using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using static FarmMachinery.Editor.FarmMachineryCatalog;

namespace FarmMachinery.Editor
{
    /// <summary>
    /// Playable layer of Lite (REWORK_LITE.md): Prefab Variants with the runtime components in Art/Prefabs/Playable
    /// (base prefabs stay without scripts) and the Demo_Playground scene, made from the island of Demo_FieldWork. Idempotent.
    /// </summary>
    public static class FarmMachineryPlayable
    {
        public static string PrefabDir => $"{FarmMachineryRelease.LiteRoot}/Art/Prefabs/Playable";
        private const string SceneName = "Demo_Playground";
        private const string SourceScene = "Demo_FieldWork";
        private const float DiscRadius = 0.35f;

        public sealed class Motion
        {
            public string Part;
            public Vector3 Axis = Vector3.right, Shift, Arc;
            public float Angle, Delay;
            /// <summary>When set, the sign of Angle is the one that gives the larger score.</summary>
            public Func<Transform, float> Score;
        }

        public sealed class Ram
        {
            public string Base, Top;
            public string[] Stages;
            public float StageLength;
        }

        public sealed class Rig
        {
            public string Id, Variant, Name, Action;
            public FarmMount Mount;
            public string[] Wheels = Array.Empty<string>();
            public (string Part, Vector3 Axis, float Radius)[] Gangs = Array.Empty<(string, Vector3, float)>();
            public string[] Rotors = Array.Empty<string>();
            public Vector3 RotorAxis;
            public Motion[] Motions = Array.Empty<Motion>();
            public Ram[] Rams = Array.Empty<Ram>();
            public string[] Hide = Array.Empty<string>();
            public float Seconds = 2.5f;
            public bool NeedsLift;
        }

        public static readonly string[] TractorIds = { "TRC-01", "TRC-02" };
        private static readonly string[] Colours = { null, "Green", "Blue" };

        private static float OutwardX(Transform part) => Mathf.Abs(Lod0Bounds(part.GetComponentsInChildren<MeshRenderer>()).center.x);
        private static float TowardPlusX(Transform part) => Lod0Bounds(part.GetComponentsInChildren<MeshRenderer>()).center.x;

        private static readonly string[] Tandem = { "Wheel_FL", "Wheel_FR", "Wheel_RL", "Wheel_RR" };
        private static readonly string[] Pair = { "Wheel_L", "Wheel_R" };
        private static string[] Numbered(string prefix, int count) => Enumerable.Range(1, count).Select(i => prefix + i).ToArray();

        private static Motion Turn(string part, Vector3 axis, float angle, float delay = 0f) => new Motion { Part = part, Axis = axis, Angle = angle, Delay = delay };
        private static Motion Outward(string part, Vector3 axis) => new Motion { Part = part, Axis = axis, Angle = 90, Score = OutwardX };

        private static Rig Tipper(string variant, string name) => new Rig
        {
            Id = "TRL-01", Variant = variant, Name = name, Mount = FarmMount.Drawbar, Wheels = Tandem, Action = "tip the body", Seconds = 4f,
            Motions = new[] { Turn("Bed", Vector3.right, -42), Turn("Tailgate", Vector3.right, 55, 0.2f) },
            Rams = new[] { new Ram { Base = "Ram_Base", Top = "Ram_Top", Stages = Numbered("Ram_", 5), StageLength = 0.8f } },
            Hide = variant == "Grain" ? new[] { "Load_Grain" } : Array.Empty<string>(),
        };

        private static Rig Flatbed(string variant, string name) => new Rig { Id = "TRL-02", Variant = variant, Name = name, Mount = FarmMount.Drawbar, Wheels = Tandem };

        /// <summary>Disc gangs of the harrow: axle line of each gang in the folded rest pose, oriented so that rolling forward is
        /// a positive turn once the wings are down.</summary>
        private static (string, Vector3, float)[] HarrowGangs()
        {
            var t = Mathf.Tan(12f * Mathf.Deg2Rad);
            return new[]
            {
                ("Gang_F_L", new Vector3(1f, 0f, t).normalized, DiscRadius), ("Gang_F_R", new Vector3(1f, 0f, -t).normalized, DiscRadius),
                ("Gang_R_L", new Vector3(1f, 0f, -t).normalized, DiscRadius), ("Gang_R_R", new Vector3(1f, 0f, t).normalized, DiscRadius),
                ("Gang_WingL_F", new Vector3(0f, -1f, t).normalized, DiscRadius), ("Gang_WingL_R", new Vector3(0f, -1f, -t).normalized, DiscRadius),
                ("Gang_WingR_F", new Vector3(0f, 1f, -t).normalized, DiscRadius), ("Gang_WingR_R", new Vector3(0f, 1f, t).normalized, DiscRadius),
            };
        }

        public static IEnumerable<Rig> Rigs() => new[]
        {
            new Rig
            {
                Id = "IMP-01", Name = "Reversible plough", Mount = FarmMount.Linkage, Wheels = new[] { "Wheel_Gauge", "Wheel_Gauge_Up" },
                Action = "turn over", Seconds = 3f, NeedsLift = true,
                Motions = new[] { new Motion { Part = "Beam_Rotate", Axis = Vector3.forward, Angle = 180, Arc = new Vector3(0f, 0.34f, 0f) } },
            },
            new Rig
            {
                Id = "IMP-02", Name = "Seeder", Mount = FarmMount.Linkage, Wheels = new[] { "Wheel_L", "Wheel_R", "Disc_Row" }, Action = "markers and lid",
                Motions = new[] { Turn("Marker_L", Vector3.forward, 105), Turn("Marker_R", Vector3.forward, -105), Turn("Lid", Vector3.right, -70, 0.35f) },
            },
            new Rig
            {
                Id = "IMP-03", Name = "Sprayer", Mount = FarmMount.Drawbar, Wheels = Pair, Action = "booms", Seconds = 3.5f,
                Motions = new[] { Outward("Boom_L", Vector3.up), Outward("Boom_R", Vector3.up) },
            },
            new Rig
            {
                Id = "IMP-04", Name = "Disc mower", Mount = FarmMount.Linkage, Action = "cutter bar", Rotors = Numbered("Disc_", 5), RotorAxis = Vector3.left,
                Motions = new[] { new Motion { Part = "Bar", Axis = Vector3.forward, Angle = 90, Score = TowardPlusX } },
            },
            new Rig
            {
                Id = "IMP-05", Name = "Disc harrow", Mount = FarmMount.Drawbar, Wheels = Pair, Gangs = HarrowGangs(), Action = "wings", Seconds = 4f,
                Motions = new[] { Outward("Wing_L", Vector3.forward), Outward("Wing_R", Vector3.forward) },
                Rams = new[]
                {
                    new Ram { Base = "Ram_Base", Top = "Ram_Top_L", Stages = Numbered("Ram_L_", 3), StageLength = 0.46f },
                    new Ram { Base = "Ram_Base", Top = "Ram_Top_R", Stages = Numbered("Ram_R_", 3), StageLength = 0.46f },
                },
            },
            new Rig { Id = "IMP-06", Name = "Cultivator", Mount = FarmMount.Linkage, Wheels = new[] { "Roller", "Wheel_L", "Wheel_R" } },
            Tipper(null, "Tipper trailer"), Tipper("Grain", "Grain trailer"),
            Flatbed(null, "Flatbed trailer"), Flatbed("Cargo", "Loaded flatbed"),
            new Rig
            {
                Id = "TRL-03", Name = "Tank trailer", Mount = FarmMount.Drawbar, Wheels = Tandem, Action = "hatch and outlet", Seconds = 1.5f,
                Motions = new[] { Turn("Hatch", Vector3.right, -95), Turn("Valve", Vector3.right, -90, 0.3f) },
            },
            new Rig
            {
                Id = "ATT-01", Name = "Quick hitch", Mount = FarmMount.Linkage, Action = "latches", Seconds = 1f,
                Motions = new[] { Turn("Lever", Vector3.right, -30), Turn("Latch_L", Vector3.right, -32, 0.25f), Turn("Latch_R", Vector3.right, -32, 0.25f) },
            },
            new Rig
            {
                Id = "ATT-02", Name = "Front ballast", Mount = FarmMount.FrontLinkage, Action = "ballast slabs", Seconds = 3.5f,
                Motions = new[] { Turn("Lock_Bar", Vector3.right, -90) }.Concat(Enumerable.Range(0, 5).Select(i =>
                    new Motion { Part = $"Plate_{i + 1}", Shift = new Vector3(0f, 0.22f, 0.34f), Delay = 0.25f + 0.12f * i })).ToArray(),
            },
        };

        public static string Path(string id, string variant, string suffix) =>
            $"{PrefabDir}/{System.IO.Path.GetFileNameWithoutExtension(PrefabPath(id, variant))}_{suffix}.prefab";

        public static string PlayablePath(Rig rig) => Path(rig.Id, rig.Variant, "Hitchable");

        [MenuItem("Tools/Farm Machinery/Playable/Build Prefabs")]
        public static string BuildPrefabs()
        {
            var log = new StringBuilder("[FarmMachinery] playable prefabs\n");
            FarmMachineryRelease.EnsureFolder(PrefabDir);
            InPreviewScene(scene =>
            {
                foreach (var id in TractorIds)
                    foreach (var variant in Colours)
                        Save(Instantiate(LoadPrefab(id, variant), scene), Path(id, variant, "Drivable"), go => BuildTractor(go, id), log);
                foreach (var rig in Rigs())
                    Save(Instantiate(LoadPrefab(rig.Id, rig.Variant), scene), PlayablePath(rig), go => BuildImplement(go, rig), log);
                return 0;
            });
            AssetDatabase.SaveAssets();
            Debug.Log(log.ToString());
            return log.ToString();
        }

        private static void Save(GameObject go, string path, Action<GameObject> setup, StringBuilder log)
        {
            try
            {
                setup(go);
                PrefabUtility.SaveAsPrefabAsset(go, path, out var ok);
                log.AppendLine($"{System.IO.Path.GetFileName(path)}{(ok ? "" : "  ! not saved")}");
            }
            finally { UnityEngine.Object.DestroyImmediate(go); }
        }

        private static void BuildTractor(GameObject go, string id)
        {
            var large = id == "TRC-02";
            var door = Mechanism(go, "door", 1.2f, new[] { Turn("Door_L", Vector3.up, 70) }, Array.Empty<string>());

            var linkage = go.AddComponent<FarmLinkage>();
            Set(linkage, s =>
            {
                Ref(s, "lowerLinks", Require(go, "Linkage_Rear"));
                Ref(s, "linkPoint", Require(go, "Link3P_Rear"));
                Ref(s, "topLink", Require(go, "TopLink"));
                s.FindProperty("topLinkEnd").vector3Value = new Vector3(0f, 1.27f, large ? -2.915f : -2.165f);
                Struts(s.FindProperty("struts"), go, "Piston");
            });

            var hitch = go.AddComponent<FarmHitch>();
            Set(hitch, s =>
            {
                Ref(s, "linkage", linkage);
                Ref(s, "drawbar", Require(go, "Hitch_Rear"));
                if (large) Ref(s, "frontLinkPoint", Require(go, "Link3P_Front"));
            });

            var vehicle = go.AddComponent<FarmVehicle>();
            Set(vehicle, s =>
            {
                s.FindProperty("displayName").stringValue = large ? "Articulated tractor" : "Cab tractor";
                Wheels(s.FindProperty("wheels"), go, Tandem, null);
                var pivotNames = large ? new[] { "Frame_Front" } : new[] { "Steer_FL", "Steer_FR" };
                var pivots = s.FindProperty("steerPivots");
                pivots.arraySize = pivotNames.Length;
                for (var i = 0; i < pivotNames.Length; i++) pivots.GetArrayElementAtIndex(i).objectReferenceValue = Require(go, pivotNames[i]);
                if (large) Struts(s.FindProperty("steerStruts"), go, "Steer");
                s.FindProperty("frontAxleZ").floatValue = go.transform.InverseTransformPoint(Require(go, "Wheel_FL").position).z;
                s.FindProperty("rearAxleZ").floatValue = go.transform.InverseTransformPoint(Require(go, "Wheel_RL").position).z;
                s.FindProperty("maxSteerAngle").floatValue = large ? 28f : 30f;
                s.FindProperty("steeringWheelRatio").floatValue = 4f;
                Ref(s, "steeringWheel", Require(go, "SteeringWheel"));
                s.FindProperty("steeringWheelAxis").vector3Value = new Vector3(0f, 0.41f, -0.29f).normalized;   // steering column of the cab
                Ref(s, "beacon", Require(go, "Beacon"));
                Ref(s, "door", door);
                Ref(s, "seat", Require(go, "Seat"));
                Ref(s, "linkage", linkage);
                Ref(s, "hitch", hitch);
                s.FindProperty("hull").boundsValue = FarmMachineryColliders.Union(go);
            });
        }

        private static void BuildImplement(GameObject go, Rig rig)
        {
            var mechanism = rig.Motions.Length > 0 ? Mechanism(go, rig.Action, rig.Seconds, rig.Motions, rig.Hide) : null;
            foreach (var ram in rig.Rams) Telescope(go, ram);
            var component = go.AddComponent<FarmImplement>();
            Set(component, s =>
            {
                s.FindProperty("displayName").stringValue = rig.Name;
                s.FindProperty("mount").enumValueIndex = (int)rig.Mount;
                var point = rig.Mount == FarmMount.Drawbar ? "Hitch_Front" : rig.Mount == FarmMount.Linkage ? "Link3P_Front" : "Link3P_Rear";
                Ref(s, "couplingPoint", Require(go, point));
                var rear = Find(go, "Hitch_Rear");
                if (rear != null) Ref(s, "rearHitch", rear);
                if (rig.Mount == FarmMount.Drawbar)
                    s.FindProperty("axleZ").floatValue = rig.Wheels.Average(w => go.transform.InverseTransformPoint(Require(go, w).position).z);
                Wheels(s.FindProperty("wheels"), go, rig.Wheels, rig.Gangs);
                Wheels(s.FindProperty("rotors"), go, Array.Empty<string>(), rig.Rotors.Select(r => (r, rig.RotorAxis, 0.15f)).ToArray());
                if (mechanism != null) Ref(s, "mechanism", mechanism);
                s.FindProperty("mechanismNeedsLift").boolValue = rig.NeedsLift;
                var stand = Find(go, "Stand");
                if (stand != null) Ref(s, "stand", stand);
            });
        }

        public static FarmTelescope Telescope(GameObject go, Ram ram)
        {
            var telescope = go.AddComponent<FarmTelescope>();
            Set(telescope, s =>
            {
                Ref(s, "baseAnchor", Require(go, ram.Base));
                Ref(s, "topAnchor", Require(go, ram.Top));
                var stages = s.FindProperty("stages");
                stages.arraySize = ram.Stages.Length;
                for (var i = 0; i < ram.Stages.Length; i++) stages.GetArrayElementAtIndex(i).objectReferenceValue = Require(go, ram.Stages[i]);
                s.FindProperty("stageLength").floatValue = ram.StageLength;
            });
            return telescope;
        }

        private static FarmMechanism Mechanism(GameObject go, string label, float seconds, Motion[] motions, string[] hide)
        {
            var mechanism = go.AddComponent<FarmMechanism>();
            Set(mechanism, s =>
            {
                s.FindProperty("label").stringValue = label;
                s.FindProperty("duration").floatValue = seconds;
                var list = s.FindProperty("motions");
                list.arraySize = motions.Length;
                for (var i = 0; i < motions.Length; i++)
                {
                    var part = Require(go, motions[i].Part);
                    var entry = list.GetArrayElementAtIndex(i);
                    entry.FindPropertyRelative("part").objectReferenceValue = part;
                    entry.FindPropertyRelative("axis").vector3Value = motions[i].Axis;
                    entry.FindPropertyRelative("angle").floatValue = Signed(part, motions[i]);
                    entry.FindPropertyRelative("shift").vector3Value = motions[i].Shift;
                    entry.FindPropertyRelative("arc").vector3Value = motions[i].Arc;
                    entry.FindPropertyRelative("delay").floatValue = motions[i].Delay;
                }
                var hidden = s.FindProperty("hideWhenOpen");
                hidden.arraySize = hide.Length;
                for (var i = 0; i < hide.Length; i++) hidden.GetArrayElementAtIndex(i).objectReferenceValue = Require(go, hide[i]).gameObject;
            });
            return mechanism;
        }

        private static float Signed(Transform part, Motion motion)
        {
            if (motion.Score == null) return motion.Angle;
            var rest = part.localRotation;
            part.localRotation = Quaternion.AngleAxis(motion.Angle, motion.Axis) * rest;
            var plus = motion.Score(part);
            part.localRotation = Quaternion.AngleAxis(-motion.Angle, motion.Axis) * rest;
            var minus = motion.Score(part);
            part.localRotation = rest;
            return plus >= minus ? motion.Angle : -motion.Angle;
        }

        private static void Struts(SerializedProperty list, GameObject go, string prefix)
        {
            list.arraySize = 2;
            for (var i = 0; i < 2; i++)
            {
                var side = i == 0 ? "L" : "R";
                list.GetArrayElementAtIndex(i).FindPropertyRelative("cylinder").objectReferenceValue = Require(go, $"{prefix}_{side}_Cyl");
                list.GetArrayElementAtIndex(i).FindPropertyRelative("rod").objectReferenceValue = Require(go, $"{prefix}_{side}_Rod");
            }
        }

        /// <summary>Rolling parts: wheels about local X with the radius of their mesh, plus parts with their own axis and radius.</summary>
        private static void Wheels(SerializedProperty list, GameObject go, string[] names, (string Part, Vector3 Axis, float Radius)[] extra)
        {
            var entries = names.Select(n => (Part: n, Axis: Vector3.right, Radius: Require(go, n).GetComponent<MeshFilter>().sharedMesh.bounds.extents.y))
                .Concat(extra ?? Array.Empty<(string, Vector3, float)>()).ToList();
            list.arraySize = entries.Count;
            for (var i = 0; i < entries.Count; i++)
            {
                var entry = list.GetArrayElementAtIndex(i);
                entry.FindPropertyRelative("wheel").objectReferenceValue = Require(go, entries[i].Part);
                entry.FindPropertyRelative("radius").floatValue = entries[i].Radius;
                entry.FindPropertyRelative("axis").vector3Value = entries[i].Axis;
            }
        }

        private static void Set(UnityEngine.Object target, Action<SerializedObject> edit)
        {
            var serialized = new SerializedObject(target);
            edit(serialized);
            serialized.ApplyModifiedPropertiesWithoutUndo();
        }

        private static void Ref(SerializedObject s, string property, UnityEngine.Object value) => s.FindProperty(property).objectReferenceValue = value;

        // ------------------------------------------------------------------ scene

        [MenuItem("Tools/Farm Machinery/Playable/Build Scene")]
        public static string BuildScene()
        {
            var scene = EditorSceneManager.OpenScene(FarmMachineryRelease.WorkScenePath(SourceScene), OpenSceneMode.Single);
            var root = scene.GetRootGameObjects().First(g => g.name == FarmMachineryPackBuilder.Config.Tag + "_Demo").transform;
            var machines = root.GetComponentsInChildren<Transform>(true)
                .Where(t => PrefabUtility.IsOutermostPrefabInstanceRoot(t.gameObject) &&
                            PrefabUtility.GetPrefabAssetPathOfNearestInstanceRoot(t.gameObject).StartsWith(FarmMachineryPackBuilder.Config.PrefabDir + "/"))
                .Select(t => t.gameObject).ToList();
            foreach (var machine in machines) UnityEngine.Object.DestroyImmediate(machine);
            foreach (var collider in root.GetComponentsInChildren<Collider>(true)) UnityEngine.Object.DestroyImmediate(collider);

            var play = new GameObject("Playground").transform;
            play.SetParent(root, false);
            GameObject Place(string path, float x, float z, float yaw)
            {
                var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(path) ?? throw new InvalidOperationException($"missing {path}: run Playable/Build Prefabs");
                var go = (GameObject)PrefabUtility.InstantiatePrefab(prefab, scene);
                go.transform.SetParent(play, false);
                go.transform.SetPositionAndRotation(new Vector3(x, 0.02f, z), Quaternion.Euler(0f, yaw, 0f));
                return go;
            }
            string Hitchable(string id, string variant = null) => Path(id, variant, "Hitchable");

            var tractors = new[]
            {
                Place(Path("TRC-01", null, "Drivable"), 2f, 1f, 90f).GetComponent<FarmVehicle>(),
                Place(Path("TRC-02", "Blue", "Drivable"), 12f, 1f, 90f).GetComponent<FarmVehicle>(),
                Place(Path("TRC-01", "Green", "Drivable"), -17f, 1f, 90f).GetComponent<FarmVehicle>(),
            };
            Place(Hitchable("IMP-01"), -4.4f, 1f, 90f);
            Place(Hitchable("ATT-02"), 16.45f, 1f, 90f);
            // implements and trailers wait along the far side of the road, their coupling point towards it
            var row = new (string Id, string Variant, float X)[]
            {
                ("IMP-06", null, -22f), ("IMP-02", null, -17.5f), ("IMP-04", null, -13f), ("TRL-01", "Grain", -8.5f), ("TRL-01", null, -4f),
                ("TRL-02", "Cargo", 0.5f), ("TRL-03", null, 5f), ("IMP-03", null, 9.5f), ("IMP-05", null, 14f), ("ATT-01", null, 18.5f),
                ("TRL-02", null, 22.5f),
            };
            foreach (var (id, variant, x) in row)
            {
                var go = Place(Hitchable(id, variant), x, 12f, 180f);
                var point = go.GetComponent<FarmImplement>().CouplingPoint;
                go.transform.position += new Vector3(0f, 0f, 7.5f - point.position.z);
            }

            var cameras = root.GetComponentsInChildren<Camera>(true);
            var main = cameras.FirstOrDefault(c => c.gameObject.activeSelf) ?? cameras[0];
            foreach (var other in cameras.Where(c => c != main).ToArray()) UnityEngine.Object.DestroyImmediate(other.gameObject);
            main.gameObject.name = "Main Camera";
            main.gameObject.tag = "MainCamera";

            var controller = new GameObject("Demo Controller").AddComponent<FarmDemoController>();
            controller.transform.SetParent(root, false);
            Set(controller, s =>
            {
                var list = s.FindProperty("tractors");
                list.arraySize = tractors.Length;
                for (var i = 0; i < tractors.Length; i++) list.GetArrayElementAtIndex(i).objectReferenceValue = tractors[i];
                Ref(s, "view", main);
                s.FindProperty("area").boundsValue = new Bounds(Vector3.zero, new Vector3(56f, 10f, 36f));
            });

            EditorSceneManager.SaveScene(scene, FarmMachineryRelease.WorkScenePath(SceneName));
            return $"[FarmMachinery] {SceneName}: removed {machines.Count} static machines, {tractors.Length} tractors, {row.Length + 2} implements and trailers";
        }
    }
}
