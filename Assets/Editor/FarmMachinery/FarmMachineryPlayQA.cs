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
            log.AppendLine($"start: tractor {Pose(tractor)}, gap to plough {Gap(link, plough.FrontPoint):F2} m");
            var seconds = 0f;
            while (tractor.Hitch.FindCandidate() == null && seconds < 6f) { Drive(tractor, 0.1f, -1f, 0f); seconds += 0.1f; }
            log.AppendLine($"reversed {seconds:F1} s: candidate {tractor.Hitch.FindCandidate()?.DisplayName ?? "none"}, gap {Gap(link, plough.FrontPoint):F2} m");
            tractor.Hitch.ToggleCoupling();
            Drive(tractor, 1f, 0f, 0f);
            log.AppendLine($"coupled {tractor.Hitch.Mounted?.DisplayName ?? "none"}: point error {Vector3.Distance(link.position, plough.FrontPoint.position) * 1000:F1} mm");
            var groundY = LowestPoint(plough.gameObject);
            tractor.Linkage.Toggle();
            Drive(tractor, 2f, 0f, 0f);
            log.AppendLine($"raised: link height {link.position.y:F2} m, plough lowest point {groundY:F2} -> {LowestPoint(plough.gameObject):F2} m, " +
                           $"point error {Vector3.Distance(link.position, plough.FrontPoint.position) * 1000:F1} mm");
            var top = Child(tractor, "TopLink");
            log.AppendLine($"top link rotation {top.localEulerAngles.x:F1} deg, piston rod height {Child(tractor, "Piston_L_Rod").position.y:F2} m");
            Drive(tractor, 2.5f, 1f, 0.6f);
            log.AppendLine($"driven: tractor {Pose(tractor)}, point error {Vector3.Distance(link.position, plough.FrontPoint.position) * 1000:F1} mm, " +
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
            var tractor = Tractor("FMS_Mach_Tractor_Cab_Blue_Drivable");
            var grain = Implement("FMS_Mach_Trailer_Tipper_Grain_Hitchable");
            var empty = Implement("FMS_Mach_Trailer_Tipper_Hitchable");
            var fork = Child(tractor, "Hitch_Rear");
            // tractor nose away from the trailer, fork 0.6 m in front of the eye
            var offset = -tractor.transform.InverseTransformPoint(fork.position).z;
            tractor.transform.SetPositionAndRotation(new Vector3(grain.FrontPoint.position.x, 0.02f, grain.FrontPoint.position.z - 0.6f - offset), Quaternion.Euler(0f, 180f, 0f));
            Physics.SyncTransforms();
            log.AppendLine($"candidate {tractor.Hitch.FindCandidate()?.DisplayName ?? "none"}, gap {Gap(fork, grain.FrontPoint):F2} m");
            tractor.Hitch.ToggleCoupling();
            Drive(tractor, 1f, 0f, 0f);
            log.AppendLine($"coupled {tractor.Hitch.Towed?.DisplayName ?? "none"}: eye error {Gap(fork, grain.FrontPoint) * 1000:F1} mm");
            Drive(tractor, 2f, 1f, 0f);
            Drive(tractor, 2f, 1f, 1f);
            log.AppendLine($"towed round a bend: tractor {Pose(tractor)}, trailer {Pose(grain)}, eye error {Gap(fork, grain.FrontPoint) * 1000:F1} mm");
            // second trailer behind the first
            var rear = grain.RearHitch;
            var local = empty.transform.InverseTransformPoint(empty.FrontPoint.position);
            var heading = Quaternion.Euler(0f, grain.transform.eulerAngles.y, 0f);
            var target = rear.position - heading * Vector3.forward * 0.5f - heading * local;
            empty.transform.SetPositionAndRotation(new Vector3(target.x, 0.02f, target.z), heading);
            tractor.Hitch.ToggleCoupling();
            Drive(tractor, 1f, 0f, 0f);
            Drive(tractor, 2f, 1f, -0.7f);
            log.AppendLine($"train: second {grain.Next?.DisplayName ?? "none"}, eye errors {Gap(fork, grain.FrontPoint) * 1000:F1} / {Gap(rear, empty.FrontPoint) * 1000:F1} mm, " +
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
            var front = flatbed.FrontPoint.position;
            tractor.transform.SetPositionAndRotation(new Vector3(front.x, 0.02f, front.z - 6f), Quaternion.identity);
            Physics.SyncTransforms();
            Drive(tractor, 5f, 1f, 0f);
            var nose = tractor.transform.position.z + 2.21f;
            return $"blocking: tractor nose z {nose:F2}, trailer eye z {front.z:F2}, stopped {Mathf.Approximately(tractor.Speed, 0f) || nose < front.z + 0.3f}, speed {tractor.Speed:F2}";
        }

        /// <summary>Renders the demo camera into a PNG (for review, not for the store).</summary>
        public static string Shot(string path, string target, float x, float y, float z, float lookUp, float fov)
        {
            var camera = Camera.main;
            var subject = target == "grain" ? Implement("FMS_Mach_Trailer_Tipper_Grain_Hitchable").transform : Tractor(target).transform;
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

        private static float LowestPoint(GameObject go) => go.GetComponentsInChildren<MeshRenderer>().Where(r => !r.name.EndsWith("_Low1")).Min(r => r.bounds.min.y);
        private static float HighestPoint(GameObject go) => go.GetComponentsInChildren<MeshRenderer>().Where(r => !r.name.EndsWith("_Low1")).Max(r => r.bounds.max.y);
    }
}
