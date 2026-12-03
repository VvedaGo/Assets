using System.Linq;
using System.Text;
using UnityEditor;
using UnityEngine;

namespace FarmMachinery.Editor
{
    /// <summary>
    /// Scripted Play Mode check of Demo_Playground (not shipped): drives the tractors with a fixed time step, couples the plough
    /// and the trailers, lifts the linkage and measures that the coupling points stay together. Enter Play Mode, then run.
    /// </summary>
    public static class FarmMachineryPlayQA
    {
        private const float Step = 0.02f;

        private static FarmVehicle Tractor(string name) => Object.FindObjectsByType<FarmVehicle>(FindObjectsSortMode.None).First(v => v.name.StartsWith(name));
        private static FarmImplement Implement(string name) => Object.FindObjectsByType<FarmImplement>(FindObjectsSortMode.None).First(i => i.name == name);
        private static Transform Child(Component root, string name) => root.GetComponentsInChildren<Transform>(true).First(t => t.name == name);
        private static float Gap(Transform a, Transform b) => Vector3.ProjectOnPlane(a.position - b.position, Vector3.up).magnitude;

        private static void Drive(FarmVehicle vehicle, float seconds, float throttle, float steer)
        {
            for (var t = 0f; t < seconds; t += Step)
            {
                Physics.SyncTransforms();
                vehicle.Tick(new FarmDriveInput { Throttle = throttle, Steer = steer, Brake = Mathf.Approximately(throttle, 0f) }, true, Step);
            }
        }

        private static string Pose(Component c) => $"({c.transform.position.x:F2}, {c.transform.position.y:F2}, {c.transform.position.z:F2}) yaw {c.transform.eulerAngles.y:F0}";

        public static string Plough()
        {
            Object.FindFirstObjectByType<FarmDemoController>().enabled = false;
            var log = new StringBuilder();
            var tractor = Tractor("FMS_Mach_Tractor_Cab_Drivable");
            var plough = Implement("FMS_Mach_Plough_Hitchable");
            var link = Child(tractor, "Link3P_Rear");
            log.AppendLine($"start: tractor {Pose(tractor)}, gap to plough {Gap(link, plough.CouplingPoint):F2} m");
            var seconds = 0f;
            while (tractor.Hitch.FindCandidate() == null && seconds < 6f) { Drive(tractor, 0.1f, -1f, 0f); seconds += 0.1f; }
            log.AppendLine($"reversed {seconds:F1} s: candidate {tractor.Hitch.FindCandidate()?.DisplayName ?? "none"}, gap {Gap(link, plough.CouplingPoint):F2} m");
            tractor.Hitch.ToggleCoupling();
            Drive(tractor, 1f, 0f, 0f);
            log.AppendLine($"coupled {tractor.Hitch.Mounted?.DisplayName ?? "none"}: point error {Vector3.Distance(link.position, plough.CouplingPoint.position) * 1000:F1} mm");
            var groundY = LowestPoint(plough.gameObject);
            tractor.Linkage.Toggle();
            Drive(tractor, 2f, 0f, 0f);
            log.AppendLine($"raised: link height {link.position.y:F2} m, plough lowest point {groundY:F2} -> {LowestPoint(plough.gameObject):F2} m, " +
                           $"point error {Vector3.Distance(link.position, plough.CouplingPoint.position) * 1000:F1} mm");
            var top = Child(tractor, "TopLink");
            log.AppendLine($"top link rotation {top.localEulerAngles.x:F1} deg, piston rod height {Child(tractor, "Piston_L_Rod").position.y:F2} m");
            Drive(tractor, 2.5f, 1f, 0.6f);
            log.AppendLine($"driven: tractor {Pose(tractor)}, point error {Vector3.Distance(link.position, plough.CouplingPoint.position) * 1000:F1} mm, " +
                           $"steer carrier yaw {Mathf.DeltaAngle(0f, Child(tractor, "Steer_FL").localEulerAngles.y):F1} deg");
            return log.ToString();
        }

        public static string Uncouple()
        {
            var tractor = Tractor("FMS_Mach_Tractor_Cab_Drivable");
            var plough = Implement("FMS_Mach_Plough_Hitchable");
            tractor.Hitch.DetachLast();
            Drive(tractor, 2f, 0f, 0f);
            return $"uncoupled: mounted {tractor.Hitch.Mounted?.DisplayName ?? "none"}, linkage raised {tractor.Linkage.Raised}, plough y {plough.transform.position.y:F3}, " +
                   $"lowest point {LowestPoint(plough.gameObject):F3}";
        }

        public static string Trailers()
        {
            Object.FindFirstObjectByType<FarmDemoController>().enabled = false;
            var log = new StringBuilder();
            var tractor = Tractor("FMS_Mach_Tractor_Cab_Green_Drivable");
            var grain = Implement("FMS_Mach_Trailer_Tipper_Grain_Hitchable");
            var empty = Implement("FMS_Mach_Trailer_Tipper_Hitchable");
            var fork = Child(tractor, "Hitch_Rear");
            // tractor nose away from the trailer, fork 0.6 m in front of the eye
            var offset = -tractor.transform.InverseTransformPoint(fork.position).z;
            tractor.transform.SetPositionAndRotation(new Vector3(grain.CouplingPoint.position.x, 0.02f, grain.CouplingPoint.position.z - 0.6f - offset), Quaternion.Euler(0f, 180f, 0f));
            Physics.SyncTransforms();
            log.AppendLine($"candidate {tractor.Hitch.FindCandidate()?.DisplayName ?? "none"}, gap {Gap(fork, grain.CouplingPoint):F2} m");
            tractor.Hitch.ToggleCoupling();
            Drive(tractor, 1f, 0f, 0f);
            log.AppendLine($"coupled {tractor.Hitch.Towed?.DisplayName ?? "none"}: eye error {Gap(fork, grain.CouplingPoint) * 1000:F1} mm");
            Drive(tractor, 2f, 1f, 0f);
            Drive(tractor, 2f, 1f, 1f);
            log.AppendLine($"towed round a bend: tractor {Pose(tractor)}, trailer {Pose(grain)}, eye error {Gap(fork, grain.CouplingPoint) * 1000:F1} mm");
            // second trailer behind the first
            var rear = grain.RearHitch;
            var local = empty.transform.InverseTransformPoint(empty.CouplingPoint.position);
            var heading = Quaternion.Euler(0f, grain.transform.eulerAngles.y, 0f);
            var target = rear.position - heading * Vector3.forward * 0.5f - heading * local;
            empty.transform.SetPositionAndRotation(new Vector3(target.x, 0.02f, target.z), heading);
            tractor.Hitch.ToggleCoupling();
            Drive(tractor, 1f, 0f, 0f);
            Drive(tractor, 2f, 1f, -0.7f);
            log.AppendLine($"train: second {grain.Next?.DisplayName ?? "none"}, eye errors {Gap(fork, grain.CouplingPoint) * 1000:F1} / {Gap(rear, empty.CouplingPoint) * 1000:F1} mm, " +
                           $"yaw {tractor.transform.eulerAngles.y:F0} / {grain.transform.eulerAngles.y:F0} / {empty.transform.eulerAngles.y:F0}");
            grain.Mechanism.Toggle();
            return log.ToString();
        }

        public static string TipState()
        {
            var grain = Implement("FMS_Mach_Trailer_Tipper_Grain_Hitchable");
            var bed = Child(grain, "Bed");
            return $"bed open {grain.Mechanism.IsOpen}, bed angle {Mathf.DeltaAngle(0f, bed.localEulerAngles.x):F1}, tailgate {Mathf.DeltaAngle(0f, Child(grain, "Tailgate").localEulerAngles.x):F1}, " +
                   $"load visible {Child(grain, "Load_Grain").gameObject.activeSelf}, bed highest point {HighestPoint(bed.gameObject):F2} m";
        }

        /// <summary>Drives the plain tractor straight into the row of parked machines; it has to stop short of them.</summary>
        public static string Blocking()
        {
            Object.FindFirstObjectByType<FarmDemoController>().enabled = false;
            var tractor = Tractor("FMS_Mach_Tractor_Cab_Drivable");
            var flatbed = Implement("FMS_Mach_Trailer_Flatbed_Hitchable");
            var front = flatbed.CouplingPoint.position;
            tractor.transform.SetPositionAndRotation(new Vector3(front.x, 0.02f, front.z - 6f), Quaternion.identity);
            Physics.SyncTransforms();
            Drive(tractor, 5f, 1f, 0f);
            var nose = tractor.transform.position.z + 2.21f;
            return $"blocking: tractor nose z {nose:F2}, trailer eye z {front.z:F2}, stopped {Mathf.Approximately(tractor.Speed, 0f) || nose < front.z + 0.3f}, speed {tractor.Speed:F2}";
        }

        /// <summary>Articulated tractor: front ballast on the front linkage, then a turn with the frame articulated.</summary>
        public static string Articulated()
        {
            Object.FindFirstObjectByType<FarmDemoController>().enabled = false;
            var tractor = Tractor("FMS_Mach_Tractor_Large_Blue_Drivable");
            var ballast = Implement("FMS_Mach_FrontWeight_Hitchable");
            var point = Child(tractor, "Link3P_Front");
            var log = new StringBuilder($"candidate {tractor.Hitch.FindCandidate()?.DisplayName ?? "none"}, gap {Gap(point, ballast.CouplingPoint):F2} m\n");
            tractor.Hitch.ToggleCoupling();
            Drive(tractor, 1f, 0f, 0f);
            log.AppendLine($"front: {tractor.Hitch.Front?.DisplayName ?? "none"}, point error {Vector3.Distance(point.position, ballast.CouplingPoint.position) * 1000:F1} mm");
            Drive(tractor, 2f, 1f, -1f);
            log.AppendLine($"articulated: frame yaw {Mathf.DeltaAngle(0f, Child(tractor, "Frame_Front").localEulerAngles.y):F1} deg, " +
                           $"steer rams {RamLength(tractor, "L"):F2} / {RamLength(tractor, "R"):F2} m, ballast error {Vector3.Distance(point.position, ballast.CouplingPoint.position) * 1000:F1} mm");
            return log.ToString();
        }

        private static float RamLength(Component tractor, string side) => Vector3.Distance(Child(tractor, $"Steer_{side}_Cyl").position, Child(tractor, $"Steer_{side}_Rod").position);

        /// <summary>Couples every free implement once to a fitting tractor and starts its mechanism; read Mechanisms() a few
        /// seconds later.</summary>
        public static string StartMechanisms()
        {
            Object.FindFirstObjectByType<FarmDemoController>().enabled = false;
            var log = new StringBuilder();
            var tractor = Tractor("FMS_Mach_Tractor_Cab_Drivable");
            var plough = Implement("FMS_Mach_Plough_Hitchable");
            tractor.Hitch.Attach(plough);
            Drive(tractor, 0.6f, 0f, 0f);
            tractor.Linkage.Toggle();
            Drive(tractor, 2f, 0f, 0f);
            var other = Tractor("FMS_Mach_Tractor_Cab_Green_Drivable");
            var mower = Implement("FMS_Mach_Mower_Hitchable");
            other.Hitch.Attach(mower);
            Drive(other, 1f, 0f, 0f);
            foreach (var implement in FarmImplement.All.Where(i => i.Mechanism != null))
            {
                implement.Mechanism.Toggle();
                log.Append(implement.DisplayName).Append("; ");
            }
            return "opening: " + log;
        }

        public static string Mechanisms()
        {
            var log = new StringBuilder();
            foreach (var name in new[] { "FMS_Mach_Trailer_Tipper_Hitchable", "FMS_Mach_DiscHarrow_Hitchable" })
            {
                var machine = Implement(name);
                foreach (var telescope in machine.GetComponents<FarmTelescope>())
                {
                    var data = new SerializedObject(telescope);
                    var top = (Transform)data.FindProperty("topAnchor").objectReferenceValue;
                    var bottom = (Transform)data.FindProperty("baseAnchor").objectReferenceValue;
                    var length = data.FindProperty("stageLength").floatValue;
                    var stages = data.FindProperty("stages");
                    var last = (Transform)stages.GetArrayElementAtIndex(stages.arraySize - 1).objectReferenceValue;
                    var span = Vector3.Distance(bottom.position, top.position);
                    var reach = Vector3.Distance(bottom.position, last.position) + length;
                    log.AppendLine($"{machine.DisplayName}: ram span {span:F2} m, last stage reaches {reach:F2} m, stages cover {(length * stages.arraySize >= span - 0.01f ? "yes" : "NO")}");
                }
            }
            var plough = Implement("FMS_Mach_Plough_Hitchable");
            log.AppendLine($"plough beam roll {Mathf.DeltaAngle(0f, Child(plough, "Beam_Rotate").localEulerAngles.z):F0} deg, lowest point {LowestPoint(plough.gameObject):F2} m");
            var mower = Implement("FMS_Mach_Mower_Hitchable");
            log.AppendLine($"mower lowest point {LowestPoint(mower.gameObject):F2} m, disc 1 local rotation {Child(mower, "Disc_1").localEulerAngles}");
            var sprayer = Implement("FMS_Mach_Sprayer_Hitchable");
            log.AppendLine($"sprayer width {Width(sprayer.gameObject):F2} m; harrow width {Width(Implement("FMS_Mach_DiscHarrow_Hitchable").gameObject):F2} m");
            var attached = Implement("FMS_Mach_Mower_Hitchable");
            var parked = Implement("FMS_Mach_Trailer_Tank_Hitchable");
            log.AppendLine($"tank stand pitch {Mathf.DeltaAngle(0f, Child(parked, "Stand").localEulerAngles.x):F0} deg (parked)");
            return log.ToString();
        }

        /// <summary>Not Play Mode: samples every clip of the animated prefabs and reports moving transforms and the loop seam.</summary>
        public static string Clips()
        {
            var log = new StringBuilder();
            var worst = 0f;
            var count = 0;
            foreach (var path in AssetDatabase.FindAssets("t:Prefab", new[] { FarmMachineryAnimations.PrefabDir }).Select(AssetDatabase.GUIDToAssetPath))
            {
                var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(path);
                var go = Object.Instantiate(prefab);
                go.hideFlags = HideFlags.HideAndDontSave;
                foreach (var clip in prefab.GetComponent<Animator>().runtimeAnimatorController.animationClips)
                {
                    count++;
                    var parts = go.GetComponentsInChildren<Transform>(true);
                    clip.SampleAnimation(go, 0f);
                    var start = parts.Select(t => (t.localPosition, t.localRotation)).ToArray();
                    clip.SampleAnimation(go, clip.length * 0.37f);
                    var moved = parts.Where((t, i) => Vector3.Distance(t.localPosition, start[i].localPosition) > 0.001f || Quaternion.Angle(t.localRotation, start[i].localRotation) > 0.2f).Count();
                    clip.SampleAnimation(go, clip.length);
                    var seam = parts.Select((t, i) => Mathf.Max(Vector3.Distance(t.localPosition, start[i].localPosition) * 1000f, Quaternion.Angle(t.localRotation, start[i].localRotation))).Max();
                    worst = Mathf.Max(worst, seam);
                    var missing = AnimationUtility.GetCurveBindings(clip).Count(b => go.transform.Find(b.path) == null);
                    log.AppendLine($"{clip.name}: {clip.length:F1} s, moving transforms {moved}, seam {seam:F2}, missing paths {missing}{(moved == 0 ? "  ! nothing moves" : "")}");
                }
                Object.DestroyImmediate(go);
            }
            return $"{count} clips, worst seam {worst:F2} (mm or deg)\n{log}";
        }

        private static float Width(GameObject go)
        {
            var renderers = go.GetComponentsInChildren<MeshRenderer>().Where(r => !r.name.EndsWith("_Low1")).ToArray();
            var bounds = renderers[0].bounds;
            foreach (var r in renderers) bounds.Encapsulate(r.bounds);
            return Mathf.Max(bounds.size.x, bounds.size.z);
        }

        /// <summary>Renders the demo camera into a PNG (for review, not for the store).</summary>
        public static string Shot(string path, string target, float x, float y, float z, float lookUp, float fov)
        {
            var camera = Camera.main;
            var subject = GameObject.Find(target).transform;
            camera.transform.position = subject.TransformPoint(new Vector3(x, y, z));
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
            System.IO.File.WriteAllBytes(path, image.EncodeToPNG());
            camera.targetTexture = null;
            RenderTexture.active = null;
            Object.Destroy(texture);
            Object.Destroy(image);
            return path;
        }

        /// <summary>Edit Mode: opens a demo scene, counts its enabled cameras and renders the Main Camera (review only).</summary>
        public static string RenderScene(string sceneName, string path)
        {
            UnityEditor.SceneManagement.EditorSceneManager.OpenScene(FarmMachineryRelease.WorkScenePath(sceneName));
            var enabled = Object.FindObjectsByType<Camera>(FindObjectsSortMode.None);
            var camera = Camera.main;
            var texture = new RenderTexture(1600, 900, 24) { antiAliasing = 4 };
            camera.targetTexture = texture;
            camera.Render();
            RenderTexture.active = texture;
            var image = new Texture2D(1600, 900, TextureFormat.RGB24, false);
            image.ReadPixels(new Rect(0, 0, 1600, 900), 0, 0);
            image.Apply();
            System.IO.File.WriteAllBytes(path, image.EncodeToPNG());
            camera.targetTexture = null;
            RenderTexture.active = null;
            Object.DestroyImmediate(texture);
            Object.DestroyImmediate(image);
            var missing = Object.FindObjectsByType<Transform>(FindObjectsSortMode.None).Sum(t => GameObjectUtility.GetMonoBehavioursWithMissingScriptCount(t.gameObject));
            return $"{sceneName}: enabled cameras {enabled.Length}, main '{camera.name}', missing scripts {missing}";
        }

        /// <summary>Play Mode in Demo_Animations: snapshot of the camera and of one moving part per animator.</summary>
        public static string AnimatorSnapshot()
        {
            var animators = Object.FindObjectsByType<Animator>(FindObjectsSortMode.None).OrderBy(a => a.name).ToArray();
            var log = new StringBuilder($"{animators.Length} animators, camera {Camera.main.transform.position.ToString("F1")}" + System.Environment.NewLine);
            foreach (var animator in animators.Where(a => a.GetComponent<Camera>() == null))
            {
                var parts = animator.GetComponentsInChildren<Transform>(true);
                var sum = parts.Sum(t => t.localEulerAngles.x + t.localEulerAngles.y + t.localEulerAngles.z + t.localPosition.sqrMagnitude);
                log.AppendLine($"{animator.name}: time {animator.GetCurrentAnimatorStateInfo(0).normalizedTime:F2}, pose {sum:F1}");
            }
            return log.ToString();
        }

        private static float LowestPoint(GameObject go) => go.GetComponentsInChildren<MeshRenderer>().Where(r => !r.name.EndsWith("_Low1")).Min(r => r.bounds.min.y);
        private static float HighestPoint(GameObject go) => go.GetComponentsInChildren<MeshRenderer>().Where(r => !r.name.EndsWith("_Low1")).Max(r => r.bounds.max.y);
    }
}
