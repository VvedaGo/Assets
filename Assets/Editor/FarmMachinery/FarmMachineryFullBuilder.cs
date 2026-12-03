using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEditor.Animations;
using UnityEngine;
using static FarmMachinery.Editor.FarmMachineryCatalog;
using Rig = FarmMachinery.Editor.FarmMachineryFullRig.Rig;
using Kind = FarmMachinery.Editor.FarmMachineryFullRig.Kind;
using Move = FarmMachinery.Editor.FarmMachineryFullRig.Move;
using Group = FarmMachinery.Editor.FarmMachineryFullRig.Group;

namespace FarmMachinery.Editor
{
    /// <summary>
    /// Full-only layer on top of the shared build: compound colliders on the base prefabs, playable Prefab Variants
    /// (Full/Art/Prefabs/Playable), animated Prefab Variants with their clips and controllers (Full/Art/Prefabs/Animated,
    /// Full/Art/Animations) and the two playable demo scenes. Runs on the unstaged layout. Idempotent.
    /// </summary>
    public static class FarmMachineryFullBuilder
    {
        private static string Full => FarmMachineryRelease.FullRoot;
        public static string PlayableDir => $"{Full}/Art/Prefabs/Playable";
        public static string AnimatedDir => $"{Full}/Art/Prefabs/Animated";
        public static string AnimationDir => $"{Full}/Art/Animations";
        private const float WorkSeconds = 2f, CycleSeconds = 8f;

        [MenuItem("Tools/Farm Machinery/Full/Build All")]
        public static string BuildAll()
        {
            var log = new StringBuilder();
            log.AppendLine(FarmMachineryPackBuilder.BuildAll());
            log.AppendLine(BuildExtras());
            return log.ToString();
        }

        /// <summary>Everything Full adds after the shared build.</summary>
        [MenuItem("Tools/Farm Machinery/Full/Build Extras")]
        public static string BuildExtras()
        {
            var log = new StringBuilder();
            log.AppendLine(BuildColliders());
            log.AppendLine(BuildPlayable());
            log.AppendLine(BuildAnimations());
            log.AppendLine(FarmMachineryFullScenes.Build());
            return log.ToString();
        }

        /// <summary>The release dependency check with its result in the log (for batch runs).</summary>
        [MenuItem("Tools/Farm Machinery/Full/Check Dependencies")]
        public static void CheckDependencies() => Debug.Log("[FarmMachinery] dependencies\n" + FarmMachineryRelease.CheckShippedDependencies());

        /// <summary>Prefab path in the unstaged layout: Lite items in Lite, the rest in Full.</summary>
        public static string PrefabAt(string id, string variant = null)
        {
            var item = Item(id);
            var root = item.Lite ? FarmMachineryRelease.LiteRoot : Full;
            var name = $"{Prefix}{item.Name}" + (variant == null ? "" : $"_{variant}");
            return $"{root}/Art/Prefabs/{item.Category}/{name}.prefab";
        }

        public static GameObject Load(string path)
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(path);
            if (prefab == null) throw new InvalidOperationException($"Prefab missing: {path}");
            return prefab;
        }

        // ------------------------------------------------------------------ colliders

        [MenuItem("Tools/Farm Machinery/Full/Build Colliders")]
        public static string BuildColliders()
        {
            var log = new StringBuilder("[FarmMachinery] full colliders\n");
            foreach (var pair in FarmMachineryFullRig.Boxes)
            {
                var path = PrefabAt(pair.Key);
                var root = PrefabUtility.LoadPrefabContents(path);
                try
                {
                    var old = root.GetComponents<BoxCollider>();
                    var boxes = pair.Value;
                    for (var i = 0; i < boxes.Length; i++)
                    {
                        // existing components are reused so that a rebuild keeps their file ids
                        var box = i < old.Length ? old[i] : root.AddComponent<BoxCollider>();
                        var b = boxes[i];
                        box.center = new Vector3((b[0] + b[1]) * 0.5f, (b[2] + b[3]) * 0.5f, (b[4] + b[5]) * 0.5f);
                        box.size = new Vector3(b[1] - b[0], b[3] - b[2], b[5] - b[4]);
                    }
                    for (var i = boxes.Length; i < old.Length; i++) UnityEngine.Object.DestroyImmediate(old[i]);
                    PrefabUtility.SaveAsPrefabAsset(root, path);
                    log.AppendLine($"{pair.Key}: {boxes.Length} boxes");
                }
                finally { PrefabUtility.UnloadPrefabContents(root); }
            }
            // pose variants: the compound boxes describe the rest pose, so a posed variant keeps one box around the new pose
            foreach (var (id, variant) in PosedVariants)
            {
                var path = PrefabAt(id, variant);
                var root = PrefabUtility.LoadPrefabContents(path);
                try
                {
                    var boxes = root.GetComponents<BoxCollider>();
                    for (var i = 1; i < boxes.Length; i++) UnityEngine.Object.DestroyImmediate(boxes[i]);
                    var b = Lod0Bounds(root);
                    boxes[0].center = b.center - root.transform.position;
                    boxes[0].size = b.size;
                    PrefabUtility.SaveAsPrefabAsset(root, path);
                    log.AppendLine($"{id} {variant}: 1 box around the pose");
                }
                finally { PrefabUtility.UnloadPrefabContents(root); }
            }
            AssetDatabase.SaveAssets();
            foreach (var (id, variant) in PosedVariants) log.AppendLine($"{id} {variant}: {Load(PrefabAt(id, variant)).GetComponents<BoxCollider>().Length} box(es) after save");
            Debug.Log(log.ToString());
            return log.ToString();
        }

        private static readonly (string Id, string Variant)[] PosedVariants = { ("IMP-07", "Work"), ("HRV-02", "Open") };

        // ------------------------------------------------------------------ playable variants

        public static string PlayablePath(Rig rig, string variant) =>
            $"{PlayableDir}/{Path.GetFileNameWithoutExtension(PrefabAt(rig.Id, variant))}_{Suffix(rig.Kind)}.prefab";

        public static string PlayablePath(string id, string variant = null) => PlayablePath(FarmMachineryFullRig.Rigs.First(r => r.Id == id), variant);

        private static string Suffix(Kind kind) =>
            kind == Kind.Harvester ? "Drivable" : kind == Kind.Header ? "Attachable" : kind == Kind.Towed ? "Hitchable" : "Operable";

        [MenuItem("Tools/Farm Machinery/Full/Build Playable Prefabs")]
        public static string BuildPlayable()
        {
            var log = new StringBuilder("[FarmMachinery] full playable prefabs\n");
            FarmMachineryRelease.EnsureFolder(PlayableDir);
            InPreviewScene(scene =>
            {
                foreach (var rig in FarmMachineryFullRig.Rigs)
                    foreach (var variant in rig.Variants)
                    {
                        var go = Instantiate(Load(PrefabAt(rig.Id, variant)), scene);
                        try
                        {
                            Setup(go, rig, variant);
                            var path = PlayablePath(rig, variant);
                            PrefabUtility.SaveAsPrefabAsset(go, path, out var ok);
                            log.AppendLine($"{Path.GetFileName(path)}{(ok ? "" : "  ! not saved")}");
                        }
                        finally { UnityEngine.Object.DestroyImmediate(go); }
                    }
                return 0;
            });
            AssetDatabase.SaveAssets();
            Debug.Log(log.ToString());
            return log.ToString();
        }

        private static void Setup(GameObject go, Rig rig, string variant)
        {
            var working = rig.Spins.Length + rig.Slides.Length > 0 ? Working(go, rig) : null;
            if (rig.Rams.Length > 0) Rams(go, rig.Rams);
            switch (rig.Kind)
            {
                case Kind.Harvester:
                    var door = Mechanism(go, rig.Door);
                    var unload = Mechanism(go, rig.Unload);
                    var service = Mechanism(go, rig.Service);
                    var harvester = go.AddComponent<FarmHarvester>();
                    Set(harvester, s =>
                    {
                        s.FindProperty("displayName").stringValue = rig.Name;
                        Wheels(s.FindProperty("wheels"), go, rig.Wheels);
                        var pivots = s.FindProperty("steerPivots");
                        pivots.arraySize = 2;
                        pivots.GetArrayElementAtIndex(0).objectReferenceValue = Require(go, "Steer_RL");
                        pivots.GetArrayElementAtIndex(1).objectReferenceValue = Require(go, "Steer_RR");
                        s.FindProperty("frontAxleZ").floatValue = go.transform.InverseTransformPoint(Require(go, "Wheel_FL").position).z;
                        s.FindProperty("rearAxleZ").floatValue = go.transform.InverseTransformPoint(Require(go, "Wheel_RL").position).z;
                        Ref(s, "steeringWheel", Require(go, "SteeringWheel"));
                        s.FindProperty("steeringWheelAxis").vector3Value = new Vector3(0f, 0.51f, -0.22f).normalized;
                        Ref(s, "beacon", Require(go, "Beacon"));
                        Ref(s, "seat", Require(go, "Seat"));
                        Ref(s, "door", door);
                        Ref(s, "feeder", Require(go, "Feeder"));
                        Ref(s, "feederPoint", Require(go, "Feeder_Front"));
                        Ref(s, "working", working);
                        Ref(s, "unload", unload);
                        Ref(s, "service", service);
                        Ref(s, "hull", go.GetComponent<BoxCollider>());
                    });
                    break;
                case Kind.Header:
                    var lift = Mechanism(go, rig.Action);
                    var header = go.AddComponent<FarmHeader>();
                    Set(header, s =>
                    {
                        s.FindProperty("displayName").stringValue = rig.Name;
                        Ref(s, "feederPoint", Require(go, "Feeder_Rear"));
                        Ref(s, "working", working);
                        Ref(s, "mechanism", lift);
                    });
                    break;
                case Kind.Towed:
                    // the end racks of a loaded bale trailer stay up: the load stands against them
                    var group = variant != "Loaded" ? rig.Action : new Group
                    {
                        Label = "stakes and stand", Seconds = rig.Action.Seconds, Moves = rig.Action.Moves.Where(m => !m.Part.StartsWith("Rack_")).ToArray(),
                    };
                    var action = Mechanism(go, group);
                    var implement = go.AddComponent<FarmImplement>();
                    Set(implement, s =>
                    {
                        s.FindProperty("displayName").stringValue = rig.Name;
                        s.FindProperty("mount").enumValueIndex = (int)FarmMount.Drawbar;
                        Ref(s, "couplingPoint", Require(go, "Hitch_Front"));
                        var rear = Find(go, "Hitch_Rear");
                        if (rear != null) Ref(s, "rearHitch", rear);
                        s.FindProperty("axleZ").floatValue = rig.Wheels.Average(w => go.transform.InverseTransformPoint(Require(go, w).position).z);
                        Wheels(s.FindProperty("wheels"), go, rig.Wheels);
                        Ref(s, "mechanism", action);
                    });
                    break;
                default:
                    Mechanism(go, rig.Action);
                    break;
            }
        }

        private static FarmWorkingParts Working(GameObject go, Rig rig)
        {
            var working = go.AddComponent<FarmWorkingParts>();
            Set(working, s =>
            {
                var rotors = s.FindProperty("rotors");
                rotors.arraySize = rig.Spins.Length;
                for (var i = 0; i < rig.Spins.Length; i++)
                {
                    var entry = rotors.GetArrayElementAtIndex(i);
                    entry.FindPropertyRelative("part").objectReferenceValue = Require(go, rig.Spins[i].Part);
                    entry.FindPropertyRelative("axis").vector3Value = rig.Spins[i].Axis;
                    entry.FindPropertyRelative("degreesPerSecond").floatValue = rig.Spins[i].Speed;
                }
                var sliders = s.FindProperty("sliders");
                sliders.arraySize = rig.Slides.Length;
                for (var i = 0; i < rig.Slides.Length; i++)
                {
                    var entry = sliders.GetArrayElementAtIndex(i);
                    entry.FindPropertyRelative("part").objectReferenceValue = Require(go, rig.Slides[i].Part);
                    entry.FindPropertyRelative("travel").vector3Value = rig.Slides[i].Travel;
                    entry.FindPropertyRelative("cyclesPerSecond").floatValue = rig.Slides[i].Hertz;
                }
                s.FindProperty("running").boolValue = rig.Running;
                s.FindProperty("runWhenMoving").boolValue = rig.RunWhenMoving;
            });
            return working;
        }

        private static void Rams(GameObject go, string[] names)
        {
            var rams = go.AddComponent<FarmRams>();
            Set(rams, s =>
            {
                var list = s.FindProperty("rams");
                list.arraySize = names.Length;
                for (var i = 0; i < names.Length; i++)
                {
                    list.GetArrayElementAtIndex(i).FindPropertyRelative("cylinder").objectReferenceValue = Require(go, names[i] + "_Cyl");
                    list.GetArrayElementAtIndex(i).FindPropertyRelative("rod").objectReferenceValue = Require(go, names[i] + "_Rod");
                }
            });
        }

        private static FarmMechanism Mechanism(GameObject go, Group group)
        {
            var mechanism = go.AddComponent<FarmMechanism>();
            Set(mechanism, s =>
            {
                s.FindProperty("label").stringValue = group.Label;
                s.FindProperty("duration").floatValue = group.Seconds;
                var list = s.FindProperty("motions");
                list.arraySize = group.Moves.Length;
                for (var i = 0; i < group.Moves.Length; i++)
                {
                    var move = group.Moves[i];
                    var entry = list.GetArrayElementAtIndex(i);
                    entry.FindPropertyRelative("part").objectReferenceValue = Require(go, move.Part);
                    entry.FindPropertyRelative("axis").vector3Value = move.Axis;
                    entry.FindPropertyRelative("angle").floatValue = move.Angle;
                    entry.FindPropertyRelative("shift").vector3Value = move.Shift;
                    entry.FindPropertyRelative("delay").floatValue = move.Delay;
                }
                s.FindProperty("hideWhenOpen").arraySize = 0;
            });
            return mechanism;
        }

        private static void Wheels(SerializedProperty list, GameObject go, string[] names)
        {
            list.arraySize = names.Length;
            for (var i = 0; i < names.Length; i++)
            {
                var wheel = Require(go, names[i]);
                var entry = list.GetArrayElementAtIndex(i);
                entry.FindPropertyRelative("wheel").objectReferenceValue = wheel;
                entry.FindPropertyRelative("axis").vector3Value = Vector3.right;
                entry.FindPropertyRelative("radius").floatValue = wheel.GetComponent<MeshFilter>().sharedMesh.bounds.extents.y;
            }
        }

        public static void Set(UnityEngine.Object target, Action<SerializedObject> edit)
        {
            var serialized = new SerializedObject(target);
            edit(serialized);
            serialized.ApplyModifiedPropertiesWithoutUndo();
        }

        public static void Ref(SerializedObject s, string property, UnityEngine.Object value) => s.FindProperty(property).objectReferenceValue = value;

        // ------------------------------------------------------------------ animations

        [MenuItem("Tools/Farm Machinery/Full/Build Animations")]
        public static string BuildAnimations()
        {
            var log = new StringBuilder("[FarmMachinery] full animations\n");
            FarmMachineryRelease.EnsureFolder(AnimatedDir);
            FarmMachineryRelease.EnsureFolder(AnimationDir);
            InPreviewScene(scene =>
            {
                foreach (var rig in FarmMachineryFullRig.Rigs)
                {
                    var name = Prefix + Item(rig.Id).Name;
                    var clips = new List<AnimationClip>();
                    var sample = Instantiate(Load(PrefabAt(rig.Id)), scene);
                    try
                    {
                        if (rig.Spins.Length + rig.Slides.Length > 0)
                            clips.Add(Record(sample, $"{name}_Work", WorkSeconds, 48, t => PoseWork(sample, rig, t), rig, log));
                        var moves = new[] { rig.Door, rig.Unload, rig.Service, rig.Action }.Where(g => g != null).SelectMany(g => g.Moves).ToArray();
                        if (moves.Length > 0)
                            clips.Add(Record(sample, $"{name}_Cycle", CycleSeconds, 64, t => PoseCycle(sample, moves, t), rig, log));
                    }
                    finally { UnityEngine.Object.DestroyImmediate(sample); }

                    var controllerPath = $"{AnimationDir}/{name}.controller";
                    var controller = AssetDatabase.LoadAssetAtPath<AnimatorController>(controllerPath)
                                     ?? AnimatorController.CreateAnimatorControllerAtPath(controllerPath);
                    var machine = controller.layers[0].stateMachine;
                    var states = machine.states.Select(s => s.state).ToList();
                    for (var i = 0; i < clips.Count; i++)
                    {
                        var label = clips[i].name.Substring(name.Length + 1);
                        var state = states.FirstOrDefault(s => s.name == label) ?? machine.AddState(label);
                        state.motion = clips[i];
                        if (i == 0) machine.defaultState = state;
                    }
                    EditorUtility.SetDirty(controller);

                    foreach (var variant in rig.Variants.Where(v => v != "Loaded"))
                    {
                        var go = Instantiate(Load(PrefabAt(rig.Id, variant)), scene);
                        try
                        {
                            var animator = go.GetComponent<Animator>();
                            if (animator == null) animator = go.AddComponent<Animator>();
                            animator.runtimeAnimatorController = controller;
                            animator.applyRootMotion = false;
                            var path = $"{AnimatedDir}/{Path.GetFileNameWithoutExtension(PrefabAt(rig.Id, variant))}_Animated.prefab";
                            PrefabUtility.SaveAsPrefabAsset(go, path, out var ok);
                            log.AppendLine($"{Path.GetFileName(path)}: states {string.Join(", ", clips.Select(c => c.name.Substring(name.Length + 1)))}{(ok ? "" : "  ! not saved")}");
                        }
                        finally { UnityEngine.Object.DestroyImmediate(go); }
                    }
                }
                return 0;
            });
            AssetDatabase.SaveAssets();
            Debug.Log(log.ToString());
            return log.ToString();
        }

        private static readonly Dictionary<Transform, (Quaternion Rotation, Vector3 Position)> Rest = new Dictionary<Transform, (Quaternion, Vector3)>();

        private static (Quaternion Rotation, Vector3 Position) RestOf(Transform t)
        {
            if (!Rest.TryGetValue(t, out var value)) Rest[t] = value = (t.localRotation, t.localPosition);
            return value;
        }

        private static IEnumerable<Transform> PoseWork(GameObject go, Rig rig, float time)
        {
            foreach (var spin in rig.Spins)
            {
                var part = Require(go, spin.Part);
                part.localRotation = RestOf(part).Rotation * Quaternion.AngleAxis(spin.Speed * time, spin.Axis);
                yield return part;
            }
            foreach (var slide in rig.Slides)
            {
                var part = Require(go, slide.Part);
                part.localPosition = RestOf(part).Position + slide.Travel * Mathf.Sin(time * slide.Hertz * Mathf.PI * 2f);
                yield return part;
            }
        }

        /// <summary>Rest → open (0.5–3.5 s) → hold → rest (4.5–7.5 s), each move after its own delay.</summary>
        private static IEnumerable<Transform> PoseCycle(GameObject go, Move[] moves, float time)
        {
            var progress = time < 4f ? Mathf.InverseLerp(0.5f, 3.5f, time) : 1f - Mathf.InverseLerp(4.5f, 7.5f, time);
            foreach (var move in moves)
            {
                var part = Require(go, move.Part);
                var t = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(move.Delay, 1f, progress));
                var rest = RestOf(part);
                part.localRotation = Quaternion.AngleAxis(move.Angle * t, move.Axis) * rest.Rotation;
                part.localPosition = rest.Position + move.Shift * t;
                yield return part;
            }
        }

        /// <summary>Poses the sample at every key, aims the rams and writes the local pose of every touched part into a looping clip.</summary>
        private static AnimationClip Record(GameObject go, string name, float seconds, int keys, Func<float, IEnumerable<Transform>> pose, Rig rig, StringBuilder log)
        {
            Rest.Clear();
            var rams = rig.Rams.Select(n => (Cyl: Require(go, n + "_Cyl"), Rod: Require(go, n + "_Rod"))).ToArray();
            var ramLocal = rams.Select(r => (Cyl: r.Cyl.localRotation, Rod: r.Rod.localRotation)).ToArray();
            var ramRest = rams.Select(r => (Direction: go.transform.InverseTransformDirection(r.Rod.position - r.Cyl.position),
                                            Cyl: Quaternion.Inverse(go.transform.rotation) * r.Cyl.rotation,
                                            Rod: Quaternion.Inverse(go.transform.rotation) * r.Rod.rotation)).ToArray();
            var touched = new Dictionary<Transform, List<(float Time, Quaternion Rotation, Vector3 Position)>>();
            for (var k = 0; k <= keys; k++)
            {
                var time = seconds * k / keys;
                for (var i = 0; i < rams.Length; i++) { rams[i].Cyl.localRotation = ramLocal[i].Cyl; rams[i].Rod.localRotation = ramLocal[i].Rod; }
                var parts = pose(time).ToList();
                for (var i = 0; i < rams.Length; i++)
                {
                    var now = go.transform.InverseTransformDirection(rams[i].Rod.position - rams[i].Cyl.position);
                    var turn = go.transform.rotation * Quaternion.FromToRotation(ramRest[i].Direction, now);
                    rams[i].Cyl.rotation = turn * ramRest[i].Cyl;
                    rams[i].Rod.rotation = turn * ramRest[i].Rod;
                    parts.Add(rams[i].Cyl);
                    parts.Add(rams[i].Rod);
                }
                foreach (var part in parts.Distinct())
                {
                    if (!touched.TryGetValue(part, out var list)) touched[part] = list = new List<(float, Quaternion, Vector3)>();
                    var rotation = part.localRotation;
                    if (list.Count > 0 && Quaternion.Dot(list[list.Count - 1].Rotation, rotation) < 0f)
                        rotation = new Quaternion(-rotation.x, -rotation.y, -rotation.z, -rotation.w);
                    list.Add((time, rotation, part.localPosition));
                }
            }
            var path = $"{AnimationDir}/{name}.anim";
            var clip = AssetDatabase.LoadAssetAtPath<AnimationClip>(path);
            if (clip == null)
            {
                clip = new AnimationClip();
                AssetDatabase.CreateAsset(clip, path);
            }
            clip.ClearCurves();
            clip.frameRate = 30f;
            var animated = 0;
            foreach (var pair in touched)
            {
                var transformPath = AnimationUtility.CalculateTransformPath(pair.Key, go.transform);
                var list = pair.Value;
                var turns = list.Any(v => Mathf.Abs(Quaternion.Dot(v.Rotation, list[0].Rotation)) < 0.999999f);
                var shifts = list.Any(v => (v.Position - list[0].Position).sqrMagnitude > 1e-8f);
                if (turns)
                {
                    Curve(clip, transformPath, "localRotation.x", list.Select(v => new Keyframe(v.Time, v.Rotation.x)));
                    Curve(clip, transformPath, "localRotation.y", list.Select(v => new Keyframe(v.Time, v.Rotation.y)));
                    Curve(clip, transformPath, "localRotation.z", list.Select(v => new Keyframe(v.Time, v.Rotation.z)));
                    Curve(clip, transformPath, "localRotation.w", list.Select(v => new Keyframe(v.Time, v.Rotation.w)));
                }
                if (shifts)
                {
                    Curve(clip, transformPath, "localPosition.x", list.Select(v => new Keyframe(v.Time, v.Position.x)));
                    Curve(clip, transformPath, "localPosition.y", list.Select(v => new Keyframe(v.Time, v.Position.y)));
                    Curve(clip, transformPath, "localPosition.z", list.Select(v => new Keyframe(v.Time, v.Position.z)));
                }
                if (turns || shifts) animated++;
                var rest = RestOf(pair.Key);
                pair.Key.localRotation = rest.Rotation;
                pair.Key.localPosition = rest.Position;
            }
            for (var i = 0; i < rams.Length; i++) { rams[i].Cyl.localRotation = ramLocal[i].Cyl; rams[i].Rod.localRotation = ramLocal[i].Rod; }
            var settings = AnimationUtility.GetAnimationClipSettings(clip);
            settings.loopTime = true;
            AnimationUtility.SetAnimationClipSettings(clip, settings);
            EditorUtility.SetDirty(clip);
            log.AppendLine($"{name}: {seconds:F0} s, {animated} animated parts");
            return clip;
        }

        private static void Curve(AnimationClip clip, string path, string property, IEnumerable<Keyframe> keys)
        {
            var curve = new AnimationCurve(keys.ToArray());
            for (var i = 0; i < curve.length; i++)
            {
                AnimationUtility.SetKeyLeftTangentMode(curve, i, AnimationUtility.TangentMode.Linear);
                AnimationUtility.SetKeyRightTangentMode(curve, i, AnimationUtility.TangentMode.Linear);
            }
            clip.SetCurve(path, typeof(Transform), property, curve);
        }
    }
}
