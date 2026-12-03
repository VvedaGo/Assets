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

        private sealed class Motion
        {
            public string Part;
            public Vector3 Axis;
            public float Angle, Delay;
            /// <summary>When set, the sign of Angle is the one that gives the larger score.</summary>
            public Func<Transform, float> Score;
        }

        private sealed class Towable
        {
            public string Id, Variant, Name, Action;
            public FarmMount Mount;
            public string[] Wheels = Array.Empty<string>();
            public Motion[] Motions = Array.Empty<Motion>();
            public string[] Hide = Array.Empty<string>();
            public float Seconds = 2.5f;
        }

        private static float OutwardX(Transform part) => Mathf.Abs(Lod0Bounds(part.GetComponentsInChildren<MeshRenderer>()).center.x);
        private static float TowardPlusX(Transform part) => Lod0Bounds(part.GetComponentsInChildren<MeshRenderer>()).center.x;

        private static readonly string[] Tandem = { "Wheel_FL", "Wheel_FR", "Wheel_RL", "Wheel_RR" };
        private static readonly string[] Pair = { "Wheel_L", "Wheel_R" };

        private static Towable Tipper(string variant, string name) => new Towable
        {
            Id = "TRL-01", Variant = variant, Name = name, Mount = FarmMount.Drawbar, Wheels = Tandem, Action = "tip the body", Seconds = 3.5f,
            Motions = new[] { new Motion { Part = "Bed", Axis = Vector3.right, Angle = -42 }, new Motion { Part = "Tailgate", Axis = Vector3.right, Angle = 55, Delay = 0.2f } },
            Hide = variant == "Grain" ? new[] { "Load_Grain" } : Array.Empty<string>(),
        };

        private static Motion Both(string part, Vector3 axis, float angle) => new Motion { Part = part, Axis = axis, Angle = angle, Score = OutwardX };

        private static IEnumerable<Towable> Towables() => new[]
        {
            new Towable { Id = "IMP-01", Name = "Plough", Mount = FarmMount.Linkage, Wheels = new[] { "Wheel_Gauge" } },
            new Towable { Id = "IMP-02", Name = "Seeder", Mount = FarmMount.Linkage, Wheels = Pair },
            new Towable { Id = "IMP-03", Name = "Sprayer", Mount = FarmMount.Drawbar, Wheels = Pair, Action = "fold booms",
                          Motions = new[] { Both("Boom_L", Vector3.up, 90), Both("Boom_R", Vector3.up, 90) } },
            new Towable { Id = "IMP-04", Name = "Mower", Mount = FarmMount.Linkage, Action = "fold cutter bar",
                          Motions = new[] { new Motion { Part = "Bar", Axis = Vector3.forward, Angle = 90, Score = TowardPlusX } } },
            new Towable { Id = "IMP-05", Name = "Disc harrow", Mount = FarmMount.Drawbar, Wheels = Pair, Action = "fold wings",
                          Motions = new[] { Both("Wing_L", Vector3.forward, 90), Both("Wing_R", Vector3.forward, 90) } },
            new Towable { Id = "IMP-06", Name = "Cultivator", Mount = FarmMount.Linkage, Wheels = new[] { "Roller" } },
            Tipper(null, "Tipper trailer"), Tipper("Grain", "Grain trailer"),
            new Towable { Id = "TRL-02", Name = "Flatbed trailer", Mount = FarmMount.Drawbar, Wheels = Tandem },
            new Towable { Id = "TRL-03", Name = "Tank trailer", Mount = FarmMount.Drawbar, Wheels = Tandem },
        };

        private static string Path(string id, string variant, string suffix) =>
            $"{PrefabDir}/{System.IO.Path.GetFileNameWithoutExtension(PrefabPath(id, variant))}_{suffix}.prefab";

        [MenuItem("Tools/Farm Machinery/Playable/Build Prefabs")]
        public static string BuildPrefabs()
        {
            var log = new StringBuilder("[FarmMachinery] playable prefabs\n");
            FarmMachineryRelease.EnsureFolder(PrefabDir);
            InPreviewScene(scene =>
            {
                foreach (var variant in new[] { null, "Green", "Blue" })
                    Save(Instantiate(LoadPrefab("TRC-01", variant), scene), Path("TRC-01", variant, "Drivable"), BuildTractor, log);
                foreach (var item in Towables())
                    Save(Instantiate(LoadPrefab(item.Id, item.Variant), scene), Path(item.Id, item.Variant, "Hitchable"), go => BuildTowable(go, item), log);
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

        private static void BuildTractor(GameObject go)
        {
            var door = Mechanism(go, "door", 1.2f, new[] { new Motion { Part = "Door_L", Axis = Vector3.up, Angle = 70 } }, Array.Empty<string>());

            var linkage = go.AddComponent<FarmLinkage>();
            Set(linkage, s =>
            {
                Ref(s, "lowerLinks", Require(go, "Linkage_Rear"));
                Ref(s, "linkPoint", Require(go, "Link3P_Rear"));
                Ref(s, "topLink", Require(go, "TopLink"));
                s.FindProperty("topLinkEnd").vector3Value = new Vector3(0f, 1.27f, -2.165f);
                var struts = s.FindProperty("struts");
                struts.arraySize = 2;
                for (var i = 0; i < 2; i++)
                {
                    var side = i == 0 ? "L" : "R";
                    struts.GetArrayElementAtIndex(i).FindPropertyRelative("cylinder").objectReferenceValue = Require(go, $"Piston_{side}_Cyl");
                    struts.GetArrayElementAtIndex(i).FindPropertyRelative("rod").objectReferenceValue = Require(go, $"Piston_{side}_Rod");
                }
            });

            var hitch = go.AddComponent<FarmHitch>();
            Set(hitch, s => { Ref(s, "linkage", linkage); Ref(s, "drawbar", Require(go, "Hitch_Rear")); });

            var vehicle = go.AddComponent<FarmVehicle>();
            Set(vehicle, s =>
            {
                s.FindProperty("displayName").stringValue = "Cab tractor";
                Wheels(s.FindProperty("wheels"), go, Tandem);
                var pivots = s.FindProperty("steerPivots");
                pivots.arraySize = 2;
                pivots.GetArrayElementAtIndex(0).objectReferenceValue = Require(go, "Steer_FL");
                pivots.GetArrayElementAtIndex(1).objectReferenceValue = Require(go, "Steer_FR");
                s.FindProperty("frontAxleZ").floatValue = go.transform.InverseTransformPoint(Require(go, "Wheel_FL").position).z;
                s.FindProperty("rearAxleZ").floatValue = go.transform.InverseTransformPoint(Require(go, "Wheel_RL").position).z;
                Ref(s, "steeringWheel", Require(go, "SteeringWheel"));
                s.FindProperty("steeringWheelAxis").vector3Value = new Vector3(0f, 0.41f, -0.29f).normalized;   // steering column of the model
                Ref(s, "beacon", Require(go, "Beacon"));
                Ref(s, "door", door);
                Ref(s, "seat", Require(go, "Seat"));
                Ref(s, "linkage", linkage);
                Ref(s, "hitch", hitch);
                Ref(s, "hull", go.GetComponent<BoxCollider>());
            });
        }

        private static void BuildTowable(GameObject go, Towable item)
        {
            var mechanism = item.Motions.Length > 0 ? Mechanism(go, item.Action, item.Seconds, item.Motions, item.Hide) : null;
            var component = go.AddComponent<FarmImplement>();
            Set(component, s =>
            {
                s.FindProperty("displayName").stringValue = item.Name;
                s.FindProperty("mount").enumValueIndex = (int)item.Mount;
                Ref(s, "frontPoint", Require(go, item.Mount == FarmMount.Linkage ? "Link3P_Front" : "Hitch_Front"));
                var rear = Find(go, "Hitch_Rear");
                if (rear != null) Ref(s, "rearHitch", rear);
                if (item.Mount == FarmMount.Drawbar)
                    s.FindProperty("axleZ").floatValue = item.Wheels.Average(w => go.transform.InverseTransformPoint(Require(go, w).position).z);
                Wheels(s.FindProperty("wheels"), go, item.Wheels);
                if (mechanism != null) Ref(s, "mechanism", mechanism);
            });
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
                    entry.FindPropertyRelative("shift").vector3Value = Vector3.zero;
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

        private static void Wheels(SerializedProperty list, GameObject go, string[] names)
        {
            list.arraySize = names.Length;
            for (var i = 0; i < names.Length; i++)
            {
                var wheel = Require(go, names[i]);
                var mesh = wheel.GetComponent<MeshFilter>().sharedMesh;
                var entry = list.GetArrayElementAtIndex(i);
                entry.FindPropertyRelative("wheel").objectReferenceValue = wheel;
                entry.FindPropertyRelative("radius").floatValue = mesh.bounds.extents.y;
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

            var tractor = Place(Path("TRC-01", null, "Drivable"), 2f, 1f, 90f).GetComponent<FarmVehicle>();
            var second = Place(Path("TRC-01", "Blue", "Drivable"), 13f, 1f, 90f).GetComponent<FarmVehicle>();
            Place(Path("IMP-01", null, "Hitchable"), -4.4f, 1f, 90f);
            // implements and trailers wait along the far side of the road, front point towards it
            var row = new (string Id, string Variant, float X)[]
            {
                ("IMP-06", null, -21f), ("IMP-02", null, -16f), ("IMP-04", null, -11f), ("TRL-01", "Grain", -6f), ("TRL-01", null, -1f),
                ("TRL-02", null, 4f), ("TRL-03", null, 9f), ("IMP-03", null, 14.5f), ("IMP-05", null, 20f),
            };
            foreach (var (id, variant, x) in row)
            {
                var go = Place(Path(id, variant, "Hitchable"), x, 12f, 180f);
                var front = go.GetComponent<FarmImplement>().FrontPoint;
                go.transform.position += new Vector3(0f, 0f, 7.5f - front.position.z);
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
                list.arraySize = 2;
                list.GetArrayElementAtIndex(0).objectReferenceValue = tractor;
                list.GetArrayElementAtIndex(1).objectReferenceValue = second;
                Ref(s, "view", main);
                s.FindProperty("area").boundsValue = new Bounds(Vector3.zero, new Vector3(54f, 10f, 34f));
            });

            EditorSceneManager.SaveScene(scene, FarmMachineryRelease.WorkScenePath(SceneName));
            return $"[FarmMachinery] {SceneName}: removed {machines.Count} static machines, 2 tractors, {row.Length + 1} implements and trailers";
        }
    }
}
