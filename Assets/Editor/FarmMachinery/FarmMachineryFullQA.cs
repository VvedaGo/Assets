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
    /// Scripted Play Mode check of the Full playable scenes and animated prefabs (not shipped). Batch run:
    /// -executeMethod FarmMachinery.Editor.FarmMachineryFullQA.Run (without -quit). Writes .work/FullPlayQA.md and shots.
    /// </summary>
    public static class FarmMachineryFullQA
    {
        private const float Step = 0.02f;
        private const string Report = ".work/FullPlayQA.md";
        private static string ShotDir => Environment.GetEnvironmentVariable("FM_SHOTS") ?? ".work/fullqa";

        private static readonly StringBuilder Log = new StringBuilder();
        private static readonly List<string> Errors = new List<string>();
        private static IEnumerator _run;
        private static int _frames, _waiting;
        private static bool _optionsEnabled;
        private static EnterPlayModeOptions _options;

        /// <summary>
        /// Listing numbers of the base prefabs (STORE-22): triangles of the LODGroup renderers counting only parts that are
        /// switched on along the whole parent chain; the loads of the empty trailers are listed apart. Batch: -executeMethod
        /// FarmMachinery.Editor.FarmMachineryFullQA.Numbers -quit. Writes .work/FullNumbers.txt.
        /// </summary>
        public static void Numbers()
        {
            var report = new StringBuilder();
            var totals = new Dictionary<bool, int[]> { [true] = new int[4], [false] = new int[4] };      // lod0, lod1, loads0, loads1
            int colliders = 0, boxedPrefabs = 0;
            foreach (var item in FarmMachineryCatalog.Items)
            {
                var root = item.Lite ? FarmMachineryRelease.LiteRoot : FarmMachineryRelease.FullRoot;
                var path = $"{root}/Art/Prefabs/{item.Category}/{FarmMachineryCatalog.Prefix}{item.Name}.prefab";
                var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(path);
                var lods = prefab.GetComponent<LODGroup>().GetLODs();
                bool On(Transform t)
                {
                    for (; t != prefab.transform; t = t.parent)
                        if (!t.gameObject.activeSelf) return false;
                    return true;
                }
                int Sum(int level, bool on) => lods[level].renderers.Where(r => r != null && On(r.transform) == on)
                    .Select(r => r.GetComponent<MeshFilter>().sharedMesh)
                    .Sum(m => Enumerable.Range(0, m.subMeshCount).Sum(i => (int)m.GetIndexCount(i)) / 3);
                var row = new[] { Sum(0, true), Sum(1, true), Sum(0, false), Sum(1, false) };
                for (var i = 0; i < 4; i++) totals[item.Lite][i] += row[i];
                var boxes = prefab.GetComponentsInChildren<BoxCollider>(true).Length;
                colliders += boxes;
                if (boxes > 0) boxedPrefabs++;
                report.AppendLine($"{item.Id} {item.Name}: LOD0 {row[0]} LOD1 {row[1]}" + (row[2] > 0 ? $" (load off: {row[2]} / {row[3]})" : "") + $" boxes {boxes}");
            }
            foreach (var lite in new[] { true, false })
                report.AppendLine($"{(lite ? "Lite" : "Full")}: LOD0 {totals[lite][0]} LOD1 {totals[lite][1]}; loads off {totals[lite][2]} / {totals[lite][3]}");
            report.AppendLine($"all {FarmMachineryCatalog.Items.Count()}: LOD0 {totals[true][0] + totals[false][0]} LOD1 {totals[true][1] + totals[false][1]}; " +
                              $"BoxCollider {colliders} on {boxedPrefabs} base prefabs");
            File.WriteAllText(".work/FullNumbers.txt", report.ToString());
            Debug.Log(report.ToString());
        }

        public static void Run()
        {
            _optionsEnabled = EditorSettings.enterPlayModeOptionsEnabled;
            _options = EditorSettings.enterPlayModeOptions;
            EditorSettings.enterPlayModeOptionsEnabled = true;
            EditorSettings.enterPlayModeOptions = EnterPlayModeOptions.DisableDomainReload;
            Directory.CreateDirectory(ShotDir);
            Application.logMessageReceived += OnLog;
            EditorSceneManager.OpenScene(FarmMachineryRelease.ScenePath(FarmMachineryFullScenes.HarvestScene));
            _run = Sequence();
            EditorApplication.update += Pump;
            EditorApplication.isPlaying = true;
        }

        private static void OnLog(string message, string stack, LogType type)
        {
            if (stack.Contains("UnityEditor.Search") || message.Contains("cdp.cloud.unity3d.com")) return;      // editor noise
            if (type == LogType.Exception || type == LogType.Error || type == LogType.Assert) Errors.Add(message);
        }

        private static void Pump()
        {
            if (!EditorApplication.isPlaying)
            {
                if (++_waiting > 20000) Finish("Play Mode did not start");
                return;
            }
            // a batch Editor does not advance frames on its own: pause and step them with a fixed delta
            if (!EditorApplication.isPaused)
            {
                Time.captureDeltaTime = Step;
                EditorApplication.isPaused = true;
            }
            EditorApplication.Step();
            if (++_frames % 200 == 0) Debug.Log($"[FullQA] frame {_frames}, time {Time.time:F1}");
            if (_frames > 6000) { Finish("frame limit reached"); return; }
            bool more;
            try { more = _run.MoveNext(); }
            catch (Exception e)
            {
                Errors.Add(e.ToString());
                more = false;
            }
            if (!more) Finish(null);
        }

        private static void Finish(string problem)
        {
            if (problem != null) Errors.Add(problem);
            EditorApplication.update -= Pump;
            Time.captureDeltaTime = 0f;
            EditorApplication.isPaused = false;
            Log.AppendLine($"\n## Console errors\n{(Errors.Count == 0 ? "None." : string.Join("\n", Errors.Select(x => "- " + x)))}");
            File.WriteAllText(Report, "# Farm Machinery Full - Play Mode check\n" + Log);
            EditorSettings.enterPlayModeOptionsEnabled = _optionsEnabled;
            EditorSettings.enterPlayModeOptions = _options;
            EditorApplication.isPlaying = false;
            EditorApplication.Exit(Errors.Count == 0 ? 0 : 1);
        }

        private static IEnumerable Wait(float seconds)
        {
            var until = Time.time + seconds;
            while (Time.time < until) yield return null;
        }

        private static Transform Child(Component root, string name) => root.GetComponentsInChildren<Transform>(true).First(t => t.name == name);

        private static Bounds MeshBounds(GameObject go)
        {
            // from the vertices: the box of a turned renderer is larger than the mesh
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

        private static void Drive(FarmHarvester harvester, float seconds, float throttle, float steer)
        {
            for (var t = 0f; t < seconds; t += Step)
            {
                Physics.SyncTransforms();
                harvester.Tick(new FarmDriveInput { Throttle = throttle, Steer = steer, Brake = Mathf.Approximately(throttle, 0f) }, true, Step);
            }
        }

        private static void Drive(FarmVehicle vehicle, float seconds, float throttle, float steer)
        {
            for (var t = 0f; t < seconds; t += Step)
            {
                Physics.SyncTransforms();
                vehicle.Tick(new FarmDriveInput { Throttle = throttle, Steer = steer, Brake = Mathf.Approximately(throttle, 0f) }, true, Step);
            }
        }

        private static void Shot(string name, Transform subject, Vector3 offset, float lookUp, float fov)
        {
            var camera = Camera.main;
            camera.transform.position = subject.TransformPoint(offset);
            camera.transform.LookAt(subject.position + Vector3.up * lookUp);
            camera.fieldOfView = fov;
            camera.nearClipPlane = 0.08f;
            var texture = new RenderTexture(1600, 900, 24) { antiAliasing = 4 };
            camera.targetTexture = texture;
            camera.Render();
            RenderTexture.active = texture;
            var image = new Texture2D(1600, 900, TextureFormat.RGB24, false);
            image.ReadPixels(new Rect(0, 0, 1600, 900), 0, 0);
            image.Apply();
            File.WriteAllBytes($"{ShotDir}/{name}.png", image.EncodeToPNG());
            camera.targetTexture = null;
            RenderTexture.active = null;
            Object.Destroy(texture);
            Object.Destroy(image);
        }

        private static IEnumerator Sequence()
        {
            foreach (var x in Wait(0.5f)) yield return x;
            var demo = Object.FindFirstObjectByType<FarmHarvestDemo>();
            demo.enabled = false;
            Log.AppendLine($"\n## {FarmMachineryFullScenes.HarvestScene}");
            Log.AppendLine($"- cameras enabled: {Object.FindObjectsByType<Camera>(FindObjectsSortMode.None).Count(c => c.isActiveAndEnabled)}");
            foreach (var harvester in Object.FindObjectsByType<FarmHarvester>(FindObjectsSortMode.None).OrderBy(h => h.name))
            {
                var found = harvester.FindHeader();
                Log.AppendLine($"\n### {harvester.name}\n- header in reach: {(found != null ? found.DisplayName : "none")}");
                if (found == null) continue;
                var start = harvester.transform.position;
                var startRotation = harvester.transform.rotation;
                harvester.ToggleHeader();
                Drive(harvester, 0.2f, 0f, 0f);
                var header = harvester.Header;
                string Error() => $"{Vector3.Distance(harvester.FeederPoint.position, header.FeederPoint.position) * 1000f:F1} mm / {Quaternion.Angle(harvester.FeederPoint.rotation, header.FeederPoint.rotation):F2} deg";
                var low = MeshBounds(header.gameObject).min.y;
                Log.AppendLine($"- attached: point error {Error()}, header lowest point {low:F3} m");
                harvester.ToggleLift();
                Drive(harvester, 2f, 0f, 0f);
                Log.AppendLine($"- feeder raised: point error {Error()}, header lowest point {low:F3} -> {MeshBounds(header.gameObject).min.y:F3} m");
                var spin = header.GetComponentsInChildren<Transform>().First(t => t.name == "Auger_Cross" || t.name == "Pickup");
                var pulley = Child(harvester, "Pulley_L");
                var before = (spin.localRotation, pulley.localRotation);
                harvester.ToggleWork();
                foreach (var x in Wait(0.37f)) yield return x;
                Log.AppendLine($"- working: header rotor turned {Quaternion.Angle(before.Item1, spin.localRotation):F0} deg, machine pulley {Quaternion.Angle(before.Item2, pulley.localRotation):F0} deg");
                Drive(harvester, 2.5f, 1f, 0f);
                Drive(harvester, 1.5f, 1f, 0.7f);
                Log.AppendLine($"- driven {Vector3.Distance(start, harvester.transform.position):F2} m, yaw {Mathf.DeltaAngle(startRotation.eulerAngles.y, harvester.transform.eulerAngles.y):F0} deg, point error {Error()}, " +
                               $"rear carrier yaw {Mathf.DeltaAngle(0f, Child(harvester, "Steer_RL").localEulerAngles.y):F1} deg");
                Shot(harvester.name + "_working", harvester.transform, new Vector3(-13f, 7f, 11f), 1.6f, 38f);
                harvester.ToggleWork();
                var outlet = harvester.transform.InverseTransformPoint(Child(harvester, harvester.name.Contains("Combine") ? "Auger_Out" : "Spout_Out").position);
                harvester.Unload.Toggle();
                harvester.Service.Toggle();
                harvester.Door.Toggle();
                foreach (var x in Wait(3.2f)) yield return x;
                var after = harvester.transform.InverseTransformPoint(Child(harvester, harvester.name.Contains("Combine") ? "Auger_Out" : "Spout_Out").position);
                Log.AppendLine($"- unload outlet (local) {outlet:F2} -> {after:F2}");
                foreach (var ram in harvester.GetComponentsInChildren<Transform>().Where(t => t.name.StartsWith("Piston_") && t.name.EndsWith("_Cyl")))
                {
                    var rod = Child(harvester, ram.name.Replace("_Cyl", "_Rod"));
                    var barrel = ram.GetComponent<MeshFilter>().sharedMesh.bounds.center;
                    var angle = Vector3.Angle(ram.TransformDirection(barrel), rod.position - ram.position);
                    Log.AppendLine($"- {ram.name}: barrel axis to rod pivot {angle:F1} deg, length {Vector3.Distance(ram.position, rod.position):F2} m");
                }
                Shot(harvester.name + "_service", harvester.transform, new Vector3(-12f, 6f, -4f), 2f, 38f);
                harvester.Unload.Toggle();
                harvester.Service.Toggle();
                harvester.Door.Toggle();
                harvester.ToggleLift();
                Drive(harvester, 2f, 0f, 0f);
                harvester.ToggleHeader();
                Drive(harvester, 0.1f, 0f, 0f);
                Log.AppendLine($"- dropped: header lowest point {MeshBounds(header.gameObject).min.y:F3} m, attached {(harvester.Header != null)}");
                foreach (var x in Wait(3f)) yield return x;
            }
            Shot("harvest_overview", demo.transform.parent, new Vector3(0f, 24f, -38f), 0f, 40f);

            EditorSceneManager.LoadSceneInPlayMode(FarmMachineryRelease.ScenePath(FarmMachineryFullScenes.YardScene), new UnityEngine.SceneManagement.LoadSceneParameters());
            foreach (var x in Wait(0.5f)) yield return x;
            var yard = Object.FindFirstObjectByType<FarmDemoController>();
            yard.enabled = false;
            Log.AppendLine($"\n## {FarmMachineryFullScenes.YardScene}");
            Log.AppendLine($"- cameras enabled: {Object.FindObjectsByType<Camera>(FindObjectsSortMode.None).Count(c => c.isActiveAndEnabled)}");
            Shot("yard_overview", yard.transform.parent, new Vector3(0f, 20f, -32f), 0f, 42f);
            var tractor = Object.FindObjectsByType<FarmVehicle>(FindObjectsSortMode.None).First(v => !v.name.Contains("Blue"));
            var home = tractor.transform.position;
            foreach (var implement in Object.FindObjectsByType<FarmImplement>(FindObjectsSortMode.None).OrderBy(i => i.name))
            {
                var restPosition = implement.transform.position;
                var restRotation = implement.transform.rotation;
                var fork = Child(tractor, "Hitch_Rear");
                var offset = -tractor.transform.InverseTransformPoint(fork.position).z;
                tractor.transform.SetPositionAndRotation(new Vector3(implement.CouplingPoint.position.x, 0.02f, implement.CouplingPoint.position.z - 0.6f - offset), Quaternion.Euler(0f, 180f, 0f));
                Physics.SyncTransforms();
                var candidate = tractor.Hitch.FindCandidate();
                tractor.Hitch.ToggleCoupling();
                Drive(tractor, 0.5f, 0f, 0f);
                foreach (var x in Wait(0.1f)) yield return x;
                Drive(tractor, 0.5f, 0f, 0f);
                var start = tractor.transform.position;
                Drive(tractor, 1.5f, 1f, 0f);
                Drive(tractor, 1.0f, 1f, 0.6f);
                var gap = Vector3.ProjectOnPlane(fork.position - implement.CouplingPoint.position, Vector3.up).magnitude;
                Log.AppendLine($"\n### {implement.name}\n- candidate {(candidate != null ? candidate.name : "none")}, towed {(tractor.Hitch.Towed != null ? tractor.Hitch.Towed.name : "none")}, " +
                               $"driven {Vector3.Distance(start, tractor.transform.position):F2} m, eye error {gap * 1000f:F1} mm");
                if (implement.Mechanism != null)
                {
                    implement.Mechanism.Toggle();
                    foreach (var x in Wait(2.8f)) yield return x;
                    var b = MeshBounds(implement.gameObject);
                    Log.AppendLine($"- {implement.Mechanism.Label}: open, size {b.size.x:F2} x {b.size.y:F2} x {b.size.z:F2}, lowest {b.min.y:F3}");
                    Shot(implement.name + "_open", implement.transform, new Vector3(-9f, 5.5f, 7f), 1.2f, 38f);
                    implement.Mechanism.Toggle();
                    foreach (var x in Wait(2.8f)) yield return x;
                }
                tractor.Hitch.DetachLast();
                implement.transform.SetPositionAndRotation(restPosition + Vector3.forward * 40f, restRotation);
                tractor.transform.SetPositionAndRotation(home, Quaternion.Euler(0f, 90f, 0f));
            }

            Log.AppendLine("\n## Animated prefabs");
            var holder = new GameObject("anim holder").transform;
            holder.position = new Vector3(0f, 0f, 80f);
            foreach (var path in AssetDatabase.FindAssets("t:Prefab", new[] { FarmMachineryFullBuilder.AnimatedDir }).Select(AssetDatabase.GUIDToAssetPath).OrderBy(p => p))
            {
                var go = Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(path), holder);
                var animator = go.GetComponent<Animator>();
                animator.cullingMode = AnimatorCullingMode.AlwaysAnimate;
                var parts = go.GetComponentsInChildren<Transform>().Where(t => !t.name.EndsWith("_Low1")).ToArray();
                var report = new List<string>();
                foreach (var clip in animator.runtimeAnimatorController.animationClips)
                {
                    var state = clip.name.Substring(clip.name.LastIndexOf('_') + 1);
                    (Quaternion, Vector3)[] At(float t)
                    {
                        animator.Play(state, 0, t);
                        animator.Update(0f);
                        return parts.Select(p => (p.localRotation, p.localPosition)).ToArray();
                    }
                    var first = At(0f);
                    var moved = new HashSet<int>();
                    foreach (var t in new[] { 0.13f, 0.31f, 0.5f, 0.77f })
                    {
                        var now = At(t);
                        for (var i = 0; i < parts.Length; i++)
                            if (Quaternion.Angle(first[i].Item1, now[i].Item1) > 0.5f || Vector3.Distance(first[i].Item2, now[i].Item2) > 0.005f) moved.Add(i);
                    }
                    var end = At(0.9999f);
                    var seam = Enumerable.Range(0, parts.Length).Max(i => Quaternion.Angle(first[i].Item1, end[i].Item1));
                    report.Add($"{state}: {moved.Count} parts move, seam {seam:F1} deg");
                }
                Log.AppendLine($"- {Path.GetFileNameWithoutExtension(path)}: {string.Join("; ", report)}");
                Object.Destroy(go);
                yield return null;
            }
        }
    }
}
