using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace PackTools.Editor
{
    /// <summary>
    /// The Play-mode camera of a demo scene, described by 'play' lines of a layout (see PackSceneBuilder). One line gives
    /// a still camera; several give a looping camera tour as an .anim + AnimatorController in Demo/Animations.
    /// </summary>
    public static class PackPlayCamera
    {
        public const string RigName = "Play_CameraRig";
        public const string CameraName = "Main Camera";

        public sealed class Stop
        {
            public float Hold, Move; public Vector3 Pos, Look; public float Fov; public Color Bg;
        }

        public static string Build(PackConfig config, Transform root, string sceneName, IReadOnlyList<Stop> stops)
        {
            var rig = new GameObject(RigName).transform;
            rig.SetParent(root, false);
            var go = new GameObject(CameraName) { tag = "MainCamera" };
            go.transform.SetParent(rig, false);
            go.transform.localPosition = stops[0].Pos;
            go.transform.localRotation = Quaternion.LookRotation(stops[0].Look - stops[0].Pos);
            var cam = go.AddComponent<Camera>();
            cam.fieldOfView = stops[0].Fov;
            cam.nearClipPlane = 0.3f;
            cam.farClipPlane = 200;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = stops[0].Bg;
            var data = go.AddComponent<UniversalAdditionalCameraData>();
            data.renderPostProcessing = false;
            data.antialiasing = AntialiasingMode.SubpixelMorphologicalAntiAliasing;
            go.AddComponent<AudioListener>();
            if (stops.Count < 2) return "play camera: still";

            var length = 0f;
            foreach (var s in stops) length += s.Hold + s.Move;
            var clipPath = $"{config.DemoDir}/Animations/{sceneName}_CameraTour.anim";
            var clip = PackAnimation.LoadOrCreateClip(clipPath);
            Write(clip, stops);
            PackAnimation.Finish(clip, length, true);
            var controller = PackAnimation.Controller($"{config.DemoDir}/Animations/{sceneName}_CameraTour.controller",
                new[] { new KeyValuePair<string, AnimationClip>("Tour", clip) }, "Tour");
            rig.gameObject.AddComponent<Animator>().runtimeAnimatorController = controller;
            return $"play camera: tour of {stops.Count} stops, {length:F1} s -> {clipPath}";
        }

        private struct Frame
        {
            public float T; public float[] V; public bool Step;       // Step: hold the value until the next key (hold or cut)
        }

        /// <summary>
        /// Hold on stop i, then ease to stop i+1 (the last one returns to the first); move 0 = cut. A hold is one stepped
        /// key, a move is sampled at the clip frame rate.
        /// </summary>
        private static void Write(AnimationClip clip, IReadOnlyList<Stop> stops)
        {
            var frames = new List<Frame>();
            var previous = Quaternion.identity;
            void Add(float time, Stop a, Stop b, float k, bool step)
            {
                var pos = Vector3.Lerp(a.Pos, b.Pos, k);
                var q = Quaternion.LookRotation(Vector3.Lerp(a.Look, b.Look, k) - pos);
                if (frames.Count > 0 && Quaternion.Dot(previous, q) < 0) q = new Quaternion(-q.x, -q.y, -q.z, -q.w);
                previous = q;
                frames.Add(new Frame { T = time, Step = step, V = new[] { pos.x, pos.y, pos.z, q.x, q.y, q.z, q.w, Mathf.Lerp(a.Fov, b.Fov, k) } });
            }
            var t = 0f;
            for (var i = 0; i < stops.Count; i++)
            {
                var a = stops[i];
                var b = stops[(i + 1) % stops.Count];
                Add(t, a, a, 0, true);
                t += a.Hold;
                if (a.Move > 0)
                {
                    var n = Mathf.CeilToInt(a.Move * PackAnimation.FrameRate);
                    for (var s = 0; s < n; s++)
                    {
                        var k = s / (float)n;
                        Add(t + a.Move * k, a, b, k * k * k * (k * (k * 6 - 15) + 10), false);
                    }
                    t += a.Move;
                }
            }
            Add(t, stops[0], stops[0], 0, true);
            var names = new[] { "m_LocalPosition.x", "m_LocalPosition.y", "m_LocalPosition.z",
                                "m_LocalRotation.x", "m_LocalRotation.y", "m_LocalRotation.z", "m_LocalRotation.w", "field of view" };
            for (var c = 0; c < names.Length; c++)
            {
                var keys = new Keyframe[frames.Count];
                for (var i = 0; i < frames.Count; i++)
                {
                    var inT = i > 0 ? (frames[i].V[c] - frames[i - 1].V[c]) / (frames[i].T - frames[i - 1].T) : 0f;
                    var outT = i < frames.Count - 1 ? (frames[i + 1].V[c] - frames[i].V[c]) / (frames[i + 1].T - frames[i].T) : 0f;
                    if (i > 0 && frames[i - 1].Step) inT = float.PositiveInfinity;
                    if (frames[i].Step) outT = float.PositiveInfinity;
                    keys[i] = new Keyframe(frames[i].T, frames[i].V[c], inT, outT);
                }
                PackAnimation.Set(clip, CameraName, c < 7 ? typeof(Transform) : typeof(Camera), names[c], new AnimationCurve(keys));
            }
        }
    }
}
