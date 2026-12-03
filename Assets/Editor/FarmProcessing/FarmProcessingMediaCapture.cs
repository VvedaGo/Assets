using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using System.Text.RegularExpressions;
using PackTools.Editor;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace FarmProcessing.Editor
{
    /// <summary>
    /// Store stills and video frames, rendered in the Editor from the saved demo / media scenes without saving them.
    /// Stills: FarmProcessingShots.txt -> AssetStore/FarmProcessing/Media/raw_v2/&lt;name&gt;.png (clean, no text).
    /// Video:  FarmProcessingVideo.txt -> %TEMP%/FarmProcessing_video/v2/frame_00000.jpg ... (encode with ffmpeg).
    /// Plates, grids and the contact sheet are added afterwards by AssetStore/FarmProcessing/Media/tools/compose_media.py.
    ///
    /// Shots file ('#' comments):
    ///   scene &lt;SceneName&gt;                      a pack demo scene or a media-stage scene; following lines use it
    ///   cam &lt;name&gt; w h  px py pz  lx ly lz  fov [options]        coordinates relative to 'origin'
    ///   fit &lt;name&gt; w h  &lt;Object[,Object]&gt; yaw pitch fov margin [options]  camera distance fitted to the renderers of Object
    ///   origin x z
    ///   swatches x y z cols size gap          grid of all pack textures as unlit upright squares (temporary objects)
    /// Options: t=4.5 (animation time of every animator), STA_09=2.2 (time of the animators whose name contains the key),
    ///   ss=&lt;n&gt; (supersampling), front=&lt;z&gt; (props of the demo root in front of z are switched off, for title room), lod=0|1 (force LOD groups), wire=&lt;Object&gt; (draw the triangle edges of that object's visible LOD), shift=dx,dy
    ///   (fit only: move the subject by a fraction of the frame, +y = up), hide=Name1,Name2 (objects switched off).
    /// </summary>
    public static class FarmProcessingMediaCapture
    {
        private const string Dir = "Assets/Editor/FarmProcessing";
        public const string RawDir = "AssetStore/FarmProcessing/Media/raw_v2";
        public static string VideoDir => Path.Combine(Path.GetTempPath(), "FarmProcessing_video", "v2");

        [MenuItem("Tools/Farm Processing/Render Store Stills")]
        public static void StillsMenu() => Debug.Log(Stills(""));

        private sealed class Options
        {
            public float Time; public readonly Dictionary<string, float> Times = new Dictionary<string, float>();
            public int Lod = -1; public int Supersample; public float Front = float.NegativeInfinity; public string Wire; public Vector2 Shift; public string[] Hide = new string[0];
        }

        /// <param name="filter">Regex on still names; empty = all.</param>
        public static string Stills(string filter)
        {
            Guard();
            Directory.CreateDirectory(RawDir);
            var log = new StringBuilder();
            var lines = Lines($"{Dir}/FarmProcessingShots.txt");
            var scene = ""; var opened = ""; var origin = Vector3.zero;
            var pending = new List<string[]>();                      // swatch lines of the current scene
            foreach (var t in lines)
            {
                if (t[0] == "scene") { scene = t[1]; origin = Vector3.zero; pending.Clear(); opened = ""; continue; }
                if (t[0] == "origin") { origin = new Vector3(F(t[1]), 0, F(t[2])); continue; }
                if (t[0] == "swatches") { pending.Add(t.Select((s, i) => i == 1 ? (F(s) + origin.x).ToString(CultureInfo.InvariantCulture)
                                                      : i == 3 ? (F(s) + origin.z).ToString(CultureInfo.InvariantCulture) : s).ToArray()); opened = ""; continue; }
                var name = t[1];
                if (!string.IsNullOrEmpty(filter) && !Regex.IsMatch(name, filter)) continue;
                if (opened != scene)
                {
                    EditorSceneManager.OpenScene(FarmProcessingSceneBuilder.ScenePath(scene));
                    foreach (var s in pending) Swatches(s);
                    opened = scene;
                }
                int w = int.Parse(t[2]), h = int.Parse(t[3]);
                var fit = t[0] == "fit";
                var o = Parse(t.Skip(fit ? 9 : 11));
                var cam = NewCamera();
                var temp = new List<GameObject> { cam.gameObject };
                var hidden = new List<GameObject>();
                var actors = FarmProcessingRecorder.Actors();
                AnimationMode.StartAnimationMode();
                try
                {
                    Pose(actors, o.Time, o.Times);
                    foreach (var n in o.Hide) { var g = GameObject.Find(n); if (g != null) { g.SetActive(false); hidden.Add(g); } }
                    if (!float.IsNegativeInfinity(o.Front))
                    {
                        var off = ClearFront(o.Front);
                        hidden.AddRange(off);
                        log.AppendLine($"{name}_front: {off.Count} props in front of z {o.Front} switched off for this still: {string.Join(", ", off.Select(g => g.name))}");
                    }
                    if (o.Lod >= 0) foreach (var g in Groups()) g.ForceLOD(o.Lod);
                    if (o.Wire != null) log.AppendLine($"{name}: " + Wire(o.Wire, Mathf.Max(0, o.Lod), temp));
                    if (fit)
                    {
                        var targets = t[4].Split(',').Select(Find).ToArray();
                        Fit(cam, targets, F(t[5]), F(t[6]), F(t[7]), w / (float)h, F(t[8]), o.Shift);
                    }
                    else
                    {
                        var p = origin + V(t, 4); var l = origin + V(t, 7);
                        cam.transform.SetPositionAndRotation(p, Quaternion.LookRotation(l - p));
                        cam.fieldOfView = F(t[10]);
                    }
                    PackSceneBuilder.Render(cam, $"{RawDir}/{name}.png", w, h, o.Supersample > 0 ? o.Supersample : w >= 2000 ? 2 : 3);
                    log.AppendLine($"{name} {w}x{h} {scene} pos {cam.transform.position.ToString("F2")} rot {cam.transform.eulerAngles.ToString("F1")} fov {cam.fieldOfView}");
                }
                finally
                {
                    if (o.Lod >= 0) foreach (var g in Groups()) g.ForceLOD(-1);
                    foreach (var g in temp) UnityEngine.Object.DestroyImmediate(g);
                    foreach (var g in hidden) g.SetActive(true);
                    AnimationMode.StopAnimationMode();
                }
            }
            EditorSceneManager.OpenScene(FarmProcessingSceneBuilder.ScenePath("Demo_WorkshopCourtyard"));   // drop all temporaries
            File.WriteAllText(Path.Combine(RawDir, "capture_log.txt"), Merge(Path.Combine(RawDir, "capture_log.txt"), log.ToString()));
            return log.ToString();
        }

        /// <summary>Video length in frames at 30 fps.</summary>
        public static int VideoFrames() => Segments().Sum(s => Mathf.RoundToInt(F(s[2]) * 30));

        /// <summary>
        /// Renders frames [first, first + count) of the video. Segment line:
        ///   seg &lt;SceneName&gt; seconds animStart  p0x p0y p0z l0x l0y l0z fov0  p1x p1y p1z l1x l1y l1z fov1 [STA_xx=animStart]
        /// </summary>
        public static string Video(int first, int count, int width = 1920, int height = 1080)
        {
            Guard();
            Directory.CreateDirectory(VideoDir);
            var frame = 0; var done = 0; var opened = "";
            Camera cam = null; List<KeyValuePair<Animator, AnimationClip>> actors = null;
            try
            {
                foreach (var t in Segments())
                {
                    var n = Mathf.RoundToInt(F(t[2]) * 30);
                    if (frame + n <= first || frame >= first + count) { frame += n; continue; }
                    if (opened != t[1])
                    {
                        if (AnimationMode.InAnimationMode()) AnimationMode.StopAnimationMode();
                        EditorSceneManager.OpenScene(FarmProcessingSceneBuilder.ScenePath(t[1]));
                        opened = t[1];
                        cam = NewCamera(); actors = FarmProcessingRecorder.Actors();
                        AnimationMode.StartAnimationMode();
                    }
                    var o = Parse(t.Skip(18));
                    for (var i = 0; i < n; i++, frame++)
                    {
                        if (frame < first || frame >= first + count) continue;
                        var local = i / 30f;
                        Pose(actors, F(t[3]) + local, o.Times.ToDictionary(kv => kv.Key, kv => kv.Value + local));
                        var k = n > 1 ? i / (float)(n - 1) : 0;
                        k = Mathf.Lerp(k, k * k * (3 - 2 * k), 0.7f);    // mostly eased, never fully still
                        var p = Vector3.Lerp(V(t, 4), V(t, 11), k); var l = Vector3.Lerp(V(t, 7), V(t, 14), k);
                        cam.transform.SetPositionAndRotation(p, Quaternion.LookRotation(l - p));
                        cam.fieldOfView = Mathf.Lerp(F(t[10]), F(t[17]), k);
                        PackSceneBuilder.Render(cam, Path.Combine(VideoDir, $"frame_{frame:00000}.jpg"), width, height, 2);
                        done++;
                    }
                }
            }
            finally
            {
                if (AnimationMode.InAnimationMode()) AnimationMode.StopAnimationMode();
                EditorSceneManager.OpenScene(FarmProcessingSceneBuilder.ScenePath("Demo_WorkshopCourtyard"));
            }
            return $"{done} frames -> {VideoDir} (total {VideoFrames()})";
        }

        /// <summary>Camera position and look point that fit an object of the open scene; for authoring layout lines.</summary>
        public static string FitReport(string objectName, float yaw, float pitch, float fov, float aspect, float margin)
        {
            var cam = NewCamera();
            try
            {
                var look = Fit(cam, new[] { Find(objectName) }, yaw, pitch, fov, aspect, margin, Vector2.zero);
                var p = cam.transform.position; var root = Find(objectName).transform.position;
                return string.Format(CultureInfo.InvariantCulture, "{0}: pos {1:F2} {2:F2} {3:F2}  look {4:F2} {5:F2} {6:F2}  fov {7}",
                                     objectName, p.x - root.x, p.y, p.z - root.z, look.x - root.x, look.y, look.z - root.z, fov);
            }
            finally { UnityEngine.Object.DestroyImmediate(cam.gameObject); }
        }

        private static void Guard()
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode) throw new InvalidOperationException("stop Play mode first");
            if (EditorSceneManager.GetActiveScene().isDirty) throw new InvalidOperationException("the open scene has unsaved changes");
        }

        private static List<string[]> Lines(string path) => File.ReadAllLines(path)
            .Select(l => l.Split('#')[0].Trim()).Where(l => l.Length > 0)
            .Select(l => l.Split((char[])null, StringSplitOptions.RemoveEmptyEntries)).ToList();

        private static List<string[]> Segments() => Lines($"{Dir}/FarmProcessingVideo.txt").Where(t => t[0] == "seg").ToList();

        private static string Merge(string path, string added)
        {
            var map = new SortedDictionary<string, string>(StringComparer.Ordinal);
            var all = (File.Exists(path) ? File.ReadAllText(path) : "") + added;
            foreach (var line in all.Replace("\r", "").Split('\n'))
                if (line.Length > 0) map[line.Split(' ')[0] + (line.Contains("triangles") ? " wire" : "")] = line;
            return string.Join("\n", map.Values) + "\n";
        }

        private static Options Parse(IEnumerable<string> tokens)
        {
            var o = new Options();
            foreach (var token in tokens)
            {
                var kv = token.Split('=');
                if (kv[0] == "t") o.Time = F(kv[1]);
                else if (kv[0] == "lod") o.Lod = int.Parse(kv[1]);
                else if (kv[0] == "ss") o.Supersample = int.Parse(kv[1]);
                else if (kv[0] == "front") o.Front = F(kv[1]);
                else if (kv[0] == "wire") o.Wire = kv[1];
                else if (kv[0] == "hide") o.Hide = kv[1].Split(',');
                else if (kv[0] == "shift") { var s = kv[1].Split(','); o.Shift = new Vector2(F(s[0]), F(s[1])); }
                else o.Times[kv[0]] = F(kv[1]);
            }
            return o;
        }

        private static void Pose(List<KeyValuePair<Animator, AnimationClip>> actors, float time, IDictionary<string, float> times)
        {
            AnimationMode.BeginSampling();
            foreach (var a in actors)
            {
                var t = time;
                foreach (var kv in times) if (a.Key.name.Contains(kv.Key)) t = kv.Value;
                var clip = a.Value;
                AnimationMode.SampleAnimationClip(a.Key.gameObject, clip, clip.isLooping ? Mathf.Repeat(t, clip.length) : Mathf.Min(t, clip.length));
            }
            AnimationMode.EndSampling();
        }

        /// <summary>Props (not floor or walls) of the demo root standing in front of a depth: keeps a title area free.</summary>
        private static List<GameObject> ClearFront(float z)
        {
            var root = Find(FarmProcessingPackBuilder.Config.Tag + "_Demo").transform;
            var off = root.Cast<Transform>().Where(c => c.name.StartsWith(FarmProcessingPackBuilder.Config.Prefix) &&
                !c.name.Contains("_MOD_") && c.position.z < z).Select(c => c.gameObject).ToList();
            foreach (var g in off) g.SetActive(false);
            return off;
        }

        private static IEnumerable<LODGroup> Groups() => UnityEngine.Object.FindObjectsByType<LODGroup>(FindObjectsSortMode.None);

        private static GameObject Find(string name)
        {
            var g = GameObject.Find(name);
            if (g == null) throw new ArgumentException($"no object '{name}' in {EditorSceneManager.GetActiveScene().name}");
            return g;
        }

        private static Camera NewCamera()
        {
            var go = new GameObject("Cam_Capture") { hideFlags = HideFlags.DontSave };
            var cam = go.AddComponent<Camera>();
            cam.enabled = false;
            cam.nearClipPlane = 0.1f; cam.farClipPlane = 300;
            cam.clearFlags = CameraClearFlags.SolidColor;
            var reference = UnityEngine.Object.FindObjectsByType<Camera>(FindObjectsInactive.Include, FindObjectsSortMode.None)
                .FirstOrDefault(c => c != cam);
            if (reference != null) cam.backgroundColor = reference.backgroundColor;
            var data = go.AddComponent<UniversalAdditionalCameraData>();
            data.renderPostProcessing = false;
            data.antialiasing = AntialiasingMode.None;
            return cam;
        }

        /// <summary>Places the camera on the (yaw, pitch) ray so that the renderer bounds of the target fill the frame.</summary>
        private static Vector3 Fit(Camera cam, GameObject[] targets, float yaw, float pitch, float fov, float aspect, float margin, Vector2 shift)
        {
            var corners = new List<Vector3>();
            foreach (var r in targets.SelectMany(g => g.GetComponentsInChildren<MeshRenderer>()))
            {
                var group = r.GetComponentInParent<LODGroup>();
                if (group != null && r.name.EndsWith("_Low1")) continue;
                var mf = r.GetComponent<MeshFilter>();
                if (mf == null || mf.sharedMesh == null || r.name.StartsWith("Backdrop")) continue;
                var b = mf.sharedMesh.bounds;
                for (var i = 0; i < 8; i++)
                    corners.Add(r.transform.TransformPoint(b.center + Vector3.Scale(b.extents,
                        new Vector3((i & 1) == 0 ? -1 : 1, (i & 2) == 0 ? -1 : 1, (i & 4) == 0 ? -1 : 1))));
            }
            var q = Quaternion.Euler(pitch, yaw, 0);
            Vector3 f = q * Vector3.forward, right = q * Vector3.right, up = q * Vector3.up;
            var ty = Mathf.Tan(fov * 0.5f * Mathf.Deg2Rad); var tx = ty * aspect;
            var bounds = new Bounds(corners[0], Vector3.zero);
            foreach (var c in corners) bounds.Encapsulate(c);
            var centre = bounds.center; var distance = 10f;
            for (var pass = 0; pass < 6; pass++)
            {
                distance = 0.2f;
                foreach (var c in corners)
                {
                    var p = c - centre;
                    distance = Mathf.Max(distance, Mathf.Abs(Vector3.Dot(p, right)) / (tx * (1 - margin)) - Vector3.Dot(p, f),
                                         Mathf.Abs(Vector3.Dot(p, up)) / (ty * (1 - margin)) - Vector3.Dot(p, f));
                }
                float minX = 9, maxX = -9, minY = 9, maxY = -9;
                foreach (var c in corners)
                {
                    var p = c - centre; var depth = distance + Vector3.Dot(p, f);
                    var x = Vector3.Dot(p, right) / depth / tx; var y = Vector3.Dot(p, up) / depth / ty;
                    minX = Mathf.Min(minX, x); maxX = Mathf.Max(maxX, x); minY = Mathf.Min(minY, y); maxY = Mathf.Max(maxY, y);
                }
                centre += right * ((minX + maxX) * 0.5f * distance * tx) + up * ((minY + maxY) * 0.5f * distance * ty);
            }
            var look = centre - right * (shift.x * 2 * distance * tx) - up * (shift.y * 2 * distance * ty);
            cam.transform.SetPositionAndRotation(look - f * distance, q);
            cam.fieldOfView = fov;
            return look;
        }

        /// <summary>Triangle edges of the meshes the given LOD shows, as temporary line meshes slightly above the surface.</summary>
        private static string Wire(string objectName, int lod, List<GameObject> temp)
        {
            var shader = Shader.Find("Universal Render Pipeline/Unlit");
            var material = new Material(shader) { hideFlags = HideFlags.DontSave };
            material.SetColor("_BaseColor", new Color32(0x10, 0x1C, 0x22, 0xFF));
            var triangles = 0;
            var renderers = new List<Renderer>();
            foreach (var g in Find(objectName).GetComponentsInChildren<LODGroup>())
            {
                var lods = g.GetLODs();
                renderers.AddRange(lods[Mathf.Min(lod, lods.Length - 1)].renderers.Where(r => r != null));
            }
            foreach (var r in renderers)
            {
                var source = r.GetComponent<MeshFilter>().sharedMesh;
                var vertices = source.vertices; var normals = source.normals; var tris = source.triangles;
                triangles += tris.Length / 3;
                if (!r.gameObject.activeInHierarchy) continue;
                var offset = new Vector3[vertices.Length];
                for (var i = 0; i < vertices.Length; i++) offset[i] = vertices[i] + normals[i] * 0.0012f;
                var lines = new int[tris.Length * 2];
                for (var i = 0; i < tris.Length; i += 3)
                    for (var e = 0; e < 3; e++) { lines[i * 2 + e * 2] = tris[i + e]; lines[i * 2 + e * 2 + 1] = tris[i + (e + 1) % 3]; }
                var mesh = new Mesh { hideFlags = HideFlags.DontSave, indexFormat = UnityEngine.Rendering.IndexFormat.UInt32, vertices = offset };
                mesh.SetIndices(lines, MeshTopology.Lines, 0);
                var go = new GameObject("Wire") { hideFlags = HideFlags.DontSave };
                go.transform.SetPositionAndRotation(r.transform.position, r.transform.rotation);
                go.transform.localScale = r.transform.lossyScale;
                go.AddComponent<MeshFilter>().sharedMesh = mesh;
                var mr = go.AddComponent<MeshRenderer>();
                mr.sharedMaterial = material;
                mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                temp.Add(go);
            }
            return $"LOD{lod} of {objectName}: {renderers.Count} meshes, {triangles} triangles";
        }

        private static void Swatches(string[] t)
        {
            var root = new Vector3(F(t[1]), F(t[2]), F(t[3]));
            var cols = int.Parse(t[4]); var size = F(t[5]); var gap = F(t[6]);
            var textures = AssetDatabase.FindAssets("t:Texture2D", new[] { FarmProcessingPackBuilder.Config.TextureDir })
                .Select(AssetDatabase.GUIDToAssetPath).OrderBy(p => p, StringComparer.Ordinal).ToList();
            var parent = new GameObject("Swatches");
            var rows = (textures.Count + cols - 1) / cols;
            for (var i = 0; i < textures.Count; i++)
            {
                var quad = GameObject.CreatePrimitive(PrimitiveType.Quad);
                quad.transform.SetParent(parent.transform, false);
                quad.transform.position = root + new Vector3((i % cols) * (size + gap), (rows - 1 - i / cols) * (size + gap) + size * 0.5f, 0);
                quad.transform.localScale = new Vector3(size, size, 1);
                var m = new Material(Shader.Find("Universal Render Pipeline/Unlit")) { hideFlags = HideFlags.DontSave };
                m.SetTexture("_BaseMap", AssetDatabase.LoadAssetAtPath<Texture2D>(textures[i]));
                var r = quad.GetComponent<MeshRenderer>();
                r.sharedMaterial = m;
                r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                UnityEngine.Object.DestroyImmediate(quad.GetComponent<Collider>());
            }
        }

        private static float F(string s) => float.Parse(s, CultureInfo.InvariantCulture);
        private static Vector3 V(string[] t, int i) => new Vector3(F(t[i]), F(t[i + 1]), F(t[i + 2]));
    }
}
