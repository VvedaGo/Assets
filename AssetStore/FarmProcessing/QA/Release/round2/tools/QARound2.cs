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

// QA-only checks of the re-review round (temporary clean-import project).
public static class QARound2
{
    const string Root = "Assets/FarmProcessing";
    static readonly CultureInfo CI = CultureInfo.InvariantCulture;
    static string F(float f) => f.ToString("0.###", CI);
    static string Id(int i) => "FMS_Workshop_STA_" + i.ToString("00");

    static Camera Stage(Color bg, float sunYaw = 150)
    {
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        var l = new GameObject("Sun").AddComponent<Light>(); l.type = LightType.Directional; l.intensity = 1.3f; l.shadows = LightShadows.Soft; l.transform.rotation = Quaternion.Euler(50, sunYaw, 0);
        RenderSettings.ambientMode = AmbientMode.Flat; RenderSettings.ambientLight = new Color(0.55f, 0.57f, 0.62f);
        var c = new GameObject("Cam").AddComponent<Camera>(); c.clearFlags = CameraClearFlags.SolidColor; c.backgroundColor = bg; c.fieldOfView = 25; c.nearClipPlane = 0.02f; c.farClipPlane = 500;
        return c;
    }

    // ---------- D1 ----------
    public static string Door()
    {
        var sb = new StringBuilder();
        foreach (var v in new (string n, float yaw, float pitch)[] { ("front", 180, 5), ("back", 0, 5), ("front34", 135, 10), ("back34", 40, 10), ("side", 90, 2), ("top", 180, 88) })
        {
            var c = Stage(new Color(0.62f, 0.66f, 0.7f), v.yaw + 180 - 25);
            var g = QATools.Spawn("MOD/FMS_Workshop_MOD_09"); QATools.Frame(c, QATools.VisibleBounds(g), v.yaw, v.pitch, 0.85f);
            QATools.Shot(c, 600, 900, QATools.Out + "/renders/D1/MOD09_" + v.n + ".png");
        }
        var cc = Stage(new Color(0.62f, 0.66f, 0.7f), 30);
        var w = QATools.Spawn("MOD/FMS_Workshop_MOD_05"); var d = QATools.Spawn("MOD/FMS_Workshop_MOD_09");
        QATools.Frame(cc, QATools.VisibleBounds(w), 0, 8, 0.8f); QATools.Shot(cc, 900, 900, QATools.Out + "/renders/D1/wall_back.png");
        var leaf = d.GetComponentsInChildren<MeshFilter>().First(m => m.name.EndsWith("Leaf"));
        var vs = leaf.sharedMesh.vertices.Select(x => d.transform.InverseTransformPoint(leaf.transform.TransformPoint(x))).ToArray();
        sb.AppendLine("leaf verts=" + vs.Length + " behind planks (z<-0.0245)=" + vs.Count(p => p.z < -0.0245f) + " minz=" + F(vs.Min(p => p.z)) + " maxz=" + F(vs.Max(p => p.z)));
        // connected components of the leaf; the diagonal brace is the one spanning both x and y diagonally
        var t = leaf.sharedMesh.triangles; var par = Enumerable.Range(0, vs.Length).ToArray(); int Find(int x) { while (par[x] != x) x = par[x] = par[par[x]]; return x; }
        var pos = new Dictionary<Vector3, int>(); for (int i = 0; i < vs.Length; i++) { if (pos.TryGetValue(vs[i], out var j)) par[Find(i)] = Find(j); else pos[vs[i]] = i; }
        for (int i = 0; i < t.Length; i += 3) { par[Find(t[i + 1])] = Find(t[i]); par[Find(t[i + 2])] = Find(t[i]); }
        foreach (var grp in Enumerable.Range(0, vs.Length).GroupBy(Find))
        {
            var b = new Bounds(vs[grp.First()], Vector3.zero); foreach (var i in grp) b.Encapsulate(vs[i]);
            if (b.size.x > 0.4f && b.size.y > 0.4f && b.size.y < 1.2f) sb.AppendLine("diagonal component min=" + b.min.ToString("F4") + " max=" + b.max.ToString("F4") + " depth_mm=" + F(b.size.z * 1000));
        }
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        File.WriteAllText(QATools.Out + "/D1_door.txt", sb.ToString());
        return sb.ToString();
    }

    // ---------- D2 ----------
    static (int open, int nonManifold, int tris, int degenerate) Topology(Mesh m)
    {
        var v = m.vertices; var t = m.triangles; var id = new int[v.Length]; var map = new Dictionary<string, int>();
        for (int i = 0; i < v.Length; i++) { var k = Mathf.RoundToInt(v[i].x * 20000) + "_" + Mathf.RoundToInt(v[i].y * 20000) + "_" + Mathf.RoundToInt(v[i].z * 20000); if (!map.TryGetValue(k, out id[i])) map[k] = id[i] = map.Count; }
        var edges = new Dictionary<long, int>(); int deg = 0;
        for (int i = 0; i < t.Length; i += 3)
        {
            if (Vector3.Cross(v[t[i + 1]] - v[t[i]], v[t[i + 2]] - v[t[i]]).magnitude < 1e-9f) deg++;
            for (int e = 0; e < 3; e++) { int a = id[t[i + e]], b = id[t[i + (e + 1) % 3]]; if (a == b) continue; long key = (long)Math.Min(a, b) * 1000000 + Math.Max(a, b); edges[key] = edges.TryGetValue(key, out var n) ? n + 1 : 1; }
        }
        return (edges.Count(e => e.Value == 1), edges.Count(e => e.Value > 2), t.Length / 3, deg);
    }

    public static string Lod1()
    {
        var sb = new StringBuilder("station;part;tris0;tris1;openEdges0;openEdges1;nonManifold0;nonManifold1;degenerate1\n");
        for (int i = 1; i <= 12; i++)
        {
            var probe = QATools.Spawn("STA/" + Id(i)); var lg = probe.GetComponent<LODGroup>(); var l = lg.GetLODs();
            foreach (var r in l[0].renderers)
            {
                var low = l[1].renderers.First(x => x.name == r.name + "_Low1");
                var a = Topology(r.GetComponent<MeshFilter>().sharedMesh); var b = Topology(low.GetComponent<MeshFilter>().sharedMesh);
                sb.AppendLine(Id(i).Substring(13) + ";" + r.name.Replace(Id(i) + "_", "") + ";" + a.tris + ";" + b.tris + ";" + a.open + ";" + b.open + ";" + a.nonManifold + ";" + b.nonManifold + ";" + b.degenerate);
            }
            Object.DestroyImmediate(probe);
            foreach (var view in new (string n, float yaw, float pitch)[] { ("a", 150, 22), ("b", -35, 25), ("c", 205, 8) })
                for (int lv = 0; lv < 2; lv++)
                {
                    var c = Stage(new Color(0.62f, 0.66f, 0.7f), view.yaw + 180 - 25);
                    var go = QATools.Spawn("STA/" + Id(i)); var bounds = QATools.VisibleBounds(go); go.GetComponent<LODGroup>().ForceLOD(lv);
                    QATools.Frame(c, bounds, view.yaw, view.pitch, 0.85f);
                    QATools.Shot(c, 600, 600, QATools.Out + "/renders/D2/" + Id(i).Substring(13) + "_" + view.n + "_lod" + lv + ".png");
                }
        }
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        File.WriteAllText(QATools.Out + "/D2_topology.csv", sb.ToString());
        return sb.ToString();
    }

    // ---------- D3 ----------
    static float Outside(IEnumerable<BoxCollider> boxes, Vector3 world)
    {
        float best = 1e9f;
        foreach (var b in boxes)
        {
            var p = b.transform.InverseTransformPoint(world) - b.center; var h = b.size * 0.5f;
            var d = new Vector3(Mathf.Max(Mathf.Abs(p.x) - h.x, 0), Mathf.Max(Mathf.Abs(p.y) - h.y, 0), Mathf.Max(Mathf.Abs(p.z) - h.z, 0));
            best = Mathf.Min(best, b.transform.TransformVector(d).magnitude);
        }
        return best;
    }

    public static string Smoker()
    {
        var sb = new StringBuilder();
        foreach (var rel in new[] { "STA/FMS_Workshop_STA_11", "Animated/FMS_Workshop_STA_11_Animated" })
        {
            var poses = new List<(string n, AnimationClip c, float t)> { ("rest", null, 0) };
            foreach (var cn in new[] { "DoorOpen", "DoorClose", "SmokerCycle" })
            {
                var clip = AssetDatabase.LoadAssetAtPath<AnimationClip>(Root + "/Art/Animations/FMS_Workshop_STA_11_" + cn + ".anim");
                for (int k = 0; k <= 16; k++) poses.Add((cn + "@" + F(clip.length * k / 16f), clip, clip.length * k / 16f));
            }
            foreach (var pose in poses)
            {
                EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
                var go = QATools.Spawn(rel); if (pose.c != null) pose.c.SampleAnimation(go, pose.t); Physics.SyncTransforms();
                var boxes = go.GetComponentsInChildren<BoxCollider>();
                var line = new StringBuilder(rel.Split('/')[1] + " " + pose.n + " boxes=" + boxes.Length);
                foreach (var mf in go.GetComponentsInChildren<MeshFilter>().Where(m => !m.name.EndsWith("_Low1")))
                {
                    var pts = mf.sharedMesh.vertices.Select(x => mf.transform.TransformPoint(x)).ToArray();
                    var o = pts.Select(p => Outside(boxes, p)).ToArray(); int n = o.Count(x => x > 0.01f);
                    line.Append(" | " + mf.name.Replace("FMS_Workshop_STA_11_", "") + " out>10mm " + n + "/" + pts.Length + (n > 0 ? " max " + F(o.Max() * 1000) + "mm" : ""));
                }
                var cb = new Bounds(); bool first = true; foreach (var b in boxes) { if (first) { cb = b.bounds; first = false; } else cb.Encapsulate(b.bounds); }
                line.Append(" | colliderZ " + F(cb.min.z) + ".." + F(cb.max.z));
                // empty space 0.15..0.60 m in front of the closed door must be free
                var hits = Physics.OverlapBox(new Vector3(0, 0.85f, 0.75f), new Vector3(0.25f, 0.3f, 0.18f));
                line.Append(" | frontHits=" + hits.Length);
                sb.AppendLine(line.ToString());
            }
        }
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        File.WriteAllText(QATools.Out + "/D3_smoker_colliders.txt", sb.ToString());
        return sb.ToString();
    }

    // ---------- D4 ----------
    static GameObject Find(IEnumerable<Transform> all, string name, Func<Transform, bool> extra = null) => all.Where(t => t.name.StartsWith(name) && t.GetComponent<MeshFilter>() == null && (extra == null || extra(t))).Select(t => t.gameObject).FirstOrDefault();

    public static string Hanging()
    {
        var sb = new StringBuilder();
        foreach (var target in new[] { "CMP", "Courtyard" })
        {
            List<Transform> all;
            if (target == "CMP")
            {
                EditorSceneManager.NewScene(NewSceneSetup.DefaultGameObjects, NewSceneMode.Single);
                var go = QATools.Spawn("CMP/FMS_Workshop_CMP_07_Smokehouse"); all = go.GetComponentsInChildren<Transform>().ToList();
            }
            else
            {
                var sc = EditorSceneManager.OpenScene(Root + "/Demo/Scenes/Demo_WorkshopCourtyard.unity", OpenSceneMode.Single);
                all = sc.GetRootGameObjects().SelectMany(g => g.GetComponentsInChildren<Transform>()).ToList();
            }
            var items = all.Where(t => (t.name.StartsWith("FMS_Workshop_PRD_16") || t.name.StartsWith("FMS_Workshop_PRD_17") || t.name.StartsWith("FMS_Workshop_TOL_15")) && !t.name.Contains("_Body")).ToList();
            var rails = all.Where(t => t.name.StartsWith("FMS_Workshop_FUR_10") && !t.name.Contains("_Body")).ToList();
            foreach (var it in items)
            {
                var rail = rails.OrderBy(r => (r.position - it.position).sqrMagnitude).First();
                var frame = rail.worldToLocalMatrix;   // rail runs along local X of FUR_10
                var si = new QATools.Soup(it.name, it.GetComponentsInChildren<MeshRenderer>(), frame);
                var sr = new QATools.Soup("rail", rail.GetComponentsInChildren<MeshRenderer>(), frame);
                var x = QATools.Intersect(si, sr);
                float cx = si.b.center.x;
                // rail cross-section at the item's x: ray cast straight down and up through the rail axis
                var down = new QATools.Soup(it.name, it.GetComponentsInChildren<MeshRenderer>(), Matrix4x4.Translate(new Vector3(0, -0.0015f, 0)) * frame);
                var xd = QATools.Intersect(down, sr);
                var up = new QATools.Soup(it.name, it.GetComponentsInChildren<MeshRenderer>(), Matrix4x4.Translate(new Vector3(0, 0.0015f, 0)) * frame);
                var xu = QATools.Intersect(up, sr);
                // rail section near item x
                var near = sr.v.Where(p => Mathf.Abs(p.y - sr.v.Max(q => q.y)) >= 0).ToArray();
                float ry0 = RayY(sr, cx, 0, true), ry1 = RayY(sr, cx, 0, false);
                sb.AppendLine(target + " " + it.name.Replace("FMS_Workshop_", "") + " posInRail=" + frame.MultiplyPoint3x4(it.position).ToString("F3") + " intersectTris=" + x.count + " lowered1.5mm=" + xd.count + " raised1.5mm=" + xu.count + " itemTopY=" + F(si.b.max.y) + " itemZ " + F(si.b.min.z) + ".." + F(si.b.max.z) + " railAtX y " + F(ry0) + ".." + F(ry1) + " loopEncircles=" + (si.b.max.y > ry1 && si.b.min.y < ry0 && Straddles(si, ry0, ry1)));
                // view along the rail axis, only rail beam level and the item, near plane cuts the end post
                var camGo = new GameObject("qa_cam"); var c = camGo.AddComponent<Camera>(); c.orthographic = true; c.orthographicSize = 0.13f; c.clearFlags = CameraClearFlags.SolidColor; c.backgroundColor = new Color(0.62f, 0.66f, 0.7f);
                var centre = rail.TransformPoint(new Vector3(cx, (ry0 + ry1) / 2 - 0.02f, 0));
                var axis = rail.right; c.transform.rotation = Quaternion.LookRotation(axis, rail.up); c.transform.position = centre - axis * 0.12f; c.nearClipPlane = 0.001f; c.farClipPlane = 0.24f;
                QATools.Shot(c, 500, 500, QATools.Out + "/renders/D4/" + target + "_" + it.name.Replace("FMS_Workshop_", "").Replace(" ", "") + "_alongRail.png");
                c.orthographic = false; c.fieldOfView = 25; c.farClipPlane = 100; c.orthographicSize = 1;
                var look = rail.TransformPoint(new Vector3(cx, ry0 - 0.1f, 0));
                var dir = (rail.forward * 1f + rail.right * 0.55f + rail.up * 0.25f).normalized; c.transform.position = look + dir * 1.35f; c.transform.LookAt(look);
                QATools.Shot(c, 500, 500, QATools.Out + "/renders/D4/" + target + "_" + it.name.Replace("FMS_Workshop_", "").Replace(" ", "") + "_view.png");
                Object.DestroyImmediate(camGo);
            }
        }
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        File.WriteAllText(QATools.Out + "/D4_hanging.txt", sb.ToString());
        return sb.ToString();
    }

    static float RayY(QATools.Soup s, float x, float z, bool min)
    {
        float best = min ? 1e9f : -1e9f;
        for (int i = 0; i < s.t.Length; i += 3)
        {
            var a = s.v[s.t[i]]; var b = s.v[s.t[i + 1]]; var c = s.v[s.t[i + 2]];
            float d = (b.z - c.z) * (a.x - c.x) + (c.x - b.x) * (a.z - c.z); if (Mathf.Abs(d) < 1e-9f) continue;
            float u = ((b.z - c.z) * (x - c.x) + (c.x - b.x) * (z - c.z)) / d, v = ((c.z - a.z) * (x - c.x) + (a.x - c.x) * (z - c.z)) / d, w = 1 - u - v;
            if (u < -1e-4f || v < -1e-4f || w < -1e-4f) continue;
            float y = u * a.y + v * b.y + w * c.y; if (y < 0.9f) continue; best = min ? Mathf.Min(best, y) : Mathf.Max(best, y);
        }
        return best;
    }

    // item geometry passes both sides of the rail (in Z) at rail mid height or above it
    static bool Straddles(QATools.Soup s, float y0, float y1)
    {
        float mid = (y0 + y1) / 2; var band = s.v.Where(p => p.y > mid - 0.004f).ToList();
        for (int i = 0; i < s.t.Length; i += 3)
            for (int e = 0; e < 3; e++)
            {
                var a = s.v[s.t[i + e]]; var b = s.v[s.t[i + (e + 1) % 3]];
                if ((a.y - mid) * (b.y - mid) < 0) band.Add(a + (b - a) * ((mid - a.y) / (b.y - a.y)));
            }
        return band.Any(p => p.z > (y1 - y0) * 0.4f) && band.Any(p => p.z < -(y1 - y0) * 0.4f);
    }

    // ---------- all clips of the courtyard animators against neighbours (incl. manual door states) ----------
    public static string CourtyardAllClips()
    {
        var scene = EditorSceneManager.OpenScene(Root + "/Demo/Scenes/Demo_WorkshopCourtyard.unity", OpenSceneMode.Single);
        var sb = new StringBuilder();
        var animators = scene.GetRootGameObjects().SelectMany(g => g.GetComponentsInChildren<Animator>()).Where(a => a.GetComponentInChildren<Camera>() == null).OrderBy(a => a.name).ToList();
        var all = scene.GetRootGameObjects().SelectMany(g => g.GetComponentsInChildren<MeshRenderer>()).Where(r => !r.name.EndsWith("_Low1")).ToList();
        foreach (var an in animators)
        {
            var own = all.Where(r => r.transform.IsChildOf(an.transform)).ToList();
            var others = all.Where(r => !r.transform.IsChildOf(an.transform)).Select(r => new QATools.Soup(r.name + "@" + r.transform.position.ToString("F2"), new[] { r }, Matrix4x4.identity)).ToList();
            foreach (var clip in an.runtimeAnimatorController.animationClips)
            {
                var bound = AnimationUtility.GetCurveBindings(clip).Select(x => x.path).Distinct().Select(p => an.transform.Find(p)).ToList();
                var moving = own.Where(r => bound.Any(t => r.transform == t || r.transform.IsChildOf(t))).ToList();
                var hits = new Dictionary<string, float>();
                for (int k = 0; k <= 32; k++)
                {
                    clip.SampleAnimation(an.gameObject, clip.length * k / 32f);
                    foreach (var m in moving.Where(m => m.gameObject.activeInHierarchy))
                    {
                        var s = new QATools.Soup(m.name, new[] { m }, Matrix4x4.identity);
                        foreach (var o in others) { var x = QATools.Intersect(s, o); if (x.count > 0) { var key = m.name + " <> " + o.name; hits[key] = Mathf.Max(hits.ContainsKey(key) ? hits[key] : 0, x.depth); } }
                    }
                }
                sb.AppendLine(clip.name.Replace("FMS_Workshop_", "") + " moving=" + moving.Count + " hits=" + hits.Count + string.Join("", hits.Select(h => " | " + h.Key + " " + F(h.Value * 1000) + "mm")));
            }
        }
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        File.WriteAllText(QATools.Out + "/courtyard_all_clips.txt", sb.ToString());
        return sb.ToString();
    }
}
