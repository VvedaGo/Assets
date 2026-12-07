using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using PackTools.Editor;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using Object = UnityEngine.Object;

namespace CottageGardenDecor.Editor
{
    /// <summary>
    /// Store media v2 (STORE rework portion 4, 2026-12-04): clean frames (no text, no labels) rendered in Unity from the current
    /// pack prefabs into AssetStore/CottageGardenDecor/Media/raw_v2, plus MANIFEST.md (file → scene → camera → processing).
    /// Staging scenes are saved OUTSIDE the pack (Assets/Editor/CottageGardenDecor/MediaOnly/Scenes, STORE-08); the garden shots use
    /// Media_Garden.unity, a copy of the shipped Demo_CottageGarden (pack scene untouched). Look: shared FMS_Garden_Look profile,
    /// CottageGardenDecorLook lights and Render (HDR, MSAA x8, supersampling, SSAO raised for the shot). Cameras are fitted to the
    /// projected mesh vertices of the shown items (area = the part of the frame the content must fill).
    /// Menu: Tools/Cottage Garden Decor/Media v2/*. The video frames are rendered by CottageGardenDecorVideo.
    /// </summary>
    public static class CottageGardenDecorMedia
    {
        private static PackConfig C => CottageGardenDecorPackBuilder.Config;
        public const string OutDir = "AssetStore/CottageGardenDecor/Media/raw_v2";
        public const string SceneDir = "Assets/Editor/CottageGardenDecor/MediaOnly/Scenes";
        public const string MediaOnly = CottageGardenDecorCatalogScene.MediaOnly;
        private static readonly CultureInfo Inv = CultureInfo.InvariantCulture;
        private static readonly Rect IslandLawn = Rect.MinMaxRect(-10.29f, -8.07f, 10.04f, 8.15f);   // DEM-01 lawn top
        public static readonly Color WarmBg = new Color32(0xF6, 0xF2, 0xEA, 0xFF);                   // vignette backdrop (series CMP shots)
        private const string LookText = "FMS_Garden_Look v2 (Demo/Settings), CottageGardenDecorLook key/fill/ambient, SSAO 0.7";

        // ======================================================================== menus

        [MenuItem("Tools/Cottage Garden Decor/Media v2/All Stills")]
        public static string All() => Garden() + DetailsB() + Closeups() + Card() + Catalog() + Variants() + Technical() + Compositions() + Modules();

        // ======================================================================== garden (copy of the demo scene)

        [MenuItem("Tools/Cottage Garden Decor/Media v2/Garden Shots")]
        public static string Garden() => Garden(null);

        public static string Garden(string only)
        {
            var log = new StringBuilder();
            var root = OpenGarden();
            var hero = root.Find("Clouds_Hero"); if (hero != null) hero.gameObject.SetActive(false);   // placed for the 16:9 Main Camera
            var all = GardenPoints(root);
            void Do(string name, Func<string> f) { if (only == null || only.Split(',').Contains(name)) log.AppendLine(f()); }

            Do("Hero", () => GardenShot(root, "05_Hero", 2400, 1600, all, -8, 40, 31, A(0.05f, 0.95f, 0.06f, 0.95f),
                new[] { ("A", .16f, .90f, 50f, .45f, 10f), ("C", .84f, .90f, 50f, .45f, -15f) },
                "whole garden, island 90 % of the width, gazebo + fountain in the centre"));
            Do("Cover", () => GardenShot(root, "Cover", 1950, 1300, all, 155, 33, 31, A(0.04f, 0.96f, 0.05f, 0.76f),
                new[] { ("A", .14f, .91f, 50f, .45f, 0f), ("B", .86f, .91f, 50f, .45f, -10f) },
                "whole garden from the north-west, gazebo in front as the focus; bottom 24 % calm (island underside + sky) for the plate"));
            Do("Social", () => GardenShot(root, "Social", 1200, 630, all, 8, 38, 31, A(0.12f, 0.88f, 0.08f, 0.92f),
                new[] { ("A", .06f, .80f, 50f, .4f, 0f), ("C", .94f, .80f, 50f, .4f, 10f) },
                "whole garden centred, 12 % side margins survive a crop"));
            Do("AltView", () => GardenShot(root, "10_Demo", 2400, 1600, all, 250, 33, 33, A(0.04f, 0.96f, 0.05f, 0.95f),
                new[] { ("C", .82f, .90f, 50f, .45f, 15f), ("E", .16f, .91f, 50f, .45f, -10f) },
                "demo garden from the east (fountain parterre, wildlife lawn and swing in front)"));

            // details and close shots: mesh points of named instances near a world position
            Do("DetailsA", () =>
            {
                // the iron arch of the pond corner (12 m behind) projects just above the gate garland and reads as an artefact:
                // hidden for this shot only (render review renders_v2, item 5); the saved Media_Garden keeps it
                var iron = root.Find("Comp_WalledPondCorner").GetComponentsInChildren<Transform>(true).Where(t => t.name == "FMS_Garden_Arch_Iron").ToList();
                foreach (var t in iron) t.gameObject.SetActive(false);
                var line = GardenShot(root, "06_DetailsA", 2400, 1600,
                    Near(root, new Vector3(-5.9f, 0, -5.2f), 2.6f), 9, 11.5f, 33, A(0.10f, 0.90f, 0.14f, 0.96f),
                    new[] { ("A", .08f, .93f, 40f, .4f, 0f), ("C", .9f, .9f, 40f, .4f, 15f) },
                    "rose arch entrance: gate arch, climbing roses, garland, planted beds, bushes, edging, gnome; the background iron arch of the pond corner is hidden for this shot (it poked out of the garland)");
                foreach (var t in iron) t.gameObject.SetActive(true);
                return line;
            });
            SaveStage(root, "Media_Garden");
            return log.ToString();
        }

        private static Transform OpenGarden()
        {
            Directory.CreateDirectory(SceneDir);
            var path = SceneDir + "/Media_Garden.unity";
            AssetDatabase.DeleteAsset(path);
            if (!AssetDatabase.CopyAsset(C.DemoDir + "/Scenes/Demo_CottageGarden.unity", path)) throw new IOException("copy " + path);
            EditorSceneManager.OpenScene(path, OpenSceneMode.Single);
            return GameObject.Find(C.Tag + "_Demo").transform;
        }

        private static List<Vector3> GardenPoints(Transform root) =>
            root.Cast<Transform>().Where(t => !t.name.StartsWith("Clouds_") && !t.name.StartsWith("Media_")).SelectMany(t => Points(t.gameObject, 3)).ToList();

        /// <summary>Mesh points of the scene's pack instances (and nested ones) whose bounds centre lies within r (XZ) of p.</summary>
        private static List<Vector3> Near(Transform root, Vector3 p, float r)
        {
            var pts = new List<Vector3>();
            foreach (var mf in root.GetComponentsInChildren<MeshFilter>())
            {
                if (mf.sharedMesh == null || mf.name.EndsWith("_Low1") || mf.name.Contains("Demo_") || mf.GetComponentInParent<Transform>().name.StartsWith("Clouds_")) continue;
                var inst = PrefabUtility.GetNearestPrefabInstanceRoot(mf.gameObject);
                if (inst == null || inst.name.StartsWith("FMS_Garden_Demo_") || inst.name.StartsWith("Comp_")) continue;
                var b = Bounds(inst.transform);
                if (new Vector2(b.center.x - p.x, b.center.z - p.z).magnitude > r) continue;
                var m = mf.transform.localToWorldMatrix; var v = mf.sharedMesh.vertices;
                for (var i = 0; i < v.Length; i += 2) pts.Add(m.MultiplyPoint3x4(v[i]));
            }
            if (pts.Count == 0) throw new InvalidOperationException($"no items near {p}");
            return pts;
        }

        private static string GardenShot(Transform root, string file, int w, int h, List<Vector3> pts, float yaw, float pitch, float fov, Rect area,
            (string letter, float u, float v, float dist, float scale, float rot)[] clouds, string shows)
        {
            var cam = Cam(root, "Cam_" + file, fov, true, Color.black);
            var fit = Fit(cam, pts, yaw, pitch, w / (float)h, area);
            var group = new GameObject("Clouds_" + file).transform;
            group.SetParent(root, false);
            if (clouds != null) foreach (var c in clouds) Cloud(group, cam, w / (float)h, c.letter, c.u, c.v, c.dist, c.scale, c.rot);
            foreach (Transform t in root) if (t.name.StartsWith("Clouds_")) t.gameObject.SetActive(t == group);
            var line = Shot(cam, file, w, h, SceneDir + "/Media_Garden.unity", shows, "sky gradient FMS_Garden_Demo_Sky, haze of the demo scene" + (clouds != null && clouds.Length > 0 ? $", {clouds.Length} clouds" : ""), fit);
            group.gameObject.SetActive(false);
            return line;
        }

        // ======================================================================== card + icon (sky stage)

        [MenuItem("Tools/Cottage Garden Decor/Media v2/Card + Icon")]
        public static string Card()
        {
            var log = new StringBuilder();
            var root = NewStage("Media_CardIcon");
            RenderSettings.skybox = LightSky();
            // Card: the CMP-01 arch group laid out compactly (renders_3 Fix 1): gate arch, climbers both posts, garland, two beds,
            // two rose bushes, gnome
            var card = new GameObject("Card").transform; card.SetParent(root, false);
            Put(card, "STR-01_Gate", 0, 0); Put(card, "PLT-02", -0.72f, 0, 90); Put(card, "PLT-02", 0.72f, 0, -90); Put(card, "PLT-03", 0, 0, 0, 2.40f);
            Put(card, "PLT-01", -2.0f, 0.7f, 15); Put(card, "PLT-01_Pink", 2.0f, 0.7f, -15);
            Put(card, "FLB-01_Planted", -2.0f, 0); Put(card, "FLB-01_Planted", 2.0f, 0); Put(card, "ORN-02", 0.95f, -0.3f, -25);
            var island = Island(card, Bounds(card), 0.3f, 0.3f, 0.15f, 0.06f);
            var cam = Cam(root, "Cam_Card", 30, true, Color.black);
            var fit = Fit(cam, Points(card.gameObject, 2), -4, 21, 1260 / 840f, A(0.08f, 0.92f, 0.05f, 0.64f));
            var clouds = new GameObject("Clouds_Card").transform; clouds.SetParent(root, false);
            Cloud(clouds, cam, 1.5f, "A", .12f, .86f, 30, .40f, 0); Cloud(clouds, cam, 1.5f, "C", .88f, .86f, 30, .38f, 15);
            log.AppendLine(Shot(cam, "Card", 1260, 840, SceneDir + "/Media_CardIcon.unity", "rose arch with the gate (closed), climbing roses, garland, 2 planted beds, 2 rose bushes, gnome on a small demo island; top 64 % content, bottom calm sky for the title plate", "light sky FMS_Garden_Demo_Sky_Light (MediaOnly), 2 clouds", fit));
            clouds.gameObject.SetActive(false);

            // Icon: arch + climbers + garland + two rose bushes on a small island, 76 % of the square
            var icon = new GameObject("Icon").transform; icon.SetParent(root, false); icon.position = new Vector3(100, 0, 0);
            Put(icon, "STR-01_Gate", 0, 0); Put(icon, "PLT-02", -0.72f, 0, 90); Put(icon, "PLT-02", 0.72f, 0, -90); Put(icon, "PLT-03", 0, 0, 0, 2.40f);
            Put(icon, "PLT-01", -1.45f, 0.3f, 15); Put(icon, "PLT-01_Pink", 1.45f, 0.3f, -15);
            Island(icon, Bounds(icon), 0.35f, 0.3f, 0.45f, 0.2f);
            var icam = Cam(root, "Cam_Icon", 30, true, Color.black);
            var ifit = Fit(icam, Points(icon.gameObject, 2), -6, 12, 1f, A(0.12f, 0.88f, 0.12f, 0.88f));
            log.AppendLine(Shot(icam, "IconSource", 1024, 1024, SceneDir + "/Media_CardIcon.unity", "rose arch with the gate, climbing roses, garland, pink + red rose bushes on a small island; ~76 % of the square", "light sky FMS_Garden_Demo_Sky_Light (MediaOnly)", ifit));
            SaveStage(root, "Media_CardIcon");
            return log.ToString();
        }

        // ======================================================================== close-ups (small island dioramas, light sky)

        [MenuItem("Tools/Cottage Garden Decor/Media v2/Closeups 08")]
        public static string Closeups()
        {
            var log = new StringBuilder();
            var root = NewStage("Media_Closeups");
            RenderSettings.skybox = LightSky();
            var sets = new (string file, string shows, float yaw, float pitch, (string id, float x, float z, float rot, float y)[] items)[]
            {
                ("08_Closeup_Swing", "garden swing (animated variant at rest) with tiered topiary, rose bush and hollyhock", 25, 10,
                    new[] { ("FUR-01_Animated", 0f, 0f, 0f, 0f), ("TOP-04", -1.75f, 0.55f, 0f, 0f), ("PLT-01", 1.85f, 0.45f, 0f, 0f), ("PLT-06", 1.75f, 1.2f, 0f, 0f) }),
                ("08_Closeup_IronArchPond", "iron arch behind a 2 × 1 pond (water tiles, edges, corners), rose bushes", 25, 22,
                    new[] { ("STR-02", 0f, 1.35f, 0f, 0f), ("MOD-09", -0.5f, -0.25f, 0f, 0f), ("MOD-09", 0.5f, -0.25f, 0f, 0f),
                            ("MOD-07", -0.5f, -0.75f, 180f, 0f), ("MOD-07", 0.5f, -0.75f, 180f, 0f), ("MOD-07", -0.5f, 0.25f, 0f, 0f), ("MOD-07", 0.5f, 0.25f, 0f, 0f),
                            ("MOD-07", -1f, -0.25f, -90f, 0f), ("MOD-07", 1f, -0.25f, 90f, 0f),
                            ("MOD-08", -1f, -0.75f, 180f, 0f), ("MOD-08", 1f, -0.75f, 90f, 0f), ("MOD-08", 1f, 0.25f, 0f, 0f), ("MOD-08", -1f, 0.25f, -90f, 0f),
                            ("PLT-01_Pink", -1.25f, 1.25f, 0f, 0f), ("PLT-01_White", 1.25f, 1.25f, 0f, 0f) }),
                ("08_Closeup_TopiaryUrn", "planted urn between spiral and rose-standard topiaries, cone topiary behind", 20, 10,
                    new[] { ("ORN-03_Planted", 0f, 0f, 0f, 0f), ("TOP-03", -0.95f, 0.25f, 0f, 0f), ("TOP-01_Rose", 0.95f, 0.2f, 0f, 0f), ("TOP-02", 0.1f, 1.0f, 0f, 0f) }),
                ("08_Closeup_InsectHotelBirdbath", "insect hotel and birdbath with hollyhocks and a gnome", 22, 12,
                    new[] { ("ORN-04", -0.45f, 0.35f, 15f, 0f), ("WTR-03", 0.5f, 0f, 0f, 0f), ("PLT-06_White", -1.25f, 0.75f, 0f, 0f), ("PLT-06", 1.3f, 0.7f, 0f, 0f), ("ORN-02", 0.05f, -0.45f, -20f, 0f) }),
            };
            for (var i = 0; i < sets.Length; i++)
            {
                var g = new GameObject(sets[i].file).transform; g.SetParent(root, false); g.position = new Vector3(i * 50, 0, 0);
                foreach (var it in sets[i].items) Put(g, it.id, it.x, it.z, it.rot, it.y);
                var itemPts = Points(g.gameObject, 2);                  // items only: they fill ~78 % of the frame, the plinth may run out
                Island(g, Bounds(g), 0.35f, 0.35f, 0.35f, 0.1f);
                var cam = Cam(root, "Cam_" + sets[i].file, 28, true, Color.black);
                var fit = Fit(cam, itemPts, sets[i].yaw, sets[i].pitch, 1.5f, A(0.11f, 0.89f, 0.09f, 0.91f));
                log.AppendLine(Shot(cam, sets[i].file, 1200, 800, SceneDir + "/Media_Closeups.unity", sets[i].shows, "light sky FMS_Garden_Demo_Sky_Light (MediaOnly), small demo-island plinth, lit side (key from the camera's left)", fit));
            }
            SaveStage(root, "Media_Closeups");
            return log.ToString();
        }

        // ======================================================================== 07 details B (diorama of the two composition prefabs)

        [MenuItem("Tools/Cottage Garden Decor/Media v2/DetailsB 07")]
        public static string DetailsB()
        {
            var root = NewStage("Media_DetailsB");
            RenderSettings.skybox = LightSky();
            var g = new GameObject("GazeboFountain").transform; g.SetParent(root, false);
            GameObject Cmp(string n) => (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>($"{C.PrefabDir}/CMP/{C.Prefix}Comp_{n}.prefab"), g);
            var gazebo = Cmp("GazeboRetreat"); gazebo.transform.localPosition = Vector3.zero;
            var fountain = Cmp("FountainParterre");
            var gb = Bounds(gazebo.transform); fountain.transform.localPosition = Vector3.zero;
            var fb = Bounds(fountain.transform);
            fountain.transform.localPosition = new Vector3(gb.max.x - fb.min.x + 0.3f, 0, gb.center.z - fb.center.z);
            var itemPts = Points(g.gameObject, 2);                      // items fill the frame; the plinth (ground) may run out of it
            Island(g, Bounds(g), 0.45f, 0.45f, 0.6f, 0.1f);
            var cam = Cam(root, "Cam_07_DetailsB", 28, true, Color.black);
            var fit = Fit(cam, itemPts, 42, 30, 1.5f, A(0.05f, 0.95f, 0.08f, 0.88f));
            var clouds = new GameObject("Clouds").transform; clouds.SetParent(root, false);
            Cloud(clouds, cam, 1.5f, "A", .10f, .90f, 40, .35f, 0); Cloud(clouds, cam, 1.5f, "C", .90f, .90f, 40, .33f, 15);
            var line = Shot(cam, "07_DetailsB", 2400, 1600, SceneDir + "/Media_DetailsB.unity",
                "gazebo retreat (FMS_Garden_Comp_GazeboRetreat) beside the fountain parterre (FMS_Garden_Comp_FountainParterre) on one demo-island plinth, mid shot; nothing cut by the frame",
                "light sky FMS_Garden_Demo_Sky_Light (MediaOnly), 2 clouds", fit);
            SaveStage(root, "Media_DetailsB");
            return line;
        }

        // ======================================================================== catalogue (neutral floor)

        [MenuItem("Tools/Cottage Garden Decor/Media v2/Catalog 14a 14b")]
        public static string Catalog()
        {
            var log = new StringBuilder();
            var root = NewStage("Media_Catalog");
            Floor(root);
            var a = Pack(root, new Vector3(0, 0, 0), new[]
            {
                new[] { "STR-01", "STR-02", "STR-03", "STR-07", "STR-04+STR-05", "STR-06" },
                new[] { "WTR-01", "WTR-02", "WTR-03", "FLB-01", "FLB-02", "FLB-03" },
                new[] { "FUR-01", "FUR-02", "FUR-03", "FUR-04", "FUR-05" },
            }, 0.7f, 0.7f, 1.6f);
            log.AppendLine(CatalogShot(root, a, "14a_Catalog", "structures (STR-01…07, STR-04 + STR-05 assembled), water (WTR-01…03), furniture (FUR-01…05), beds (FLB-01…03): 18 base items"));
            var b = Pack(root, new Vector3(200, 0, 0), new[]
            {
                new[] { "PLT-01", "PLT-02", "PLT-03", "PLT-04", "PLT-05" },
                new[] { "PLT-06", "TOP-01", "TOP-02", "TOP-03", "TOP-04", "ORN-01", "ORN-02" },
                new[] { "ORN-03", "ORN-04", "ORN-05", "MOD-01", "MOD-02", "MOD-03" },
                new[] { "MOD-04", "MOD-05", "MOD-06", "MOD-07", "MOD-08", "MOD-09" },
            }, 0.6f, 0.6f, 1.35f, true);
            log.AppendLine(CatalogShot(root, b, "14b_Catalog", "plants (PLT-01…06), topiary (TOP-01…04), ornaments (ORN-01…05), modules (MOD-01…09): 24 base items, 4 rows balanced by width (5/7/6/6, equal row width)", 20, A(0.05f, 0.95f, 0.08f, 0.92f)));
            SaveStage(root, "Media_Catalog");
            return log.ToString();
        }

        [MenuItem("Tools/Cottage Garden Decor/Media v2/Variants 11a 11b")]
        public static string Variants()
        {
            var log = new StringBuilder();
            var root = NewStage("Media_Variants");
            Floor(root);
            var a = Pack(root, Vector3.zero, new[]
            {
                new[] { "STR-01", "STR-01_White", "STR-01_Gate", "|", "STR-07", "STR-07_White" },
                new[] { "FLB-01", "FLB-02", "FLB-03" },
                new[] { "FLB-01_Planted", "FLB-02_Planted", "FLB-03_Planted" },
                new[] { "FUR-03", "FUR-03_White", "FUR-04", "FUR-04_White", "|", "FUR-05", "FUR-05_Blue" },
            }, 1.0f, 1.3f, 0.9f, true);
            log.AppendLine(CatalogShot(root, a, "11a_Variants", "wood / white / gate arch, obelisk + white; beds empty (row 2) above the same beds planted (row 3): straight, corner, round; bistro table + chair black / white, deck chair red / blue; 4 rows of equal width", 19, A(0.08f, 0.92f, 0.10f, 0.90f), 40));
            var b = Pack(root, new Vector3(200, 0, 0), new[]
            {
                new[] { "PLT-01", "PLT-01_Pink", "PLT-01_White", "|", "PLT-02", "PLT-02_Pink" },
                new[] { "PLT-03", "PLT-03_Pink", "|", "PLT-06", "PLT-06_White" },
                new[] { "TOP-01", "TOP-01_Rose", "|", "ORN-03", "ORN-03_Planted", "|", "ORN-05", "ORN-05_Feeder", "|", "ORN-02", "ORN-02_Blue" },
            }, 0.45f, 0.8f, 1.6f, true);
            log.AppendLine(CatalogShot(root, b, "11b_Variants", "rose bush red / pink / white, climbing rose red / pink, rose garland red / pink, hollyhock pink / white, standard topiary plain / rose, urn empty / planted, shepherd hook basket / feeder, gnome red / blue; 3 rows of equal width (5/4/8 items, balanced by width; variants beside their base)", 20, A(0.06f, 0.94f, 0.10f, 0.90f), 45));
            SaveStage(root, "Media_Variants");
            return log.ToString();
        }

        private static string CatalogShot(Transform root, Transform group, string file, string shows, float fov = 24, Rect? area = null, float pitch = 50)
        {
            var cam = Cam(root, "Cam_" + file, fov, false, CottageGardenDecorCatalogScene.FloorBackground);
            foreach (var lg in group.GetComponentsInChildren<LODGroup>()) lg.ForceLOD(0);
            var fit = Fit(cam, Points(group.gameObject, 2), -4, pitch, 1.5f, area ?? A(0.035f, 0.965f, 0.05f, 0.95f));
            return Shot(cam, file, 2400, 1600, SceneDir + "/" + root.name + ".unity", shows, "neutral catalogue floor FMS_Garden_Media_CatalogFloor (MediaOnly, renders ~#E9E9EC), LOD0 forced", fit);
        }

        // ======================================================================== technical

        [MenuItem("Tools/Cottage Garden Decor/Media v2/Technical 09")]
        public static string Technical()
        {
            var root = NewStage("Media_Technical");
            Floor(root);
            root.Find("Fill_Sky").gameObject.SetActive(false);    // one camera, one light (the key)
            var log = new StringBuilder();
            var set = new GameObject("Gazebos").transform; set.SetParent(root, false);
            foreach (var (x, lod) in new[] { (-2.45f, 0), (2.45f, 1) })
            {
                var go = Put(set, "STR-06", x, 0, 30);
                go.GetComponent<LODGroup>().ForceLOD(lod);
                Wire(go, lod);
            }
            var cam = Cam(root, "Cam_09_Technical", 24, false, CottageGardenDecorCatalogScene.FloorBackground);
            var fit = Fit(cam, Points(set.gameObject, 2), 0, 26, 1.5f, A(0.06f, 0.94f, 0.06f, 0.80f));
            ThickenWire(set, cam, 1600);
            log.AppendLine(Shot(cam, "09_Technical", 2400, 1600, SceneDir + "/Media_Technical.unity",
                "STR-06 Gazebo LOD0 (left) | LOD1 (right), shaded with a wireframe overlay (edge lines of the rendered LOD, 2 px), one camera, one light; bottom 20 % calm floor under each model for the triangle labels (layout step)",
                "neutral catalogue floor, key light only (fill off), LOD forced per instance, wireframe FMS_Garden_Demo_Wire (MediaOnly) drawn 2 px wide (4 copies offset by 1 px in screen space)", fit, 1));
            RemoveManifest("09b_Technical_Wire.png");
            if (File.Exists(OutDir + "/09b_Technical_Wire.png")) File.Delete(OutDir + "/09b_Technical_Wire.png");
            SaveStage(root, "Media_Technical");
            return log.ToString();
        }

        // ======================================================================== compositions + modules (island plinths, warm backdrop)

        [MenuItem("Tools/Cottage Garden Decor/Media v2/Compositions 12")]
        public static string Compositions()
        {
            var log = new StringBuilder();
            var root = NewStage("Media_Compositions");
            var names = new[] { "RoseArchEntrance", "PergolaTerrace", "GazeboRetreat", "FountainParterre", "WalledPondCorner", "WildlifeLawn" };
            for (var i = 0; i < names.Length; i++)
            {
                var g = new GameObject("CMP-0" + (i + 1)).transform; g.SetParent(root, false); g.position = new Vector3(i * 60, 0, 0);
                var cmp = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>($"{C.PrefabDir}/CMP/{C.Prefix}Comp_{names[i]}.prefab"), g);
                cmp.transform.localPosition = Vector3.zero;
                Island(g, Bounds(cmp.transform), 0.45f, 0.45f, 0.5f, 0.08f);
                var cam = Cam(root, "Cam_12_CMP-0" + (i + 1), 30, false, WarmBg);
                var fit = Fit(cam, Points(g.gameObject, 2), -30, 36, 1f, A(0.06f, 0.94f, 0.08f, 0.94f));
                log.AppendLine(Shot(cam, $"12_Compositions_{i + 1}_{names[i]}", 800, 800, SceneDir + "/Media_Compositions.unity",
                    $"composition prefab FMS_Garden_Comp_{names[i]} (CMP-0{i + 1}) on a demo-island plinth", "warm light backdrop #F6F2EA, same camera rule for all six (bearing 150, 36° down, vFOV 30, fitted)", fit));
            }
            SaveStage(root, "Media_Compositions");
            return log.ToString();
        }

        /// <summary>The five modular systems of the Demo_Compositions modules group (layout Demo_Compositions.txt, x - 240):
        /// pond 3 × 2 (water tiles, edges, corners), brick edging ring, lattice screen, stone wall with pillars, pergola + bay with wisteria.</summary>
        private const string ModuleLayout = @"
MOD-09 -5.5 -1.3 0 0|MOD-09 -4.5 -1.3 0 0|MOD-09 -3.5 -1.3 0 0|MOD-09 -5.5 -0.3 0 0|MOD-09 -4.5 -0.3 0 0|MOD-09 -3.5 -0.3 0 0
MOD-07 -5.5 -1.8 180 0|MOD-07 -4.5 -1.8 180 0|MOD-07 -3.5 -1.8 180 0|MOD-07 -5.5 0.2 0 0|MOD-07 -4.5 0.2 0 0|MOD-07 -3.5 0.2 0 0
MOD-07 -6 -1.3 -90 0|MOD-07 -6 -0.3 -90 0|MOD-07 -3 -1.3 90 0|MOD-07 -3 -0.3 90 0
MOD-08 -6 -1.8 180 0|MOD-08 -3 -1.8 90 0|MOD-08 -3 0.2 0 0|MOD-08 -6 0.2 -90 0
MOD-05 -0.1 -2.4 0 0|MOD-05 -0.1 0.6 0 0|MOD-05 -1.6 -0.9 90 0|MOD-05 1.4 -0.9 90 0
MOD-06 -0.6 -1.4 0 0|MOD-06 -0.6 -0.4 90 0|MOD-06 0.4 -0.4 180 0|MOD-06 0.4 -1.4 -90 0
MOD-02 2.3 -1.9 0 0|MOD-01 3.3 -1.9 0 0|MOD-02 4.3 -1.9 0 0|MOD-01 5.3 -1.9 0 0|MOD-02 6.3 -1.9 0 0
MOD-04 -5.8 1.6 0 0|MOD-03 -4.8 1.6 0 0|MOD-04 -3.8 1.6 0 0|MOD-03 -2.8 1.6 0 0|MOD-04 -1.8 1.6 0 0
STR-04 1 3.3 0 0|STR-05 2.5 3.3 180 0|PLT-05 0.3 1.8 0 2.24|PLT-05 1.7 1.8 0 2.24|PLT-05 3.3 1.8 0 2.24|PLT-05 4.7 1.8 0 2.24";

        [MenuItem("Tools/Cottage Garden Decor/Media v2/Modules 13")]
        public static string Modules()
        {
            var root = NewStage("Media_Modules");
            var g = new GameObject("Modules").transform; g.SetParent(root, false);
            foreach (var e in ModuleLayout.Split(new[] { '|', '\n', '\r' }, StringSplitOptions.RemoveEmptyEntries))
            {
                var t = e.Trim().Split(' ');
                Put(g, t[0], F(t[1]), F(t[2]), F(t[3]), F(t[4]));
            }
            Island(g, Bounds(g), 0.7f, 0.7f, 1.0f, 0.08f);
            var cam = Cam(root, "Cam_13_Modules", 28, false, WarmBg);
            var fit = Fit(cam, Points(g.gameObject, 2), -25, 38, 1.5f, A(0.04f, 0.96f, 0.05f, 0.95f));
            var line = Shot(cam, "13_Modules", 2400, 1600, SceneDir + "/Media_Modules.unity",
                "assembled modular systems: pond 3 × 2 (MOD-07 edges, MOD-08 corners, MOD-09 water), brick edging ring (MOD-05 + MOD-06), lattice screen (MOD-01 + MOD-02), stone wall with pillars (MOD-03 + MOD-04), pergola + bay (STR-04 + STR-05) with wisteria (PLT-05)",
                "warm light backdrop #F6F2EA, demo-island plinth", fit);
            SaveStage(root, "Media_Modules");
            return line;
        }

        // ======================================================================== staging helpers

        public static Transform NewStage(string name)
        {
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var root = new GameObject(name).transform;
            var key = new GameObject("Key_Sun").AddComponent<Light>();
            key.type = LightType.Directional; key.transform.SetParent(root, false);
            var fill = new GameObject("Fill_Sky").AddComponent<Light>();
            fill.type = LightType.Directional; fill.transform.SetParent(root, false);
            fill.transform.localRotation = Quaternion.LookRotation(new Vector3(-0.9f, -0.6f, 0.4f)); fill.shadows = LightShadows.None;
            CottageGardenDecorLook.ApplyLights(root);
            CottageGardenDecorLook.Haze(Color.white, 0);
            RenderSettings.skybox = AssetDatabase.LoadAssetAtPath<Material>(C.DemoDir + "/Materials/FMS_Garden_Demo_Sky.mat");
            var volume = new GameObject("Look_Volume").AddComponent<Volume>();
            volume.transform.SetParent(root, false);
            volume.isGlobal = true; volume.priority = 10;
            volume.sharedProfile = AssetDatabase.LoadAssetAtPath<VolumeProfile>(CottageGardenDecorLook.ProfilePath)
                                   ?? throw new FileNotFoundException(CottageGardenDecorLook.ProfilePath);
            return root;
        }

        private static void SaveStage(Transform root, string name)
        {
            Directory.CreateDirectory(SceneDir);
            EditorSceneManager.MarkSceneDirty(root.gameObject.scene);
            EditorSceneManager.SaveScene(root.gameObject.scene, $"{SceneDir}/{name}.unity");
        }

        public static GameObject Put(Transform parent, string id, float x, float z, float rot = 0, float y = 0)
        {
            string path;
            if (id.EndsWith("_Animated")) path = CottageGardenDecorAnimated.PathOf(C.Prefix + C.PrefabNames[id]);
            else path = C.PrefabPath(id);
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(path) ?? throw new FileNotFoundException(path);
            var go = (GameObject)PrefabUtility.InstantiatePrefab(prefab, parent);
            go.transform.localPosition = new Vector3(x, y, z);
            go.transform.localRotation = Quaternion.Euler(0, rot + 180, 0);   // rot 0 faces the camera at -z (layout convention)
            return go;
        }

        /// <summary>Rows of items (back row first) packed left to right with gap (groupGap after a "|"), centred, rows rowGap apart,
        /// every item resting on the floor by its lowest vertex. "STR-04+STR-05" = the pergola with its bay assembled.</summary>
        private static Transform Pack(Transform root, Vector3 origin, string[][] rows, float gap, float groupGap, float rowGap, bool justify = false)
        {
            var group = new GameObject("Pack").transform; group.SetParent(root, false); group.position = origin;
            // pass 1: instantiate, rest on the floor, measure
            var built = new List<List<(Transform t, Bounds b, float gapBefore)>>();
            foreach (var row in rows)
            {
                var items = new List<(Transform, Bounds, float)>();
                var nextGap = 0f;
                foreach (var id in row)
                {
                    if (id == "|") { nextGap = groupGap; continue; }
                    Transform t;
                    if (id == "STR-04+STR-05")
                    {
                        t = new GameObject("STR-04+STR-05").transform; t.SetParent(group, false);
                        Put(t, "STR-04", 0, 0); Put(t, "STR-05", 1.5f, 0, 180);
                    }
                    else t = Put(group, id, 0, 0).transform;
                    t.localPosition = Vector3.zero;
                    var minY = Points(t.gameObject, 1).Min(p => p.y) - origin.y;
                    t.localPosition = new Vector3(0, -minY, 0);
                    items.Add((t, Bounds(t), items.Count == 0 ? 0 : (nextGap > 0 ? nextGap : gap)));
                    nextGap = 0;
                }
                built.Add(items);
            }
            float Natural(List<(Transform t, Bounds b, float g)> r) => r.Sum(i => i.b.size.x + i.g);
            var target = built.Max(Natural);
            // pass 2: place; justified rows spread the spare width evenly over their gaps (equal row widths)
            var z = 0f;
            foreach (var items in built)
            {
                var spare = justify && items.Count > 1 ? (target - Natural(items)) / (items.Count - 1) : 0;
                var width = Natural(items) + spare * (items.Count - 1);
                var x = -width / 2; var depth = items.Max(i => i.b.size.z);
                for (var k = 0; k < items.Count; k++)
                {
                    var (t, b, g) = items[k];
                    if (k > 0) x += g + spare;
                    t.localPosition += new Vector3(x - (b.min.x - origin.x), 0, z - depth / 2 - (b.center.z - origin.z));
                    x += b.size.x;
                }
                z -= depth + rowGap;
            }
            return group;
        }

        private static void Floor(Transform root)
        {
            Directory.CreateDirectory(MediaOnly);
            var path = MediaOnly + "/FMS_Garden_Media_CatalogFloor.mat";
            var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (mat == null) { mat = new Material(Shader.Find("Universal Render Pipeline/Lit")); AssetDatabase.CreateAsset(mat, path); }
            mat.SetColor("_BaseColor", CottageGardenDecorCatalogScene.FloorColor);
            mat.SetFloat("_Smoothness", 0f);
            EditorUtility.SetDirty(mat);
            var floor = GameObject.CreatePrimitive(PrimitiveType.Plane);
            floor.name = "Media_Floor";
            floor.transform.SetParent(root, false);
            floor.transform.position = new Vector3(100, -0.003f, -20);
            floor.transform.localScale = new Vector3(60, 1, 30);
            floor.GetComponent<Renderer>().sharedMaterial = mat;
            Object.DestroyImmediate(floor.GetComponent<Collider>());
        }

        private static Transform Island(Transform parent, Bounds b, float side, float back, float front, float depth)
        {
            var island = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(C.DemoDir + "/Prefabs/FMS_Garden_Demo_Island.prefab"), parent);
            island.name = "Plinth_Island";
            var w = b.size.x + 2 * side; var d = b.size.z + back + front;
            var sx = w / IslandLawn.width; var sz = d / IslandLawn.height;
            var cz = b.center.z + (back - front) / 2;
            island.transform.localScale = new Vector3(sx, depth, sz);
            island.transform.position = new Vector3(b.center.x - IslandLawn.center.x * sx, 0, cz - IslandLawn.center.y * sz);
            return island.transform;
        }

        private static Material LightSky() => AssetDatabase.LoadAssetAtPath<Material>(MediaOnly + "/FMS_Garden_Demo_Sky_Light.mat")
                                              ?? throw new FileNotFoundException(MediaOnly + "/FMS_Garden_Demo_Sky_Light.mat");

        private static void Cloud(Transform parent, Camera cam, float aspect, string letter, float u, float v, float dist, float scale, float rotY)
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>($"{C.DemoDir}/Prefabs/FMS_Garden_Demo_Cloud_{letter}.prefab");
            var cloud = (GameObject)PrefabUtility.InstantiatePrefab(prefab, parent);
            cam.aspect = aspect;
            var ray = cam.ViewportPointToRay(new Vector3(u, v, 0));
            cloud.transform.position = ray.origin + ray.direction * dist;
            cloud.transform.rotation = Quaternion.Euler(0, cam.transform.eulerAngles.y + rotY, 0);
            cloud.transform.localScale = Vector3.one * scale;
        }

        public static Camera Cam(Transform root, string name, float fov, bool sky, Color bg)
        {
            var go = new GameObject(name);
            go.transform.SetParent(root, false);
            var cam = go.AddComponent<Camera>();
            cam.fieldOfView = fov; cam.nearClipPlane = 0.1f; cam.farClipPlane = 500;
            cam.clearFlags = sky ? CameraClearFlags.Skybox : CameraClearFlags.SolidColor;
            cam.backgroundColor = bg;
            cam.enabled = false;                                   // rendered explicitly; staging scenes have no live camera
            var data = go.AddComponent<UniversalAdditionalCameraData>();
            data.renderPostProcessing = true; data.antialiasing = AntialiasingMode.None; data.renderShadows = true;
            return cam;
        }

        /// <summary>Viewport area (x0, x1 from the left; y0, y1 from the TOP) the content must fill.</summary>
        public static Rect A(float x0, float x1, float top, float bottom) => Rect.MinMaxRect(x0, 1 - bottom, x1, 1 - top);

        /// <summary>Camera at yaw/pitch; distance and target so the projected points fill the area on the binding side, centred in it.</summary>
        public static string Fit(Camera cam, List<Vector3> pts, float yaw, float pitch, float aspect, Rect area)
        {
            cam.aspect = aspect;
            var rot = Quaternion.Euler(pitch, yaw, 0);
            var fwd = rot * Vector3.forward;
            var b = new Bounds(pts[0], Vector3.zero); foreach (var p in pts) b.Encapsulate(p);
            var target = b.center;
            Rect v = default;
            for (var pass = 0; pass < 8; pass++)
            {
                float lo = 0.5f, hi = 800;
                for (var i = 0; i < 40; i++)
                {
                    var d = (lo + hi) / 2;
                    cam.transform.SetPositionAndRotation(target - fwd * d, rot);
                    v = Viewport(cam, pts);
                    if (v.width <= area.width && v.height <= area.height) hi = d; else lo = d;
                }
                cam.transform.SetPositionAndRotation(target - fwd * hi, rot);
                v = Viewport(cam, pts);
                var h = 2 * hi * Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad); var w = h * aspect;
                target += cam.transform.right * ((v.center.x - area.center.x) * w) + cam.transform.up * ((v.center.y - area.center.y) * h);
            }
            cam.transform.SetPositionAndRotation(target - fwd * (cam.transform.position - target).magnitude, rot);
            v = Viewport(cam, pts);
            return string.Format(Inv, "content x {0:0.0}–{1:0.0} %, y(top) {2:0.0}–{3:0.0} %", v.xMin * 100, v.xMax * 100, (1 - v.yMax) * 100, (1 - v.yMin) * 100);
        }

        private static Rect Viewport(Camera cam, List<Vector3> pts)
        {
            float x0 = 9, x1 = -9, y0 = 9, y1 = -9;
            foreach (var p in pts)
            {
                var q = cam.WorldToViewportPoint(p);
                if (q.z <= 0.05f) return Rect.MinMaxRect(-5, -5, 5, 5);
                x0 = Mathf.Min(x0, q.x); x1 = Mathf.Max(x1, q.x); y0 = Mathf.Min(y0, q.y); y1 = Mathf.Max(y1, q.y);
            }
            return Rect.MinMaxRect(x0, y0, x1, y1);
        }

        public static List<Vector3> Points(GameObject go, int stride)
        {
            var pts = new List<Vector3>();
            foreach (var mf in go.GetComponentsInChildren<MeshFilter>())
            {
                if (mf.sharedMesh == null || mf.name.EndsWith("_Low1") || mf.name == "Wire") continue;
                if (mf.sharedMesh.GetTopology(0) != MeshTopology.Triangles) continue;
                var m = mf.transform.localToWorldMatrix; var v = mf.sharedMesh.vertices;
                for (var i = 0; i < v.Length; i += stride) pts.Add(m.MultiplyPoint3x4(v[i]));
            }
            return pts;
        }

        private static Bounds Bounds(Transform t)
        {
            var rs = t.GetComponentsInChildren<Renderer>().Where(r => !r.name.EndsWith("_Low1") && r.name != "Wire").ToArray();
            var b = rs[0].bounds;
            foreach (var r in rs) b.Encapsulate(r.bounds);
            return b;
        }

        /// <summary>Shaded wireframe overlay (as the catalogue media): edge lines of the rendered LOD, unlit dark, 4 mm out along the normals.</summary>
        private static void Wire(GameObject go, int lod)
        {
            var mat = AssetDatabase.LoadAssetAtPath<Material>(MediaOnly + "/FMS_Garden_Demo_Wire.mat") ?? throw new FileNotFoundException("Wire mat");
            var lods = go.GetComponent<LODGroup>().GetLODs();
            foreach (var r in lods[lod].renderers)
            {
                var m = r.GetComponent<MeshFilter>().sharedMesh; var v = m.vertices; var n = m.normals; var tri = m.triangles;
                var key = new Dictionary<Vector3Int, int>(); var verts = new List<Vector3>(); var edges = new HashSet<long>(); var idx = new List<int>();
                int Id(int k)
                {
                    var p = v[k]; var q = new Vector3Int(Mathf.RoundToInt(p.x * 2000), Mathf.RoundToInt(p.y * 2000), Mathf.RoundToInt(p.z * 2000));
                    if (!key.TryGetValue(q, out var id)) { id = verts.Count; key[q] = id; verts.Add(p + (n.Length > k ? n[k] * 0.004f : Vector3.zero)); }
                    return id;
                }
                for (var i = 0; i < tri.Length; i += 3)
                    for (var e = 0; e < 3; e++)
                    {
                        int a = Id(tri[i + e]), c = Id(tri[i + (e + 1) % 3]);
                        var lo = Mathf.Min(a, c); var hi = Mathf.Max(a, c);
                        if (edges.Add(((long)lo << 32) | (uint)hi)) { idx.Add(lo); idx.Add(hi); }
                    }
                var lines = new Mesh { indexFormat = IndexFormat.UInt32, name = "Wire_" + r.name };
                lines.SetVertices(verts); lines.SetIndices(idx, MeshTopology.Lines, 0); lines.RecalculateBounds();
                var w = new GameObject("Wire"); w.transform.SetParent(r.transform, false);
                w.AddComponent<MeshFilter>().sharedMesh = lines;
                var wr = w.AddComponent<MeshRenderer>(); wr.sharedMaterial = mat; wr.shadowCastingMode = ShadowCastingMode.Off; wr.receiveShadows = false;
            }
        }

        // ======================================================================== render + manifest

        /// <summary>Line meshes are 1 px wide: add copies shifted by one pixel right, up and diagonally (at the object's distance from
        /// the camera) so the wireframe reads 2 px wide in the final frame (rendered without supersampling).</summary>
        private static void ThickenWire(Transform set, Camera cam, int heightPx)
        {
            foreach (var w in set.GetComponentsInChildren<Transform>().Where(t => t.name == "Wire").ToList())
            {
                var d = Vector3.Dot(w.position - cam.transform.position, cam.transform.forward);
                var px = 2 * d * Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad) / heightPx;
                foreach (var off in new[] { cam.transform.right, cam.transform.up, cam.transform.right + cam.transform.up })
                {
                    var copy = Object.Instantiate(w.gameObject, w.parent);
                    copy.name = "Wire";
                    copy.transform.position = w.position + off * px;
                }
            }
        }

        public static void RemoveManifest(string file)
        {
            var tsv = OutDir + "/.manifest.tsv";
            if (!File.Exists(tsv)) return;
            File.WriteAllLines(tsv, File.ReadAllLines(tsv).Where(l => l.Split('\t')[0] != file));
            var f = File.ReadAllLines(tsv).First().Split('\t');
            Manifest(f[0], f[1], f[2], f[3], f[4], f[5], f[6]);   // rewrites MANIFEST.md
        }

        private static string Shot(Camera cam, string file, int w, int h, string scene, string shows, string bgInfo, string fit, int ss = 2)
        {
            Directory.CreateDirectory(OutDir);
            var path = $"{OutDir}/{file}.png";
            cam.aspect = w / (float)h;
            CottageGardenDecorLook.Render(cam, path, w, h, ss);
            var t = cam.transform;
            Manifest(file + ".png", $"{w}×{h}", scene,
                string.Format(Inv, "{0} pos ({1:0.00}, {2:0.00}, {3:0.00}) rot ({4:0.0}, {5:0.0}, 0) vFOV {6:0.#}", cam.name, t.position.x, t.position.y, t.position.z,
                    t.eulerAngles.x, t.eulerAngles.y, cam.fieldOfView),
                shows, LookText + "; " + bgInfo, $"HDR target, MSAA x8, {ss}× supersampling, downscale + sRGB PNG; no text; {fit}");
            return $"{path}: {fit}";
        }

        public static void Manifest(string file, string size, string scene, string camera, string shows, string look, string processing)
        {
            Directory.CreateDirectory(OutDir);
            var tsv = OutDir + "/.manifest.tsv";
            var rows = new SortedDictionary<string, string>(StringComparer.Ordinal);
            if (File.Exists(tsv))
                foreach (var l in File.ReadAllLines(tsv)) { var k = l.Split('\t')[0]; if (k.Length > 0) rows[k] = l; }
            string Clean(string s) => s.Replace("\t", " ").Replace("\n", " ").Replace("|", "/");
            rows[file] = string.Join("\t", new[] { file, size, scene, camera, shows, look, processing }.Select(Clean));
            File.WriteAllLines(tsv, rows.Values);
            var md = new StringBuilder();
            md.AppendLine("# Cottage Garden Decor — media raw_v2 manifest (STORE-13)");
            md.AppendLine();
            md.AppendLine("Rendered in Unity 6000.3 / URP from the pack prefabs of the STORE rework (portion 3: reworked models, colliders, animated variants).");
            md.AppendLine("Capture code: `Assets/Editor/CottageGardenDecor/CottageGardenDecorMedia.cs` (stills, menu Tools/Cottage Garden Decor/Media v2) and");
            md.AppendLine("`CottageGardenDecorVideo.cs` (video frames); staging scenes in `Assets/Editor/CottageGardenDecor/MediaOnly/Scenes` (outside the pack).");
            md.AppendLine("All frames are clean renders: no text, labels or plates (the layout step adds the Card/Cover plates and the LOD labels of 09).");
            md.AppendLine();
            md.AppendLine("| File | Size | Scene | Camera (position, rotation, vFOV) | Shows (pack prefabs) | Look / background | Processing |");
            md.AppendLine("|---|---|---|---|---|---|---|");
            foreach (var r in rows.Values) md.AppendLine("| " + string.Join(" | ", r.Split('\t')) + " |");
            md.AppendLine();
            md.AppendLine("## Gallery order (render review renders_v2, STORE-14: distinctive details first, catalogues last)");
            md.AppendLine();
            md.AppendLine("05_Hero → 06_DetailsA → 08_Closeup_Swing → 08_Closeup_TopiaryUrn → 08_Closeup_InsectHotelBirdbath → 08_Closeup_IronArchPond →");
            md.AppendLine("07_DetailsB → 12_Compositions (3 × 2 grid of the six 800 × 800 frames) → 10_Demo → 13_Modules → 11a_Variants → 11b_Variants →");
            md.AppendLine("14a_Catalog → 14b_Catalog → 09_Technical (+ LOD labels: STR-06 LOD0 2 314 / LOD1 1 122 tris). Video before the gallery.");
            md.AppendLine("Card, IconSource, Cover and Social are the main images (plates only on Card/Cover, added by the layout step). The 08 close-ups are");
            md.AppendLine("collage panels; the layout step decides how many stills go to the portal gallery. The file order of the table above is not the gallery order.");
            File.WriteAllText(OutDir + "/MANIFEST.md", md.ToString());
        }

        private static float F(string s) => float.Parse(s, Inv);
    }
}
