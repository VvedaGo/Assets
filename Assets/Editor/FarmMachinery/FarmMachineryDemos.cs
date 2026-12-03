using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEditor.Animations;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using static FarmMachinery.Editor.FarmMachineryCatalog;

namespace FarmMachinery.Editor
{
    /// <summary>
    /// Demo scenes of the reworked Lite: Demo_Animations (every animated prefab looping on a neutral floor) and script-free
    /// camera tours (an Animator on the Main Camera) for Demo_Animations and Demo_FieldWork. Idempotent.
    /// </summary>
    public static class FarmMachineryDemos
    {
        public const string AnimationsScene = "Demo_Animations";
        private const string FloorSource = "Demo_Catalog_Lite";
        private static string TourDir => $"{FarmMachineryRelease.LiteRoot}/Demo/Settings";

        private struct View
        {
            public Vector3 Position;
            public Quaternion Rotation;
        }

        private static Transform DemoRoot(Scene scene) =>
            scene.GetRootGameObjects().First(g => g.name == FarmMachineryPackBuilder.Config.Tag + "_Demo").transform;

        // ------------------------------------------------------------------ animations showcase

        [MenuItem("Tools/Farm Machinery/Playable/Build Demo_Animations")]
        public static string BuildAnimationsScene()
        {
            var scene = EditorSceneManager.OpenScene(FarmMachineryRelease.WorkScenePath(FloorSource), OpenSceneMode.Single);
            var root = DemoRoot(scene);
            var machines = root.GetComponentsInChildren<Transform>(true)
                .Where(t => PrefabUtility.IsOutermostPrefabInstanceRoot(t.gameObject) &&
                            PrefabUtility.GetPrefabAssetPathOfNearestInstanceRoot(t.gameObject).StartsWith(FarmMachineryPackBuilder.Config.PrefabDir + "/"))
                .Select(t => t.gameObject).ToList();
            foreach (var machine in machines) UnityEngine.Object.DestroyImmediate(machine);

            var show = new GameObject("Animated").transform;
            show.SetParent(root, false);
            // rows from back to front: id and width reserved for the widest pose of the clip, in metres
            var rows = new[]
            {
                new[] { ("IMP-03", 12f), ("IMP-05", 6.5f), ("TRL-01", 5f), ("TRL-02", 5f) },
                new[] { ("TRC-02", 6.5f), ("TRC-01", 5.5f), ("TRL-03", 5f), ("IMP-02", 6f), ("IMP-04", 6f) },
                new[] { ("IMP-01", 4f), ("IMP-06", 5f), ("ATT-01", 3f), ("ATT-02", 3f) },
            };
            var depth = new[] { 9f, 0f, -8f };
            var views = new List<View>();
            var count = 0;
            for (var r = 0; r < rows.Length; r++)
            {
                var x = -rows[r].Sum(i => i.Item2) * 0.5f;
                foreach (var (id, width) in rows[r])
                {
                    var path = $"{FarmMachineryAnimations.PrefabDir}/{System.IO.Path.GetFileNameWithoutExtension(BasePath(id))}_Animated.prefab";
                    var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(path) ?? throw new InvalidOperationException($"missing {path}");
                    var go = (GameObject)PrefabUtility.InstantiatePrefab(prefab, scene);
                    go.transform.SetParent(show, false);
                    var slot = x + width * 0.5f;
                    // machines hanging on a linkage are shown resting on the floor
                    var lowest = Lod0Bounds(go).min.y;
                    go.transform.SetPositionAndRotation(new Vector3(slot, lowest > 0.02f ? -lowest : 0f, depth[r]), Quaternion.Euler(0f, 215f, 0f));
                    x += width;
                    count++;
                }
                var half = rows[r].Sum(i => i.Item2) * 0.5f;
                views.Add(Look(new Vector3(-half * 0.45f, 6.5f, depth[r] - 15f), new Vector3(-half * 0.3f, 1f, depth[r])));
                views.Add(Look(new Vector3(half * 0.45f, 6.5f, depth[r] - 15f), new Vector3(half * 0.3f, 1f, depth[r])));
            }
            views.Insert(0, Look(new Vector3(0f, 15.5f, -27f), new Vector3(0f, 0f, 0f)));

            var camera = root.GetComponentsInChildren<Camera>(true).First(c => c.CompareTag("MainCamera"));
            camera.orthographic = false;
            camera.fieldOfView = 38f;
            camera.transform.SetPositionAndRotation(views[0].Position, views[0].Rotation);
            Tour(camera, AnimationsScene, views);
            EditorSceneManager.SaveScene(scene, FarmMachineryRelease.WorkScenePath(AnimationsScene));
            return $"[FarmMachinery] {AnimationsScene}: {count} animated prefabs, {views.Count} tour views";
        }

        private static View Look(Vector3 from, Vector3 at) => new View { Position = from, Rotation = Quaternion.LookRotation(at - from) };

        // ------------------------------------------------------------------ camera tours

        /// <summary>Tour of Demo_FieldWork through its saved shot viewpoints.</summary>
        [MenuItem("Tools/Farm Machinery/Playable/Build FieldWork Tour")]
        public static string BuildFieldWorkTour()
        {
            var scene = EditorSceneManager.OpenScene(FarmMachineryRelease.WorkScenePath("Demo_FieldWork"), OpenSceneMode.Single);
            var cameras = DemoRoot(scene).GetComponentsInChildren<Camera>(true);
            var main = cameras.First(c => c.CompareTag("MainCamera") && c.gameObject.activeSelf);
            var views = new[] { main }.Concat(cameras.Where(c => c != main && c.name.Contains("Beauty") || c != main && c.name.Contains("Close")))
                .Select(c => new View { Position = c.transform.position, Rotation = c.transform.rotation }).ToList();
            Tour(main, "Demo_FieldWork", views);
            EditorSceneManager.MarkSceneDirty(scene);
            EditorSceneManager.SaveScene(scene);
            return $"[FarmMachinery] Demo_FieldWork tour: {views.Count} views from {string.Join(", ", cameras.Select(c => c.name))}";
        }

        /// <summary>Holds each view for three seconds with a slow push in, then glides to the next; loops.</summary>
        private static void Tour(Camera camera, string sceneName, List<View> views)
        {
            const float hold = 3f, move = 2.5f;
            FarmMachineryRelease.EnsureFolder(TourDir);
            var path = $"{TourDir}/{sceneName}_Tour.anim";
            var clip = AssetDatabase.LoadAssetAtPath<AnimationClip>(path);
            if (clip == null)
            {
                clip = new AnimationClip();
                AssetDatabase.CreateAsset(clip, path);
            }
            clip.ClearCurves();
            var curves = Enumerable.Range(0, 7).Select(_ => new AnimationCurve()).ToArray();
            var previous = views[0].Rotation;
            var time = 0f;
            void Key(Vector3 position, Quaternion rotation)
            {
                if (Quaternion.Dot(previous, rotation) < 0f) rotation = new Quaternion(-rotation.x, -rotation.y, -rotation.z, -rotation.w);
                previous = rotation;
                for (var c = 0; c < 3; c++) curves[c].AddKey(time, position[c]);
                for (var c = 0; c < 4; c++) curves[3 + c].AddKey(time, rotation[c]);
            }
            foreach (var view in views)
            {
                Key(view.Position, view.Rotation);
                time += hold;
                Key(view.Position + view.Rotation * Vector3.forward * 1.2f, view.Rotation);
                time += move;
            }
            Key(views[0].Position, views[0].Rotation);
            var names = new[] { "m_LocalPosition.x", "m_LocalPosition.y", "m_LocalPosition.z", "m_LocalRotation.x", "m_LocalRotation.y", "m_LocalRotation.z", "m_LocalRotation.w" };
            for (var c = 0; c < 7; c++)
            {
                for (var k = 0; k < curves[c].length; k++)
                {
                    AnimationUtility.SetKeyLeftTangentMode(curves[c], k, AnimationUtility.TangentMode.ClampedAuto);
                    AnimationUtility.SetKeyRightTangentMode(curves[c], k, AnimationUtility.TangentMode.ClampedAuto);
                }
                AnimationUtility.SetEditorCurve(clip, EditorCurveBinding.FloatCurve("", typeof(Transform), names[c]), curves[c]);
            }
            var settings = AnimationUtility.GetAnimationClipSettings(clip);
            settings.loopTime = true;
            AnimationUtility.SetAnimationClipSettings(clip, settings);

            var controllerPath = $"{TourDir}/{sceneName}_Tour.controller";
            var controller = AssetDatabase.LoadAssetAtPath<AnimatorController>(controllerPath);
            if (controller == null) controller = AnimatorController.CreateAnimatorControllerAtPath(controllerPath);
            var machine = controller.layers[0].stateMachine;
            var state = machine.states.Select(s => s.state).FirstOrDefault();
            if (state == null) state = machine.AddState("Tour");
            state.motion = clip;
            var animator = camera.GetComponent<Animator>();
            if (animator == null) animator = camera.gameObject.AddComponent<Animator>();
            animator.runtimeAnimatorController = controller;
            animator.applyRootMotion = false;
            EditorUtility.SetDirty(clip);
            EditorUtility.SetDirty(controller);
            AssetDatabase.SaveAssets();
        }
    }
}
