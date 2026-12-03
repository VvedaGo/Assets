using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEngine;
using static FarmMachinery.Editor.FarmMachineryCatalog;

namespace FarmMachinery.Editor
{
    /// <summary>
    /// Compound colliders instead of one box around a whole machine (REQUIREMENTS STORE-10): the LOD0 mesh is cut into slabs
    /// along Z (drawbar, body, nose...) and every slab gets its own BoxCollider on the root.
    /// </summary>
    public static class FarmMachineryColliders
    {
        // Z of the cuts in root space, from the front; items not listed keep one box.
        private static readonly Dictionary<string, float[]> Cuts = new Dictionary<string, float[]>
        {
            ["TRC-01"] = new[] { 0.32f, -1.21f }, ["TRC-02"] = new[] { 0.36f, -1.45f },
            ["IMP-01"] = new[] { 1.16f }, ["IMP-03"] = new[] { 1.45f, -2.40f }, ["IMP-05"] = new[] { 1.40f },
            ["TRL-01"] = new[] { 1.75f }, ["TRL-02"] = new[] { 2.12f }, ["TRL-03"] = new[] { 1.75f },
        };

        /// <summary>Compound boxes for a freshly built base prefab; items without cuts keep the box of the shared builder.</summary>
        public static void Apply(GameObject prefab)
        {
            var item = Items.FirstOrDefault(i => Prefix + i.Name == prefab.name);
            if (item != null && Cuts.ContainsKey(item.Id)) Apply(prefab, item.Id);
        }

        /// <summary>Fits the boxes of <paramref name="root"/> to its current pose; existing boxes are reused in order.</summary>
        public static int Apply(GameObject root, string id)
        {
            if (!Cuts.TryGetValue(id, out var cuts))
            {
                var whole = Lod0Bounds(root);                       // one box around the posed LOD0 renderers
                var only = root.GetComponent<BoxCollider>();
                only.center = whole.center - root.transform.position;
                only.size = whole.size;
                return 1;
            }
            var slabs = new Bounds?[cuts.Length + 1];
            var toRoot = root.transform.worldToLocalMatrix;
            foreach (var filter in root.GetComponentsInChildren<MeshFilter>(true))
            {
                if (filter.name.EndsWith("_Low1") || !ActiveChain(filter.transform)) continue;
                var matrix = toRoot * filter.transform.localToWorldMatrix;
                var vertices = filter.sharedMesh.vertices.Select(v => matrix.MultiplyPoint3x4(v)).ToArray();
                var triangles = filter.sharedMesh.triangles;
                for (var t = 0; t < triangles.Length; t += 3)
                    for (var e = 0; e < 3; e++)
                        Add(slabs, cuts, vertices[triangles[t + e]], vertices[triangles[t + (e + 1) % 3]]);
            }
            var boxes = root.GetComponents<BoxCollider>().ToList();
            var used = 0;
            foreach (var slab in slabs.Where(s => s.HasValue && s.Value.size.z > 0.02f))
            {
                var box = used < boxes.Count ? boxes[used] : root.AddComponent<BoxCollider>();
                box.center = slab.Value.center;
                box.size = slab.Value.size;
                box.enabled = true;
                used++;
            }
            for (var i = used; i < boxes.Count; i++) boxes[i].enabled = false;
            return used;
        }

        /// <summary>Adds the piece of the edge a-b that lies in each slab (clipped at the cuts).</summary>
        private static void Add(Bounds?[] slabs, float[] cuts, Vector3 a, Vector3 b)
        {
            for (var i = 0; i < slabs.Length; i++)
            {
                var top = i == 0 ? float.MaxValue : cuts[i - 1];
                var bottom = i == cuts.Length ? float.MinValue : cuts[i];
                float from = 0f, to = 1f;
                if (Mathf.Abs(b.z - a.z) < 1e-6f)
                {
                    if (a.z > top || a.z < bottom) continue;
                }
                else
                {
                    var atTop = (top - a.z) / (b.z - a.z);
                    var atBottom = (bottom - a.z) / (b.z - a.z);
                    from = Mathf.Max(0f, Mathf.Min(atTop, atBottom));
                    to = Mathf.Min(1f, Mathf.Max(atTop, atBottom));
                    if (from > to) continue;
                }
                Grow(ref slabs[i], Vector3.Lerp(a, b, from));
                Grow(ref slabs[i], Vector3.Lerp(a, b, to));
            }
        }

        private static void Grow(ref Bounds? bounds, Vector3 point)
        {
            if (!bounds.HasValue) bounds = new Bounds(point, Vector3.zero);
            else
            {
                var b = bounds.Value;
                b.Encapsulate(point);
                bounds = b;
            }
        }

        /// <summary>All enabled boxes of a prefab joined, in root space.</summary>
        public static Bounds Union(GameObject root)
        {
            var boxes = root.GetComponents<BoxCollider>().Where(b => b.enabled).ToArray();
            var union = new Bounds(boxes[0].center, boxes[0].size);
            foreach (var box in boxes.Skip(1)) union.Encapsulate(new Bounds(box.center, box.size));
            return union;
        }
    }
}
