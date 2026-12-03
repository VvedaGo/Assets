// Play Mode check of the eight shipped demo scenes of the Full package in a clean project (batchmode works: frames are stepped).
//   Unity -projectPath <p> -fmPlay <out dir> -logFile <log>
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using FarmMachinery;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

[InitializeOnLoad]
public static class FMPlayFull
{
    static readonly string[] Scenes = { "Demo_Playground", "Demo_Animations", "Demo_FieldWork", "Demo_Catalog_Lite",
        "Demo_HarvestPlay", "Demo_FullYard", "Demo_Harvest", "Demo_Catalog" };
    static string OutDir => Arg("-fmPlay");
    static int _frames;

    static string Arg(string name)
    {
        var a = System.Environment.GetCommandLineArgs();
        var i = System.Array.IndexOf(a, name);
        return i >= 0 && i + 1 < a.Length ? a[i + 1] : null;
    }

    static FMPlayFull()
    {
        if (OutDir == null) return;
        Application.logMessageReceived += (msg, st, type) =>
        {
            if (type == LogType.Error || type == LogType.Exception || type == LogType.Assert) Append($"ERROR in {SessionState.GetInt("fm", 0)}: {msg}");
        };
        EditorApplication.update += Tick;
    }

    static void Append(string line)
    {
        Directory.CreateDirectory(OutDir);
        File.AppendAllText(Path.Combine(OutDir, "play.txt"), line + "\n");
    }

    static void Tick()
    {
        if (EditorApplication.isCompiling || EditorApplication.isUpdating) return;
        var index = SessionState.GetInt("fm", 0);
        if (!EditorApplication.isPlayingOrWillChangePlaymode)
        {
            if (index >= Scenes.Length) { Append("done"); EditorApplication.Exit(0); return; }
            EditorSceneManager.OpenScene($"Assets/FarmMachinery/{(index < 4 ? "Lite" : "Full")}/Demo/Scenes/{Scenes[index]}.unity");
            _frames = 0;
            EditorApplication.EnterPlaymode();
            return;
        }
        // batchmode: frames do not advance by themselves, the paused player is stepped with a fixed time step
        if (Application.isBatchMode && EditorApplication.isPlaying)
        {
            if (!EditorApplication.isPaused) { Time.captureDeltaTime = 0.02f; EditorApplication.isPaused = true; }
            EditorApplication.Step();
        }
        if (!EditorApplication.isPlaying || Time.frameCount < 90 || ++_frames != 1) return;
        try { Check(Scenes[index]); }
        catch (System.Exception e) { Append($"ERROR {Scenes[index]}: {e}"); }
        SessionState.SetInt("fm", index + 1);
        EditorApplication.ExitPlaymode();
    }

    static void Check(string scene)
    {
        var cameras = Object.FindObjectsByType<Camera>(FindObjectsSortMode.None);
        var line = new StringBuilder($"{scene}: frame {Time.frameCount}, enabled cameras {cameras.Length}, animators {Object.FindObjectsByType<Animator>(FindObjectsSortMode.None).Length}");
        if (scene == "Demo_Playground") line.Append(Play());
        if (scene == "Demo_HarvestPlay") line.Append(Harvest());
        Append(line.ToString());
        var camera = Camera.main;
        var texture = new RenderTexture(1600, 900, 24);
        camera.targetTexture = texture;
        camera.Render();
        RenderTexture.active = texture;
        var image = new Texture2D(1600, 900, TextureFormat.RGB24, false);
        image.ReadPixels(new Rect(0, 0, 1600, 900), 0, 0);
        var magenta = image.GetPixels32().Count(c => c.r > 230 && c.g < 30 && c.b > 230);
        File.WriteAllBytes(Path.Combine(OutDir, scene + ".png"), image.EncodeToPNG());
        camera.targetTexture = null;
        RenderTexture.active = null;
        Append($"{scene}: magenta pixels {magenta}");
    }

    static string Harvest()
    {
        Object.FindFirstObjectByType<FarmHarvestDemo>().enabled = false;
        var line = new StringBuilder();
        foreach (var harvester in Object.FindObjectsByType<FarmHarvester>(FindObjectsSortMode.None).OrderBy(h => h.name))
        {
            void Drive(float seconds, float throttle)
            {
                for (var t = 0f; t < seconds; t += 0.02f)
                {
                    Physics.SyncTransforms();
                    harvester.Tick(new FarmDriveInput { Throttle = throttle, Brake = throttle == 0f }, true, 0.02f);
                }
            }
            var start = harvester.transform.position;
            harvester.ToggleHeader();
            harvester.ToggleLift();
            harvester.ToggleWork();
            Drive(2f, 0f);
            Drive(2f, 1f);
            var header = harvester.Header;
            line.Append($", {harvester.name}: header {(header != null ? header.DisplayName : "none")}, point error " +
                        $"{(header != null ? Vector3.Distance(harvester.FeederPoint.position, header.FeederPoint.position) * 1000f : -1f):F1} mm, " +
                        $"driven {Vector3.Distance(start, harvester.transform.position):F1} m");
        }
        return line.ToString();
    }

    static string Play()
    {
        var controller = Object.FindFirstObjectByType<FarmDemoController>();
        controller.enabled = false;
        var tractor = controller.Active;
        var plough = FarmImplement.All.First(i => i.name.StartsWith("FMS_Mach_Plough"));
        void Drive(float seconds, float throttle, float steer)
        {
            for (var t = 0f; t < seconds; t += 0.02f)
            {
                Physics.SyncTransforms();
                tractor.Tick(new FarmDriveInput { Throttle = throttle, Steer = steer, Brake = throttle == 0f }, true, 0.02f);
            }
        }
        var time = 0f;
        while (tractor.Hitch.FindCandidate() == null && time < 6f) { Drive(0.1f, -1f, 0f); time += 0.1f; }
        tractor.Hitch.ToggleCoupling();
        Drive(1f, 0f, 0f);
        tractor.Linkage.Toggle();
        Drive(2f, 0f, 0f);
        Drive(2f, 1f, 0.5f);
        var point = tractor.GetComponentsInChildren<Transform>().First(t => t.name == "Link3P_Rear");
        var mounted = tractor.Hitch.Mounted;
        return $", coupled {(mounted != null ? mounted.DisplayName : "none")}, point error {(mounted != null ? Vector3.Distance(point.position, mounted.CouplingPoint.position) * 1000f : -1f):F1} mm, " +
               $"free implements {FarmImplement.All.Count(i => i.Owner == null)}, tractor at {tractor.transform.position.ToString("F1")}";
    }
}
