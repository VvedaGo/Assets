using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEngine;

namespace CottageGardenDecor.Editor
{
    /// <summary>Read-only dump of the built prefabs (transforms, renderers, materials, LODGroups, colliders) for the import report.</summary>
    public static class CottageGardenDecorImportChecks
    {
        public const string DumpPath = "Temp/CottageGardenDecor_PrefabChecks.txt";   // Unity Temp/: scratch, not part of the pack;

        [MenuItem("Tools/Cottage Garden Decor/Dump Prefab Checks")]
        public static string Dump()
        {
            var sb = new StringBuilder();
            var prefabDir = CottageGardenDecorPackBuilder.Config.PrefabDir;
            foreach (var guid in AssetDatabase.FindAssets("t:Prefab", new[] { prefabDir }).OrderBy(AssetDatabase.GUIDToAssetPath))
            {
                var path = AssetDatabase.GUIDToAssetPath(guid);
                var go = AssetDatabase.LoadAssetAtPath<GameObject>(path);
                var t = go.transform;
                sb.AppendLine($"# {path.Substring(prefabDir.Length + 1)}  pos {V(t.localPosition)} rot {V(t.localEulerAngles)} scale {V(t.localScale)}");
                foreach (var tr in go.GetComponentsInChildren<Transform>(true).Skip(1))
                {
                    var line = $"  node {Path(tr, t)}  lpos {V(tr.localPosition)} lrot {V(tr.localEulerAngles)} lscale {V(tr.localScale)}";
                    var mf = tr.GetComponent<MeshFilter>();
                    var mr = tr.GetComponent<MeshRenderer>();
                    if (mf != null && mf.sharedMesh != null)
                    {
                        var verts = mf.sharedMesh.vertices.Select(v => tr.localToWorldMatrix.MultiplyPoint3x4(v)).ToArray();
                        var min = new Vector3(verts.Min(v => v.x), verts.Min(v => v.y), verts.Min(v => v.z));
                        var max = new Vector3(verts.Max(v => v.x), verts.Max(v => v.y), verts.Max(v => v.z));
                        var mats = mr != null ? string.Join("|", mr.sharedMaterials.Select(m => m == null ? "NULL" : m.name + "/" + m.shader.name + "/" + (m.GetTexture("_BaseMap") ? m.GetTexture("_BaseMap").name : "notex"))) : "no renderer";
                        line += $"  tris {mf.sharedMesh.triangles.Length / 3} min {V(min)} max {V(max)} mats {mats}";
                    }
                    sb.AppendLine(line);
                }
                var lg = go.GetComponent<LODGroup>();
                if (lg != null)
                {
                    var lods = lg.GetLODs();
                    for (var i = 0; i < lods.Length; i++)
                        sb.AppendLine($"  LOD{i} h {lods[i].screenRelativeTransitionHeight:F3}: " + string.Join(", ", lods[i].renderers.Select(r => r == null ? "NULL" : Path(r.transform, t))));
                }
                foreach (var c in go.GetComponentsInChildren<Collider>(true))
                {
                    var bc = c as BoxCollider;
                    sb.AppendLine(bc != null ? $"  collider Box on {c.name} center {V(bc.center)} size {V(bc.size)}" : $"  collider {c.GetType().Name} on {c.name}");
                }
            }
            Directory.CreateDirectory(System.IO.Path.GetDirectoryName(DumpPath));
            File.WriteAllText(DumpPath, sb.ToString());
            return "dumped " + sb.Length;
        }

        /// <summary>Import report tail (STORE-22 / TECH-05 / TECH-06): triangles counted only on enabled renderers in active
        /// hierarchies (whole parent chain), LOD0 and LOD1 (*_Low1) apart, for the 60 single prefabs, the animated variants, all
        /// shipped item prefabs and each composition; then the collider table of every single prefab (model space, metres).</summary>
        public static string Summary()
        {
            var inv = System.Globalization.CultureInfo.InvariantCulture;
            var dir = CottageGardenDecorPackBuilder.Config.PrefabDir;
            var sb = new StringBuilder();
            var rows = AssetDatabase.FindAssets("t:Prefab", new[] { dir }).Select(AssetDatabase.GUIDToAssetPath).OrderBy(p => p, System.StringComparer.Ordinal)
                .Select(p => (path: p.Substring(dir.Length + 1), go: AssetDatabase.LoadAssetAtPath<GameObject>(p))).ToList();
            (int l0, int l1, int col) Count(GameObject go)
            {
                int l0 = 0, l1 = 0;
                foreach (var r in go.GetComponentsInChildren<MeshRenderer>(true))
                {
                    if (!r.enabled || !Active(r.transform, go.transform)) continue;
                    var mf = r.GetComponent<MeshFilter>(); if (mf == null || mf.sharedMesh == null) continue;
                    var n = mf.sharedMesh.triangles.Length / 3;
                    if (r.name.EndsWith("_Low1")) l1 += n; else l0 += n;
                }
                var col = go.GetComponentsInChildren<Collider>(true).Count(c => c.enabled && Active(c.transform, go.transform));
                return (l0, l1, col);
            }
            var single = rows.Where(r => !r.path.StartsWith("CMP/") && !r.path.StartsWith("Animated/")).Select(r => (r.path, c: Count(r.go))).ToList();
            var animated = rows.Where(r => r.path.StartsWith("Animated/")).Select(r => (r.path, c: Count(r.go))).ToList();
            var cmp = rows.Where(r => r.path.StartsWith("CMP/")).Select(r => (r.path, c: Count(r.go))).ToList();
            var min = single.OrderBy(r => r.c.l0).First(); var max = single.OrderBy(r => r.c.l0).Last();
            sb.AppendLine("--- totals (STORE-22: enabled renderers in active hierarchy only)");
            sb.AppendLine(string.Format(inv, "single prefabs {0}: LOD0 {1} (min {2} {3}, max {4} {5}), LOD1 {6} ({7} LODGroups), colliders {8}, Animator {9}",
                single.Count, single.Sum(r => r.c.l0), min.c.l0, min.path, max.c.l0, max.path, single.Sum(r => r.c.l1),
                rows.Count(r => !r.path.StartsWith("CMP/") && !r.path.StartsWith("Animated/") && r.go.GetComponent<LODGroup>() != null),
                single.Sum(r => r.c.col), rows.Where(r => !r.path.StartsWith("Animated/")).Sum(r => r.go.GetComponentsInChildren<Animator>(true).Length)));
            sb.AppendLine(string.Format(inv, "animated variants {0}: LOD0 {1}, LOD1 {2} ({3})", animated.Count, animated.Sum(r => r.c.l0), animated.Sum(r => r.c.l1),
                string.Join(", ", animated.Select(r => System.IO.Path.GetFileNameWithoutExtension(r.path) + " " + r.c.l0 + "/" + r.c.l1))));
            sb.AppendLine(string.Format(inv, "all item prefabs {0} (single + animated): LOD0 {1}, LOD1 {2}", single.Count + animated.Count,
                single.Sum(r => r.c.l0) + animated.Sum(r => r.c.l0), single.Sum(r => r.c.l1) + animated.Sum(r => r.c.l1)));
            foreach (var r in cmp) sb.AppendLine(string.Format(inv, "{0}: LOD0 {1}, LOD1 {2}, colliders {3}", r.path, r.c.l0, r.c.l1, r.c.col));
            sb.AppendLine("--- colliders (model space, m; Box centre/size; rotated boxes on Col_* children)");
            foreach (var r in rows.Where(r => !r.path.StartsWith("CMP/") && !r.path.StartsWith("Animated/")))
            {
                var cols = r.go.GetComponentsInChildren<Collider>(true);
                var parts = cols.Select(c =>
                {
                    var on = c.transform == r.go.transform ? "" : c.transform.name + ":";
                    switch (c)
                    {
                        case BoxCollider b:
                            var yaw = c.transform.localEulerAngles.y;
                            var at = c.transform == r.go.transform ? b.center : c.transform.localPosition + c.transform.localRotation * b.center;
                            return string.Format(inv, "{0}box c({1:0.###},{2:0.###},{3:0.###}) s({4:0.###},{5:0.###},{6:0.###}){7}", on, at.x, at.y, at.z, b.size.x, b.size.y, b.size.z, yaw > 0.01f ? string.Format(inv, " yaw {0:0.#}", yaw) : "");
                        case CapsuleCollider k: return string.Format(inv, "{0}capsule r {1:0.###} h {2:0.###} cy {3:0.###}", on, k.radius, k.height, k.center.y);
                        default: return on + c.GetType().Name;
                    }
                });
                sb.AppendLine($"{r.path}: {cols.Length}" + (cols.Length > 0 ? " — " + string.Join("; ", parts) : " (none by design)"));
            }
            return sb.ToString();
        }

        private static bool Active(Transform t, Transform root)
        {
            for (; t != null; t = t == root ? null : t.parent) if (!t.gameObject.activeSelf) return false;
            return true;
        }

        private static string V(Vector3 v) => $"({v.x:F3},{v.y:F3},{v.z:F3})".Replace("-0.000", "0.000");
        private static string Path(Transform tr, Transform root) => tr == root ? "" : (tr.parent == root ? tr.name : Path(tr.parent, root) + "/" + tr.name);
    }
}
