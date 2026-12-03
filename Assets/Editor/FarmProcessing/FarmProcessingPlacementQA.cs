using System.Collections.Generic;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Contacts = FarmProcessing.Editor.FarmProcessingMeshContacts;

namespace FarmProcessing.Editor
{
    /// <summary>
    /// Layout check of a built scene: which items cut into each other, and which items neither rest on something below
    /// them nor touch another item (floating). Modular architecture is expected to join, so MOD x MOD is not listed.
    /// </summary>
    public static class FarmProcessingPlacementQA
    {
        private const float Gap = 0.012f;

        private sealed class Item
        {
            public string Name; public bool Module; public List<Contacts.Tri> Tris; public Vector3[] Points; public Bounds Box;
        }

        public static string Check(string sceneName)
        {
            EditorSceneManager.OpenScene(FarmProcessingSceneBuilder.ScenePath(sceneName));
            var items = Object.FindObjectsByType<MeshFilter>(FindObjectsSortMode.None)
                .Where(f => !f.name.EndsWith("_Low1") && f.name != "Backdrop_Ground")
                .GroupBy(f => PrefabUtility.GetNearestPrefabInstanceRoot(f.gameObject))
                .Select(g =>
                {
                    var tris = g.SelectMany(f => Contacts.Triangles(f, Matrix4x4.identity)).ToList();
                    var points = tris.SelectMany(t => new[] { t.A, t.B, t.C }).Distinct().ToArray();
                    var box = new Bounds(points[0], Vector3.zero);
                    foreach (var p in points) box.Encapsulate(p);
                    var at = g.Key.transform.position;
                    return new Item { Name = $"{g.Key.name.Replace(FarmProcessingPackBuilder.Config.Prefix, "")}@({at.x:F2},{at.y:F2},{at.z:F2})",
                                      Module = g.Key.name.Contains("_MOD_"), Tris = tris, Points = points, Box = box };
                })
                .OrderBy(i => i.Name).ToList();

            var report = new StringBuilder().AppendLine($"== {sceneName}: {items.Count} items");
            var overlaps = 0;
            for (var i = 0; i < items.Count; i++)
                for (var j = i + 1; j < items.Count; j++)
                {
                    var a = items[i]; var b = items[j];
                    if (a.Module && b.Module || !a.Box.Intersects(b.Box)) continue;
                    var hits = Contacts.Crossings(a.Tris, b.Tris);
                    if (hits.Count == 0) continue;
                    var box = new Bounds(hits[0], Vector3.zero);
                    foreach (var h in hits) box.Encapsulate(h);
                    overlaps++;
                    report.AppendLine($"  cut: {a.Name} x {b.Name}: {hits.Count} crossings, region {box.size.x * 1000:F0} x {box.size.y * 1000:F0} x {box.size.z * 1000:F0} mm" +
                                      $" at x {box.min.x:F3}..{box.max.x:F3} y {box.min.y:F3}..{box.max.y:F3} z {box.min.z:F3}..{box.max.z:F3}");
                }

            var floating = 0; var carried = 0;
            foreach (var item in items)
            {
                var low = item.Points.Where(p => p.y < item.Box.min.y + 0.004f).ToArray();
                var below = low.Min(p => Below(p, item, items));
                if (below <= Gap) continue;
                var near = float.MaxValue; var who = "";
                var reach = item.Box; reach.Expand(0.1f);
                foreach (var other in items.Where(o => o != item && reach.Intersects(o.Box)))
                {
                    var d = Contacts.Crossings(item.Tris, other.Tris).Count > 0 ? 0f
                        : Mathf.Min(Distance(item.Points, other.Tris, reach), Distance(other.Points, item.Tris, reach));
                    if (d < near) { near = d; who = other.Name; }
                }
                if (near <= Gap) { carried++; report.AppendLine($"  carried: {item.Name} (nothing within {Gap * 1000:F0} mm below) held by {who}, {near * 1000:F0} mm"); }
                else { floating++; report.AppendLine($"  FLOATING: {item.Name}: {below * 1000:F0} mm above what is below, nearest neighbour {(who == "" ? "none" : who + " " + (near * 1000).ToString("F0") + " mm")}"); }
            }
            report.AppendLine($"  total: {overlaps} cutting pairs, {carried} items held from the side or above, {floating} floating");
            return report.ToString();
        }

        /// <summary>Distance from a bottom point to the first surface under it (items, else the backdrop floor y = 0).</summary>
        private static float Below(Vector3 p, Item self, List<Item> items)
        {
            var best = Mathf.Abs(p.y);
            var from = p + Vector3.up * 0.006f;                  // tolerate parts seated a few mm into their support
            foreach (var other in items)
            {
                if (other == self || other.Box.min.x > p.x || other.Box.max.x < p.x || other.Box.min.z > p.z || other.Box.max.z < p.z || other.Box.min.y > from.y) continue;
                foreach (var t in other.Tris)
                {
                    if (t.Min.x > p.x || t.Max.x < p.x || t.Min.z > p.z || t.Max.z < p.z || t.Min.y > from.y) continue;
                    var e1 = t.B - t.A; var e2 = t.C - t.A;
                    var h = Vector3.Cross(Vector3.down, e2);
                    var det = Vector3.Dot(e1, h);
                    if (Mathf.Abs(det) < 1e-12f) continue;
                    var s = from - t.A;
                    var u = Vector3.Dot(s, h) / det;
                    if (u < -1e-4f || u > 1.0001f) continue;
                    var q = Vector3.Cross(s, e1);
                    var v = Vector3.Dot(Vector3.down, q) / det;
                    if (v < -1e-4f || u + v > 1.0001f) continue;
                    var along = Vector3.Dot(e2, q) / det;
                    if (along >= 0) best = Mathf.Min(best, Mathf.Max(0, along - 0.006f));
                }
            }
            return best;
        }

        private static float Distance(Vector3[] points, List<Contacts.Tri> tris, Bounds reach)
        {
            var near = tris.Where(t => reach.min.x <= t.Max.x && reach.max.x >= t.Min.x && reach.min.y <= t.Max.y &&
                                       reach.max.y >= t.Min.y && reach.min.z <= t.Max.z && reach.max.z >= t.Min.z).ToList();
            var best = float.MaxValue;
            foreach (var p in points)
            {
                if (!reach.Contains(p)) continue;
                foreach (var t in near)
                {
                    var m = Mathf.Min(best, 0.1f);
                    if (p.x < t.Min.x - m || p.x > t.Max.x + m || p.y < t.Min.y - m || p.y > t.Max.y + m || p.z < t.Min.z - m || p.z > t.Max.z + m) continue;
                    best = Mathf.Min(best, Vector3.Distance(p, Closest(p, t.A, t.B, t.C)));
                }
            }
            return best;
        }

        /// <summary>Closest point of triangle abc to p (Ericson, Real-Time Collision Detection 5.1.5).</summary>
        private static Vector3 Closest(Vector3 p, Vector3 a, Vector3 b, Vector3 c)
        {
            var ab = b - a; var ac = c - a; var ap = p - a;
            float d1 = Vector3.Dot(ab, ap), d2 = Vector3.Dot(ac, ap);
            if (d1 <= 0 && d2 <= 0) return a;
            var bp = p - b; float d3 = Vector3.Dot(ab, bp), d4 = Vector3.Dot(ac, bp);
            if (d3 >= 0 && d4 <= d3) return b;
            var vc = d1 * d4 - d3 * d2;
            if (vc <= 0 && d1 >= 0 && d3 <= 0) return a + ab * (d1 / (d1 - d3));
            var cp = p - c; float d5 = Vector3.Dot(ab, cp), d6 = Vector3.Dot(ac, cp);
            if (d6 >= 0 && d5 <= d6) return c;
            var vb = d5 * d2 - d1 * d6;
            if (vb <= 0 && d2 >= 0 && d6 <= 0) return a + ac * (d2 / (d2 - d6));
            var va = d3 * d6 - d5 * d4;
            if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) return b + (c - b) * ((d4 - d3) / (d4 - d3 + (d5 - d6)));
            var denom = 1f / (va + vb + vc);
            return a + ab * (vb * denom) + ac * (vc * denom);
        }
    }
}
