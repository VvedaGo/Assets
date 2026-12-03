using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEditor.Animations;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using Object = UnityEngine.Object;

// QA-only tooling of the temporary clean-import project. Never saved into the package.
public static class QATools
{
    public const string Out = "C:/Users/Sergv/orca/workspaces/Assets_Farm/Farm-Processing/AssetStore/FarmProcessing/QA/Release";
    const string Root = "Assets/FarmProcessing";
    static readonly CultureInfo CI = CultureInfo.InvariantCulture;
    static string F(float f) => f.ToString("0.###", CI);

    public static GameObject Spawn(string rel)
    {
        var a = AssetDatabase.LoadAssetAtPath<GameObject>(Root + "/Art/Prefabs/" + rel + ".prefab");
        if (a == null) throw new Exception("no prefab " + rel);
        return (GameObject)PrefabUtility.InstantiatePrefab(a);
    }

    static string Id(int i) => "FMS_Workshop_STA_" + i.ToString("00");

    // ---------- rendering ----------
    static Camera NewStage(Color bg)
    {
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        var l = new GameObject("Sun").AddComponent<Light>();
        l.type = LightType.Directional; l.intensity = 1.4f; l.shadows = LightShadows.Soft;
        l.transform.rotation = Quaternion.Euler(50, 150, 0);
        RenderSettings.ambientMode = AmbientMode.Flat; RenderSettings.ambientLight = new Color(0.55f, 0.57f, 0.62f);
        var c = new GameObject("Cam").AddComponent<Camera>();
        c.clearFlags = CameraClearFlags.SolidColor; c.backgroundColor = bg; c.fieldOfView = 25;
        c.nearClipPlane = 0.02f; c.farClipPlane = 500;
        return c;
    }

    public static void Shot(Camera c, int w, int h, string file)
    {
        var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 1 };
        rt.Create();
        var req = new RenderPipeline.StandardRequest { destination = rt };
        if (RenderPipeline.SupportsRenderRequest(c, req)) RenderPipeline.SubmitRenderRequest(c, req);
        else { c.targetTexture = rt; c.Render(); c.targetTexture = null; }
        var prev = RenderTexture.active; RenderTexture.active = rt;
        var t = new Texture2D(w, h, TextureFormat.RGB24, false);
        t.ReadPixels(new Rect(0, 0, w, h), 0, 0); t.Apply(); RenderTexture.active = prev;
        Directory.CreateDirectory(Path.GetDirectoryName(file));
        if (file.EndsWith(".jpg")) File.WriteAllBytes(file, t.EncodeToJPG(90)); else File.WriteAllBytes(file, t.EncodeToPNG());
        Object.DestroyImmediate(t); rt.Release(); Object.DestroyImmediate(rt);
    }

    public static Bounds VisibleBounds(GameObject go)
    {
        var rs = go.GetComponentsInChildren<Renderer>().Where(r => !r.name.EndsWith("_Low1") && r.enabled).ToArray();
        var b = rs[0].bounds; foreach (var r in rs) b.Encapsulate(r.bounds); return b;
    }

    public static void Frame(Camera c, Bounds b, float yaw, float pitch, float pad = 1.08f)
    {
        var rot = Quaternion.Euler(pitch, yaw, 0);
        float radius = b.extents.magnitude * pad;
        float dist = radius / Mathf.Sin(c.fieldOfView * 0.5f * Mathf.Deg2Rad);
        c.transform.rotation = rot; c.transform.position = b.center - rot * Vector3.forward * dist;
    }

    static GameObject Floor(float y, Color col, float size = 60)
    {
        var p = GameObject.CreatePrimitive(PrimitiveType.Plane);
        p.transform.position = new Vector3(0, y - 0.001f, 0); p.transform.localScale = Vector3.one * (size / 10f);
        var m = new Material(Shader.Find("Universal Render Pipeline/Lit")); m.color = col; m.SetFloat("_Smoothness", 0.05f);
        p.GetComponent<Renderer>().sharedMaterial = m; return p;
    }

    // front of an item is local +Z, camera yaw 180 looks at the front
    public static string Presses()
    {
        var dir = Out + "/renders/presses/";
        var views = new (string n, float yaw, float pitch)[] { ("front", 180, 8), ("q34", 145, 22), ("side", 90, 8), ("back34", -35, 22) };
        foreach (var i in new[] { 2, 5, 10 })
        {
            foreach (var v in views)
            {
                var c = NewStage(new Color(0.62f, 0.66f, 0.7f)); Floor(0, new Color(0.55f, 0.55f, 0.55f));
                var go = Spawn("STA/" + Id(i)); var b = new Bounds(new Vector3(0, 0.8f, 0), new Vector3(1.4f, 1.62f, 1.4f));
                Frame(c, b, v.yaw, v.pitch, 0.95f); Shot(c, 600, 600, dir + "STA_" + i.ToString("00") + "_" + v.n + ".png");
                // silhouette, same camera, no floor
                c = NewStage(Color.white); go = Spawn("STA/" + Id(i));
                var black = new Material(Shader.Find("Universal Render Pipeline/Unlit")); black.color = Color.black;
                foreach (var r in go.GetComponentsInChildren<Renderer>()) r.sharedMaterials = r.sharedMaterials.Select(_ => black).ToArray();
                Frame(c, b, v.yaw, v.pitch, 0.95f); Shot(c, 600, 600, dir + "STA_" + i.ToString("00") + "_" + v.n + "_sil.png");
            }
        }
        return "ok";
    }

    public static string Lods()
    {
        var sb = new StringBuilder();
        var dir = Out + "/renders/lod/";
        for (int i = 1; i <= 12; i++)
        {
            for (int l = 0; l < 2; l++)
            {
                var c = NewStage(new Color(0.62f, 0.66f, 0.7f));
                var go = Spawn("STA/" + Id(i)); var b = VisibleBounds(go);
                var lg = go.GetComponent<LODGroup>(); lg.ForceLOD(l);
                Frame(c, b, 150, 22, 0.95f); Shot(c, 500, 500, dir + "STA_" + i.ToString("00") + "_lod" + l + ".png");
                // at the switch distance: object ~25 % of a 1080p screen height
                c.fieldOfView = 25;
                float d = lg.size * lg.transform.lossyScale.y / (0.25f * 2f * Mathf.Tan(c.fieldOfView * 0.5f * Mathf.Deg2Rad));
                c.transform.position = lg.transform.TransformPoint(lg.localReferencePoint) - c.transform.rotation * Vector3.forward * d;
                Shot(c, 1920, 1080, dir + "far/STA_" + i.ToString("00") + "_lod" + l + ".png");
            }
            var g = Spawn("STA/" + Id(i)); var grp = g.GetComponent<LODGroup>(); var lods = grp.GetLODs();
            var n0 = lods[0].renderers.Select(r => r.name).ToList(); var n1 = lods[1].renderers.Select(r => r.name).ToList();
            var all = g.GetComponentsInChildren<Renderer>(true);
            var missing1 = n0.Where(n => !n1.Contains(n + "_Low1")).ToList();
            var orphan = all.Where(r => !lods.SelectMany(x => x.renderers).Contains(r)).Select(r => r.name).ToList();
            float worst = 0; string worstPart = "";
            foreach (var r in lods[0].renderers)
            {
                var low = lods[1].renderers.FirstOrDefault(x => x.name == r.name + "_Low1"); if (low == null) continue;
                var m0 = r.GetComponent<MeshFilter>().sharedMesh.bounds; var m1b = low.GetComponent<MeshFilter>().sharedMesh.bounds;
                var m1min = r.transform.InverseTransformPoint(low.transform.TransformPoint(m1b.min)); var m1max = r.transform.InverseTransformPoint(low.transform.TransformPoint(m1b.max));
                float d = Mathf.Max((Vector3.Min(m1min, m1max) - m0.min).magnitude, (Vector3.Max(m1min, m1max) - m0.max).magnitude);
                if (d > worst) { worst = d; worstPart = r.name; }
                if (low.sharedMaterial != r.sharedMaterial) sb.Append("  material differs " + r.name + "\n");
                if (low.transform.localPosition.magnitude > 1e-4f || Quaternion.Angle(low.transform.localRotation, Quaternion.identity) > 0.01f) sb.Append("  LOD1 local offset " + low.name + "\n");
            }
            sb.Append(Id(i) + " lod0=" + n0.Count + " lod1=" + n1.Count + " missingInLod1=[" + string.Join(",", missing1) + "] outside=[" + string.Join(",", orphan) + "] size=" + F(grp.size) + " maxBoundsDelta=" + F(worst * 1000) + "mm " + worstPart + "\n");
        }
        File.WriteAllText(Out + "/lod_check.txt", sb.ToString());
        return sb.ToString();
    }

    public static string Items()
    {
        var paths = AssetDatabase.FindAssets("t:Prefab", new[] { Root + "/Art/Prefabs" }).Select(AssetDatabase.GUIDToAssetPath).OrderBy(p => p, StringComparer.Ordinal).ToList();
        foreach (var p in paths)
        {
            var c = NewStage(new Color(0.62f, 0.66f, 0.7f));
            var go = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(p));
            var b = VisibleBounds(go); Floor(b.min.y, new Color(0.55f, 0.55f, 0.55f));
            Frame(c, b, 145, 25, 0.9f);
            var cat = Path.GetFileName(Path.GetDirectoryName(p));
            Shot(c, 400, 400, Out + "/renders/items/" + cat + "/" + Path.GetFileNameWithoutExtension(p) + ".jpg");
        }
        return "rendered " + paths.Count;
    }

    // ---------- demo scenes ----------
    public static string Scenes()
    {
        var sb = new StringBuilder();
        foreach (var s in new[] { "Demo_Catalog", "Demo_Compositions", "Demo_WorkshopCourtyard" })
        {
            var scene = EditorSceneManager.OpenScene(Root + "/Demo/Scenes/" + s + ".unity", OpenSceneMode.Single);
            var all = scene.GetRootGameObjects().SelectMany(g => g.GetComponentsInChildren<Transform>(true)).ToList();
            int missing = 0, bad = 0;
            foreach (var t in all)
            {
                missing += GameObjectUtility.GetMonoBehavioursWithMissingScriptCount(t.gameObject);
                if (PrefabUtility.IsPrefabAssetMissing(t.gameObject)) missing++;
                var mr = t.GetComponent<MeshRenderer>();
                if (mr != null)
                {
                    var mf = t.GetComponent<MeshFilter>(); if (mf == null || mf.sharedMesh == null) missing++;
                    foreach (var m in mr.sharedMaterials) if (m == null || m.shader == null || !m.shader.isSupported || m.shader.name == "Hidden/InternalErrorShader") bad++;
                }
                foreach (var comp in t.GetComponents<Component>())
                {
                    if (comp == null) { missing++; continue; }
                    var so = new SerializedObject(comp); var it = so.GetIterator();
                    while (it.Next(true)) if (it.propertyType == SerializedPropertyType.ObjectReference && it.objectReferenceValue == null && it.objectReferenceInstanceIDValue != 0) { missing++; sb.Append("  missing " + t.name + "." + it.propertyPath + "\n"); }
                }
            }
            var cams = all.Select(t => t.GetComponent<Camera>()).Where(c => c != null).ToList();
            var listeners = all.Count(t => t.GetComponent<AudioListener>() != null);
            var lights = all.Select(t => t.GetComponent<Light>()).Where(c => c != null).ToList();
            var animators = all.Select(t => t.GetComponent<Animator>()).Where(c => c != null).ToList();
            sb.Append(s + " objects=" + all.Count + " renderers=" + all.Count(t => t.GetComponent<Renderer>() != null) + " missing=" + missing + " badMat=" + bad + " listeners=" + listeners + " lights=" + lights.Count + " animators=" + animators.Count + " noController=" + animators.Count(a => a.runtimeAnimatorController == null) + " ambient=" + RenderSettings.ambientMode + " skybox=" + (RenderSettings.skybox ? RenderSettings.skybox.name : "none") + "\n");
            foreach (var c in cams) sb.Append("  cam " + c.name + " active=" + c.gameObject.activeInHierarchy + " enabled=" + c.enabled + " tag=" + c.tag + " anim=" + (c.GetComponent<Animator>() != null) + "\n");
            foreach (var c in cams)
            {
                bool wasA = c.gameObject.activeSelf, wasE = c.enabled; c.gameObject.SetActive(true); c.enabled = true;
                Shot(c, 1600, 900, Out + "/renders/scenes/" + s + "_" + c.name.Replace(' ', '_') + ".jpg");
                c.enabled = wasE; c.gameObject.SetActive(wasA);
            }
        }
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        File.WriteAllText(Out + "/scenes_check.txt", sb.ToString());
        return sb.ToString();
    }

    // ---------- geometry ----------
    public class Soup
    {
        public string name; public Vector3[] v; public int[] t; public Bounds b; public Bounds[] tb;
        public Soup(string name, IEnumerable<Renderer> rs, Matrix4x4 toSpace)
        {
            this.name = name; var vs = new List<Vector3>(); var ts = new List<int>();
            foreach (var r in rs)
            {
                var mf = r.GetComponent<MeshFilter>(); if (mf == null || mf.sharedMesh == null) continue;
                var m = toSpace * r.transform.localToWorldMatrix; int off = vs.Count;
                vs.AddRange(mf.sharedMesh.vertices.Select(x => m.MultiplyPoint3x4(x)));
                ts.AddRange(mf.sharedMesh.triangles.Select(x => x + off));
            }
            v = vs.ToArray(); t = ts.ToArray();
            tb = new Bounds[t.Length / 3];
            for (int i = 0; i < tb.Length; i++) { var bb = new Bounds(v[t[3 * i]], Vector3.zero); bb.Encapsulate(v[t[3 * i + 1]]); bb.Encapsulate(v[t[3 * i + 2]]); tb[i] = bb; }
            if (v.Length > 0) { b = new Bounds(v[0], Vector3.zero); foreach (var p in v) b.Encapsulate(p); }
        }
    }

    // proper crossing of segment through the interior of a triangle; depth = how far the shorter end passes the plane
    static bool Cross(Vector3 p0, Vector3 p1, Vector3 a, Vector3 b, Vector3 c, out float depth, out Vector3 hit)
    {
        depth = 0; hit = default;
        var n = Vector3.Cross(b - a, c - a); float len = n.magnitude; if (len < 1e-10f) return false; n /= len;
        float d0 = Vector3.Dot(p0 - a, n), d1 = Vector3.Dot(p1 - a, n);
        const float eps = 0.0004f;
        if (!((d0 > eps && d1 < -eps) || (d0 < -eps && d1 > eps))) return false;
        hit = p0 + (p1 - p0) * (d0 / (d0 - d1));
        float u = Vector3.Dot(Vector3.Cross(b - a, hit - a), n) / len, w = Vector3.Dot(Vector3.Cross(c - b, hit - b), n) / len, s = Vector3.Dot(Vector3.Cross(a - c, hit - c), n) / len;
        if (u < 0.002f || w < 0.002f || s < 0.002f) return false;
        depth = Mathf.Min(Mathf.Abs(d0), Mathf.Abs(d1)); return true;
    }

    public static (int count, float depth, Vector3 at) Intersect(Soup A, Soup B)
    {
        if (A.v.Length == 0 || B.v.Length == 0) return (0, 0, default);
        var ab = A.b; ab.Expand(0.001f); if (!ab.Intersects(B.b)) return (0, 0, default);
        var zone = new Bounds(); zone.SetMinMax(Vector3.Max(A.b.min, B.b.min) - Vector3.one * 0.001f, Vector3.Min(A.b.max, B.b.max) + Vector3.one * 0.001f);
        var ia = Enumerable.Range(0, A.tb.Length).Where(i => A.tb[i].Intersects(zone)).ToList();
        var ib = Enumerable.Range(0, B.tb.Length).Where(i => B.tb[i].Intersects(zone)).ToList();
        int n = 0; float depth = 0; Vector3 at = default;
        foreach (var i in ia)
            foreach (var j in ib)
            {
                if (!A.tb[i].Intersects(B.tb[j])) continue;
                bool any = false;
                for (int e = 0; e < 3; e++)
                {
                    if (Cross(A.v[A.t[3 * i + e]], A.v[A.t[3 * i + (e + 1) % 3]], B.v[B.t[3 * j]], B.v[B.t[3 * j + 1]], B.v[B.t[3 * j + 2]], out var d, out var h)) { any = true; if (d > depth) { depth = d; at = h; } }
                    if (Cross(B.v[B.t[3 * j + e]], B.v[B.t[3 * j + (e + 1) % 3]], A.v[A.t[3 * i]], A.v[A.t[3 * i + 1]], A.v[A.t[3 * i + 2]], out d, out h)) { any = true; if (d > depth) { depth = d; at = h; } }
                }
                if (any) n++;
            }
        return (n, depth, at);
    }

    static float PointTri(Vector3 p, Vector3 a, Vector3 b, Vector3 c)
    {
        Vector3 ab = b - a, ac = c - a, ap = p - a; float d1 = Vector3.Dot(ab, ap), d2 = Vector3.Dot(ac, ap);
        if (d1 <= 0 && d2 <= 0) return ap.magnitude;
        var bp = p - b; float d3 = Vector3.Dot(ab, bp), d4 = Vector3.Dot(ac, bp); if (d3 >= 0 && d4 <= d3) return bp.magnitude;
        float vc = d1 * d4 - d3 * d2; if (vc <= 0 && d1 >= 0 && d3 <= 0) return (p - (a + ab * (d1 / (d1 - d3)))).magnitude;
        var cp = p - c; float d5 = Vector3.Dot(ab, cp), d6 = Vector3.Dot(ac, cp); if (d6 >= 0 && d5 <= d6) return cp.magnitude;
        float vb = d5 * d2 - d1 * d6; if (vb <= 0 && d2 >= 0 && d6 <= 0) return (p - (a + ac * (d2 / (d2 - d6)))).magnitude;
        float va = d3 * d6 - d5 * d4; if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) return (p - (b + (c - b) * ((d4 - d3) / ((d4 - d3) + (d5 - d6))))).magnitude;
        float den = 1f / (va + vb + vc); return (p - (a + ab * (vb * den) + ac * (vc * den))).magnitude;
    }

    static float Gap(Soup A, Soup B, float limit)
    {
        float best = limit;
        void One(Soup X, Soup Y)
        {
            var zone = Y.b; zone.Expand(2 * limit);
            foreach (var p in X.v)
            {
                if (!zone.Contains(p)) continue;
                for (int j = 0; j < Y.tb.Length; j++)
                {
                    if (Y.tb[j].SqrDistance(p) > best * best) continue;
                    best = Mathf.Min(best, PointTri(p, Y.v[Y.t[3 * j]], Y.v[Y.t[3 * j + 1]], Y.v[Y.t[3 * j + 2]]));
                }
            }
        }
        One(A, B); if (best > 0.0005f) One(B, A);
        return best;
    }

    // ---------- clips ----------
    public static string Clips()
    {
        var sb = new StringBuilder();
        var csv = new StringBuilder("station;clip;part;maxVertexTravel_mm;seam_mm;active_toggles\n");
        for (int i = 1; i <= 12; i++)
        {
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var probe = Spawn("Animated/" + Id(i) + "_Animated");
            var ctrl = (AnimatorController)probe.GetComponent<Animator>().runtimeAnimatorController;
            var clips = ctrl.animationClips.OrderBy(c => c.name).ToList();
            Object.DestroyImmediate(probe);
            foreach (var clip in clips)
            {
                var go = Spawn("Animated/" + Id(i) + "_Animated");
                var lg = go.GetComponent<LODGroup>(); var parts = lg.GetLODs()[0].renderers.OrderBy(r => r.name).ToList();
                var bound = AnimationUtility.GetCurveBindings(clip).Select(x => x.path).Distinct().Select(p => go.transform.Find(p)).ToList();
                bool Moves(Renderer r) => bound.Any(t => r.transform == t || r.transform.IsChildOf(t));
                var moving = parts.Where(Moves).ToList();
                var rest = parts.Select(r => new Soup(r.name, new[] { r }, Matrix4x4.identity)).ToList();
                var restPairs = new Dictionary<string, (int count, float depth, Vector3 at)>();
                for (int a = 0; a < parts.Count; a++) for (int b = a + 1; b < parts.Count; b++) if (moving.Contains(parts[a]) || moving.Contains(parts[b])) restPairs[a + "_" + b] = Intersect(rest[a], rest[b]);
                int N = Mathf.Max(48, Mathf.CeilToInt(clip.length * 12));
                var travel = new float[parts.Count]; var first = new List<Vector3[]>(); var actives = new HashSet<bool>[parts.Count];
                var worst = new Dictionary<string, (float depth, int count, float time, Vector3 at, float atDepthMax)>();
                float prevMaxStep = 0; var prev = new List<Vector3[]>(); var maxStep = new float[parts.Count];
                for (int k = 0; k <= N; k++)
                {
                    float tm = clip.length * k / N; if (k == N) tm = clip.length;
                    clip.SampleAnimation(go, tm);
                    var now = parts.Select(r => new Soup(r.name, new[] { r }, Matrix4x4.identity)).ToList();
                    for (int a = 0; a < parts.Count; a++)
                    {
                        if (k == 0) { first.Add(now[a].v); actives[a] = new HashSet<bool>(); }
                        actives[a].Add(parts[a].gameObject.activeInHierarchy);
                        for (int q = 0; q < now[a].v.Length; q++) travel[a] = Mathf.Max(travel[a], (now[a].v[q] - first[a][q]).magnitude);
                    }
                    for (int a = 0; a < parts.Count; a++)
                        for (int b = a + 1; b < parts.Count; b++)
                        {
                            if (!restPairs.ContainsKey(a + "_" + b)) continue;
                            if (!parts[a].gameObject.activeInHierarchy || !parts[b].gameObject.activeInHierarchy) continue;
                            var x = Intersect(now[a], now[b]); if (x.count == 0) continue;
                            var key = a + "_" + b;
                            if (!worst.ContainsKey(key) || x.depth > worst[key].depth) worst[key] = (x.depth, x.count, tm, x.at, 0);
                        }
                    if (k == N)
                        for (int a = 0; a < parts.Count; a++)
                        {
                            float seam = 0; for (int q = 0; q < now[a].v.Length; q++) seam = Mathf.Max(seam, (now[a].v[q] - first[a][q]).magnitude);
                            if (moving.Contains(parts[a])) csv.Append(Id(i) + ";" + clip.name.Replace(Id(i) + "_", "") + ";" + parts[a].name.Replace(Id(i) + "_", "") + ";" + F(travel[a] * 1000) + ";" + (clip.isLooping ? F(seam * 1000) : "n/a(once) end-start=" + F(seam * 1000)) + ";" + (actives[a].Count > 1 ? "toggles" : (actives[a].Contains(true) ? "on" : "off")) + "\n");
                        }
                }
                sb.Append("== " + clip.name + " len=" + F(clip.length) + " loop=" + clip.isLooping + " samples=" + (N + 1) + " movingRenderers=" + moving.Count + "\n");
                foreach (var kv in worst.OrderByDescending(w => w.Value.depth))
                {
                    var ab = kv.Key.Split('_').Select(int.Parse).ToArray(); var r0 = restPairs[kv.Key];
                    sb.Append("   " + parts[ab[0]].name.Replace(Id(i) + "_", "") + " x " + parts[ab[1]].name.Replace(Id(i) + "_", "") + " maxDepth=" + F(kv.Value.depth * 1000) + "mm tris=" + kv.Value.count + " t=" + F(kv.Value.time) + " at=" + kv.Value.at.ToString("F3") + " | rest: tris=" + r0.count + " depth=" + F(r0.depth * 1000) + "mm\n");
                }
                // pose renders at 6 phases
                var cam = new GameObject("c").AddComponent<Camera>(); Object.DestroyImmediate(cam.gameObject);
                Object.DestroyImmediate(go);
                var c = NewStage(new Color(0.62f, 0.66f, 0.7f)); Floor(0, new Color(0.55f, 0.55f, 0.55f));
                var g2 = Spawn("Animated/" + Id(i) + "_Animated"); g2.GetComponent<LODGroup>().ForceLOD(0);
                var u = new Bounds(); bool has = false;
                for (int k = 0; k <= 12; k++) { clip.SampleAnimation(g2, clip.length * k / 12f); var vb = VisibleBounds(g2); if (!has) { u = vb; has = true; } else u.Encapsulate(vb); }
                for (int k = 0; k < 6; k++)
                {
                    float frac = clip.isLooping ? k / 6f : k / 5f;
                    clip.SampleAnimation(g2, clip.length * frac);
                    float yaw = i == 11 ? 140 : (i == 10 ? 160 : 155);
                    Frame(c, u, yaw, 24, 0.85f); Shot(c, 400, 400, Out + "/renders/clips/" + clip.name.Replace("FMS_Workshop_", "") + "_" + k + ".jpg");
                }
            }
        }
        File.WriteAllText(Out + "/clip_intersections.txt", sb.ToString());
        File.WriteAllText(Out + "/clip_motion.csv", csv.ToString());
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        return sb.ToString();
    }

    // ---------- placement in demo scenes and compositions ----------
    static GameObject ItemRoot(Transform t)
    {
        var g = PrefabUtility.GetNearestPrefabInstanceRoot(t.gameObject);
        while (g != null)
        {
            var src = PrefabUtility.GetCorrespondingObjectFromOriginalSource(g);
            var path = PrefabUtility.GetPrefabAssetPathOfNearestInstanceRoot(g);
            if (path.EndsWith(".prefab") && !path.Contains("/CMP/")) return g;
            if (path.EndsWith(".fbx") || path.Contains("/CMP/"))
            {
                var parent = g.transform.parent ? PrefabUtility.GetNearestPrefabInstanceRoot(g.transform.parent.gameObject) : null;
                if (path.EndsWith(".fbx") && parent != null) { g = parent; continue; }
                return g;
            }
            return g;
        }
        return t.gameObject;
    }

    static string Placement(string label, IEnumerable<GameObject> roots)
    {
        var rs = roots.SelectMany(g => g.GetComponentsInChildren<MeshRenderer>(false)).Where(r => r.enabled && !r.name.EndsWith("_Low1")).ToList();
        var groups = rs.GroupBy(r => ItemRoot(r.transform)).ToList();
        var soups = groups.Select(g => new Soup(g.Key.name + "@" + g.Key.transform.position.ToString("F2"), g, Matrix4x4.identity)).ToList();
        var sb = new StringBuilder("== " + label + " items=" + soups.Count + "\n");
        var touching = new float[soups.Count]; for (int i = 0; i < touching.Length; i++) touching[i] = 0.06f;
        for (int a = 0; a < soups.Count; a++)
            for (int b = a + 1; b < soups.Count; b++)
            {
                var ea = soups[a].b; ea.Expand(0.12f); if (!ea.Intersects(soups[b].b)) continue;
                var x = Intersect(soups[a], soups[b]);
                if (x.count > 0) { touching[a] = 0; touching[b] = 0; if (x.depth > 0.012f) sb.Append("  PENETRATE " + F(x.depth * 1000) + "mm tris=" + x.count + "  " + soups[a].name + "  <>  " + soups[b].name + " at " + x.at.ToString("F2") + "\n"); }
                else if (touching[a] > 0.004f || touching[b] > 0.004f) { var g = Gap(soups[a], soups[b], 0.06f); touching[a] = Mathf.Min(touching[a], g); touching[b] = Mathf.Min(touching[b], g); }
            }
        for (int a = 0; a < soups.Count; a++)
        {
            var s = soups[a]; float ground = Mathf.Abs(s.b.min.y);
            if (touching[a] > 0.006f && ground > 0.006f) sb.Append("  FLOAT gapToNearest=" + (touching[a] >= 0.059f ? ">=60" : F(touching[a] * 1000)) + "mm minY=" + F(s.b.min.y) + "  " + s.name + "\n");
        }
        return sb.ToString();
    }

    public static string PlacementAll()
    {
        var sb = new StringBuilder();
        foreach (var s in new[] { "Demo_WorkshopCourtyard", "Demo_Compositions", "Demo_Catalog" })
        {
            var scene = EditorSceneManager.OpenScene(Root + "/Demo/Scenes/" + s + ".unity", OpenSceneMode.Single);
            sb.Append(Placement(s, scene.GetRootGameObjects()));
        }
        for (int i = 1; i <= 8; i++)
        {
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var p = AssetDatabase.FindAssets("t:Prefab", new[] { Root + "/Art/Prefabs/CMP" }).Select(AssetDatabase.GUIDToAssetPath).OrderBy(x => x, StringComparer.Ordinal).ToList()[i - 1];
            var go = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(p));
            PrefabUtility.UnpackPrefabInstance(go, PrefabUnpackMode.OutermostRoot, InteractionMode.AutomatedAction);
            sb.Append(Placement(go.name, go.transform.Cast<Transform>().Select(t => t.gameObject).ToList()));
        }
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        File.WriteAllText(Out + "/placement_check.txt", sb.ToString());
        return sb.ToString();
    }

    // moving parts of the courtyard stations against everything else in the scene, through whole clips
    public static string CourtyardMotion()
    {
        var scene = EditorSceneManager.OpenScene(Root + "/Demo/Scenes/Demo_WorkshopCourtyard.unity", OpenSceneMode.Single);
        var sb = new StringBuilder();
        var animators = scene.GetRootGameObjects().SelectMany(g => g.GetComponentsInChildren<Animator>()).Where(a => a.GetComponent<Camera>() == null).ToList();
        var all = scene.GetRootGameObjects().SelectMany(g => g.GetComponentsInChildren<MeshRenderer>()).Where(r => !r.name.EndsWith("_Low1")).ToList();
        foreach (var an in animators)
        {
            var clip = an.runtimeAnimatorController.animationClips.First(c => c.name == ((AnimatorController)an.runtimeAnimatorController).layers[0].stateMachine.defaultState.motion.name);
            var bound = AnimationUtility.GetCurveBindings(clip).Select(x => x.path).Distinct().Select(p => an.transform.Find(p)).ToList();
            var own = all.Where(r => r.transform.IsChildOf(an.transform)).ToList();
            var moving = own.Where(r => bound.Any(t => r.transform == t || r.transform.IsChildOf(t))).ToList();
            var others = all.Where(r => !r.transform.IsChildOf(an.transform)).GroupBy(r => ItemRoot(r.transform)).Select(g => new Soup(g.Key.name + "@" + g.Key.transform.position.ToString("F2"), g, Matrix4x4.identity)).ToList();
            var hits = new Dictionary<string, float>();
            for (int k = 0; k <= 32; k++)
            {
                clip.SampleAnimation(an.gameObject, clip.length * k / 32f);
                foreach (var m in moving.Where(m => m.gameObject.activeInHierarchy))
                {
                    var s = new Soup(m.name, new[] { m }, Matrix4x4.identity);
                    foreach (var o in others) { var x = Intersect(s, o); if (x.count > 0) { var key = m.name + " <> " + o.name; hits[key] = Mathf.Max(hits.ContainsKey(key) ? hits[key] : 0, x.depth); } }
                }
            }
            sb.Append(an.name + " @" + an.transform.position.ToString("F2") + " clip=" + clip.name + " moving=" + moving.Count + " hits=" + hits.Count + "\n");
            foreach (var h in hits) sb.Append("   " + h.Key + " depth=" + F(h.Value * 1000) + "mm\n");
        }
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        File.WriteAllText(Out + "/courtyard_motion.txt", sb.ToString());
        return sb.ToString();
    }

    // ---------- modular kit ----------
    static GameObject Mod(string n, Vector3 p, float yaw = 0) { var g = Spawn("MOD/FMS_Workshop_MOD_" + n); g.transform.SetPositionAndRotation(p, Quaternion.Euler(0, yaw, 0)); return g; }

    static int Magenta(Camera c, string file, int w, int h)
    {
        Shot(c, w, h, file);
        var t = new Texture2D(2, 2); t.LoadImage(File.ReadAllBytes(file));
        int n = t.GetPixels32().Count(p => p.r > 230 && p.g < 30 && p.b > 230); Object.DestroyImmediate(t); return n;
    }

    static Camera Ortho(Vector3 center, Vector3 forward, Vector3 up, float halfH, float aspect)
    {
        var c = NewStage(Color.magenta); c.orthographic = true; c.orthographicSize = halfH; c.aspect = aspect;
        c.transform.rotation = Quaternion.LookRotation(forward, up); c.transform.position = center - forward * 20; return c;
    }

    public static string Modules()
    {
        var sb = new StringBuilder(); var dir = Out + "/renders/modules/";
        // floors 3 x 2 on the 2 m grid, orthographic top view cropped 2 mm inside the outline
        foreach (var f in new[] { "01", "02", "02_Plain", "08" })
        {
            var c = Ortho(new Vector3(2, 0, 1), Vector3.down, Vector3.forward, 1.998f, 5.996f / 3.996f);
            for (int x = 0; x < 3; x++) for (int z = 0; z < 2; z++) Mod(f, new Vector3(x * 2, 0, z * 2));
            sb.Append("grid MOD_" + f + " 3x2 see-through px=" + Magenta(c, dir + "grid_" + f + ".png", 3000, 2000) + " of 6000000\n");
        }
        // walls in a row, orthographic front view
        {
            var c = Ortho(new Vector3(2, 1.2f, 0), Vector3.back, Vector3.up, 1.198f, 5.996f / 2.396f);
            Mod("03", new Vector3(0, 0, 0)); Mod("03", new Vector3(2, 0, 0)); Mod("03", new Vector3(4, 0, 0));
            sb.Append("walls 03+03+03 see-through px=" + Magenta(c, dir + "walls_solid.png", 3000, 1199) + "\n");
            c = Ortho(new Vector3(2, 1.2f, 0), Vector3.back, Vector3.up, 1.198f, 5.996f / 2.396f);
            Mod("03", new Vector3(0, 0, 0)); Mod("04", new Vector3(2, 0, 0)); Mod("05", new Vector3(4, 0, 0));
            sb.Append("walls 03+04+05 (window, door openings) see-through px=" + Magenta(c, dir + "walls_openings.png", 3000, 1199) + "\n");
            foreach (var dx in new[] { 0f })
            {
                c = Ortho(new Vector3(2, 1.2f, 0), Vector3.back, Vector3.up, 1.198f, 5.996f / 2.396f);
                Mod("03", new Vector3(0, 0, 0)); Mod("04", new Vector3(2, 0, 0)); Mod("05", new Vector3(4, 0, 0)); Mod("09", new Vector3(4 + dx, 0, 0));
                sb.Append("walls 03+04+05+door(09 at wall origin) see-through px=" + Magenta(c, dir + "walls_door.png", 3000, 1199) + "\n");
            }
            c = Ortho(new Vector3(0, 1.2f, 0), Vector3.back, Vector3.up, 1.198f, 1.996f / 2.396f);
            Mod("05", Vector3.zero);
            sb.Append("door wall alone see-through px=" + Magenta(c, dir + "doorwall.png", 1000, 1200) + " of 1200000\n");
            c = Ortho(new Vector3(0, 1.2f, 0), Vector3.back, Vector3.up, 1.198f, 1.996f / 2.396f);
            Mod("05", Vector3.zero); Mod("09", Vector3.zero);
            sb.Append("door wall + door see-through px=" + Magenta(c, dir + "doorwall_door.png", 1000, 1200) + "\n");
        }
        // door against wall: intersection and nearest gap
        {
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var w = Mod("05", Vector3.zero); var d = Mod("09", Vector3.zero);
            var sw = new Soup("wall", w.GetComponentsInChildren<MeshRenderer>(), Matrix4x4.identity);
            var sd = new Soup("door", d.GetComponentsInChildren<MeshRenderer>(), Matrix4x4.identity);
            var x = Intersect(sw, sd); sb.Append("door x doorwall tris=" + x.count + " depth=" + F(x.depth * 1000) + "mm at " + x.at.ToString("F3") + "\n");
            sb.Append("door parts: " + string.Join(", ", d.GetComponentsInChildren<Transform>().Select(t => t.name + " lp=" + t.localPosition.ToString("F3"))) + "\n");
        }
        // two-bay house for a visual check
        {
            foreach (var view in new (string n, float yaw, float pitch)[] { ("outside", 25, 22), ("inside", 215, 30), ("top", 200, 75), ("under_roof", 200, 5) })
            {
                var c = NewStage(Color.magenta);
                for (int x = 0; x < 2; x++) for (int z = 0; z < 2; z++) Mod("01", new Vector3(x * 2, 0, z * 2));
                Mod("05", new Vector3(0, 0.15f, 3)); Mod("09", new Vector3(0, 0.15f, 3)); Mod("04", new Vector3(2, 0.15f, 3));
                Mod("03", new Vector3(-1, 0.15f, 0), 90); Mod("03", new Vector3(-1, 0.15f, 2), 90);
                foreach (var p in new[] { new Vector3(-1, 0.15f, 3), new Vector3(3, 0.15f, 3), new Vector3(-1, 0.15f, -1), new Vector3(3, 0.15f, -1), new Vector3(1, 0.15f, 3) }) Mod("06", p);
                Mod("07", new Vector3(0, 2.55f, -1)); Mod("07", new Vector3(2, 2.55f, -1));
                if (view.n != "top") for (int x = 0; x < 2; x++) Mod("08", new Vector3(x * 2, 2.75f, 2));
                Frame(c, new Bounds(new Vector3(1, 1.4f, 1), new Vector3(4.4f, 3f, 4.4f)), view.yaw, view.pitch, 0.9f);
                if (view.n == "outside") Frame(c, new Bounds(new Vector3(1, 1.4f, 1), new Vector3(4.4f, 3f, 4.4f)), 180 + 25, 22, 0.9f);
                if (view.n == "inside") Frame(c, new Bounds(new Vector3(1, 1.4f, 1), new Vector3(4.4f, 3f, 4.4f)), -35, 28, 0.9f);
                if (view.n == "top") Frame(c, new Bounds(new Vector3(1, 1.4f, 1), new Vector3(4.4f, 3f, 4.4f)), 0, 80, 0.9f);
                if (view.n == "under_roof") Frame(c, new Bounds(new Vector3(1, 1.4f, 1), new Vector3(4.4f, 3f, 4.4f)), 0, 4, 0.9f);
                Shot(c, 1200, 900, dir + "house_" + view.n + ".png");
            }
        }
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        File.WriteAllText(Out + "/modules_check.txt", sb.ToString());
        return sb.ToString();
    }
}
