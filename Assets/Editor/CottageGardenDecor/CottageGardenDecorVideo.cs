using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Object = UnityEngine.Object;

namespace CottageGardenDecor.Editor
{
    /// <summary>
    /// Trailer frames (STORE-13 / 24 / 25, rework portion 4): 1920×1080, 30 fps, rendered in the Unity Editor from
    /// MediaOnly/Scenes/Media_Garden.unity (copy of Demo_CottageGarden, made by CottageGardenDecorMedia.Garden) with the shared look.
    /// The animated variants and the camera tour are sampled from their clips (AnimationClip.SampleAnimation) at the frame time,
    /// so every frame is deterministic. Timeline (45 s):
    ///   0–5 s     quick montage: gate opening, swing, hanging basket (close, lit side)
    ///   5–29 s    camera tour of the demo garden (FMS_Garden_Demo_CameraTour clip, the scene's own tour)
    ///   29–45 s   each animation in a close shot from its lit side (sun from the south-west) with a slow camera drift: gate 6 s,
    ///             swing 5 s (from the south-west, raised over the topiaries), basket 5 s
    /// No text overlays. Frames → ffmpeg (see .work/pipeline/CottageGardenDecor/renders_v2_report.md).
    /// </summary>
    public static class CottageGardenDecorVideo
    {
        public const int Fps = 30, Width = 1920, Height = 1080;
        private static string Anim => CottageGardenDecorAnimated.AnimDir;

        private sealed class Seg
        {
            public string Name; public float Start, Length;
            public Func<Ctx, float, (Vector3 pos, Vector3 look, float fov)> Cam;   // null = tour clip
            public Func<float, float> GateT, SwingT, HookT;                         // local time -> clip time
        }

        private sealed class Ctx { public Vector3 Gate, Seat, Basket; }

        private static List<Seg> Timeline()
        {
            var segs = new List<Seg>();
            var t0 = 0f;
            void Add(string name, float len, Func<Ctx, float, (Vector3, Vector3, float)> cam, Func<float, float> g = null, Func<float, float> s = null, Func<float, float> h = null)
            { segs.Add(new Seg { Name = name, Start = t0, Length = len, Cam = cam, GateT = g, SwingT = s, HookT = h }); t0 += len; }
            Vector3 L(Vector3 a, Vector3 b, float u) => Vector3.Lerp(a, b, Mathf.SmoothStep(0, 1, u));

            // montage (sun from the south-west: gate front = south, swing west side, basket south-west)
            Add("montage_gate", 1.8f, (c, t) => (L(c.Gate + new Vector3(0.8f, 0.6f, -4.6f), c.Gate + new Vector3(0.4f, 0.5f, -4.1f), t / 1.8f), c.Gate + new Vector3(0, 0.15f, 0.3f), 34f),
                g: t => 0.35f + t);
            Add("montage_swing", 1.6f, (c, t) => (L(c.Seat + new Vector3(-5.2f, 3.6f, -4.8f), c.Seat + new Vector3(-4.9f, 3.5f, -5.1f), t / 1.6f), c.Seat + new Vector3(0, 0.4f, 0), 23f),
                s: t => t);
            Add("montage_basket", 1.6f, (c, t) => (L(c.Basket + new Vector3(-1.0f, 0.35f, -1.5f), c.Basket + new Vector3(-0.85f, 0.3f, -1.35f), t / 1.6f), c.Basket, 34f),
                h: t => t);
            // the demo tour (camera from the clip; variants run on the global time)
            Add("tour", 24f, null, g: t => t, s: t => t, h: t => t);
            // close shots, slow drift
            Add("close_gate", 6f, (c, t) => (L(c.Gate + new Vector3(-1.9f, 0.7f, -3.0f), c.Gate + new Vector3(-1.2f, 0.6f, -3.3f), t / 6f), c.Gate + new Vector3(0, -0.05f, 0.3f), 34f),
                g: t => t);
            Add("close_swing", 5f, (c, t) => (L(c.Seat + new Vector3(-5.6f, 3.9f, -4.6f), c.Seat + new Vector3(-4.6f, 3.8f, -5.6f), t / 5f), c.Seat + new Vector3(0, 0.4f, 0), 22f),
                s: t => t);
            Add("close_basket", 5f, (c, t) => (L(c.Basket + new Vector3(-1.4f, 0.45f, -1.1f), c.Basket + new Vector3(-0.9f, 0.4f, -1.6f), t / 5f), c.Basket + new Vector3(0, 0.05f, 0), 32f),
                h: t => t);
            return segs;
        }

        public static float Duration => Timeline().Sum(s => s.Length);
        public static int FrameCount => Mathf.RoundToInt(Duration * Fps);

        [MenuItem("Tools/Cottage Garden Decor/Media v2/Video Frames (all)")]
        public static string RenderAll() => Render(0, FrameCount, DefaultDir);

        public static string DefaultDir => Path.Combine(Path.GetTempPath(), "CottageGardenDecor_video");

        /// <summary>Renders frames [from, from + count) as frame_00000.png … into dir.</summary>
        public static string Render(int from, int count, string dir)
        {
            Directory.CreateDirectory(dir);
            EditorSceneManager.OpenScene(CottageGardenDecorMedia.SceneDir + "/Media_Garden.unity", OpenSceneMode.Single);
            var root = GameObject.Find(CottageGardenDecorPackBuilder.Config.Tag + "_Demo").transform;
            foreach (Transform t in root) if (t.name.StartsWith("Clouds_")) t.gameObject.SetActive(t.name == "Clouds_Hero");
            var gate = GameObject.Find("FMS_Garden_Arch_Wood_Gate_Animated");
            var swing = GameObject.Find("FMS_Garden_Swing_Animated");
            var hook = GameObject.Find("FMS_Garden_Shepherd_Hook_Animated");
            var gateClip = Clip("FMS_Garden_Gate_OpenClose"); var swingClip = Clip("FMS_Garden_Swing_SeatSwing"); var hookClip = Clip("FMS_Garden_Shepherd_Hook_BasketSway");
            var tour = AssetDatabase.LoadAssetAtPath<AnimationClip>(CottageGardenDecorDemoTour.AnimDir + "/" + CottageGardenDecorDemoTour.ClipName + ".anim");
            gateClip.SampleAnimation(gate, 0); swingClip.SampleAnimation(swing, 0); hookClip.SampleAnimation(hook, 0);
            var ctx = new Ctx
            {
                Gate = gate.transform.position + Vector3.up * 1.0f,
                Seat = swing.transform.Find("Seat").position + Vector3.down * 1.35f,
                Basket = hook.transform.Find("Hanging").position + Vector3.down * 0.25f,
            };
            var cam = CottageGardenDecorMedia.Cam(root, "Cam_Video", 31, true, Color.black);
            cam.transform.SetParent(null, true);                     // the tour clip drives a root-level transform (path "")
            var segs = Timeline();
            var log = new StringBuilder();
            for (var f = from; f < Mathf.Min(from + count, FrameCount); f++)
            {
                var time = f / (float)Fps;
                var seg = segs.Last(s => s.Start <= time + 1e-4f);
                var t = time - seg.Start;
                gateClip.SampleAnimation(gate, Mathf.Repeat(seg.GateT != null ? seg.GateT(t) : 0, gateClip.length));
                swingClip.SampleAnimation(swing, Mathf.Repeat(seg.SwingT != null ? seg.SwingT(t) : 0, swingClip.length));
                hookClip.SampleAnimation(hook, Mathf.Repeat(seg.HookT != null ? seg.HookT(t) : 0, hookClip.length));
                if (seg.Cam == null) { tour.SampleAnimation(cam.gameObject, Mathf.Repeat(t, tour.length)); cam.fieldOfView = 31; }
                else
                {
                    var (pos, look, fov) = seg.Cam(ctx, t);
                    cam.transform.SetPositionAndRotation(pos, Quaternion.LookRotation(look - pos));
                    cam.fieldOfView = fov;
                }
                CottageGardenDecorLook.Render(cam, Path.Combine(dir, $"frame_{f:00000}.png"), Width, Height, 1);
                if (f == from || seg.Start > (f - 1) / (float)Fps) log.AppendLine(string.Format(CultureInfo.InvariantCulture, "{0} f{1} t{2:0.00} {3}", seg.Name, f, time, cam.transform.position.ToString("F2")));
            }
            Object.DestroyImmediate(cam.gameObject);
            return log.ToString() + $"frames {from}..{Mathf.Min(from + count, FrameCount) - 1} of {FrameCount} -> {dir}";
        }

        /// <summary>Segment table for the manifest.</summary>
        public static string Describe() => string.Join("; ", Timeline().Select(s => string.Format(CultureInfo.InvariantCulture, "{0} {1:0.#}–{2:0.#} s", s.Name, s.Start, s.Start + s.Length)));

        private static AnimationClip Clip(string name) => AssetDatabase.LoadAssetAtPath<AnimationClip>($"{Anim}/{name}.anim") ?? throw new FileNotFoundException(name);
    }
}
