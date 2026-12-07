using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace CottageGardenDecor.Editor
{
    /// <summary>
    /// Collider sets of the Cottage Garden Decor prefabs (STORE-03 / STORE-10 / TECH-05; owner decision 2026-12-04: colliders yes).
    /// Added by <see cref="CottageGardenDecorPrefabBuilder"/> before the first save. Numbers are model space (metres, y up, root at
    /// the base centre) measured from the mesh parts of the FBX (2026-12-04); a moving part gets its colliders on its own pivot child
    /// (gate leaf, swing seat, hanging basket), so they follow the animated variants. Rules:
    ///   arches/arbour/gazebo: posts or side frames + top beam, the walk-through opening stays clear;
    ///   pergolas: posts + one beam/rafter layer; modules: boxes along the length; beds: kerb boxes only (the soil and plants are
    ///   not walkable, a character is stopped by the kerb); fountains: basin/bowls as hexagonal prisms (3 boxes) + pedestal;
    ///   furniture: seat/back boxes; small ornaments: one box; plants none, topiaries one thin capsule on the stem/core;
    ///   garlands, ivy, wisteria and pond water none. Rotated boxes live on child objects "Col_&lt;label&gt;".
    /// The gate is measured in its closed pose (as modelled).
    /// </summary>
    public static class CottageGardenDecorColliders
    {
        private const float Tan30 = 0.57735f;

        /// <summary>Model name without the "FMS_Garden_" prefix → collider set. An empty set = no collider by design.</summary>
        private static readonly Dictionary<string, Action<Set>> Sets = new Dictionary<string, Action<Set>>
        {
            // ---------------- FLB: kerbs only ----------------
            { "Bed_Straight", BedStraight }, { "Bed_Straight_Planted", BedStraight },
            { "Bed_Corner", BedCorner }, { "Bed_Corner_Planted", BedCorner },
            { "Bed_Round", s => s.Ring("Kerb", 8, 0.88f, 1.00f, 0, 0.25f, 0, 360) },
            { "Bed_Round_Planted", s => s.Ring("Kerb", 8, 0.88f, 1.00f, 0, 0.25f, 0, 360) },

            // ---------------- FUR ----------------
            { "Swing", s =>
                {
                    s.Box(1.03f, 0, -0.75f, 1.17f, 2.16f, 0.75f);           // end frame A
                    s.Box(-1.17f, 0, -0.75f, -1.03f, 2.16f, 0.75f);         // end frame B
                    s.Box(-1.24f, 1.98f, -0.075f, 1.24f, 2.10f, 0.075f);    // top beam
                    s.Box(-0.81f, 0.34f, -0.30f, 0.81f, 0.55f, 0.255f, "Seat");     // seat, on the swinging pivot
                    s.Box(-0.81f, 0.55f, -0.351f, 0.81f, 1.045f, -0.17f, "Seat");   // backrest
                } },
            { "Hammock", s =>
                {
                    s.Box(1.37f, 0, -0.45f, 1.53f, 1.10f, 0.45f);
                    s.Box(-1.53f, 0, -0.45f, -1.37f, 1.10f, 0.45f);
                    s.Box(-1.16f, 0.59f, -0.45f, 1.16f, 0.84f, 0.45f);      // bed
                    s.Box(-1.37f, 0.13f, -0.06f, 1.37f, 0.59f, 0.06f);      // bottom rail
                } },
            { "Bistro_Table", BistroTable }, { "Bistro_Table_White", BistroTable },
            { "Bistro_Chair", BistroChair }, { "Bistro_Chair_White", BistroChair },
            { "Deck_Chair", DeckChair }, { "Deck_Chair_Blue", DeckChair },

            // ---------------- MOD ----------------
            { "Lattice_Panel", s => s.Box(-0.94f, 0.05f, -0.03f, 0.94f, 1.80f, 0.03f) },
            { "Lattice_Post", s => s.Box(-0.08f, 0, -0.08f, 0.08f, 1.95f, 0.08f) },
            { "Wall_Stone", s => { s.Box(-1, 0, -0.19f, 1, 0.54f, 0.19f); s.Box(-1, 0.54f, -0.22f, 1, 0.60f, 0.22f); } },
            { "Wall_Pillar", s => { s.Box(-0.25f, 0, -0.25f, 0.25f, 0.80f, 0.25f); s.Box(-0.12f, 0.80f, -0.125f, 0.12f, 1.05f, 0.125f); } },
            { "Edging_Brick", s => s.Box(-0.5f, 0, -0.05f, 0.5f, 0.15f, 0.05f) },
            { "Edging_Brick_Curve", s => s.Ring("Curve", 3, 0.95f, 1.05f, 0, 0.15f, 0, 90) },
            { "Pond_Edge", s => s.Box(-0.5f, 0, -0.37f, 0.5f, 0.45f, 0) },
            { "Pond_Edge_Corner", s => s.Box(-0.37f, 0, -0.37f, 0, 0.53f, 0) },
            { "Pond_Water", s => { } },

            // ---------------- ORN: one box (+ the hanging part on its pivot) ----------------
            { "Gnome", Gnome }, { "Gnome_Blue", Gnome },
            { "Insect_Hotel", s => s.Box(-0.30f, 0, -0.188f, 0.30f, 0.865f, 0.188f) },
            { "Sundial", s => s.Box(-0.225f, 0, -0.225f, 0.225f, 0.955f, 0.225f) },
            { "Urn", Urn }, { "Urn_Planted", Urn },
            { "Shepherd_Hook", s => { HookPole(s); s.Box(-0.433f, 1.03f, -0.137f, -0.159f, 1.30f, 0.145f, "Hanging"); } },
            { "Shepherd_Hook_Feeder", s => { HookPole(s); s.Box(-0.448f, 0.935f, -0.152f, -0.144f, 1.227f, 0.152f, "Hanging"); } },

            // ---------------- PLT: none ----------------
            { "Hollyhock", s => { } }, { "Hollyhock_White", s => { } }, { "Ivy_Patch", s => { } },
            { "Rose_Bush", s => { } }, { "Rose_Bush_Pink", s => { } }, { "Rose_Bush_White", s => { } },
            { "Rose_Climbing_Side", s => { } }, { "Rose_Climbing_Side_Pink", s => { } },
            { "Rose_Climbing_Top", s => { } }, { "Rose_Climbing_Top_Pink", s => { } }, { "Wisteria_Drape", s => { } },

            // ---------------- STR ----------------
            { "Arch_Wood", ArchWood }, { "Arch_Wood_White", ArchWood },
            { "Arch_Wood_Gate", s => { ArchWood(s); s.Box(-0.54f, 0.05f, -0.056f, 0.59f, 1.60f, 0.006f, "Gate_Leaf"); } },
            { "Arch_Iron", s =>
                {
                    s.Box(0.60f, 0, -0.232f, 0.75f, 1.87f, 0.232f);         // side hoops, opening 1.20 wide
                    s.Box(-0.75f, 0, -0.232f, -0.60f, 1.87f, 0.232f);
                    s.Box(0.42f, 1.87f, -0.22f, 0.64f, 2.25f, 0.22f);       // shoulders of the arc
                    s.Box(-0.64f, 1.87f, -0.22f, -0.42f, 2.25f, 0.22f);
                    s.Box(-0.64f, 2.25f, -0.22f, 0.64f, 2.50f, 0.22f);      // crown, clear height 2.25
                } },
            { "Arbor_Bench", s =>
                {
                    s.Box(0.78f, 0, -0.40f, 0.90f, 1.97f, 0.40f);           // side frames + lattices
                    s.Box(-0.90f, 0, -0.40f, -0.78f, 1.97f, 0.40f);
                    s.Box(-0.78f, 0.44f, -0.365f, 0.78f, 1.94f, -0.315f);   // back lattice
                    s.Box(-0.79f, 0, -0.32f, 0.79f, 0.45f, 0.30f);          // seat
                    s.Box(-0.90f, 1.95f, -0.40f, 0.90f, 2.30f, 0.40f);      // top beams
                } },
            { "Gazebo", Gazebo },
            { "Obelisk", Obelisk }, { "Obelisk_White", Obelisk },
            { "Pergola", s =>
                {
                    foreach (var x in new[] { -1.5f, 1.5f })
                        foreach (var z in new[] { -1.5f, 1.5f })
                            s.Box(x - 0.09f, 0, z - 0.09f, x + 0.09f, 2.245f, z + 0.09f);
                    s.Box(-1.75f, 2.24f, -1.75f, 1.75f, 2.62f, 1.75f);      // beams + rafters
                } },
            { "Pergola_Bay", s =>
                {
                    s.Box(2.91f, 0, 1.41f, 3.09f, 2.245f, 1.59f);
                    s.Box(2.91f, 0, -1.59f, 3.09f, 2.245f, -1.41f);
                    s.Box(0.25f, 2.24f, -1.75f, 3.25f, 2.62f, 1.75f);
                } },

            // ---------------- TOP: thin capsule on the stem / core ----------------
            { "Topiary_Standard", s => s.Capsule(0, 1.10f, 0.05f) }, { "Topiary_Standard_Rose", s => s.Capsule(0, 1.10f, 0.05f) },
            { "Topiary_Cone", s => s.Capsule(0, 1.40f, 0.08f) }, { "Topiary_Spiral", s => s.Capsule(0, 1.40f, 0.08f) },
            { "Topiary_Tiered", s => s.Capsule(0, 1.40f, 0.08f) },

            // ---------------- WTR ----------------
            { "Fountain_Tiered", s =>
                {
                    s.Hex("Basin", 0, 0.34f, 1.13f);
                    s.Box(-0.265f, 0.34f, -0.265f, 0.265f, 0.91f, 0.265f);  // lower pedestal
                    s.Hex("LowerBowl", 0.87f, 1.37f, 0.70f);
                    s.Box(-0.165f, 1.37f, -0.165f, 0.165f, 1.75f, 0.165f);  // upper stem
                    s.Hex("UpperBowl", 1.72f, 2.03f, 0.40f);
                    s.Box(-0.175f, 2.03f, -0.175f, 0.175f, 2.42f, 0.175f);  // finial
                } },
            { "Birdbath", s => { s.Box(-0.17f, 0, -0.17f, 0.17f, 0.55f, 0.17f); s.Box(-0.30f, 0.55f, -0.30f, 0.30f, 0.70f, 0.30f); } },
            { "Fountain_Wall", s => { s.Box(-0.40f, 0, 0, 0.40f, 1.30f, 0.20f); s.Box(-0.45f, 0, 0.20f, 0.45f, 0.44f, 0.59f); } },
        };

        private static void BedStraight(Set s)
        {
            s.Box(-1, 0, -0.50f, 1, 0.25f, -0.38f);
            s.Box(-1, 0, 0.38f, 1, 0.25f, 0.50f);
            s.Box(-1, 0, -0.38f, -0.88f, 0.25f, 0.38f);
            s.Box(0.88f, 0, -0.38f, 1, 0.25f, 0.38f);
        }

        /// <summary>L-shaped bed: x -1..0 full depth, x 0..1 only z -1..0 (the missing quadrant is x&gt;0, z&gt;0).</summary>
        private static void BedCorner(Set s)
        {
            s.Box(-1, 0, -1, 1, 0.25f, -0.88f);           // back
            s.Box(-1, 0, -0.88f, -0.88f, 0.25f, 1);       // right
            s.Box(-0.88f, 0, 0.88f, 0, 0.25f, 1);         // front
            s.Box(-0.12f, 0, -0.12f, 0, 0.25f, 0.88f);    // inner, along z
            s.Box(0, 0, -0.12f, 1, 0.25f, 0);             // inner, along x
            s.Box(0.88f, 0, -0.88f, 1, 0.25f, -0.12f);    // left
        }

        private static void BistroTable(Set s) { s.Box(-0.35f, 0.66f, -0.35f, 0.35f, 0.75f, 0.35f); s.Box(-0.25f, 0, -0.25f, 0.25f, 0.66f, 0.25f); }
        private static void BistroChair(Set s) { s.Box(-0.205f, 0, -0.225f, 0.205f, 0.45f, 0.225f); s.Box(-0.20f, 0.45f, -0.225f, 0.20f, 0.85f, -0.074f); }
        private static void DeckChair(Set s) { s.Box(-0.34f, 0, -0.53f, 0.34f, 0.58f, 0.53f); s.Box(-0.34f, 0.58f, -0.53f, 0.34f, 0.903f, -0.25f); }
        private static void Gnome(Set s) => s.Box(-0.121f, 0, -0.088f, 0.121f, 0.45f, 0.138f);
        private static void Urn(Set s) => s.Box(-0.30f, 0, -0.30f, 0.30f, 1.20f, 0.30f);
        private static void HookPole(Set s) => s.Box(-0.027f, 0, -0.027f, 0.027f, 1.70f, 0.027f);
        private static void Obelisk(Set s) { s.Box(-0.30f, 0, -0.30f, 0.30f, 0.90f, 0.30f); s.Box(-0.20f, 0.90f, -0.20f, 0.20f, 1.90f, 0.20f); }

        /// <summary>Wooden arch (and the gate / white variants): two side frames (posts + lattice) and the top beam layer;
        /// opening x ±0.60 (1.20 wide), clear height 2.10.</summary>
        private static void ArchWood(Set s)
        {
            s.Box(0.60f, 0, -0.30f, 0.72f, 2.16f, 0.30f);
            s.Box(-0.72f, 0, -0.30f, -0.60f, 2.16f, 0.30f);
            s.Box(-0.80f, 2.10f, -0.335f, 0.80f, 2.40f, 0.335f);
        }

        /// <summary>Hexagonal gazebo (flats at ±x, apothem 1.342, posts at the corners, entrance + steps at -x): deck, steps,
        /// 6 post shafts, 5 railings (entrance side open, 1.27 × 2.10 between the shafts), 3 benches, stepped roof.</summary>
        private static void Gazebo(Set s)
        {
            s.Hex("Deck", 0, 0.36f, 1.342f);
            s.Box(-2.002f, 0, -0.70f, -1.297f, 0.12f, 0.70f);   // lower step
            s.Box(-1.672f, 0, -0.70f, -1.297f, 0.24f, 0.70f);   // upper step
            var posts = new[] { new Vector2(0, -1.45f), new Vector2(1.256f, -0.725f), new Vector2(1.256f, 0.725f), new Vector2(0, 1.45f),
                                new Vector2(-1.256f, 0.725f), new Vector2(-1.256f, -0.725f) };
            foreach (var p in posts) s.Box(p.x - 0.09f, 0.34f, p.y - 0.09f, p.x + 0.09f, 2.47f, p.y + 0.09f);
            for (var i = 0; i < 6; i++)                          // side 4 (posts 4→5, x = -1.256) is the entrance
                if (i != 4) s.Along("Railing" + i, posts[i], posts[(i + 1) % 6], 0.36f, 1.26f, 0.10f);
            s.Box(0.79f, 0.36f, -0.567f, 1.19f, 0.81f, 0.567f);  // bench along +x
            s.Oriented("Bench_S", new Vector2(0.595f, -0.915f), posts[0] - posts[1], 0.36f, 0.81f, 0.40f, 0.90f);
            s.Oriented("Bench_N", new Vector2(0.595f, 0.915f), posts[3] - posts[2], 0.36f, 0.81f, 0.40f, 0.90f);
            s.Hex("Roof0", 2.46f, 2.74f, 1.35f);
            s.Hex("Roof1", 2.74f, 3.06f, 0.90f);
            s.Hex("Roof2", 3.06f, 3.41f, 0.45f);
        }

        /// <summary>Adds the collider set of a model instance (root at the origin, identity). Returns the collider count;
        /// <paramref name="issue"/> is set when the model has no entry in the table.</summary>
        public static int Apply(GameObject root, out string issue)
        {
            issue = null;
            var name = root.name.StartsWith(CottageGardenDecorPackBuilder.Config.Prefix) ? root.name.Substring(CottageGardenDecorPackBuilder.Config.Prefix.Length) : root.name;
            if (!Sets.TryGetValue(name, out var set)) { issue = "no collider set"; return 0; }
            var s = new Set(root);
            set(s);
            return root.GetComponentsInChildren<Collider>(true).Length;
        }

        /// <summary>Collider table for the import report: name → "n colliders (boxes / capsules)".</summary>
        public static IEnumerable<string> Names => Sets.Keys;

        public sealed class Set
        {
            private readonly GameObject root;
            public Set(GameObject root) { this.root = root; }

            private Transform Owner(string part)
            {
                if (part == null) return root.transform;
                var t = root.GetComponentsInChildren<Transform>(true).FirstOrDefault(x => x.name == part)
                        ?? throw new InvalidOperationException($"{root.name}: collider part '{part}' not found");
                if (Quaternion.Angle(t.rotation, Quaternion.identity) > 0.01f || (t.lossyScale - Vector3.one).sqrMagnitude > 1e-6f)
                    throw new InvalidOperationException($"{root.name}: part '{part}' must be unrotated and unscaled");
                return t;
            }

            /// <summary>Axis-aligned box from model-space min/max, on the root or on a moving part.</summary>
            public void Box(float x0, float y0, float z0, float x1, float y1, float z1, string part = null)
            {
                var owner = Owner(part);
                var c = owner.InverseTransformPoint(root.transform.TransformPoint(new Vector3((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)));
                var box = owner.gameObject.AddComponent<BoxCollider>();
                box.center = Round(c);
                box.size = Round(new Vector3(x1 - x0, y1 - y0, z1 - z0));
            }

            /// <summary>Box on a child "Col_&lt;label&gt;" at (x, z) turned so its local z runs along <paramref name="dir"/>:
            /// width across, length along.</summary>
            public void Oriented(string label, Vector2 center, Vector2 dir, float y0, float y1, float width, float length)
            {
                var go = new GameObject("Col_" + label);
                go.transform.SetParent(root.transform, false);
                go.transform.localPosition = Round(new Vector3(center.x, 0, center.y));
                go.transform.localRotation = Quaternion.Euler(0, Mathf.Round(Mathf.Atan2(dir.x, dir.y) * Mathf.Rad2Deg * 100) / 100, 0);
                var box = go.AddComponent<BoxCollider>();
                box.center = Round(new Vector3(0, (y0 + y1) / 2, 0));
                box.size = Round(new Vector3(width, y1 - y0, length));
            }

            /// <summary>Wall-like box between two points (e.g. a railing between two posts).</summary>
            public void Along(string label, Vector2 a, Vector2 b, float y0, float y1, float thickness) =>
                Oriented(label, (a + b) / 2, b - a, y0, y1, thickness, (b - a).magnitude);

            /// <summary>Hexagonal prism (flats at ±x) as 3 boxes at 0/60/120°: a cylinder-ish basin, bowl, deck or roof tier.</summary>
            public void Hex(string label, float y0, float y1, float apothem)
            {
                foreach (var yaw in new[] { 0, 60, 120 })
                {
                    var go = new GameObject($"Col_{label}_{yaw}");
                    go.transform.SetParent(root.transform, false);
                    go.transform.localRotation = Quaternion.Euler(0, yaw, 0);
                    var box = go.AddComponent<BoxCollider>();
                    box.center = Round(new Vector3(0, (y0 + y1) / 2, 0));
                    box.size = Round(new Vector3(2 * apothem, y1 - y0, 2 * apothem * Tan30));
                }
            }

            /// <summary>Ring (kerb, curved edging) as n straight segments between angles a0..a1 (degrees from +x towards +z).</summary>
            public void Ring(string label, int n, float rIn, float rOut, float y0, float y1, float a0, float a1)
            {
                var step = (a1 - a0) / n;
                var rMid = (rIn + rOut) / 2;
                var length = 2 * rOut * Mathf.Tan(step * 0.5f * Mathf.Deg2Rad);
                for (var i = 0; i < n; i++)
                {
                    var a = (a0 + (i + 0.5f) * step) * Mathf.Deg2Rad;
                    var center = new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * rMid;
                    Oriented($"{label}{i}", center, new Vector2(-Mathf.Sin(a), Mathf.Cos(a)), y0, y1, rOut - rIn, length);
                }
            }

            /// <summary>Vertical capsule on the stem / core (topiary).</summary>
            public void Capsule(float y0, float y1, float radius)
            {
                var cap = root.AddComponent<CapsuleCollider>();
                cap.direction = 1;
                cap.radius = radius;
                cap.height = y1 - y0;
                cap.center = new Vector3(0, (y0 + y1) / 2, 0);
            }

            private static Vector3 Round(Vector3 v) => new Vector3(R(v.x), R(v.y), R(v.z));
            private static float R(float f) => Mathf.Round(f * 10000f) / 10000f;
        }
    }
}
