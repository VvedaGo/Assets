using System.Collections.Generic;
using UnityEngine;

namespace FarmProcessing.Editor
{
    /// <summary>
    /// Triangle-edge intersection test between two posed meshes, used to check that animated parts do not cut through
    /// the rest of a station. Touching and coplanar faces are ignored (only edges that really cross a triangle count).
    /// Edit mode only: the pack meshes are not Read/Write enabled.
    /// </summary>
    public static class FarmProcessingMeshContacts
    {
        private const float Eps = 1e-4f;

        public struct Tri
        {
            public Vector3 A, B, C, Min, Max;
            public Tri(Vector3 a, Vector3 b, Vector3 c)
            {
                A = a; B = b; C = c;
                Min = Vector3.Min(a, Vector3.Min(b, c));
                Max = Vector3.Max(a, Vector3.Max(b, c));
            }
        }

        public static List<Tri> Triangles(MeshFilter filter, Matrix4x4 toSpace)
        {
            var mesh = filter.sharedMesh;
            var m = toSpace * filter.transform.localToWorldMatrix;
            var v = mesh.vertices;
            var i = mesh.triangles;
            var list = new List<Tri>(i.Length / 3);
            for (var k = 0; k < i.Length; k += 3)
                list.Add(new Tri(m.MultiplyPoint3x4(v[i[k]]), m.MultiplyPoint3x4(v[i[k + 1]]), m.MultiplyPoint3x4(v[i[k + 2]])));
            return list;
        }

        /// <summary>Points where an edge of one set passes through a triangle of the other.</summary>
        public static List<Vector3> Crossings(List<Tri> a, List<Tri> b)
        {
            var hits = new List<Vector3>();
            if (a.Count == 0 || b.Count == 0) return hits;
            var min = a[0].Min; var max = a[0].Max;
            foreach (var t in a) { min = Vector3.Min(min, t.Min); max = Vector3.Max(max, t.Max); }
            var near = b.FindAll(t => Overlap(t.Min, t.Max, min, max));
            foreach (var x in a)
                foreach (var y in near)
                {
                    if (!Overlap(x.Min, x.Max, y.Min, y.Max)) continue;
                    Edges(x, y, hits);
                    Edges(y, x, hits);
                }
            return hits;
        }

        private static bool Overlap(Vector3 amin, Vector3 amax, Vector3 bmin, Vector3 bmax) =>
            amin.x <= bmax.x && amax.x >= bmin.x && amin.y <= bmax.y && amax.y >= bmin.y && amin.z <= bmax.z && amax.z >= bmin.z;

        private static void Edges(Tri e, Tri t, List<Vector3> hits)
        {
            Segment(e.A, e.B, t, hits);
            Segment(e.B, e.C, t, hits);
            Segment(e.C, e.A, t, hits);
        }

        private static void Segment(Vector3 p, Vector3 q, Tri t, List<Vector3> hits)
        {
            var d = q - p;
            var e1 = t.B - t.A;
            var e2 = t.C - t.A;
            var h = Vector3.Cross(d, e2);
            var det = Vector3.Dot(e1, h);
            var scale = d.magnitude * e1.magnitude * e2.magnitude;
            if (Mathf.Abs(det) <= scale * 1e-4f) return;                    // parallel / coplanar: touching, not crossing
            var inv = 1f / det;
            var s = p - t.A;
            var u = inv * Vector3.Dot(s, h);
            if (u < Eps || u > 1 - Eps) return;
            var r = Vector3.Cross(s, e1);
            var v = inv * Vector3.Dot(d, r);
            if (v < Eps || u + v > 1 - Eps) return;
            var w = inv * Vector3.Dot(e2, r);
            var len = d.magnitude;
            if (w * len < 0.0005f || (1 - w) * len < 0.0005f) return;      // an end resting on a face (< 0.5 mm) is contact
            hits.Add(p + d * w);
        }
    }
}
