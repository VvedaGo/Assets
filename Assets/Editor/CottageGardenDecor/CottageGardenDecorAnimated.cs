using System;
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
    /// Animated prefab variants (STORE-07; owner decision 2026-12-04: animated variants yes). Base prefabs stay without Animator;
    /// each variant in Art/Prefabs/Animated adds one Animator with its own controller and one looping clip with a unique name
    /// (Art/Prefabs/Animated/Animations). No runtime scripts. The clips rotate the modelled pivot child of the base prefab, so its
    /// LOD1 node (moved under the part by the builder) and its collider follow.
    ///   Arch_Wood_Gate_Animated   Gate_Leaf yaw 0 → 85° (opens away from the front, -z side) and back, 4 s loop
    ///   Swing_Animated            Seat pitch ±18° (sine), 2.4 s loop
    ///   Shepherd_Hook_Animated    Hanging basket roll ±6° (sine) with ±2.5° pitch a quarter period later, 3 s loop
    /// Idempotent: existing clips are rewritten with the same keys, controllers and variants are created once and only re-saved
    /// when their settings differ.
    /// </summary>
    public static class CottageGardenDecorAnimated
    {
        public static string Dir => CottageGardenDecorPackBuilder.Config.PrefabDir + "/Animated";
        public static string AnimDir => Dir + "/Animations";

        private sealed class Spec
        {
            public string Base, Name, Clip, Part; public float Period; public int Keys;
            public Func<float, Vector3> Euler;   // local euler angles of the part at time t
        }

        private static readonly Spec[] Specs =
        {
            new Spec { Base = "STR/FMS_Garden_Arch_Wood_Gate", Name = "FMS_Garden_Arch_Wood_Gate_Animated", Clip = "FMS_Garden_Gate_OpenClose",
                       Part = "Gate_Leaf", Period = 4f, Keys = 40, Euler = t => new Vector3(0, GateYaw(t), 0) },
            new Spec { Base = "FUR/FMS_Garden_Swing", Name = "FMS_Garden_Swing_Animated", Clip = "FMS_Garden_Swing_SeatSwing",
                       Part = "Seat", Period = 2.4f, Keys = 24, Euler = t => new Vector3(18f * Mathf.Sin(2 * Mathf.PI * t / 2.4f), 0, 0) },
            new Spec { Base = "ORN/FMS_Garden_Shepherd_Hook", Name = "FMS_Garden_Shepherd_Hook_Animated", Clip = "FMS_Garden_Shepherd_Hook_BasketSway",
                       Part = "Hanging", Period = 3f, Keys = 30,
                       Euler = t => new Vector3(2.5f * Mathf.Cos(2 * Mathf.PI * t / 3f), 0, 6f * Mathf.Sin(2 * Mathf.PI * t / 3f)) },
        };

        /// <summary>Gate: closed 0–0.4 s, opens 0.4–1.6 s, open 1.6–2.4 s, closes 2.4–3.6 s, closed to 4 s (smoothstep ramps).</summary>
        public static float GateYaw(float t)
        {
            t = Mathf.Repeat(t, 4f);
            float S(float x) { x = Mathf.Clamp01(x); return x * x * (3 - 2 * x); }
            if (t < 2f) return 85f * S((t - 0.4f) / 1.2f);
            return 85f * (1 - S((t - 2.4f) / 1.2f));
        }

        public static string Build()
        {
            Directory.CreateDirectory(AnimDir);
            var log = new StringBuilder();
            foreach (var s in Specs)
            {
                var clip = Clip(s);
                var controller = Controller(s, clip);
                log.AppendLine($"[{CottageGardenDecorPackBuilder.Config.Tag}] {Variant(s, controller)}  clip {clip.name} {s.Period:0.0#} s loop  part {s.Part}");
            }
            AssetDatabase.SaveAssets();
            return log.ToString();
        }

        private static AnimationClip Clip(Spec s)
        {
            var path = $"{AnimDir}/{s.Clip}.anim";
            var clip = AssetDatabase.LoadAssetAtPath<AnimationClip>(path);
            if (clip == null)
            {
                clip = new AnimationClip { name = s.Clip, frameRate = 30 };
                AssetDatabase.CreateAsset(clip, path);
            }
            var axes = new[] { "x", "y", "z" };
            var wanted = axes.Select(a => EditorCurveBinding.FloatCurve(s.Part, typeof(Transform), "localEulerAnglesRaw." + a)).ToArray();
            foreach (var b in AnimationUtility.GetCurveBindings(clip).Where(b => !wanted.Contains(b)))
                AnimationUtility.SetEditorCurve(clip, b, null);
            for (var i = 0; i < 3; i++)
            {
                var axis = i;
                AnimationUtility.SetEditorCurve(clip, wanted[i], Curve(t => s.Euler(t)[axis], s.Period, s.Keys));
            }
            var settings = AnimationUtility.GetAnimationClipSettings(clip);
            settings.loopTime = true;
            settings.stopTime = s.Period;
            AnimationUtility.SetAnimationClipSettings(clip, settings);
            EditorUtility.SetDirty(clip);
            return clip;
        }

        /// <summary>Keys every period/n with tangents from the periodic derivative: the loop seam has equal value and slope.
        /// A constant channel gets two flat keys. <paramref name="seam"/>: f(t + period) = f(t) + seam (an angle that makes whole
        /// turns over the loop; the end key is then the same pose as the start key).</summary>
        public static AnimationCurve Curve(Func<float, float> f, float period, int n, float seam = 0)
        {
            var values = Enumerable.Range(0, n + 1).Select(i => i == n ? f(0) + seam : f(i * period / n)).ToArray();
            if (values.All(v => Mathf.Abs(v - values[0]) < 1e-5f))
                return new AnimationCurve(new Keyframe(0, R(values[0]), 0, 0), new Keyframe(period, R(values[0]), 0, 0));
            const float h = 1e-3f;
            var keys = new Keyframe[n + 1];
            for (var i = 0; i <= n; i++)
            {
                var t = i * period / n;
                float F(float x) => f(Mathf.Repeat(x, period)) + seam * Mathf.Floor(x / period);
                var slope = (F(t + h) - F(t - h)) / (2 * h);
                keys[i] = new Keyframe(R(t), R(values[i]), R(slope), R(slope)) { weightedMode = WeightedMode.None };
            }
            return new AnimationCurve(keys);
        }

        private static float R(float v) => Mathf.Round(v * 10000f) / 10000f;

        private static AnimatorController Controller(Spec s, AnimationClip clip)
        {
            var path = $"{AnimDir}/{s.Name}.controller";
            var controller = AssetDatabase.LoadAssetAtPath<AnimatorController>(path);
            if (controller == null)
                controller = AnimatorController.CreateAnimatorControllerAtPathWithClip(path, clip);
            var sm = controller.layers[0].stateMachine;
            var state = sm.defaultState != null ? sm.defaultState : sm.states.First().state;
            if (state.motion != clip || state.name != s.Clip)
            {
                state.motion = clip;
                state.name = s.Clip;
                EditorUtility.SetDirty(controller);
            }
            return controller;
        }

        private static string Variant(Spec s, AnimatorController controller)
        {
            var path = $"{Dir}/{s.Name}.prefab";
            var basePath = $"{CottageGardenDecorPackBuilder.Config.PrefabDir}/{s.Base}.prefab";
            var basePrefab = AssetDatabase.LoadAssetAtPath<GameObject>(basePath) ?? throw new FileNotFoundException(basePath);
            if (basePrefab.GetComponentInChildren<Animator>(true) != null) throw new InvalidOperationException(basePath + " must not carry an Animator");
            if (AssetDatabase.LoadAssetAtPath<GameObject>(path) == null)
            {
                var inst = (GameObject)PrefabUtility.InstantiatePrefab(basePrefab);
                inst.name = s.Name;
                Setup(inst.AddComponent<Animator>(), controller);
                PrefabUtility.SaveAsPrefabAsset(inst, path);
                UnityEngine.Object.DestroyImmediate(inst);
                return $"{path} created (variant of {basePath})";
            }
            var root = PrefabUtility.LoadPrefabContents(path);
            var animator = root.GetComponent<Animator>();
            var changed = animator == null || animator.runtimeAnimatorController != controller || animator.applyRootMotion
                          || animator.cullingMode != AnimatorCullingMode.CullUpdateTransforms || root.name != s.Name;
            if (changed)
            {
                if (animator == null) animator = root.AddComponent<Animator>();
                Setup(animator, controller);
                root.name = s.Name;
                PrefabUtility.SaveAsPrefabAsset(root, path);
            }
            PrefabUtility.UnloadPrefabContents(root);
            return $"{path} {(changed ? "updated" : "unchanged")}";
        }

        private static void Setup(Animator animator, AnimatorController controller)
        {
            animator.runtimeAnimatorController = controller;
            animator.applyRootMotion = false;
            animator.cullingMode = AnimatorCullingMode.CullUpdateTransforms;
        }

        /// <summary>Variant prefab path by name (the shared PackConfig.PrefabPath derives the folder from the ID category, so
        /// the *_Animated keys of PrefabNames resolve here, not through PrefabPath).</summary>
        public static string PathOf(string variantName) => $"{Dir}/{variantName}.prefab";
    }
}
