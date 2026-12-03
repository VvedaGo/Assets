using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Object = UnityEngine.Object;

namespace FarmMachinery.Editor
{
    /// <summary>
    /// Store media of Full, rendered from the pack's prefabs (STORE-13). Stills: the shot layouts of
    /// planning/FarmMachinery/layouts. Video: a scripted Play Mode run of the playable scenes, one PNG per frame
    /// (encode with ffmpeg, see AssetStore/FarmMachinery/Full/Media/MANIFEST.md). Not shipped.
    /// </summary>
    public static class FarmMachineryFullMedia
    {
        public static readonly string[] Layouts =
        {
            "Card_Full", "Cover_Full", "Hero_Full", "Catalog_06_Full", "Catalog_08_ColourVariants",
            "Catalog_08_Poses", "Catalog_09_Technical", "Catalog_11_Harvest", "Catalog_12_Compositions", "Catalog_13_Materials",
        };

        [MenuItem("Tools/Farm Machinery/Full/Media/Render Stills")]
        public static string RenderStills()
        {
            var log = new StringBuilder();
            var only = Environment.GetEnvironmentVariable("FM_LAYOUTS");
            var names = string.IsNullOrEmpty(only) ? Layouts : only.Split(',');
            FarmMachineryRelease.Staged(() =>
            {
                foreach (var name in names)
                {
                    try { log.AppendLine(FarmMachinerySceneBuilder.Build(name)); }
                    catch (Exception e) { log.AppendLine($"{name}: FAILED {e.Message}"); }
                }
                EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
                return string.Empty;
            });
            Debug.Log(log.ToString());
            return log.ToString();
        }

        private static string DetailDir => Environment.GetEnvironmentVariable("FM_DETAILS") ?? "Temp/fm_details";

        /// <summary>Beauty frame and detail frames from the cameras and machines of the shipped Demo_Harvest (not saved).</summary>
        [MenuItem("Tools/Farm Machinery/Full/Media/Render Details")]
        public static void RenderDetails()
        {
            Directory.CreateDirectory(DetailDir);
            var scene = EditorSceneManager.OpenScene(FarmMachineryRelease.ScenePath("Demo_Harvest"), OpenSceneMode.Single);
            var all = scene.GetRootGameObjects().SelectMany(g => g.GetComponentsInChildren<Transform>(true)).ToArray();
            var camera = all.Select(t => t.GetComponent<Camera>()).First(c => c != null && c.isActiveAndEnabled);
            FarmMachinerySceneBuilder.RenderShot(camera, $"{DetailDir}/overview.png", 2400, 1600);
            var beauty = all.Select(t => t.GetComponent<Camera>()).FirstOrDefault(c => c != null && c.name.Contains("Beauty"));
            if (beauty != null)
            {
                var active = beauty.gameObject.activeSelf;
                beauty.gameObject.SetActive(true);
                // tighter than the scene camera: the trailer and the tractor at the top edge of its frame stay outside (STORE-24)
                beauty.aspect = 1.5f;
                var rotation = beauty.transform.rotation;
                var fov = beauty.fieldOfView;
                beauty.transform.rotation = Quaternion.LookRotation(beauty.ViewportPointToRay(new Vector3(0.4225f, 0.4546f, 0f)).direction);
                beauty.fieldOfView = 2f * Mathf.Atan(Mathf.Tan(fov * 0.5f * Mathf.Deg2Rad) * 0.87f) * Mathf.Rad2Deg;
                FarmMachinerySceneBuilder.RenderShot(beauty, $"{DetailDir}/beauty.png", 2400, 1600);
                beauty.transform.rotation = rotation;
                beauty.fieldOfView = fov;
                beauty.ResetAspect();
                beauty.gameObject.SetActive(active);
            }
            // detail panels: offset and look-at point in the local space of one machine of the scene
            var panels = new (string Name, string Machine, Vector3 Eye, Vector3 Look, float Fov)[]
            {
                ("cab", "FMS_Mach_Combine", new Vector3(-5.2f, 4.2f, 7.4f), new Vector3(-0.3f, 2.7f, 2.2f), 32f),
                ("header", "FMS_Mach_Header_Grain", new Vector3(-5.0f, 2.8f, 3.8f), new Vector3(-0.2f, 0.8f, 0f), 50f),
                ("baler", "Pickup_Rotor", new Vector3(5.2f, 5.2f, -4.6f), new Vector3(0f, 1.5f, -0.7f), 34f),
                ("forage", "FMS_Mach_ForageHarvester", new Vector3(-9.2f, 5.6f, 4.0f), new Vector3(0f, 2.1f, 0.8f), 46f),
            };
            foreach (var panel in panels)
            {
                // a machine is found by its name, or by a part that only it has (nested instances in compositions keep part names)
                var machine = all.FirstOrDefault(t => t.name.StartsWith(panel.Machine));
                if (machine != null && !machine.name.StartsWith("FMS_"))
                    machine = PrefabUtility.GetNearestPrefabInstanceRoot(machine.gameObject).transform;
                if (machine == null)
                {
                    Debug.LogError($"[FullMedia] {panel.Machine} not in Demo_Harvest");
                    continue;
                }
                camera.transform.position = machine.TransformPoint(panel.Eye);
                camera.transform.LookAt(machine.TransformPoint(panel.Look));
                camera.fieldOfView = panel.Fov;
                camera.nearClipPlane = 0.1f;
                FarmMachinerySceneBuilder.RenderShot(camera, $"{DetailDir}/{panel.Name}.png", 1200, 800);
            }
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        }

        // ------------------------------------------------------------------ icon

        /// <summary>
        /// Item render for the store icon in the style of the Lite icon: combine with the grain header on the dark backdrop of the
        /// series, lit as the catalogue scene. The scene is not saved; framing and badge are done by build_media_full.py.
        /// </summary>
        [MenuItem("Tools/Farm Machinery/Full/Media/Render Icon")]
        public static void RenderIcon()
        {
            var folder = Environment.GetEnvironmentVariable("FM_ICON") ?? "AssetStore/FarmMachinery/Full/Media/rework/stills";
            var scene = EditorSceneManager.OpenScene(FarmMachineryRelease.ScenePath("Demo_Catalog"), OpenSceneMode.Single);
            var root = scene.GetRootGameObjects().First(g => g.name == FarmMachineryPackBuilder.Config.Tag + "_Demo").transform;
            var camera = root.GetComponentsInChildren<Camera>().First(c => c.isActiveAndEnabled);
            foreach (var t in root.GetComponentsInChildren<Transform>(true).Where(t => t != null && PrefabUtility.IsOutermostPrefabInstanceRoot(t.gameObject)).ToArray())
                t.gameObject.SetActive(false);
            var backdrop = root.Find("Backdrop_Ground");
            if (backdrop != null) backdrop.gameObject.SetActive(false);

            GameObject Item(string id)
            {
                var path = $"{FarmMachineryRelease.FullRoot}/Art/Prefabs/{id.Split('-')[0]}/{FarmMachineryCatalog.Prefix}{FarmMachineryCatalog.Item(id).Name}.prefab";
                var go = (GameObject)PrefabUtility.InstantiatePrefab(FarmMachineryFullBuilder.Load(path), scene);
                foreach (var lod in go.GetComponentsInChildren<LODGroup>()) lod.ForceLOD(0);
                return go;
            }

            var combine = Item("HRV-01");
            combine.transform.SetPositionAndRotation(Vector3.zero, Quaternion.Euler(0f, 218f, 0f));
            var header = Item("ATT-03");
            FarmMachineryCatalog.Attach(FarmMachineryCatalog.Require(combine, "Feeder_Front"), header, "Feeder_Rear");

            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = new Color32(0x17, 0x3C, 0x45, 0xFF);
            camera.fieldOfView = 28f;
            camera.nearClipPlane = 0.1f;
            var points = new[] { combine, header }.SelectMany(g => g.GetComponentsInChildren<MeshFilter>().Where(f => !f.name.EndsWith("_Low1"))
                .SelectMany(f => f.sharedMesh.vertices.Select(v => f.transform.TransformPoint(v)))).ToArray();
            var rotation = Quaternion.Euler(25f, 0f, 0f);
            var tan = Mathf.Tan(camera.fieldOfView * 0.5f * Mathf.Deg2Rad);
            var from = rotation * new Vector3(0f, 0f, -40f);
            for (var pass = 0; pass < 30; pass++)                       // centre the silhouette and fill 92 % of the square
            {
                var local = points.Select(p => Quaternion.Inverse(rotation) * (p - from)).ToArray();
                float minU = local.Min(p => p.x / (p.z * tan)), maxU = local.Max(p => p.x / (p.z * tan));
                float minV = local.Min(p => p.y / (p.z * tan)), maxV = local.Max(p => p.y / (p.z * tan));
                var depth = local.Average(p => p.z);
                var size = Mathf.Max(maxU - minU, maxV - minV) * 0.5f / 0.92f;
                from += rotation * new Vector3((minU + maxU) * 0.5f * tan * depth, (minV + maxV) * 0.5f * tan * depth, depth * (1f - size));
            }
            camera.transform.SetPositionAndRotation(from, rotation);
            camera.farClipPlane = 300f;
            FarmMachinerySceneBuilder.RenderShot(camera, $"{folder}/Icon_Full_Icon.png", 1024, 1024);
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        }

        // ------------------------------------------------------------------ animation showcase

        private const float ShowSeconds = 2.9f;

        /// <summary>
        /// Animated machines of the pack in turn (the Full ones and four of Lite), posed only by the shipped clips: the looping
        /// clip at normal speed, one whole mechanism clip per shot. Field of Demo_HarvestPlay; one JPG per frame into
        /// FM_FRAMES. Edit mode, the scene is not saved.
        /// </summary>
        [MenuItem("Tools/Farm Machinery/Full/Media/Render Animation Showcase")]
        public static void AnimationShowcase()
        {
            Directory.CreateDirectory(FrameDir);
            var scene = EditorSceneManager.OpenScene(FarmMachineryRelease.ScenePath(FarmMachineryFullScenes.HarvestScene), OpenSceneMode.Single);
            var all = scene.GetRootGameObjects().SelectMany(g => g.GetComponentsInChildren<Transform>(true)).ToArray();
            Object.DestroyImmediate(all.First(t => t.name == "Playground").gameObject);
            var camera = scene.GetRootGameObjects().SelectMany(g => g.GetComponentsInChildren<Camera>(true)).First(c => c.CompareTag("MainCamera"));
            // viewing direction in the machine's space, chosen so that its moving parts face the camera
            var shots = new (string Id, Vector3 View, float Zoom, string Loop, string Cycle)[]
            {
                ("HRV-01", new Vector3(-0.85f, 0.48f, 0.30f), 0.70f, "Work", "Cycle"), ("TRC-02", new Vector3(-0.70f, 0.40f, 0.70f), 0.72f, "Drive", "Steer"),
                ("HRV-03", new Vector3(-0.80f, 0.42f, -0.45f), 0.72f, "Work", "Cycle"), ("IMP-01", new Vector3(-0.72f, 0.50f, -0.68f), 0.82f, "Rolling", "TurnOver"),
                ("HRV-02", new Vector3(-0.75f, 0.38f, -0.62f), 0.72f, "Work", "Cycle"), ("IMP-03", new Vector3(-0.45f, 0.48f, -0.85f), 0.66f, "Rolling", "Booms"),
                ("IMP-07", new Vector3(-0.45f, 0.45f, 0.80f), 0.70f, "Work", "Cycle"), ("TRL-01", new Vector3(-0.82f, 0.45f, -0.52f), 0.72f, "Rolling", "TipBody"),
                ("ATT-04", new Vector3(-0.45f, 0.70f, 0.70f), 0.68f, "Work", "Cycle"), ("ATT-03", new Vector3(-0.50f, 0.55f, 0.75f), 0.68f, "Work", "Cycle"),
                ("ATT-05", new Vector3(-0.40f, 0.45f, 0.85f), 0.74f, "Work", "Cycle"), ("TRL-05", new Vector3(-0.65f, 0.42f, 0.70f), 0.70f, "Work", "Cycle"),
                ("TRL-06", new Vector3(-0.85f, 0.52f, 0.35f), 0.68f, "Work", "Cycle"), ("EQP-02", new Vector3(0.30f, 0.30f, 0.92f), 0.74f, "Work", "Cycle"),
                ("EQP-01", new Vector3(0.92f, 0.30f, -0.20f), 0.52f, "Work", "Cycle"), ("TRL-04", new Vector3(-0.62f, 0.50f, -0.75f), 0.52f, "Work", "Cycle"),
            };
            var frame = 0;
            foreach (var (id, view, zoom, loopName, cycleName) in shots)
            {
                var item = FarmMachineryCatalog.Item(id);
                var name = FarmMachineryCatalog.Prefix + item.Name;
                var prefabDir = item.Lite ? FarmMachineryAnimations.PrefabDir : FarmMachineryFullBuilder.AnimatedDir;
                var clipDir = item.Lite ? FarmMachineryAnimations.ClipDir : FarmMachineryFullBuilder.AnimationDir;
                var prefab = FarmMachineryFullBuilder.Load($"{prefabDir}/{name}_Animated.prefab");
                var go = (GameObject)PrefabUtility.InstantiatePrefab(prefab, scene);
                go.transform.SetPositionAndRotation(new Vector3(-6f, 0.02f, -8f), Quaternion.identity);
                foreach (var lod in go.GetComponentsInChildren<LODGroup>()) lod.ForceLOD(0);
                var loop = AssetDatabase.LoadAssetAtPath<AnimationClip>($"{clipDir}/{name}_{loopName}.anim");
                var cycle = AssetDatabase.LoadAssetAtPath<AnimationClip>($"{clipDir}/{name}_{cycleName}.anim");
                if (loop == null && cycle == null) throw new InvalidOperationException($"{name}: no clips {loopName} / {cycleName}");

                void Pose(float t)
                {
                    if (loop != null) loop.SampleAnimation(go, Mathf.Repeat(t, loop.length));
                    if (cycle != null) cycle.SampleAnimation(go, Mathf.Repeat(t / ShowSeconds * cycle.length, cycle.length));
                }

                // frame the machine so that it fits both at rest and fully moved
                Pose(0f);
                var bounds = Bounds(go);
                Pose(ShowSeconds * 0.5f);
                bounds.Encapsulate(Bounds(go));
                const float fov = 32f;
                var distance = bounds.extents.magnitude / Mathf.Sin(fov * 0.5f * Mathf.Deg2Rad) * zoom;
                // the auger drive and the trailer boards are small: look at their end of the machine
                if (id == "EQP-01") bounds.center = FarmMachineryCatalog.Require(go, "Pulley_Drive").position * 0.65f + bounds.center * 0.35f;
                if (id == "TRL-04") bounds.center = FarmMachineryCatalog.Require(go, "Board_L").position * 0.55f + bounds.center * 0.45f;
                var count = Mathf.RoundToInt(ShowSeconds * Fps);
                for (var i = 0; i < count; i++)
                {
                    Pose(i * Step);
                    var turn = Quaternion.Euler(0f, Mathf.Lerp(-9f, 9f, (float)i / (count - 1)), 0f);
                    camera.transform.position = bounds.center + turn * view.normalized * distance;
                    camera.transform.LookAt(bounds.center);
                    camera.fieldOfView = fov;
                    camera.nearClipPlane = 0.1f;
                    _frame = frame++;
                    CaptureFrom(camera);
                }
                Object.DestroyImmediate(go);
            }
            Debug.Log($"[FullShowcase] {frame} frames, {shots.Length} machines");
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        }

        private static Bounds Bounds(GameObject go)
        {
            var first = true;
            var b = new Bounds();
            foreach (var filter in go.GetComponentsInChildren<MeshFilter>().Where(f => !f.name.EndsWith("_Low1")))
                foreach (var vertex in filter.sharedMesh.vertices)
                {
                    var p = filter.transform.TransformPoint(vertex);
                    if (first) { b = new Bounds(p, Vector3.zero); first = false; }
                    else b.Encapsulate(p);
                }
            return b;
        }

        // ------------------------------------------------------------------ video

        private const int Fps = 30;
        private const float Step = 1f / Fps;
        private static string FrameDir => Environment.GetEnvironmentVariable("FM_FRAMES") ?? "Temp/fm_video";
        private static IEnumerator _run;
        private static int _frame, _waiting;
        private static bool _optionsEnabled;
        private static EnterPlayModeOptions _options;
        private static RenderTexture _target;
        private static Texture2D _image;

        /// <summary>Batch run: -executeMethod FarmMachinery.Editor.FarmMachineryFullMedia.Video (without -quit).</summary>
        public static void Video() => Record(Film());

        /// <summary>Opening of the store video: the combine picks up its header, then the view from the cab while driving.</summary>
        public static void Intro() => Record(Opening());

        private static void Record(IEnumerable film)
        {
            _optionsEnabled = EditorSettings.enterPlayModeOptionsEnabled;
            _options = EditorSettings.enterPlayModeOptions;
            EditorSettings.enterPlayModeOptionsEnabled = true;
            EditorSettings.enterPlayModeOptions = EnterPlayModeOptions.DisableDomainReload;
            Directory.CreateDirectory(FrameDir);
            EditorSceneManager.OpenScene(FarmMachineryRelease.ScenePath(FarmMachineryFullScenes.HarvestScene));
            _frame = 0;
            _run = film.GetEnumerator();
            EditorApplication.update += Pump;
            EditorApplication.isPlaying = true;
        }

        private static void Pump()
        {
            if (!EditorApplication.isPlaying)
            {
                if (++_waiting > 20000) Finish(1);
                return;
            }
            if (!EditorApplication.isPaused)
            {
                Time.captureDeltaTime = Step;
                EditorApplication.isPaused = true;
            }
            EditorApplication.Step();
            bool more;
            try { more = _run.MoveNext(); }
            catch (Exception e)
            {
                Debug.LogError(e);
                Finish(1);
                return;
            }
            if (!more) Finish(0);
        }

        private static void Finish(int code)
        {
            Debug.Log($"[FullVideo] {_frame} frames, exit {code}");
            EditorApplication.update -= Pump;
            Time.captureDeltaTime = 0f;
            EditorSettings.enterPlayModeOptionsEnabled = _optionsEnabled;
            EditorSettings.enterPlayModeOptions = _options;
            EditorApplication.isPaused = false;
            EditorApplication.isPlaying = false;
            EditorApplication.Exit(code);
        }

        private static void Capture() => CaptureFrom(Camera.main);

        private static void CaptureFrom(Camera camera)
        {
            if (_target == null)
            {
                _target = new RenderTexture(1920, 1080, 24) { antiAliasing = 4 };
                _image = new Texture2D(1920, 1080, TextureFormat.RGB24, false);
            }
            camera.targetTexture = _target;
            camera.Render();
            RenderTexture.active = _target;
            _image.ReadPixels(new Rect(0, 0, 1920, 1080), 0, 0);
            _image.Apply();
            File.WriteAllBytes($"{FrameDir}/f{_frame++:00000}.jpg", _image.EncodeToJPG(95));
            camera.targetTexture = null;
            RenderTexture.active = null;
        }

        /// <summary>Camera orbiting the subject from yaw a to yaw b (degrees around it), looking a little above its root.</summary>
        private static void Orbit(Transform subject, float a, float b, float t, float distance, float height, float look)
        {
            var camera = Camera.main;
            var yaw = subject.eulerAngles.y + Mathf.Lerp(a, b, Mathf.SmoothStep(0f, 1f, t));
            var offset = Quaternion.Euler(0f, yaw, 0f) * new Vector3(0f, 0f, distance);
            camera.transform.position = subject.position + offset + Vector3.up * height;
            camera.transform.LookAt(subject.position + Vector3.up * look);
            camera.fieldOfView = 36f;
            camera.nearClipPlane = 0.1f;
        }

        private static Transform Child(Component root, string name) => root.GetComponentsInChildren<Transform>(true).First(t => t.name == name);

        private static IEnumerable Shot(float seconds, Action<float, float> frame)
        {
            var count = Mathf.RoundToInt(seconds * Fps);
            for (var i = 0; i < count; i++)
            {
                frame(i * Step, (float)i / (count - 1));
                yield return null;
                Capture();
            }
        }

        private static IEnumerable Opening()
        {
            for (var i = 0; i < 15; i++) yield return null;
            Object.FindFirstObjectByType<FarmHarvestDemo>().enabled = false;
            var combine = Object.FindObjectsByType<FarmHarvester>(FindObjectsSortMode.None).First(h => h.name.Contains("Combine"));

            void Tick(float throttle)
            {
                Physics.SyncTransforms();
                combine.Tick(new FarmDriveInput { Throttle = throttle, Brake = Mathf.Approximately(throttle, 0f) }, true, Step);
            }

            combine.ToggleHeader();
            foreach (var x in Shot(3f, (s, t) => { Tick(0f); Orbit(combine.transform, 30f, 52f, t, 17f, 6f, 1.5f); })) yield return x;
            combine.ToggleLift();
            combine.ToggleWork();
            for (var i = 0; i < 45; i++) { Tick(0f); yield return null; }
            var seat = Child(combine, "Seat");
            foreach (var x in Shot(5f, (s, t) =>
                     {
                         Tick(0.5f);
                         var camera = Camera.main;
                         camera.transform.position = seat.position + combine.transform.TransformDirection(new Vector3(0f, 0.85f, -0.12f));
                         var side = Mathf.Lerp(-0.9f, 0.9f, Mathf.SmoothStep(0f, 1f, t));          // the driver looks across the header
                         camera.transform.LookAt(combine.transform.TransformPoint(new Vector3(side, 0.6f, 8.5f)));
                         camera.fieldOfView = 68f;
                         camera.nearClipPlane = 0.05f;
                     })) yield return x;
        }

        private static IEnumerable Film()
        {
            for (var i = 0; i < 15; i++) yield return null;
            Object.FindFirstObjectByType<FarmHarvestDemo>().enabled = false;
            var harvesters = Object.FindObjectsByType<FarmHarvester>(FindObjectsSortMode.None);
            var combine = harvesters.First(h => h.name.Contains("Combine"));
            var forage = harvesters.First(h => h.name.Contains("Forage"));

            void Tick(FarmHarvester h, float throttle, float steer)
            {
                Physics.SyncTransforms();
                h.Tick(new FarmDriveInput { Throttle = throttle, Steer = steer, Brake = Mathf.Approximately(throttle, 0f) }, true, Step);
            }

            // 1. the combine picks up the grain header, lifts it and starts working
            combine.ToggleHeader();
            foreach (var x in Shot(2.5f, (s, t) => { Tick(combine, 0f, 0f); Orbit(combine.transform, 35f, 55f, t, 17f, 6f, 1.5f); })) yield return x;
            combine.ToggleLift();
            combine.ToggleWork();
            foreach (var x in Shot(5f, (s, t) => { Tick(combine, s > 1f ? 0.55f : 0f, 0f); Orbit(combine.transform, 55f, 20f, t, 16f, 5f, 1.4f); })) yield return x;
            // 2. unload auger, tank covers, service panels
            combine.ToggleWork();
            combine.Unload.Toggle();
            combine.Service.Toggle();
            foreach (var x in Shot(5f, (s, t) => { Tick(combine, 0f, 0f); Orbit(combine.transform, -50f, -125f, t, 15f, 7f, 2f); })) yield return x;
            // 3. forage harvester: pickup header, then the spout swings
            forage.ToggleHeader();
            forage.ToggleWork();
            foreach (var x in Shot(3.5f, (s, t) => { Tick(forage, 0.5f, 0f); Orbit(forage.transform, 25f, 50f, t, 13f, 4f, 1.3f); })) yield return x;
            forage.Unload.Toggle();
            forage.Service.Toggle();
            foreach (var x in Shot(4f, (s, t) => { Tick(forage, 0f, 0f); Orbit(forage.transform, -60f, -110f, t, 15f, 7f, 2.2f); })) yield return x;
            // 4. grain bin
            var bin = Object.FindObjectsByType<FarmMechanism>(FindObjectsSortMode.None).First(m => m.name.Contains("GrainBin"));
            bin.Toggle();
            foreach (var x in Shot(3.5f, (s, t) => Orbit(bin.transform, -25f, 25f, t, 17f, 6.5f, 2.8f))) yield return x;

            // 5. towed machines in the yard scene
            EditorSceneManager.LoadSceneInPlayMode(FarmMachineryRelease.ScenePath(FarmMachineryFullScenes.YardScene),
                new UnityEngine.SceneManagement.LoadSceneParameters());
            for (var i = 0; i < 15; i++) yield return null;
            Object.FindFirstObjectByType<FarmDemoController>().enabled = false;
            var tractor = Object.FindObjectsByType<FarmVehicle>(FindObjectsSortMode.None).First(v => !v.name.Contains("Blue"));
            var implements = Object.FindObjectsByType<FarmImplement>(FindObjectsSortMode.None);
            var home = tractor.transform.position;
            var parked = implements.ToDictionary(i => i, i => (i.transform.position, i.transform.rotation));
            foreach (var (name, seconds) in new[] { ("HayRake", 4.5f), ("Baler_Round", 4.5f), ("GrainCart_Full", 4f), ("Trailer_Bale_Hitchable", 3.5f) })
            {
                var implement = implements.First(i => i.name.Contains(name));
                var fork = Child(tractor, "Hitch_Rear");
                var offset = -tractor.transform.InverseTransformPoint(fork.position).z;
                tractor.transform.SetPositionAndRotation(new Vector3(implement.CouplingPoint.position.x, 0.02f, implement.CouplingPoint.position.z - 0.6f - offset), Quaternion.Euler(0f, 180f, 0f));
                Physics.SyncTransforms();
                tractor.Hitch.ToggleCoupling();
                for (var i = 0; i < 20; i++)
                {
                    tractor.Tick(new FarmDriveInput { Brake = true }, true, Step);
                    yield return null;
                }
                for (var i = 0; i < 90; i++)                      // pull clear of the parking row, off camera
                {
                    Physics.SyncTransforms();
                    tractor.Tick(new FarmDriveInput { Throttle = 1f }, true, Step);
                    yield return null;
                }
                var mechanismStarted = false;
                var rake = name == "HayRake" || name == "Baler_Round";
                foreach (var x in Shot(seconds, (s, t) =>
                         {
                             Physics.SyncTransforms();
                             var drive = rake && s > 2.4f;
                             tractor.Tick(drive ? new FarmDriveInput { Throttle = 0.4f } : new FarmDriveInput { Brake = true }, true, Step);
                             if (!mechanismStarted && s > 0.4f)
                             {
                                 implement.Mechanism.Toggle();
                                 mechanismStarted = true;
                             }
                             Orbit(implement.transform, name.Contains("Baler") ? 105f : 55f, name.Contains("Baler") ? 140f : 100f, t, 13f, 5f, 1.1f);
                         })) yield return x;
                tractor.Hitch.DetachLast();
                implement.transform.SetPositionAndRotation(parked[implement].Item1 + Vector3.forward * 60f, parked[implement].Item2);
                tractor.transform.SetPositionAndRotation(home, Quaternion.Euler(0f, 90f, 0f));
            }
        }
    }
}
