using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Animations;
using UnityEngine;

namespace PackTools.Editor
{
    /// <summary>
    /// Shared helpers for hand-authored mechanism clips (no scripts in the pack): clips and controllers are updated in
    /// place, so their GUIDs and the references to them survive a rebuild.
    /// </summary>
    public static class PackAnimation
    {
        public const float FrameRate = 30f;

        public struct Key
        {
            public float T, V;
            public Key(float t, float v) { T = t; V = v; }
        }

        public static AnimationClip LoadOrCreateClip(string path)
        {
            var clip = AssetDatabase.LoadAssetAtPath<AnimationClip>(path);
            if (clip == null)
            {
                Directory.CreateDirectory(Path.GetDirectoryName(path));
                clip = new AnimationClip();
                AssetDatabase.CreateAsset(clip, path);
            }
            clip.ClearCurves();
            clip.frameRate = FrameRate;
            return clip;
        }

        public static void Finish(AnimationClip clip, float length, bool loop)
        {
            var settings = AnimationUtility.GetAnimationClipSettings(clip);
            settings.startTime = 0;
            settings.stopTime = length;
            settings.loopTime = loop;
            AnimationUtility.SetAnimationClipSettings(clip, settings);
            EditorUtility.SetDirty(clip);
            AssetDatabase.SaveAssetIfDirty(clip);     // creating the next new asset would otherwise drop these curves
        }

        /// <summary>Constant speed between the keys.</summary>
        public static AnimationCurve Linear(params Key[] keys) => Curve(keys, true);

        /// <summary>Ease in and out of every key (flat tangents); two equal keys in a row make a still hold.</summary>
        public static AnimationCurve Eased(params Key[] keys) => Curve(keys, false);

        private static AnimationCurve Curve(Key[] k, bool linear)
        {
            var frames = new Keyframe[k.Length];
            for (var i = 0; i < k.Length; i++)
            {
                var inT = linear && i > 0 ? (k[i].V - k[i - 1].V) / (k[i].T - k[i - 1].T) : 0f;
                var outT = linear && i < k.Length - 1 ? (k[i + 1].V - k[i].V) / (k[i + 1].T - k[i].T) : 0f;
                frames[i] = new Keyframe(k[i].T, k[i].V, inT, outT);
            }
            return new AnimationCurve(frames);
        }

        public static void Set(AnimationClip clip, string path, Type type, string property, AnimationCurve curve) =>
            AnimationUtility.SetEditorCurve(clip, EditorCurveBinding.FloatCurve(path, type, property), curve);

        /// <summary>
        /// Any single property sampled from a formula of time (linked kinematics, "m_LocalScale.y" of a pressed load,
        /// "m_IsActive" of a GameObject with typeof(GameObject)).
        /// </summary>
        public static void Function(AnimationClip clip, string path, Type type, string property, float length, int samples,
                                    Func<float, float> value)
        {
            var keys = new Key[samples + 1];
            for (var i = 0; i <= samples; i++) keys[i] = new Key(length * i / samples, value(length * i / samples));
            Set(clip, path, type, property, Linear(keys));
        }

        /// <summary>GameObject switched on inside [from, to) and off for the rest of the clip (stepped m_IsActive).</summary>
        public static void ActiveBetween(AnimationClip clip, string path, float length, float from, float to)
        {
            var curve = new AnimationCurve(new Keyframe(0, 0), new Keyframe(from, 1), new Keyframe(to, 0), new Keyframe(length, 0));
            for (var i = 0; i < curve.length; i++)
            {
                AnimationUtility.SetKeyLeftTangentMode(curve, i, AnimationUtility.TangentMode.Constant);
                AnimationUtility.SetKeyRightTangentMode(curve, i, AnimationUtility.TangentMode.Constant);
            }
            Set(clip, path, typeof(GameObject), "m_IsActive", curve);
        }

        /// <summary>
        /// Rotation about one local axis (0 = x, 1 = y, 2 = z) added to the rest euler angles. Raw euler curves keep full
        /// turns (0 -> 360 and beyond); all three components have to be written.
        /// </summary>
        public static void Euler(AnimationClip clip, string path, Vector3 rest, int axis, AnimationCurve degrees)
        {
            var length = degrees[degrees.length - 1].time;
            for (var a = 0; a < 3; a++)
            {
                AnimationCurve curve;
                if (a == axis)
                {
                    var keys = degrees.keys;
                    for (var i = 0; i < keys.Length; i++) keys[i].value += rest[a];
                    curve = new AnimationCurve(keys);
                }
                else curve = Linear(new Key(0, rest[a]), new Key(length, rest[a]));
                Set(clip, path, typeof(Transform), "localEulerAnglesRaw." + "xyz"[a], curve);
            }
        }

        /// <summary>Straight slide along one local axis added to the rest position.</summary>
        public static void Slide(AnimationClip clip, string path, Vector3 rest, int axis, AnimationCurve metres)
        {
            var length = metres[metres.length - 1].time;
            for (var a = 0; a < 3; a++)
            {
                AnimationCurve curve;
                if (a == axis)
                {
                    var keys = metres.keys;
                    for (var i = 0; i < keys.Length; i++) keys[i].value += rest[a];
                    curve = new AnimationCurve(keys);
                }
                else curve = Linear(new Key(0, rest[a]), new Key(length, rest[a]));
                Set(clip, path, typeof(Transform), "m_LocalPosition." + "xyz"[a], curve);
            }
        }

        /// <summary>
        /// Arbitrary motion sampled into position and quaternion curves (tilted axes, cones, camera moves). The pose
        /// function takes seconds; for a looping clip pose(length) has to equal pose(0).
        /// </summary>
        public static void Sampled(AnimationClip clip, string path, float length, int samples, bool loop,
                                   Func<float, Pose> pose, bool writePosition = true)
        {
            var times = new float[samples + 1];
            var values = new float[7][];
            for (var c = 0; c < 7; c++) values[c] = new float[samples + 1];
            var previous = Quaternion.identity;
            for (var i = 0; i <= samples; i++)
            {
                times[i] = length * i / samples;
                var p = pose(times[i]);
                var q = p.rotation;
                if (i > 0 && Quaternion.Dot(previous, q) < 0) q = new Quaternion(-q.x, -q.y, -q.z, -q.w);
                previous = q;
                for (var c = 0; c < 3; c++) values[c][i] = p.position[c];
                for (var c = 0; c < 4; c++) values[3 + c][i] = q[c];
            }
            // a full turn ends on -q(0): same rotation, so the seam tangents are taken from the mirrored neighbour
            var flip = loop && Quaternion.Dot(new Quaternion(values[3][0], values[4][0], values[5][0], values[6][0]), previous) < 0;
            for (var c = writePosition ? 0 : 3; c < 7; c++)
            {
                var sign = flip && c >= 3 ? -1f : 1f;
                var v = values[c];
                var frames = new Keyframe[samples + 1];
                for (var i = 0; i <= samples; i++)
                {
                    var hasPrev = i > 0 || loop;
                    var hasNext = i < samples || loop;
                    var pv = i > 0 ? v[i - 1] : loop ? sign * v[samples - 1] : v[0];
                    var nv = i < samples ? v[i + 1] : loop ? sign * v[1] : v[samples];
                    var span = (hasPrev && hasNext ? 2f : 1f) * length / samples;
                    var slope = (nv - pv) / span;
                    frames[i] = new Keyframe(times[i], v[i], slope, slope);
                }
                var property = c < 3 ? "m_LocalPosition." + "xyz"[c] : "m_LocalRotation." + "xyzw"[c - 3];
                Set(clip, path, typeof(Transform), property, new AnimationCurve(frames));
            }
        }

        /// <summary>
        /// One-layer controller with one state per clip and no transitions or parameters: the default state plays on its
        /// own, the others are started with Animator.Play("State"). Existing states are reused.
        /// </summary>
        public static AnimatorController Controller(string path, IReadOnlyList<KeyValuePair<string, AnimationClip>> states, string defaultState)
        {
            var controller = AssetDatabase.LoadAssetAtPath<AnimatorController>(path);
            if (controller == null)
            {
                Directory.CreateDirectory(Path.GetDirectoryName(path));
                controller = AnimatorController.CreateAnimatorControllerAtPath(path);
            }
            var machine = controller.layers[0].stateMachine;
            foreach (var old in machine.states.Select(s => s.state).Where(s => states.All(n => n.Key != s.name)).ToArray())
                machine.RemoveState(old);
            for (var i = 0; i < states.Count; i++)
            {
                var state = machine.states.Select(s => s.state).FirstOrDefault(s => s.name == states[i].Key)
                            ?? machine.AddState(states[i].Key, new Vector3(320, 60 + 70 * i, 0));
                if (state.motion != states[i].Value) { state.motion = states[i].Value; EditorUtility.SetDirty(state); }
                if (states[i].Key == defaultState && machine.defaultState != state) machine.defaultState = state;
            }
            EditorUtility.SetDirty(machine);
            EditorUtility.SetDirty(controller);
            return controller;
        }
    }
}
