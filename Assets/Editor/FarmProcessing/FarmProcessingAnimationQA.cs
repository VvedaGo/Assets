using System.Collections.Generic;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEngine;
using Contacts = FarmProcessing.Editor.FarmProcessingMeshContacts;

namespace FarmProcessing.Editor
{
    /// <summary>
    /// Numeric checks of the mechanism animations: bindings, loop seams, LOD1 parts following LOD0, kept collider and
    /// LODGroup, and moving parts cutting through other meshes at places they do not already touch in the rest pose.
    /// Reads only; prints a report.
    /// </summary>
    public static class FarmProcessingAnimationQA
    {
        private const int Samples = 48;
        private const float Near = 0.02f;      // a crossing this close to a rest-pose crossing is the modelled joint itself

        [MenuItem("Tools/Farm Processing/Check Animations")]
        public static string Check()
        {
            var sb = new StringBuilder();
            foreach (var station in FarmProcessingAnimationBuilder.Stations())
            {
                var variant = AssetDatabase.LoadAssetAtPath<GameObject>(station.VariantPath);
                var basePrefab = AssetDatabase.LoadAssetAtPath<GameObject>(station.BasePath);
                var boxes = variant.GetComponentsInChildren<BoxCollider>(true);
                var baseBoxes = basePrefab.GetComponentsInChildren<BoxCollider>(true);
                var lods = variant.GetComponent<LODGroup>().GetLODs();
                sb.AppendLine($"== {station.Id}  {PrefabUtility.GetPrefabAssetType(variant)} of " +
                              $"{PrefabUtility.GetCorrespondingObjectFromSource(variant).name}  animator {variant.GetComponent<Animator>() != null}" +
                              $" (base: {basePrefab.GetComponent<Animator>() != null})  colliders {boxes.Length} ({boxes.Count(b => b.gameObject != variant)} on moving parts) kept {boxes.Select(b => (b.name == variant.name ? "" : b.name, b.center, b.size)).SequenceEqual(baseBoxes.Select(b => (b.name == basePrefab.name ? "" : b.name, b.center, b.size)))}" +
                              $"  LOD renderers {string.Join("/", lods.Select(l => l.renderers.Count(r => r != null)))}");
                foreach (var spec in station.Clips)
                    sb.Append(CheckClip(station, AssetDatabase.LoadAssetAtPath<AnimationClip>(station.ClipPath(spec))));
            }
            return sb.ToString();
        }

        /// <summary>In a built scene: moving parts of every actor against the objects around it, over its default clip.</summary>
        public static string CheckScene(string sceneName)
        {
            UnityEditor.SceneManagement.EditorSceneManager.OpenScene($"{FarmProcessingPackBuilder.Config.DemoDir}/Scenes/{sceneName}.unity");
            var actors = FarmProcessingRecorder.Actors().Where(a => a.Key.GetComponent<LODGroup>() != null).ToList();
            var all = Object.FindObjectsByType<MeshFilter>(FindObjectsSortMode.None)
                .Where(f => !f.name.EndsWith("_Low1") && f.name != "Backdrop_Ground").ToArray();
            var sb = new StringBuilder().AppendLine($"{sceneName}: {actors.Count} animated stations");
            foreach (var a in actors.OrderBy(a => a.Key.name))
            {
                var movers = AnimationUtility.GetCurveBindings(a.Value).Select(b => b.path).Distinct()
                    .Select(p => a.Key.transform.Find(p)).ToArray();
                var parts = movers.SelectMany(m => m.GetComponentsInChildren<MeshFilter>()).Where(f => !f.name.EndsWith("_Low1")).Distinct().ToArray();
                var others = all.Where(f => !f.transform.IsChildOf(a.Key.transform))
                    .SelectMany(f => Contacts.Triangles(f, Matrix4x4.identity)).ToList();
                var rest = Contacts.Crossings(parts.SelectMany(f => Contacts.Triangles(f, Matrix4x4.identity)).ToList(), others);
                var added = new List<Vector3>();
                AnimationMode.StartAnimationMode();
                try
                {
                    for (var k = 0; k <= Samples; k++)
                    {
                        FarmProcessingRecorder.Sample(new List<KeyValuePair<Animator, AnimationClip>> { a }, a.Value.length * k / Samples * 0.9999f);
                        var hits = Contacts.Crossings(parts.SelectMany(f => Contacts.Triangles(f, Matrix4x4.identity)).ToList(), others);
                        added.AddRange(hits.Where(h => rest.All(r => (r - h).sqrMagnitude > Near * Near)));
                    }
                }
                finally { AnimationMode.StopAnimationMode(); }
                sb.AppendLine($"  {a.Key.name}: rest crossings with neighbours {rest.Count}, new while moving {added.Count}" +
                              (added.Count > 0 ? $", around {added[0].ToString("F2")}" : ""));
            }
            UnityEditor.SceneManagement.EditorSceneManager.OpenScene($"{FarmProcessingPackBuilder.Config.DemoDir}/Scenes/{sceneName}.unity");
            return sb.ToString();
        }

        /// <summary>
        /// Call in Play mode right after entering it: at the given game times writes the transform of every animated part
        /// to outDir/play_samples.csv and the MainCamera picture to outDir/play_tNN.png; play_done.txt marks the end.
        /// </summary>
        public static string StartPlayProbe(string outDir, params float[] times)
        {
            if (!Application.isPlaying) throw new System.InvalidOperationException("enter Play mode first");
            System.IO.Directory.CreateDirectory(outDir);
            var csv = outDir + "/play_samples.csv";
            var done = outDir + "/play_done.txt";
            System.IO.File.Delete(done);
            System.IO.File.WriteAllText(csv, "time;object;part;state_time;pos_x;pos_y;pos_z;euler_x;euler_y;euler_z;scale_y;active\n");
            var next = 0;
            while (next < times.Length && times[next] < Time.timeSinceLevelLoad) next++;
            var skipped = next;
            EditorApplication.CallbackFunction tick = null;
            tick = () =>
            {
                if (!Application.isPlaying) { EditorApplication.update -= tick; return; }
                if (next < times.Length && Time.timeSinceLevelLoad >= times[next])
                {
                    var now = Time.timeSinceLevelLoad;
                    var rows = new StringBuilder();
                    foreach (var a in Object.FindObjectsByType<Animator>(FindObjectsSortMode.None).OrderBy(a => a.name))
                    {
                        var clip = a.GetCurrentAnimatorClipInfo(0)[0].clip;
                        var state = a.GetCurrentAnimatorStateInfo(0).normalizedTime * clip.length;
                        foreach (var path in AnimationUtility.GetCurveBindings(clip).Select(b => b.path).Distinct())
                        {
                            var t = a.transform.Find(path);
                            var p = t.localPosition; var e = t.localEulerAngles;
                            rows.AppendLine(System.FormattableString.Invariant(
                                $"{now:F3};{a.name};{path};{state:F3};{p.x:F4};{p.y:F4};{p.z:F4};{e.x:F2};{e.y:F2};{e.z:F2};{t.localScale.y:F4};{(t.gameObject.activeSelf ? 1 : 0)}"));
                        }
                    }
                    System.IO.File.AppendAllText(csv, rows.ToString());
                    var cam = Camera.main;
                    PackTools.Editor.PackSceneBuilder.Render(cam, $"{outDir}/play_t{next:00}.png", 960, 540, 2);
                    cam.ResetAspect();
                    next++;
                }
                if (next >= times.Length)
                {
                    EditorApplication.update -= tick;
                    System.IO.File.WriteAllText(done, "done");
                }
                EditorApplication.QueuePlayerLoopUpdate();
            };
            EditorApplication.update += tick;
            return $"probe started at t={Time.timeSinceLevelLoad:F2}, {skipped} sample times already passed";
        }

        private static string CheckClip(FarmProcessingAnimationBuilder.Station station, AnimationClip clip)
        {
            var root = PrefabUtility.LoadPrefabContents(station.VariantPath);
            try
            {
                var bindings = AnimationUtility.GetCurveBindings(clip);
                var paths = bindings.Select(b => b.path).Distinct().ToArray();
                var missing = paths.Count(p => root.transform.Find(p) == null);
                var movers = paths.Select(p => root.transform.Find(p)).Where(t => t != null).ToArray();
                var all = root.GetComponentsInChildren<MeshFilter>().Where(f => !f.name.EndsWith("_Low1")).ToArray();
                var lowFollows = movers.All(m => m.GetComponentsInChildren<MeshFilter>().Where(f => !f.name.EndsWith("_Low1"))
                    .All(f => f.transform.Find(f.name + "_Low1") != null));

                Transform Owner(Transform t) { while (t != null && !movers.Contains(t)) t = t.parent; return t; }
                var groups = movers.Select(m => all.Where(f => Owner(f.transform) == m).ToArray()).ToList();
                groups.Add(all.Where(f => Owner(f.transform) == null).ToArray());       // last: static parts
                var names = movers.Select(m => Short(m.name, station)).Concat(new[] { "static" }).ToArray();

                List<Vector3> Cross(int i, int j)
                {
                    var a = groups[i].SelectMany(f => Contacts.Triangles(f, Matrix4x4.identity)).ToList();
                    var b = groups[j].SelectMany(f => Contacts.Triangles(f, Matrix4x4.identity)).ToList();
                    return Contacts.Crossings(a, b);
                }

                var pairs = new List<(int, int)>();
                for (var i = 0; i < movers.Length; i++)
                    for (var j = i + 1; j < groups.Count; j++) pairs.Add((i, j));
                var rest = pairs.ToDictionary(p => p, p => Cross(p.Item1, p.Item2));

                var first = Snapshot(movers, clip, root, 0);
                var last = Snapshot(movers, clip, root, clip.length);
                var seam = 0f; var seamAngle = 0f;
                for (var i = 0; i < movers.Length; i++)
                {
                    seam = Mathf.Max(seam, Vector3.Distance(first[i].position, last[i].position));
                    seamAngle = Mathf.Max(seamAngle, Quaternion.Angle(first[i].rotation, last[i].rotation));
                }
                clip.SampleAnimation(root, 0);
                var state0 = movers.Select(m => (m.localScale, m.gameObject.activeSelf)).ToArray();
                clip.SampleAnimation(root, clip.length);
                var state1 = movers.Select(m => (m.localScale, m.gameObject.activeSelf)).ToArray();
                var sameState = state0.Zip(state1, (a, b) => Vector3.Distance(a.localScale, b.localScale) < 1e-4f && a.activeSelf == b.activeSelf).All(v => v);

                var found = pairs.ToDictionary(p => p, p => new List<(float, Vector3)>());
                var maxStep = 0f;
                var previous = first;
                for (var k = 0; k <= Samples; k++)
                {
                    var t = clip.length * k / Samples;
                    var now = Snapshot(movers, clip, root, t);
                    for (var i = 0; i < movers.Length; i++)
                        if (k > 0) maxStep = Mathf.Max(maxStep, Vector3.Distance(previous[i].position, now[i].position));
                    previous = now;
                    foreach (var p in pairs)
                        foreach (var hit in Cross(p.Item1, p.Item2))
                            if (rest[p].All(r => (r - hit).sqrMagnitude > Near * Near)) found[p].Add((t, hit));
                }

                var sb = new StringBuilder();
                sb.AppendLine($"  {clip.name}: {clip.length:F2} s, loop {clip.isLooping}, curves {bindings.Length}, missing paths {missing}, " +
                              $"LOD1 follows {lowFollows}" + (clip.isLooping ? $", seam {seam * 1000:F2} mm / {seamAngle:F3} deg, scale+active seam equal {sameState}" : "") +
                              $", largest part step {maxStep * 1000:F0} mm per 1/{Samples}");
                var clean = true;
                foreach (var p in pairs.Where(p => found[p].Count > 0))
                {
                    clean = false;
                    var pts = found[p].Select(f => f.Item2).ToList();
                    var min = pts.Aggregate(Vector3.Min); var max = pts.Aggregate(Vector3.Max);
                    var times = found[p].Select(f => f.Item1).ToList();
                    sb.AppendLine($"    new crossings {names[p.Item1]} x {names[p.Item2]}: {pts.Count} (rest {rest[p].Count}), " +
                                  $"t {times.Min():F2}..{times.Max():F2}, x {min.x:F3}..{max.x:F3} y {min.y:F3}..{max.y:F3} z {min.z:F3}..{max.z:F3}");
                }
                if (clean) sb.AppendLine("    no new crossings");
                return sb.ToString();
            }
            finally { PrefabUtility.UnloadPrefabContents(root); }
        }

        private static Pose[] Snapshot(Transform[] movers, AnimationClip clip, GameObject root, float t)
        {
            clip.SampleAnimation(root, t);
            return movers.Select(m => new Pose(m.localPosition, m.localRotation)).ToArray();
        }

        private static string Short(string name, FarmProcessingAnimationBuilder.Station s) =>
            name.StartsWith(s.AssetName + "_") ? name.Substring(s.AssetName.Length + 1) : name;
    }
}
