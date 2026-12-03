using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEditor.Animations;
using UnityEngine;
using static FarmMachinery.Editor.FarmMachineryCatalog;

namespace FarmMachinery.Editor
{
    /// <summary>
    /// Animation clips for people who do not want the scripts (REQUIREMENTS STORE-07): Prefab Variants of the base prefabs with
    /// an Animator in Art/Prefabs/Animated. The clips are recorded from the playable components posed frame by frame, so the
    /// struts and rams move exactly as in the demo. Idempotent: clips and controllers are overwritten in place.
    /// </summary>
    public static class FarmMachineryAnimations
    {
        private const float Rate = 30f;
        public static string ClipDir => $"{FarmMachineryRelease.LiteRoot}/Art/Animations";
        public static string PrefabDir => $"{FarmMachineryRelease.LiteRoot}/Art/Prefabs/Animated";

        private sealed class Take
        {
            public string Name;
            public float Seconds;
            public Action<float> Pose;
        }

        [MenuItem("Tools/Farm Machinery/Playable/Build Animations")]
        public static string Build()
        {
            var log = new StringBuilder("[FarmMachinery] animations\n");
            FarmMachineryRelease.EnsureFolder(ClipDir);
            FarmMachineryRelease.EnsureFolder(PrefabDir);
            foreach (var id in FarmMachineryPlayable.TractorIds)
                Record(id, FarmMachineryPlayable.Path(id, null, "Drivable"), TractorTakes, log);
            foreach (var rig in FarmMachineryPlayable.Rigs().Where(r => r.Variant == null))
                Record(rig.Id, FarmMachineryPlayable.PlayablePath(rig), go => ImplementTakes(go, rig), log);
            AssetDatabase.SaveAssets();
            Debug.Log(log.ToString());
            return log.ToString();
        }

        /// <summary>Open, hold, close, hold: progress of a looping two-state mechanism.</summary>
        private static float Cycle(float time, float move, float hold)
        {
            if (time < move) return time / move;
            if (time < move + hold) return 1f;
            if (time < 2f * move + hold) return 1f - (time - move - hold) / move;
            return 0f;
        }

        private static List<Take> TractorTakes(GameObject go)
        {
            var linkage = go.GetComponent<FarmLinkage>();
            var door = go.GetComponents<FarmMechanism>().First(m => m.Label == "door");
            var large = Find(go, "Frame_Front") != null;
            var wheels = new[] { "Wheel_FL", "Wheel_FR", "Wheel_RL", "Wheel_RR" }.Select(n => Require(go, n)).ToArray();
            var wheelRest = wheels.Select(w => w.localRotation).ToArray();
            var beacon = Require(go, "Beacon");
            var beaconRest = beacon.localRotation;
            var pivots = (large ? new[] { "Frame_Front" } : new[] { "Steer_FL", "Steer_FR" }).Select(n => Require(go, n)).ToArray();
            var pivotRest = pivots.Select(p => p.localRotation).ToArray();
            var steering = Require(go, "SteeringWheel");
            var steeringRest = steering.localRotation;
            var column = new Vector3(0f, 0.41f, -0.29f).normalized;
            var rams = large ? new[] { "L", "R" }.Select(s => new FarmStrut { cylinder = Require(go, $"Steer_{s}_Cyl"), rod = Require(go, $"Steer_{s}_Rod") }).ToArray()
                             : Array.Empty<FarmStrut>();
            foreach (var ram in rams) ram.Prepare(go.transform);
            return new List<Take>
            {
                // whole turns over the loop so that the seam is invisible; the small front wheels of the cab tractor turn faster
                new Take
                {
                    Name = "Drive", Seconds = 2f, Pose = t =>
                    {
                        for (var i = 0; i < wheels.Length; i++)
                            wheels[i].localRotation = wheelRest[i] * Quaternion.AngleAxis(t / 2f * 360f * (!large && i < 2 ? 3f : 2f), Vector3.right);
                        beacon.localRotation = beaconRest * Quaternion.AngleAxis(t / 2f * 720f, Vector3.up);
                    },
                },
                new Take
                {
                    Name = "Steer", Seconds = 4f, Pose = t =>
                    {
                        var angle = Mathf.Sin(t / 4f * Mathf.PI * 2f) * 28f;
                        for (var i = 0; i < pivots.Length; i++) pivots[i].localRotation = pivotRest[i] * Quaternion.AngleAxis(angle, Vector3.up);
                        steering.localRotation = steeringRest * Quaternion.AngleAxis(angle * 4f, column);
                        foreach (var ram in rams) ram.Aim(go.transform);
                    },
                },
                new Take { Name = "Linkage", Seconds = 4f, Pose = t => linkage.Pose(linkage.RaisedAngle * Mathf.SmoothStep(0f, 1f, Cycle(t, 1.3f, 0.7f))) },
                new Take { Name = "Door", Seconds = 4f, Pose = t => door.Pose(Cycle(t, 1.2f, 1f)) },
            };
        }

        private static List<Take> ImplementTakes(GameObject go, FarmMachineryPlayable.Rig rig)
        {
            var takes = new List<Take>();
            var mechanism = go.GetComponent<FarmMechanism>();
            var rams = go.GetComponents<FarmTelescope>();
            foreach (var ram in rams) ram.Prepare();
            if (mechanism != null)
            {
                var move = mechanism.Duration;
                takes.Add(new Take
                {
                    Name = Title(rig.Action), Seconds = 2f * move + 2f, Pose = t =>
                    {
                        mechanism.Pose(Cycle(t, move, 1f));
                        foreach (var ram in rams) ram.Apply();
                    },
                });
            }
            var rolling = rig.Wheels.Select(n => (Part: Require(go, n), Axis: Vector3.right)).Concat(rig.Gangs.Select(g => (Part: Require(go, g.Part), Axis: g.Axis))).ToList();
            var rest = rolling.Select(r => r.Part.localRotation).ToList();
            if (rig.Rotors.Length > 0)
            {
                var rotors = rig.Rotors.Select(n => Require(go, n)).ToArray();
                var rotorRest = rotors.Select(r => r.localRotation).ToArray();
                takes.Add(new Take
                {
                    Name = "Cutting", Seconds = 1f, Pose = t =>
                    {
                        mechanism.Pose(1f);
                        for (var i = 0; i < rotors.Length; i++) rotors[i].localRotation = rotorRest[i] * Quaternion.AngleAxis(t * 720f, rig.RotorAxis);
                    },
                });
            }
            else if (rolling.Count > 0)
                takes.Add(new Take
                {
                    Name = "Rolling", Seconds = 2f, Pose = t =>
                    {
                        for (var i = 0; i < rolling.Count; i++) rolling[i].Part.localRotation = rest[i] * Quaternion.AngleAxis(t * 180f, rolling[i].Axis);
                    },
                });
            return takes;
        }

        private static string Title(string action) =>
            string.Concat(action.Split(' ').Where(w => w != "the" && w != "and").Select(w => char.ToUpperInvariant(w[0]) + w.Substring(1)));

        private static void Record(string id, string playable, Func<GameObject, List<Take>> takes, StringBuilder log)
        {
            var baseName = System.IO.Path.GetFileNameWithoutExtension(PrefabPath(id, null));
            var clips = new List<AnimationClip>();
            InPreviewScene(scene =>
            {
                var source = AssetDatabase.LoadAssetAtPath<GameObject>(playable) ?? throw new InvalidOperationException($"missing {playable}");
                var count = 1;
                for (var i = 0; i < count; i++)
                {
                    var go = Instantiate(source, scene);                // every take starts from a fresh rest pose
                    var list = takes(go);
                    count = list.Count;
                    if (i < count) clips.Add(Bake(go, list[i], $"{ClipDir}/{baseName}_{list[i].Name}.anim"));
                    UnityEngine.Object.DestroyImmediate(go);
                }
                return 0;
            });
            if (clips.Count == 0) return;
            var controller = Controller($"{ClipDir}/{baseName}.controller", clips);
            InPreviewScene(scene =>
            {
                var go = Instantiate(LoadPrefab(id), scene);
                var animator = go.GetComponent<Animator>();
                if (animator == null) animator = go.AddComponent<Animator>();
                animator.runtimeAnimatorController = controller;
                animator.applyRootMotion = false;
                PrefabUtility.SaveAsPrefabAsset(go, $"{PrefabDir}/{baseName}_Animated.prefab");
                return 0;
            });
            log.AppendLine($"{baseName}_Animated: {string.Join(", ", clips.Select(c => c.name))}");
        }

        private static AnimationClip Bake(GameObject go, Take take, string path)
        {
            var transforms = go.GetComponentsInChildren<Transform>(true).Where(t => t != go.transform).ToArray();
            var restRotation = transforms.Select(t => t.localRotation).ToArray();
            var restPosition = transforms.Select(t => t.localPosition).ToArray();
            var frames = Mathf.RoundToInt(take.Seconds * Rate);
            var rotations = new Quaternion[frames + 1][];
            var positions = new Vector3[frames + 1][];
            for (var f = 0; f <= frames; f++)
            {
                take.Pose(take.Seconds * f / frames);
                rotations[f] = transforms.Select(t => t.localRotation).ToArray();
                positions[f] = transforms.Select(t => t.localPosition).ToArray();
            }

            var clip = AssetDatabase.LoadAssetAtPath<AnimationClip>(path);
            if (clip == null)
            {
                clip = new AnimationClip();
                AssetDatabase.CreateAsset(clip, path);
            }
            clip.ClearCurves();
            clip.frameRate = Rate;
            for (var i = 0; i < transforms.Length; i++)
            {
                var index = i;
                var bone = AnimationUtility.CalculateTransformPath(transforms[i], go.transform);
                if (rotations.Any(r => Quaternion.Angle(r[index], restRotation[index]) > 0.05f))
                {
                    var q = new Quaternion[frames + 1];
                    for (var f = 0; f <= frames; f++)
                    {
                        q[f] = rotations[f][index];
                        if (f > 0 && Quaternion.Dot(q[f], q[f - 1]) < 0f) q[f] = new Quaternion(-q[f].x, -q[f].y, -q[f].z, -q[f].w);
                    }
                    for (var c = 0; c < 4; c++) SetCurve(clip, bone, "m_LocalRotation." + "xyzw"[c], q.Select(v => v[c]).ToArray(), take.Seconds);
                }
                if (positions.Any(p => (p[index] - restPosition[index]).sqrMagnitude > 1e-8f))
                    for (var c = 0; c < 3; c++) SetCurve(clip, bone, "m_LocalPosition." + "xyz"[c], positions.Select(p => p[index][c]).ToArray(), take.Seconds);
            }
            var settings = AnimationUtility.GetAnimationClipSettings(clip);
            settings.loopTime = true;
            AnimationUtility.SetAnimationClipSettings(clip, settings);
            EditorUtility.SetDirty(clip);
            return clip;
        }

        private static void SetCurve(AnimationClip clip, string bone, string property, float[] values, float seconds)
        {
            var keys = Reduce(values).Select(f => new Keyframe(seconds * f / (values.Length - 1), values[f])).ToArray();
            var curve = new AnimationCurve(keys);
            for (var i = 0; i < keys.Length; i++)
            {
                AnimationUtility.SetKeyLeftTangentMode(curve, i, AnimationUtility.TangentMode.Linear);
                AnimationUtility.SetKeyRightTangentMode(curve, i, AnimationUtility.TangentMode.Linear);
            }
            AnimationUtility.SetEditorCurve(clip, EditorCurveBinding.FloatCurve(bone, typeof(Transform), property), curve);
        }

        /// <summary>Frames to keep so that linear interpolation stays within the tolerance of every recorded sample.</summary>
        private static List<int> Reduce(float[] values)
        {
            const float tolerance = 0.0004f;
            var keep = new List<int> { 0 };
            var from = 0;
            for (var to = 2; to < values.Length; to++)
            {
                for (var f = from + 1; f < to; f++)
                {
                    if (Mathf.Abs(Mathf.Lerp(values[from], values[to], (f - from) / (float)(to - from)) - values[f]) <= tolerance) continue;
                    from = to - 1;
                    keep.Add(from);
                    break;
                }
            }
            keep.Add(values.Length - 1);
            return keep;
        }

        private static AnimatorController Controller(string path, List<AnimationClip> clips)
        {
            var controller = AssetDatabase.LoadAssetAtPath<AnimatorController>(path);
            if (controller == null) controller = AnimatorController.CreateAnimatorControllerAtPath(path);
            var machine = controller.layers[0].stateMachine;
            foreach (var old in machine.states.Where(s => clips.All(c => c.name != s.state.name)).ToArray()) machine.RemoveState(old.state);
            foreach (var clip in clips)
            {
                var state = machine.states.Select(s => s.state).FirstOrDefault(s => s.name == clip.name);
                if (state == null) state = machine.AddState(clip.name);
                state.motion = clip;
            }
            // the first clip plays by default: the mechanism of an implement, the drive loop of a tractor
            machine.defaultState = machine.states.Select(s => s.state).First(s => s.name == clips[0].name);
            EditorUtility.SetDirty(controller);
            return controller;
        }
    }
}
