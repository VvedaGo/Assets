using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEditor.Animations;
using UnityEngine;

namespace CottageGardenDecor.Editor
{
    /// <summary>
    /// Demo_CottageGarden shipping step (STORE-08, rework 2026-12-04), run by CottageGardenDecorSceneFinalize after the Main Camera
    /// is made: (1) the gate arch of Comp_RoseArchEntrance, the swing and the shepherd hook of Comp_WildlifeLawn are replaced in the
    /// scene by their animated variants (same pose; the CMP prefab assets stay static, the swap is a scene override of the
    /// composition instance); (2) cloud E joins the Hero sky (U-FIX-05: the prefab is also used by the AltView media shot);
    /// (3) the Main Camera gets an Animator with a looping camera tour clip (no scripts): approach to the rose-arch gate, over the
    /// arch, across the garden to the swing, out over the fountain and back to the Hero view.
    /// Re-running is safe: swapped instances are found by their prefab, assets are rewritten with the same keys.
    /// </summary>
    public static class CottageGardenDecorDemoTour
    {
        public static string AnimDir => CottageGardenDecorPackBuilder.Config.DemoDir + "/Animations";
        public const string ClipName = "FMS_Garden_Demo_CameraTour";
        public const float Period = 24f;

        /// <summary>Tour waypoints: time, camera position, look-at point (world, lawn top y 0). The first point is the Hero shot
        /// (the camera pose of the saved scene); the loop returns to it.</summary>
        public static readonly (float t, Vector3 pos, Vector3 look)[] Waypoints =
        {
            (0.0f,  new Vector3(2.58f, 17.44f, -21.98f), new Vector3(-0.3f, 0f, -1.4f)),
            (3.5f,  new Vector3(-4.2f, 6.5f, -15.0f),   new Vector3(-5.9f, 1.0f, -4.7f)),
            (6.5f,  new Vector3(-5.9f, 1.9f, -9.6f),    new Vector3(-5.9f, 1.3f, -4.7f)),   // in front of the gate, eye level
            (9.0f,  new Vector3(-5.6f, 6.5f, -4.2f),    new Vector3(-2.0f, 0.5f, 2.0f)),    // up over the rose arch, the garden ahead
            (12.0f, new Vector3(-2.2f, 4.2f, 0.8f),     new Vector3(2.0f, 1.2f, 3.2f)),     // the gazebo ahead
            (15.0f, new Vector3(1.4f, 3.6f, 1.0f),      new Vector3(2.7f, 0.9f, -3.7f)),    // down to the swing (front, north side)
            (17.5f, new Vector3(6.6f, 3.2f, -0.8f),     new Vector3(2.7f, 0.9f, -3.9f)),    // around the swing
            (20.5f, new Vector3(12.0f, 7.5f, -6.5f),    new Vector3(5.0f, 0.5f, -1.0f)),    // out over the fountain
            (22.5f, new Vector3(9.0f, 13.0f, -17.0f),   new Vector3(1.0f, 0f, -2.0f)),
        };

        private static readonly (string from, string to)[] Swaps =
        {
            ("STR/FMS_Garden_Arch_Wood_Gate", "FMS_Garden_Arch_Wood_Gate_Animated"),
            ("FUR/FMS_Garden_Swing", "FMS_Garden_Swing_Animated"),
            ("ORN/FMS_Garden_Shepherd_Hook", "FMS_Garden_Shepherd_Hook_Animated"),
        };

        public static string Apply(Transform root, Camera main)
        {
            var log = new StringBuilder();
            log.Append(SwapAnimated(root));
            log.Append(CloudE(root, main));
            log.Append(Tour(main));
            return log.ToString();
        }

        private static string SwapAnimated(Transform root)
        {
            var log = new StringBuilder();
            var prefabDir = CottageGardenDecorPackBuilder.Config.PrefabDir;
            foreach (var (from, to) in Swaps)
            {
                var fromPath = $"{prefabDir}/{from}.prefab";
                var variant = AssetDatabase.LoadAssetAtPath<GameObject>(CottageGardenDecorAnimated.PathOf(to))
                              ?? throw new FileNotFoundException(CottageGardenDecorAnimated.PathOf(to) + " (run Build Prefabs)");
                var statics = root.GetComponentsInChildren<Transform>(true)
                    .Where(t => PrefabUtility.IsAnyPrefabInstanceRoot(t.gameObject) && PrefabUtility.GetPrefabAssetPathOfNearestInstanceRoot(t.gameObject) == fromPath)
                    .ToList();
                foreach (var s in statics)
                {
                    var go = (GameObject)PrefabUtility.InstantiatePrefab(variant, s.parent);
                    go.transform.SetLocalPositionAndRotation(s.localPosition, s.localRotation);
                    go.transform.localScale = s.localScale;
                    go.transform.SetSiblingIndex(s.GetSiblingIndex() + 1);
                    var where = s.parent != null ? s.parent.name : "scene";
                    Object.DestroyImmediate(s.gameObject);   // inside a composition instance: a removed-GameObject override of the scene
                    log.AppendLine($"{where}: {Path.GetFileName(fromPath)} -> {to} at {go.transform.position.ToString("F2")}");
                }
                var count = root.GetComponentsInChildren<Transform>(true).Count(t => PrefabUtility.IsAnyPrefabInstanceRoot(t.gameObject)
                    && PrefabUtility.GetPrefabAssetPathOfNearestInstanceRoot(t.gameObject) == CottageGardenDecorAnimated.PathOf(to));
                if (statics.Count == 0) log.AppendLine($"{to}: {count} in the scene (already swapped)");
            }
            return log.ToString();
        }

        private static string CloudE(Transform root, Camera main)
        {
            var sky = root.Find("Clouds_Hero");
            if (sky == null) return "no Clouds_Hero\n";
            if (sky.Cast<Transform>().Any(t => t.name.StartsWith("FMS_Garden_Demo_Cloud_E"))) return "cloud E already in Clouds_Hero\n";
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(CottageGardenDecorPackBuilder.Config.DemoDir + "/Prefabs/FMS_Garden_Demo_Cloud_E.prefab");
            var cloud = (GameObject)PrefabUtility.InstantiatePrefab(prefab, sky);
            var aspect = main.aspect; main.aspect = 16f / 9f;
            var ray = main.ViewportPointToRay(new Vector3(0.55f, 0.95f, 0));
            main.ResetAspect();
            cloud.transform.position = ray.origin + ray.direction * 50f;
            cloud.transform.rotation = Quaternion.Euler(0, main.transform.eulerAngles.y + 5f, 0);
            cloud.transform.localScale = Vector3.one * 0.5f;
            return $"cloud E added to Clouds_Hero at {cloud.transform.position.ToString("F1")}\n";
        }

        private static string Tour(Camera main)
        {
            Directory.CreateDirectory(AnimDir);
            var clipPath = $"{AnimDir}/{ClipName}.anim";
            var clip = AssetDatabase.LoadAssetAtPath<AnimationClip>(clipPath);
            if (clip == null) { clip = new AnimationClip { name = ClipName, frameRate = 30 }; AssetDatabase.CreateAsset(clip, clipPath); }

            var n = 96;
            var eulers = new Vector3[n + 1];
            var prev = Vector3.zero;
            for (var i = 0; i <= n; i++)
            {
                var e = Quaternion.LookRotation(Look(i * Period / n) - Pos(i * Period / n)).eulerAngles;
                if (i > 0) for (var a = 0; a < 3; a++) e[a] = prev[a] + Mathf.DeltaAngle(prev[a], e[a]);   // unwrapped
                eulers[i] = prev = e;
            }
            var turns = Mathf.Round((eulers[n].y - eulers[0].y) / 360f) * 360f;   // the tour circles the garden once: end yaw = start + 360
            System.Func<float, Vector3> euler = t =>
            {
                var f = t / Period * n; var i = Mathf.Clamp(Mathf.FloorToInt(f), 0, n - 1);
                return Vector3.Lerp(eulers[i], eulers[i + 1], f - i);
            };
            var channels = new (string prop, System.Func<float, float> f)[]
            {
                ("m_LocalPosition.x", t => Pos(t).x), ("m_LocalPosition.y", t => Pos(t).y), ("m_LocalPosition.z", t => Pos(t).z),
                ("localEulerAnglesRaw.x", t => euler(t).x), ("localEulerAnglesRaw.y", t => euler(t).y), ("localEulerAnglesRaw.z", t => 0f),
            };
            foreach (var b in AnimationUtility.GetCurveBindings(clip)) AnimationUtility.SetEditorCurve(clip, b, null);
            foreach (var (prop, f) in channels)
                AnimationUtility.SetEditorCurve(clip, EditorCurveBinding.FloatCurve("", typeof(Transform), prop),
                    CottageGardenDecorAnimated.Curve(f, Period, n, prop == "localEulerAnglesRaw.y" ? turns : 0));
            var settings = AnimationUtility.GetAnimationClipSettings(clip);
            settings.loopTime = true; settings.stopTime = Period;
            AnimationUtility.SetAnimationClipSettings(clip, settings);
            EditorUtility.SetDirty(clip);

            var ctrlPath = $"{AnimDir}/{ClipName}.controller";
            var controller = AssetDatabase.LoadAssetAtPath<AnimatorController>(ctrlPath) ?? AnimatorController.CreateAnimatorControllerAtPathWithClip(ctrlPath, clip);
            var state = controller.layers[0].stateMachine.defaultState;
            if (state.motion != clip) { state.motion = clip; EditorUtility.SetDirty(controller); }
            AssetDatabase.SaveAssets();

            var animator = main.GetComponent<Animator>();
            if (animator == null) animator = main.gameObject.AddComponent<Animator>();
            animator.runtimeAnimatorController = controller;
            animator.applyRootMotion = false;
            animator.cullingMode = AnimatorCullingMode.AlwaysAnimate;   // a camera has no renderer: culling would freeze it
            main.transform.SetPositionAndRotation(Pos(0), Quaternion.LookRotation(Look(0) - Pos(0)));
            return $"camera tour {ClipName}: {Waypoints.Length} waypoints, {Period} s loop, keys every {Period / n:0.##} s, yaw turn over the loop {turns}\n";
        }

        public static Vector3 Pos(float t) => Spline(t, w => w.pos);
        public static Vector3 Look(float t) => Spline(t, w => w.look);

        /// <summary>Closed centripetal-free (uniform) Catmull-Rom through the waypoints, time-parameterised per segment.</summary>
        private static Vector3 Spline(float t, System.Func<(float t, Vector3 pos, Vector3 look), Vector3> pick)
        {
            t = Mathf.Repeat(t, Period);
            var w = Waypoints; var m = w.Length;
            var i = 0;
            while (i < m - 1 && t >= w[i + 1].t) i++;
            var t0 = w[i].t; var t1 = i + 1 < m ? w[i + 1].t : Period;
            var u = (t - t0) / (t1 - t0);
            Vector3 P(int k) => pick(w[((k % m) + m) % m]);
            var p0 = P(i - 1); var p1 = P(i); var p2 = P(i + 1); var p3 = P(i + 2);
            return 0.5f * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u * u * u);
        }
    }
}
