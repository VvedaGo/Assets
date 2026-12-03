using System;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace FarmMachinery.Editor
{
    /// <summary>
    /// Playable demo scenes of Full, made from the island of Demo_Harvest: Demo_HarvestPlay (harvesters and headers) and
    /// Demo_FullYard (tractors towing the Full trailers and implements). Unstaged layout. Idempotent.
    /// </summary>
    public static class FarmMachineryFullScenes
    {
        public const string HarvestScene = "Demo_HarvestPlay";
        public const string YardScene = "Demo_FullYard";
        private const string SourceScene = "Demo_Harvest";

        [MenuItem("Tools/Farm Machinery/Full/Build Playable Scenes")]
        public static string Build()
        {
            var log = new StringBuilder("[FarmMachinery] full playable scenes\n");
            log.AppendLine(BuildHarvest());
            log.AppendLine(BuildYard());
            Debug.Log(log.ToString());
            return log.ToString();
        }

        /// <summary>Demo_Catalog (all base prefabs and variants) from the catalogue layout, then a render of every shipped scene.</summary>
        [MenuItem("Tools/Farm Machinery/Full/Build Catalogue Scene")]
        public static string BuildCatalogue()
        {
            var log = new StringBuilder();
            log.AppendLine(FarmMachineryRelease.Staged(() =>
            {
                var built = new StringBuilder();
                built.AppendLine(FarmMachinerySceneBuilder.Build("Catalog_06_Full"));
                built.AppendLine(FarmMachineryRelease.MakeCatalogScene("Catalog_06_Full", "Demo_Catalog"));
                return built.ToString();
            }));
            log.AppendLine(FarmMachineryRelease.RenderShippedScenes(System.Environment.GetEnvironmentVariable("FM_SHOTS") ?? ".work/fullqa"));
            Debug.Log(log.ToString());
            return log.ToString();
        }

        private static string Playable(string id, string variant = null) => FarmMachineryFullBuilder.PlayablePath(id, variant);

        private static string Tractor(string variant) =>
            $"{FarmMachineryRelease.LiteRoot}/Art/Prefabs/Playable/{FarmMachineryCatalog.Prefix}Tractor_Cab{(variant == null ? "" : "_" + variant)}_Drivable.prefab";

        private static (Scene Scene, Transform Root, Transform Play) Island()
        {
            var scene = EditorSceneManager.OpenScene(FarmMachineryRelease.ScenePath(SourceScene), OpenSceneMode.Single);
            var root = scene.GetRootGameObjects().First(g => g.name == FarmMachineryPackBuilder.Config.Tag + "_Demo").transform;
            var machines = root.GetComponentsInChildren<Transform>(true)
                .Where(t => t != null && PrefabUtility.IsOutermostPrefabInstanceRoot(t.gameObject) &&
                            (PrefabUtility.GetPrefabAssetPathOfNearestInstanceRoot(t.gameObject).Contains("/Art/Prefabs/") ||
                             PrefabUtility.GetPrefabAssetPathOfNearestInstanceRoot(t.gameObject).Contains("_Demo_Bales")))      // loose bales would stand in the way
                .Select(t => t.gameObject).ToList();
            foreach (var machine in machines) UnityEngine.Object.DestroyImmediate(machine);
            foreach (var collider in root.GetComponentsInChildren<Collider>(true)) UnityEngine.Object.DestroyImmediate(collider);
            var play = new GameObject("Playground").transform;
            play.SetParent(root, false);
            return (scene, root, play);
        }

        private static GameObject Place(Scene scene, Transform parent, string path, float x, float z, float yaw)
        {
            var prefab = FarmMachineryFullBuilder.Load(path);
            var go = (GameObject)PrefabUtility.InstantiatePrefab(prefab, scene);
            go.transform.SetParent(parent, false);
            go.transform.SetPositionAndRotation(new Vector3(x, 0.02f, z), Quaternion.Euler(0f, yaw, 0f));
            return go;
        }

        private static Camera MainCamera(Transform root)
        {
            var cameras = root.GetComponentsInChildren<Camera>(true);
            var main = cameras.FirstOrDefault(c => c.gameObject.activeSelf) ?? cameras[0];
            foreach (var other in cameras.Where(c => c != main).ToArray()) UnityEngine.Object.DestroyImmediate(other.gameObject);
            main.gameObject.name = "Main Camera";
            main.gameObject.tag = "MainCamera";
            return main;
        }

        /// <summary>Header ahead of a harvester that faces +X: its Feeder_Rear waits <c>gap</c> metres in front of Feeder_Front.</summary>
        private static GameObject HeaderAhead(Scene scene, Transform parent, GameObject harvester, string id, float gap)
        {
            var header = Place(scene, parent, Playable(id), 0f, harvester.transform.position.z, 90f);
            var front = FarmMachineryCatalog.Require(harvester, "Feeder_Front").position;
            var rear = FarmMachineryCatalog.Require(header, "Feeder_Rear").position;
            header.transform.position += new Vector3(front.x + gap - rear.x, 0f, front.z - rear.z);
            return header;
        }

        private static string BuildHarvest()
        {
            var (scene, root, play) = Island();
            var combine = Place(scene, play, Playable("HRV-01"), -10f, -9f, 90f);
            var forage = Place(scene, play, Playable("HRV-03"), -10f, 8f, 90f);
            HeaderAhead(scene, play, combine, "ATT-03", 1.0f);
            HeaderAhead(scene, play, forage, "ATT-05", 1.0f);
            // the lanes ahead of both harvesters stay free; the rest waits along the road between them
            Place(scene, play, Playable("ATT-04"), -2f, 0.4f, 90f);
            Place(scene, play, Playable("TRL-04"), 6f, -0.4f, 90f);
            Place(scene, play, Playable("TRL-05", "Full"), 18f, -6f, 0f);
            Place(scene, play, Playable("EQP-02"), 21f, 3.2f, 180f);
            Place(scene, play, Playable("EQP-01"), 13f, 3.2f, -90f);

            var main = MainCamera(root);
            var controller = new GameObject("Demo Controller").AddComponent<FarmHarvestDemo>();
            controller.transform.SetParent(root, false);
            FarmMachineryFullBuilder.Set(controller, s =>
            {
                var list = s.FindProperty("harvesters");
                list.arraySize = 2;
                list.GetArrayElementAtIndex(0).objectReferenceValue = combine.GetComponent<FarmHarvester>();
                list.GetArrayElementAtIndex(1).objectReferenceValue = forage.GetComponent<FarmHarvester>();
                FarmMachineryFullBuilder.Ref(s, "view", main);
                s.FindProperty("area").boundsValue = new Bounds(Vector3.zero, new Vector3(46f, 10f, 28f));
            });
            EditorSceneManager.SaveScene(scene, FarmMachineryRelease.ScenePath(HarvestScene));
            return $"{HarvestScene}: 2 harvesters, 3 headers, header trailer, grain cart, grain bin, auger";
        }

        private static string BuildYard()
        {
            var (scene, root, play) = Island();
            var first = Place(scene, play, Tractor(null), 2f, -1f, 90f).GetComponent<FarmVehicle>();
            var second = Place(scene, play, Tractor("Blue"), -15f, -9f, 90f).GetComponent<FarmVehicle>();
            var row = new (string Id, string Variant, float X)[]
            {
                ("TRL-05", "Full", -21f), ("TRL-05", null, -15.5f), ("TRL-06", "Loaded", -10.5f), ("TRL-06", null, -6f),
                ("TRL-04", null, -1.5f), ("HRV-02", null, 3f), ("IMP-07", null, 8.5f), ("EQP-01", null, 13.5f),
            };
            foreach (var (id, variant, x) in row)
            {
                var go = Place(scene, play, Playable(id, variant), x, 10f, 180f);
                var front = go.GetComponent<FarmImplement>().CouplingPoint;
                go.transform.position += new Vector3(0f, 0f, 5.5f - front.position.z);
            }
            Place(scene, play, Playable("EQP-02"), 20f, -10f, 0f);

            var main = MainCamera(root);
            var controller = new GameObject("Demo Controller").AddComponent<FarmDemoController>();
            controller.transform.SetParent(root, false);
            FarmMachineryFullBuilder.Set(controller, s =>
            {
                var list = s.FindProperty("tractors");
                list.arraySize = 2;
                list.GetArrayElementAtIndex(0).objectReferenceValue = first;
                list.GetArrayElementAtIndex(1).objectReferenceValue = second;
                FarmMachineryFullBuilder.Ref(s, "view", main);
                s.FindProperty("area").boundsValue = new Bounds(Vector3.zero, new Vector3(50f, 10f, 30f));
            });
            EditorSceneManager.SaveScene(scene, FarmMachineryRelease.ScenePath(YardScene));
            return $"{YardScene}: 2 tractors, {row.Length} trailers and implements, grain bin";
        }
    }
}
