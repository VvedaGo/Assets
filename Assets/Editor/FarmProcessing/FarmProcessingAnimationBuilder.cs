using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using PackTools.Editor;
using UnityEditor;
using UnityEngine;
using Key = PackTools.Editor.PackAnimation.Key;

namespace FarmProcessing.Editor
{
    /// <summary>
    /// Builds the ready-made mechanism animations of the stations: clips and controllers in Art/Animations and prefab
    /// variants with an Animator in Art/Prefabs/Animated. The base prefabs are not touched and the pack gets no scripts.
    /// Rest transforms and pivots are read from the base prefabs, so a re-exported model only needs a rebuild.
    /// Idempotent: clips, controllers and variants keep their GUIDs. To add a station, add an entry to Stations().
    /// Each state of a controller is started with Animator.Play("State name"); the default state plays on its own.
    /// </summary>
    public static class FarmProcessingAnimationBuilder
    {
        public const string Variant = "Animated";
        private const int X = 0, Y = 1, Z = 2;

        private static PackConfig C => FarmProcessingPackBuilder.Config;
        public static string AnimationDir => C.Root + "/Art/Animations";

        public sealed class ClipSpec
        {
            public string State; public float Length; public bool Loop; public string Parts;
            public Action<AnimationClip, Rig> Author;
        }

        public sealed class Station
        {
            public string Id;                      // catalogue ID, e.g. STA-06
            public ClipSpec[] Clips;               // the first one is the default state
            public string AssetName => C.Prefix + Id.Replace('-', '_');
            public string BasePath => C.PrefabPath(Id);
            public string VariantPath => C.PrefabPath(Id + "@" + Variant);
            public string ClipPath(ClipSpec c) => $"{AnimationDir}/{AssetName}_{c.State}.anim";
            public string ControllerPath => $"{AnimationDir}/{AssetName}_{Variant}.controller";
        }

        /// <summary>Access to the parts of the base prefab: "UpperStone" -> child FMS_Workshop_STA_06_UpperStone.</summary>
        public sealed class Rig
        {
            private readonly Station station; private readonly Transform root;
            public Rig(Station s, GameObject prefab) { station = s; root = prefab.transform; }
            public string Path(string part) => station.AssetName + "_" + part;
            public Transform Part(string part)
            {
                var t = root.Find(Path(part));
                if (t == null) throw new InvalidOperationException($"{station.Id}: no part '{Path(part)}' in {station.BasePath}");
                return t;
            }
            public Vector3 Position(string part) => Part(part).localPosition;
            public Vector3 Angles(string part) => Part(part).localEulerAngles;
        }

        private static Key K(float t, float v) => new Key(t, v);

        private static void Spin(AnimationClip clip, Rig rig, string part, int axis, float degrees, float length) =>
            PackAnimation.Euler(clip, rig.Path(part), rig.Angles(part), axis, PackAnimation.Linear(K(0, 0), K(length, degrees)));

        private static void Turn(AnimationClip clip, Rig rig, string part, int axis, params Key[] keys) =>
            PackAnimation.Euler(clip, rig.Path(part), rig.Angles(part), axis, PackAnimation.Eased(keys));

        private static void Slide(AnimationClip clip, Rig rig, string part, int axis, params Key[] keys) =>
            PackAnimation.Slide(clip, rig.Path(part), rig.Position(part), axis, PackAnimation.Eased(keys));

        private static ClipSpec Loop(string state, float length, string parts, Action<AnimationClip, Rig> author) =>
            new ClipSpec { State = state, Length = length, Loop = true, Parts = parts, Author = author };

        private static ClipSpec Once(string state, float length, string parts, Action<AnimationClip, Rig> author) =>
            new ClipSpec { State = state, Length = length, Loop = false, Parts = parts, Author = author };

        public static Station[] Stations() => new[]
        {
            new Station { Id = "STA-01", Clips = new[] { Loop("Stir", 2.4f, "Paddle", (c, r) => Stir(c, r, 2.4f, 0.820f, 8f, 8f)) } },

            new Station { Id = "STA-02", Clips = new[] { Loop("Press", 8f, "Lever, Weight, Plate, Cheese (scale), Whey (on/off)", LeverPress) } },

            new Station { Id = "STA-03", Clips = new[] { Loop("Churn", 1.4f, "Dasher", (c, r) =>
            {
                // stroke: the dasher cross stays 5 mm above the bottom board and well inside the barrel
                var p = r.Position("Dasher");
                var path = r.Path("Dasher");
                PackAnimation.Slide(c, path, p, Y, PackAnimation.Eased(K(0, -0.035f), K(0.8f, 0.18f), K(1.4f, -0.035f)));
                PackAnimation.Euler(c, path, r.Angles("Dasher"), Y, PackAnimation.Eased(K(0, 0), K(0.35f, 14), K(1.05f, -14), K(1.4f, 0)));
            }) } },

            new Station { Id = "STA-04", Clips = new[] { Loop("Crush", 2f, "Crank, Roller_A, Roller_B", (c, r) =>
            {
                Spin(c, r, "Crank", X, 360, 2f);          // crank and upper roller share the axle
                Spin(c, r, "Roller_A", X, 360, 2f);
                Spin(c, r, "Roller_B", X, -360, 2f);      // the lower roller counter-rotates
            }) } },

            new Station { Id = "STA-05", Clips = new[] { Loop("Press", 7f, "Screw, Plate, Mash (scale), Juice (on/off)", BasketPress) } },

            new Station { Id = "STA-06", Clips = new[] { Loop("Grind", 3f, "UpperStone (with hopper and Crank)", (c, r) =>
                Spin(c, r, "UpperStone", Y, -360, 3f)) } },

            new Station { Id = "STA-07", Clips = new[] { Loop("Stir", 2f, "Paddle", (c, r) => Stir(c, r, 2f, 0.725f, 12f, 15f)) } },

            new Station { Id = "STA-08", Clips = new[] { Loop("Trays", 6f, "Tray_1, Tray_2, Tray_3", (c, r) =>
            {
                const float Out = 0.26f;                  // the trays stay on their side rails
                for (var i = 0; i < 3; i++)
                {
                    var start = 0.3f + i * 1.5f;
                    Slide(c, r, "Tray_" + (3 - i), Z, K(0, 0), K(start, 0), K(start + 0.7f, Out), K(start + 1.7f, Out),
                          K(start + 2.4f, 0), K(6f, 0));
                }
            }) } },

            new Station { Id = "STA-09", Clips = new[]
            {
                Loop("DoorCycle", 4.5f, "Door", (c, r) => Turn(c, r, "Door", Y, K(0, 0), K(0.8f, 0), K(1.8f, 100), K(3.2f, 100), K(4.2f, 0), K(4.5f, 0))),
                Once("DoorOpen", 1f, "Door", (c, r) => Turn(c, r, "Door", Y, K(0, 0), K(1f, 100))),
                Once("DoorClose", 1f, "Door", (c, r) => Turn(c, r, "Door", Y, K(0, 100), K(1f, 0))),
            } },

            new Station { Id = "STA-10", Clips = new[] { Loop("Press", 6f, "Screw, Wheel, Stream (on/off)", AugerPress) } },

            // The smoker door is modelled 100 degrees open (angle 0); -100 closes it. The racks may only be pulled out while
            // the door is at least 88 degrees open, so they are back in before it moves, and the door clips hold them in.
            new Station { Id = "STA-11", Clips = new[]
            {
                Loop("SmokerCycle", 8f, "Rack_1, Rack_2, Door", (c, r) =>
                {
                    const float Out = 0.22f;
                    Slide(c, r, "Rack_2", Z, K(0, 0), K(0.4f, 0), K(1.2f, Out), K(1.7f, Out), K(2.5f, 0), K(8f, 0));
                    Slide(c, r, "Rack_1", Z, K(0, 0), K(1.9f, 0), K(2.7f, Out), K(3.2f, Out), K(4f, 0), K(8f, 0));
                    Turn(c, r, "Door", Y, K(0, 0), K(4.4f, 0), K(5.6f, -100), K(6.4f, -100), K(7.6f, 0), K(8f, 0));
                }),
                Once("DoorOpen", 1.2f, "Door (racks held in)", (c, r) => { RacksIn(c, r, 1.2f); Turn(c, r, "Door", Y, K(0, -100), K(1.2f, 0)); }),
                Once("DoorClose", 1.2f, "Door (racks held in)", (c, r) => { RacksIn(c, r, 1.2f); Turn(c, r, "Door", Y, K(0, 0), K(1.2f, -100)); }),
            } },

            new Station { Id = "STA-12", Clips = new[] { Loop("Extract", 1.6f, "Crank, Basket", (c, r) =>
            {
                // the crank axle leaves the drum radially, at an angle to the model axes: quaternion curves
                var p = r.Position("Crank");
                var axis = new Vector3(p.x, 0, p.z).normalized;
                var rest = r.Part("Crank").localRotation;
                PackAnimation.Sampled(c, r.Path("Crank"), 1.6f, 48, true,
                    t => new Pose(p, Quaternion.AngleAxis(360f * t / 1.6f, axis) * rest), writePosition: false);
                Spin(c, r, "Basket", Y, 1080, 1.6f);      // geared up: three turns per turn of the crank
            }) } },
        };

        private static void RacksIn(AnimationClip clip, Rig rig, float length)
        {
            Slide(clip, rig, "Rack_1", Z, K(0, 0), K(length, 0));
            Slide(clip, rig, "Rack_2", Z, K(0, 0), K(length, 0));
        }

        /// <summary>
        /// STA-02 lever cheese press. theta = lever angle, positive lifts the stone: load (+20), close, press slowly (-7).
        /// The plate follows the lever, the stone keeps hanging upright from its pin, the cheese is squeezed.
        /// </summary>
        private static void LeverPress(AnimationClip clip, Rig rig)
        {
            const float Length = 8f, CheeseHeight = 0.3025f;
            const int Samples = 240;
            var theta = PackAnimation.Eased(K(0, 0), K(0.3f, 0), K(1.5f, 20), K(2.3f, 20), K(3.3f, 0), K(6.3f, -7), K(7f, -7), K(Length, 0));
            var lever = rig.Position("Lever");
            var weight = rig.Position("Weight");
            var plate = rig.Position("Plate");
            var arm = lever.x - weight.x;                    // lever pin -> hanging pin
            var reach = lever.x - plate.x;                   // lever pin -> pressing rod
            float Angle(float t) => theta.Evaluate(t) * Mathf.Deg2Rad;
            float Drop(float t) => reach * Mathf.Tan(Angle(t)) - 0.068f * (1f / Mathf.Cos(Angle(t)) - 1f);
            void Curve(string part, Type type, string property, Func<float, float> f) =>
                PackAnimation.Function(clip, rig.Path(part), type, property, Length, Samples, f);
            var angles = rig.Angles("Lever");
            Curve("Lever", typeof(Transform), "localEulerAnglesRaw.x", t => angles.x);
            Curve("Lever", typeof(Transform), "localEulerAnglesRaw.y", t => angles.y);
            Curve("Lever", typeof(Transform), "localEulerAnglesRaw.z", t => angles.z - theta.Evaluate(t));
            Curve("Weight", typeof(Transform), "m_LocalPosition.x", t => lever.x - arm * Mathf.Cos(Angle(t)));
            Curve("Weight", typeof(Transform), "m_LocalPosition.y", t => lever.y + arm * Mathf.Sin(Angle(t)));
            Curve("Weight", typeof(Transform), "m_LocalPosition.z", t => weight.z);
            Curve("Plate", typeof(Transform), "m_LocalPosition.x", t => plate.x);
            Curve("Plate", typeof(Transform), "m_LocalPosition.y", t => plate.y + Drop(t));
            Curve("Plate", typeof(Transform), "m_LocalPosition.z", t => plate.z);
            Curve("Cheese", typeof(Transform), "m_LocalScale.x", t => 1f);
            Curve("Cheese", typeof(Transform), "m_LocalScale.y", t => Mathf.Min(1f, (CheeseHeight + Drop(t)) / CheeseHeight));
            Curve("Cheese", typeof(Transform), "m_LocalScale.z", t => 1f);
            PackAnimation.ActiveBetween(clip, rig.Path("Whey"), Length, 3.7f, 7.4f);     // whey runs while pressing
        }

        /// <summary>STA-05 basket press: the nut screws down the fixed spindle and pushes the plate into the mash.</summary>
        private static void BasketPress(AnimationClip clip, Rig rig)
        {
            const float Length = 7f, Stroke = 0.21f, Pitch = 0.064f;
            const int Samples = 210;
            var travel = PackAnimation.Eased(K(0, 0), K(0.4f, 0), K(4.4f, Stroke), K(5f, Stroke), K(6.6f, 0), K(Length, 0));
            void Curve(string part, string property, Func<float, float> f) =>
                PackAnimation.Function(clip, rig.Path(part), typeof(Transform), property, Length, Samples, f);
            foreach (var part in new[] { "Screw", "Plate" })
            {
                var home = rig.Position(part);
                Curve(part, "m_LocalPosition.x", t => home.x);
                Curve(part, "m_LocalPosition.y", t => home.y - travel.Evaluate(t));
                Curve(part, "m_LocalPosition.z", t => home.z);
            }
            var angles = rig.Angles("Screw");
            Curve("Screw", "localEulerAnglesRaw.x", t => angles.x);
            Curve("Screw", "localEulerAnglesRaw.y", t => angles.y + 360f * travel.Evaluate(t) / Pitch);    // clockwise = down
            Curve("Screw", "localEulerAnglesRaw.z", t => angles.z);
            Curve("Mash", "m_LocalScale.x", t => 1f);
            Curve("Mash", "m_LocalScale.y", t => Mathf.Min(1f, (0.547f - travel.Evaluate(t)) / 0.5478f));
            Curve("Mash", "m_LocalScale.z", t => 1f);
            PackAnimation.ActiveBetween(clip, rig.Path("Juice"), Length, 1.4f, 5.6f);
        }

        /// <summary>STA-10 auger oil press: flywheel and screw start, make three turns in the working direction and stop.</summary>
        private static void AugerPress(AnimationClip clip, Rig rig)
        {
            const float Length = 6f;
            foreach (var part in new[] { "Screw", "Wheel" })
                Turn(clip, rig, part, X, K(0, 0), K(0.5f, 0), K(5f, -1080), K(Length, -1080));
            PackAnimation.ActiveBetween(clip, rig.Path("Stream"), Length, 1.2f, 5f);       // oil runs while the screw works
        }

        /// <summary>
        /// Working a paddle that stands in the vessel: the handle circles around a cone whose tip is where the shaft
        /// meets the content surface, with a little swing about the vessel axis. The handle stays clear of the rim.
        /// </summary>
        private static void Stir(AnimationClip clip, Rig rig, float length, float surface, float tilt, float swing)
        {
            var part = rig.Part("Paddle");
            var mesh = part.GetComponent<MeshFilter>().sharedMesh;
            var points = mesh.vertices.Select(v => part.parent.InverseTransformPoint(part.TransformPoint(v))).ToArray();
            var low = points.Min(v => v.y);
            var blade = points.Where(v => v.y < low + 0.04f).Aggregate(Vector3.zero, (s, v) => s + v) / points.Count(v => v.y < low + 0.04f);
            var home = part.localPosition;
            var rest = part.localRotation;
            var tip = blade + (home - blade) * ((surface - blade.y) / (home.y - blade.y));
            PackAnimation.Sampled(clip, rig.Path("Paddle"), length, 48, true, t =>
            {
                var phase = 2f * Mathf.PI * t / length;
                var cone = Quaternion.AngleAxis(tilt, new Vector3(Mathf.Cos(phase), 0, Mathf.Sin(phase)));
                var yaw = Quaternion.Euler(0, swing * Mathf.Sin(phase), 0);
                return new Pose(yaw * (tip + cone * (home - tip)), yaw * cone * rest);
            });
        }

        [MenuItem("Tools/Farm Processing/Build Animations")]
        public static string Build()
        {
            var report = new StringBuilder();
            var clips = 0;
            var stations = Stations();
            foreach (var s in stations)
            {
                var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(s.BasePath);
                if (prefab == null) throw new InvalidOperationException("missing base prefab " + s.BasePath);
                var rig = new Rig(s, prefab);
                var states = new List<KeyValuePair<string, AnimationClip>>();
                foreach (var spec in s.Clips)
                {
                    var clip = PackAnimation.LoadOrCreateClip(s.ClipPath(spec));
                    spec.Author(clip, rig);
                    PackAnimation.Finish(clip, spec.Length, spec.Loop);
                    foreach (var binding in AnimationUtility.GetCurveBindings(clip))
                        if (prefab.transform.Find(binding.path) == null)
                            throw new InvalidOperationException($"{clip.name}: no object '{binding.path}'");
                    states.Add(new KeyValuePair<string, AnimationClip>(spec.State, clip));
                    report.AppendLine($"{clip.name}  {spec.Length:F1} s  {(spec.Loop ? "loop" : "once")}  parts: {spec.Parts}" +
                                      (spec == s.Clips[0] ? "  (default state)" : ""));
                    clips++;
                }
                var controller = PackAnimation.Controller(s.ControllerPath, states, s.Clips[0].State);
                SaveVariant(s, prefab, controller);
            }
            AssetDatabase.SaveAssets();
            foreach (var s in stations)
                foreach (var spec in s.Clips)
                    if (AnimationUtility.GetCurveBindings(AssetDatabase.LoadAssetAtPath<AnimationClip>(s.ClipPath(spec))).Length +
                        AnimationUtility.GetObjectReferenceCurveBindings(AssetDatabase.LoadAssetAtPath<AnimationClip>(s.ClipPath(spec))).Length == 0)
                        throw new InvalidOperationException("clip saved without curves: " + s.ClipPath(spec));
            report.Insert(0, $"[{C.Tag}] {clips} clips, {stations.Length} animated prefab variants\n");
            Debug.Log(report.ToString());
            return report.ToString();
        }

        private static void SaveVariant(Station s, GameObject basePrefab, RuntimeAnimatorController controller)
        {
            var path = s.VariantPath;
            var existing = AssetDatabase.LoadAssetAtPath<GameObject>(path);
            if (existing == null)
            {
                System.IO.Directory.CreateDirectory(System.IO.Path.GetDirectoryName(path));
                var instance = (GameObject)PrefabUtility.InstantiatePrefab(basePrefab);
                instance.name = System.IO.Path.GetFileNameWithoutExtension(path);
                var animator = instance.AddComponent<Animator>();
                animator.runtimeAnimatorController = controller;
                animator.applyRootMotion = false;
                PrefabUtility.SaveAsPrefabAsset(instance, path);        // saving a prefab instance makes a variant
                UnityEngine.Object.DestroyImmediate(instance);
                return;
            }
            var current = existing.GetComponent<Animator>();
            if (current != null && current.runtimeAnimatorController == controller && !current.applyRootMotion) return;
            var contents = PrefabUtility.LoadPrefabContents(path);      // edit in place: fileIDs used by scenes stay
            try
            {
                var animator = contents.GetComponent<Animator>();
                if (animator == null) animator = contents.AddComponent<Animator>();
                animator.runtimeAnimatorController = controller;
                animator.applyRootMotion = false;
                PrefabUtility.SaveAsPrefabAsset(contents, path);
            }
            finally { PrefabUtility.UnloadPrefabContents(contents); }
        }
    }
}
