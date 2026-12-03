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
            "Icon_Full", "Card_Full", "Cover_Full", "Hero_Full", "Catalog_06_Full", "Catalog_08_ColourVariants",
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
                FarmMachinerySceneBuilder.RenderShot(beauty, $"{DetailDir}/beauty.png", 2400, 1600);
                beauty.gameObject.SetActive(active);
            }
            // detail panels: offset and look-at point in the local space of one machine of the scene
            var panels = new (string Name, string Machine, Vector3 Eye, Vector3 Look, float Fov)[]
            {
                ("cab", "FMS_Mach_Combine", new Vector3(-5.2f, 4.2f, 7.4f), new Vector3(-0.3f, 2.7f, 2.2f), 32f),
                ("header", "FMS_Mach_Header_Grain", new Vector3(-5.0f, 2.8f, 3.8f), new Vector3(-1.4f, 0.8f, 0f), 34f),
                ("baler", "Pickup_Rotor", new Vector3(5.2f, 5.2f, -4.6f), new Vector3(0f, 1.5f, -0.7f), 34f),
                ("forage", "FMS_Mach_ForageHarvester", new Vector3(-8.0f, 5.0f, 3.5f), new Vector3(0f, 2.6f, -0.6f), 34f),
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
        public static void Video()
        {
            _optionsEnabled = EditorSettings.enterPlayModeOptionsEnabled;
            _options = EditorSettings.enterPlayModeOptions;
            EditorSettings.enterPlayModeOptionsEnabled = true;
            EditorSettings.enterPlayModeOptions = EnterPlayModeOptions.DisableDomainReload;
            Directory.CreateDirectory(FrameDir);
            EditorSceneManager.OpenScene(FarmMachineryRelease.ScenePath(FarmMachineryFullScenes.HarvestScene));
            _frame = 0;
            _run = Film();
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

        private static void Capture()
        {
            var camera = Camera.main;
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

        private static IEnumerator Film()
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
                tractor.transform.SetPositionAndRotation(new Vector3(implement.FrontPoint.position.x, 0.02f, implement.FrontPoint.position.z - 0.6f - offset), Quaternion.Euler(0f, 180f, 0f));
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
