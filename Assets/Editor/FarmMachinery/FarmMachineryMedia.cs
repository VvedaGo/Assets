using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using static FarmMachinery.Editor.FarmMachineryCatalog;
using Object = UnityEngine.Object;

namespace FarmMachinery.Editor
{
    /// <summary>
    /// Store images and mechanism video of Lite (REQUIREMENTS STORE-12…14), not shipped. Every frame is rendered here from the
    /// pack prefabs: scene shots and the video in Play Mode on Demo_Playground (the playable components pose the machines),
    /// neutral sheets in Edit Mode on Demo_Catalog_Lite. Text is added afterwards only on Card, Cover, video title and LOD
    /// labels (AssetStore/FarmMachinery/Lite/Media/tools/compose_media.py).
    /// </summary>
    public static class FarmMachineryMedia
    {
        private const float Fps = 30f;
        private static readonly List<GameObject> Spawned = new List<GameObject>();

        // ------------------------------------------------------------------ actors

        private static GameObject Spawn(string path, float x, float z, float yaw, float y = 0.02f)
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(path) ?? throw new InvalidOperationException($"missing {path}");
            var go = Object.Instantiate(prefab, new Vector3(x, y, z), Quaternion.Euler(0f, yaw, 0f));
            go.name = prefab.name;
            foreach (var group in go.GetComponentsInChildren<LODGroup>()) group.ForceLOD(0);   // store frames always show LOD0
            Spawned.Add(go);
            return go;
        }

        private static FarmVehicle Tractor(string id, string colour, float x, float z, float yaw) =>
            Spawn(FarmMachineryPlayable.Path(id, colour, "Drivable"), x, z, yaw).GetComponent<FarmVehicle>();

        private static FarmImplement Machine(string id, float x, float z, float yaw, string variant = null) =>
            Spawn(FarmMachineryPlayable.Path(id, variant, "Hitchable"), x, z, yaw).GetComponent<FarmImplement>();

        /// <summary>Couples at once: the implement jumps onto the coupling and its parking leg folds.</summary>
        private static FarmImplement Hitch(FarmVehicle tractor, FarmImplement implement)
        {
            tractor.Hitch.Attach(implement);
            Physics.SyncTransforms();
            tractor.Hitch.Follow(1f);
            tractor.Hitch.Follow(1f);
            implement.SnapStand();
            return implement;
        }

        private static void Pose(FarmImplement implement, float progress)
        {
            implement.Mechanism.Pose(progress);
            foreach (var ram in implement.GetComponents<FarmTelescope>()) ram.Apply();
        }

        private static void Lift(FarmVehicle tractor, float share)
        {
            tractor.Linkage.Pose(tractor.Linkage.RaisedAngle * share);
            tractor.Hitch.Follow(1f);
        }

        private static void Drive(FarmVehicle tractor, float seconds, float throttle, float steer, float step = 1f / Fps)
        {
            for (var t = 0f; t < seconds - step * 0.5f; t += step)
            {
                Physics.SyncTransforms();
                tractor.Tick(new FarmDriveInput { Throttle = throttle, Steer = steer, Brake = Mathf.Approximately(throttle, 0f) }, true, step);
            }
        }

        private static void Clear()
        {
            foreach (var go in Spawned.Where(g => g != null)) Object.DestroyImmediate(go);
            Spawned.Clear();
        }

        // ------------------------------------------------------------------ camera

        private static void Render(Vector3 from, Vector3 at, float fov, int width, int height, string path)
        {
            var camera = Camera.main;
            camera.transform.position = from;
            camera.transform.LookAt(at);
            camera.fieldOfView = fov;
            camera.nearClipPlane = 0.08f;
            var texture = RenderTexture.GetTemporary(width, height, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB, 8);
            camera.targetTexture = texture;
            camera.Render();
            RenderTexture.active = texture;
            var image = new Texture2D(width, height, TextureFormat.RGB24, false);
            image.ReadPixels(new Rect(0, 0, width, height), 0, 0);
            image.Apply();
            File.WriteAllBytes(path, path.EndsWith(".jpg") ? image.EncodeToJPG(95) : image.EncodeToPNG());
            camera.targetTexture = null;
            RenderTexture.active = null;
            RenderTexture.ReleaseTemporary(texture);
            Object.DestroyImmediate(image);
        }

        private static Vector3 V(float x, float y, float z) => new Vector3(x, y, z);

        // ------------------------------------------------------------------ scene stills (Play Mode, Demo_Playground)

        private sealed class Still
        {
            public string Name;
            public Func<(Vector3 From, Vector3 At, float Fov)> Set;
            public int Width = 2400, Height = 1600;
        }

        private static IEnumerable<Still> Stills()
        {
            yield return new Still
            {
                Name = "05_FieldWork", Set = () =>
                {
                    var red = Tractor("TRC-01", null, -6.5f, -7.5f, 8f);
                    Hitch(red, Machine("IMP-01", 0f, -30f, 0f));
                    Drive(red, 0.4f, 0f, 0f);
                    var big = Tractor("TRC-02", "Blue", 5.5f, 1f, 270f);
                    Hitch(big, Machine("TRL-01", 20f, -30f, 0f, "Grain"));
                    Drive(big, 1.5f, 0.6f, -0.06f);
                    var green = Tractor("TRC-01", "Green", 0f, 13f, 115f);
                    Hitch(green, Machine("IMP-02", 30f, -30f, 0f));
                    Machine("TRL-02", 8f, 13f, 200f, "Cargo");
                    Machine("TRL-03", 14f, 12f, 160f);
                    return (V(-17.5f, 8.2f, -20f), V(-1.5f, 0.6f, -1f), 34f);
                },
            };
            yield return new Still
            {
                Name = "06_Articulated", Set = () =>
                {
                    var big = Tractor("TRC-02", null, 6f, 1f, 270f);
                    Hitch(big, Machine("ATT-02", 30f, -30f, 0f));
                    Drive(big, 1.3f, 0.5f, 0.9f);
                    var t = big.transform;
                    return (t.TransformPoint(-7.2f, 3.3f, 7.4f), t.TransformPoint(0.1f, 1.35f, 0.4f), 33f);
                },
            };
            yield return new Still
            {
                Name = "07_Cab", Set = () =>
                {
                    var red = Tractor("TRC-01", null, 0f, 1f, 270f);
                    red.Door.Pose(1f);
                    var t = red.transform;
                    return (t.TransformPoint(-5.4f, 3.3f, 2.9f), t.TransformPoint(0f, 1.75f, -0.15f), 33f);
                },
            };
            yield return new Still
            {
                Name = "08_PloughTurnover", Set = () =>
                {
                    var red = Tractor("TRC-01", null, -8f, -6f, 0f);
                    var plough = Hitch(red, Machine("IMP-01", 20f, -30f, 0f));
                    Lift(red, 1f);
                    Pose(plough, 0.36f);
                    var t = red.transform;
                    return (t.TransformPoint(-6.2f, 3.2f, -7.4f), t.TransformPoint(0.1f, 1.15f, -2.7f), 36f);
                },
            };
            yield return new Still
            {
                Name = "09_Tipping", Set = () =>
                {
                    var green = Tractor("TRC-01", "Green", 3f, 1f, 270f);
                    var trailer = Hitch(green, Machine("TRL-01", 25f, -30f, 0f));
                    Drive(green, 0.4f, 0f, 0f);
                    Pose(trailer, 1f);
                    trailer.transform.Find("Bed/Load_Grain")?.gameObject.SetActive(false);
                    var t = trailer.transform;
                    return (t.TransformPoint(-11.5f, 4.6f, 5.5f), t.TransformPoint(0f, 2.1f, 1.2f), 36f);
                },
            };
            yield return new Still
            {
                Name = "10_Spraying", Set = () =>
                {
                    var blue = Tractor("TRC-01", "Blue", 2.5f, -9.5f, 0f);
                    var sprayer = Hitch(blue, Machine("IMP-03", 25f, -30f, 0f));
                    Pose(sprayer, 1f);
                    Drive(blue, 1f, 0.6f, 0f);
                    var t = sprayer.transform;
                    return (t.TransformPoint(-8.5f, 5.4f, -9.5f), t.TransformPoint(0.4f, 1.1f, 1.8f), 40f);
                },
            };
            yield return new Still
            {
                Name = "11_Mowing", Set = () =>
                {
                    var green = Tractor("TRC-01", "Green", -4f, 8.5f, 90f);
                    var mower = Hitch(green, Machine("IMP-04", 30f, -30f, 0f));
                    Pose(mower, 1f);
                    Drive(green, 1f, 0.5f, 0f);
                    var t = green.transform;
                    return (t.TransformPoint(7.4f, 3.6f, -6.6f), t.TransformPoint(0.7f, 0.9f, -1.6f), 36f);
                },
            };
            yield return new Still
            {
                Name = "12_DiscHarrow", Set = () =>
                {
                    var big = Tractor("TRC-02", "Green", -6f, -8f, 90f);
                    var harrow = Hitch(big, Machine("IMP-05", 30f, -30f, 0f));
                    Pose(harrow, 1f);
                    Drive(big, 0.8f, 0.5f, 0f);
                    var t = harrow.transform;
                    return (t.TransformPoint(-7.6f, 4.6f, -5.8f), t.TransformPoint(0f, 0.8f, 1.3f), 37f);
                },
            };
            yield return new Still
            {
                Name = "13_Seeder", Set = () =>
                {
                    var red = Tractor("TRC-01", null, 3f, -9f, 0f);
                    var seeder = Hitch(red, Machine("IMP-02", 30f, -30f, 0f));
                    Pose(seeder, 1f);
                    Drive(red, 0.6f, 0.4f, 0f);
                    var t = seeder.transform;
                    return (t.TransformPoint(-3.9f, 3.6f, -4.6f), t.TransformPoint(0f, 1.0f, 0.4f), 38f);
                },
            };
            yield return new Still
            {
                Name = "14_Trailers", Set = () =>
                {
                    Machine("TRL-02", -3.4f, 10.4f, 222f, "Cargo");
                    var tank = Machine("TRL-03", 0.9f, 9.4f, 222f);
                    Pose(tank, 1f);
                    Machine("TRL-01", 5.0f, 10.4f, 222f, "Grain");
                    return (V(-6.5f, 7.5f, -2.9f), V(0.9f, 1.1f, 10.2f), 39f);
                },
            };
            yield return new Still
            {
                Name = "15_Implements", Set = () =>
                {
                    Machine("IMP-06", -3.1f, 9.6f, 205f);
                    Machine("IMP-01", 0.0f, 10.2f, 232f);
                    var hitch = Machine("ATT-01", 1.0f, 7.2f, 205f);
                    hitch.transform.position += Vector3.down * 0.47f;
                    var weight = Machine("ATT-02", 2.6f, 7.4f, 30f);
                    weight.transform.position += Vector3.down * 0.07f;
                    var mower = Machine("IMP-04", 3.7f, 9.8f, 200f);
                    Pose(mower, 1f);
                    return (V(-2.0f, 5.8f, -0.4f), V(0.1f, 0.55f, 9.0f), 40f);
                },
            };
            yield return new Still
            {
                Name = "16_Fleet", Set = () =>
                {
                    Tractor("TRC-02", null, -5.4f, 6.5f, 200f);
                    Tractor("TRC-01", "Green", -0.9f, 5.2f, 200f);
                    Tractor("TRC-01", "Blue", 3.0f, 5.6f, 200f);
                    Tractor("TRC-02", "Blue", 7.8f, 7.5f, 200f);
                    Machine("TRL-01", -6.5f, 15f, 205f, "Grain");
                    Machine("TRL-02", -1.5f, 15.5f, 205f, "Cargo");
                    Machine("TRL-03", 3.5f, 15f, 205f);
                    Machine("IMP-03", 9f, 15.5f, 200f);
                    Machine("IMP-02", -6.0f, 0.2f, 200f);
                    Machine("IMP-06", 6.6f, 0.6f, 160f);
                    return (V(0.5f, 11f, -15.5f), V(0.4f, 0.4f, 7.5f), 38f);
                },
            };
            yield return new Still
            {
                Name = "03_Cover", Width = 1950, Height = 1300, Set = () =>
                {
                    var red = Tractor("TRC-01", null, -3.4f, -7.6f, 272f);
                    Hitch(red, Machine("IMP-01", 20f, -30f, 0f));
                    Lift(red, 1f);
                    var big = Tractor("TRC-02", "Blue", 4.6f, 1.0f, 270f);
                    Hitch(big, Machine("TRL-01", 25f, -30f, 0f, "Grain"));
                    Drive(big, 0.5f, 0f, 0f);
                    return (V(-11.6f, 4.6f, -15.8f), V(0.2f, 2.4f, -3.4f), 36f);
                },
            };
            yield return new Still
            {
                Name = "02_Card", Width = 1260, Height = 840, Set = () =>
                {
                    var red = Tractor("TRC-01", null, -1.5f, -7f, 272f);
                    Hitch(red, Machine("IMP-01", 20f, -30f, 0f));
                    Lift(red, 1f);
                    return (V(-7.4f, 3.9f, -14.0f), V(0.2f, 2.0f, -7.0f), 35f);
                },
            };
            yield return new Still
            {
                Name = "04_Social", Width = 1200, Height = 630, Set = () =>
                {
                    var big = Tractor("TRC-02", null, 0f, 1f, 270f);
                    Hitch(big, Machine("TRL-01", 25f, -30f, 0f, "Grain"));
                    Drive(big, 0.4f, 0f, 0f);
                    Tractor("TRC-01", "Green", -2.4f, 9.8f, 230f);
                    return (V(-8.6f, 4.8f, -11.6f), V(2.0f, 1.4f, 1.6f), 34f);
                },
            };
        }

        /// <summary>Play Mode on Demo_Playground. Renders the scene stills whose name contains <paramref name="filter"/>.</summary>
        public static string RenderStills(string folder, string filter)
        {
            Prepare();
            Directory.CreateDirectory(folder);
            var done = new List<string>();
            foreach (var still in Stills().Where(s => s.Name.Contains(filter)))
            {
                try
                {
                    var view = still.Set();
                    Render(view.From, view.At, view.Fov, still.Width, still.Height, $"{folder}/{still.Name}.png");
                    done.Add(still.Name);
                }
                finally { Clear(); }
            }
            return string.Join(", ", done);
        }

        private static void Prepare()
        {
            if (!Application.isPlaying) throw new InvalidOperationException("enter Play Mode on Demo_Playground first");
            var controller = Object.FindFirstObjectByType<FarmDemoController>(FindObjectsInactive.Include);
            controller.gameObject.SetActive(false);
            var machines = GameObject.Find("Playground");
            if (machines != null) machines.SetActive(false);
            Clear();
        }

        // ------------------------------------------------------------------ video (Play Mode, Demo_Playground)

        private sealed class Segment
        {
            public float Seconds;
            /// <summary>Creates the actors and returns the per-frame update: time in the segment to camera (from, at, fov).</summary>
            public Func<Func<float, (Vector3 From, Vector3 At, float Fov)>> Set;
        }

        private static float Ease(float from, float to, float t) => Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(from, to, t));

        private static IEnumerable<Segment> Segments()
        {
            // opening: four short cuts of the biggest mechanisms
            yield return Tipping(1.5f, -0.27f, 1.15f, 0.84f);
            yield return Turnover(1.4f, -0.35f, 1.45f);
            yield return Wings(1.4f, -0.25f, 1.35f, 10f);
            yield return Booms(1.3f, -0.45f, 1.25f, 10f);

            // the cab tractor, short orbit, door opens
            yield return new Segment
            {
                Seconds = 2.5f, Set = () =>
                {
                    var red = Tractor("TRC-01", null, 1f, 1f, 270f);
                    return t =>
                    {
                        Drive(red, 1f / Fps, 0f, Mathf.Sin(t * 2.6f) * 0.8f);
                        red.Door.Pose(Ease(0.7f, 1.8f, t));
                        var a = Mathf.Lerp(-68f, -30f, t / 2.5f);
                        var local = Quaternion.Euler(0f, a, 0f) * new Vector3(0f, 0f, 8.0f);
                        return (red.transform.TransformPoint(local + V(0f, 3.0f, 0f)), red.transform.TransformPoint(0f, 1.6f, 0f), 34f);
                    };
                },
            };
            // driving, seen from the seat: steering wheel, front wheels and the farm ahead
            yield return new Segment
            {
                Seconds = 3.5f, Set = () =>
                {
                    var red = Tractor("TRC-01", null, 11f, 1f, 270f);
                    Tractor("TRC-02", "Blue", -5f, 7.8f, 150f);
                    Machine("TRL-01", -12f, 8.5f, 160f, "Grain");
                    Machine("TRL-02", 2f, 10.5f, 200f, "Cargo");
                    return t =>
                    {
                        Drive(red, 1f / Fps, 0.75f, Mathf.Sin(t * 2.1f) * 0.42f);
                        var body = red.transform;
                        var eye = red.Seat.position + Vector3.up * 0.74f - body.forward * 0.24f;
                        return (eye, eye + body.forward * 6f - Vector3.up * 1.75f, 66f);
                    };
                },
            };
            // reverse to the plough, couple, lift, pull away
            yield return new Segment
            {
                Seconds = 4.5f, Set = () =>
                {
                    var red = Tractor("TRC-01", null, 1.2f, 1f, 90f);
                    var plough = Machine("IMP-01", -4.4f, 1f, 90f);
                    var coupled = false;
                    return t =>
                    {
                        if (!coupled && t > 1.15f && red.Hitch.FindCandidate() != null)
                        {
                            red.Hitch.Attach(plough);
                            coupled = true;
                            red.Linkage.Toggle();
                        }
                        Drive(red, 1f / Fps, !coupled && t > 0.15f ? -0.7f : t > 2.9f ? 0.5f : 0f, t > 2.9f ? 0.3f : 0f);
                        return (V(-5.6f, 3.3f, -6.6f), V(-1.7f + Ease(2.9f, 4.5f, t) * 1.7f, 1.0f, 1f), 38f);
                    };
                },
            };
            yield return Turnover(3f, 0.2f, 2.5f);
            // articulated tractor with ballast, snaking along the road
            yield return new Segment
            {
                Seconds = 3f, Set = () =>
                {
                    var big = Tractor("TRC-02", "Blue", 8f, 1f, 270f);
                    Hitch(big, Machine("ATT-02", 30f, -30f, 0f));
                    return t =>
                    {
                        Drive(big, 1f / Fps, 0.6f, Mathf.Sin(t * 2.2f + 0.3f) * 0.95f);
                        return (big.transform.position + V(-8.0f, 4.6f, -8.4f), big.transform.position + V(0f, 1.3f, 0f), 35f);
                    };
                },
            };
            // front ballast: the locking bar opens and the slabs come off one by one
            yield return new Segment
            {
                Seconds = 3.5f, Set = () =>
                {
                    var big = Tractor("TRC-02", null, 2f, 1f, 270f);
                    var weight = Hitch(big, Machine("ATT-02", 30f, -30f, 0f));
                    return t =>
                    {
                        Pose(weight, Mathf.InverseLerp(0.25f, 3.0f, t));
                        var w = weight.transform;
                        return (w.TransformPoint(Mathf.Lerp(-2.7f, -2.35f, t / 3.5f), 1.85f, Mathf.Lerp(1.7f, 1.2f, t / 3.5f)), w.TransformPoint(0f, 0.82f, 0.28f), 36f);
                    };
                },
            };
            // quick hitch on the linkage: lever, spring latches, lift
            yield return new Segment
            {
                Seconds = 2.5f, Set = () =>
                {
                    var red = Tractor("TRC-01", null, -1f, -8f, 0f);
                    var coupler = Hitch(red, Machine("ATT-01", 30f, -30f, 0f));
                    return t =>
                    {
                        Pose(coupler, Mathf.InverseLerp(0.25f, 1.3f, t));
                        Lift(red, Ease(1.35f, 2.4f, t));
                        var c = coupler.transform;
                        return (c.TransformPoint(-1.25f, 1.45f, -1.55f), c.TransformPoint(-0.12f, 0.87f, 0f), 40f);
                    };
                },
            };
            yield return Tipping(4f, -0.15f, 3.1f, 2.4f);
            // tank trailer: filler hatch and outlet lever
            yield return new Segment
            {
                Seconds = 3f, Set = () =>
                {
                    var green = Tractor("TRC-01", "Green", 6.5f, 9.5f, 90f);
                    var tank = Hitch(green, Machine("TRL-03", 30f, -30f, 0f));
                    Drive(green, 0.3f, 0f, 0f);
                    return t =>
                    {
                        Pose(tank, Mathf.InverseLerp(0.3f, 2.1f, t));
                        var body = tank.transform;
                        return (body.TransformPoint(Mathf.Lerp(5.0f, 3.9f, t / 3f), 4.3f, -5.7f), body.TransformPoint(0f, 1.85f, -0.9f), 37f);
                    };
                },
            };
            yield return Booms(3.5f, 0.2f, 2.5f, 2.2f);
            // mower bar goes down, discs spin, mowing run
            yield return new Segment
            {
                Seconds = 3f, Set = () =>
                {
                    var green = Tractor("TRC-01", "Green", -8f, 8.5f, 90f);
                    var mower = Hitch(green, Machine("IMP-04", 30f, -30f, 0f));
                    var rotors = Enumerable.Range(1, 5).Select(i => mower.transform.Find($"Bar/Disc_{i}")).ToArray();
                    return t =>
                    {
                        Pose(mower, Mathf.InverseLerp(0.15f, 1.5f, t));
                        if (t > 1.2f)
                            foreach (var rotor in rotors) rotor.Rotate(Vector3.left, 790f / Fps, Space.Self);
                        Drive(green, 1f / Fps, t > 1.55f ? 0.6f : 0f, 0f);
                        return (green.transform.TransformPoint(6.8f, 3.6f, -7.0f), green.transform.TransformPoint(0.8f, 0.9f, -1.6f), 37f);
                    };
                },
            };
            yield return Wings(3f, 0.15f, 2.4f, 2.2f);
            // seeder markers and lid
            yield return new Segment
            {
                Seconds = 2.5f, Set = () =>
                {
                    var red = Tractor("TRC-01", null, 3f, -10f, 0f);
                    var seeder = Hitch(red, Machine("IMP-02", 30f, -30f, 0f));
                    return t =>
                    {
                        Pose(seeder, Mathf.InverseLerp(0.15f, 1.9f, t));
                        return (seeder.transform.TransformPoint(Mathf.Lerp(-4.6f, -3.0f, t / 2.5f), 3.7f, -4.7f), seeder.transform.TransformPoint(0f, 1.0f, 0.3f), 40f);
                    };
                },
            };
            // the fleet, rising camera
            yield return new Segment
            {
                Seconds = 3f, Set = () =>
                {
                    var view = Stills().First(s => s.Name == "16_Fleet").Set();
                    // the two implements in front of the road would be cut by the frame edges while the camera rises
                    foreach (var near in Spawned.Where(go => go != null && go.transform.position.z < 3f)) near.SetActive(false);
                    return t => (Vector3.Lerp(view.From + V(-1f, -5.0f, 4.8f), view.From + V(0f, -0.8f, 1.4f), Ease(0f, 2.7f, t)), view.At, view.Fov);
                },
            };
        }

        // The four mechanisms of the opening return later at full length: one definition each. The mechanism runs from rest to
        // open between the two times; a start below zero cuts into a movement that is already under way.

        private static Segment Tipping(float seconds, float start, float end, float emptyAt) => new Segment
        {
            Seconds = seconds, Set = () =>
            {
                var green = Tractor("TRC-01", "Green", 3f, 1f, 270f);
                var trailer = Hitch(green, Machine("TRL-01", 25f, -30f, 0f, "Grain"));
                Drive(green, 0.4f, 0f, 0f);
                var load = trailer.transform.Find("Bed/Load_Grain").gameObject;
                return t =>
                {
                    Pose(trailer, Mathf.InverseLerp(start, end, t));
                    load.SetActive(t < emptyAt);
                    var a = Mathf.Lerp(-80f, -56f, t / seconds);
                    var local = Quaternion.Euler(0f, a, 0f) * new Vector3(0f, 0f, 12.3f);
                    return (trailer.transform.TransformPoint(local + V(0f, 4.3f, 1f)), trailer.transform.TransformPoint(0f, 2.1f, 1f), 37f);
                };
            },
        };

        private static Segment Turnover(float seconds, float start, float end) => new Segment
        {
            Seconds = seconds, Set = () =>
            {
                var red = Tractor("TRC-01", null, -8f, -6f, 0f);
                var plough = Hitch(red, Machine("IMP-01", 20f, -30f, 0f));
                Lift(red, 1f);
                return t =>
                {
                    Pose(plough, Mathf.InverseLerp(start, end, t));
                    return (red.transform.TransformPoint(Mathf.Lerp(-5.4f, -3.6f, t / seconds), 2.9f, -7.9f), red.transform.TransformPoint(0.1f, 1.1f, -2.7f), 36f);
                };
            },
        };

        private static Segment Wings(float seconds, float start, float end, float driveFrom) => new Segment
        {
            Seconds = seconds, Set = () =>
            {
                var big = Tractor("TRC-02", null, -7f, -8f, 90f);
                var harrow = Hitch(big, Machine("IMP-05", 30f, -30f, 0f));
                return t =>
                {
                    Pose(harrow, Mathf.InverseLerp(start, end, t));
                    Drive(big, 1f / Fps, t > driveFrom ? 0.5f : 0f, 0f);
                    return (harrow.transform.TransformPoint(-6.6f, 4.5f, -6.8f), harrow.transform.TransformPoint(0f, 0.8f, 0.9f), 38f);
                };
            },
        };

        private static Segment Booms(float seconds, float start, float end, float driveFrom) => new Segment
        {
            Seconds = seconds, Set = () =>
            {
                var blue = Tractor("TRC-01", "Blue", 2.5f, -8.5f, 0f);
                var sprayer = Hitch(blue, Machine("IMP-03", 25f, -30f, 0f));
                return t =>
                {
                    Pose(sprayer, Mathf.InverseLerp(start, end, t));
                    Drive(blue, 1f / Fps, t > driveFrom ? 0.6f : 0f, 0f);
                    return (sprayer.transform.TransformPoint(-6.3f, 5.6f, -9.2f), sprayer.transform.TransformPoint(0.2f, 0.9f, 1.0f), 43f);
                };
            },
        };

        /// <summary>Play Mode on Demo_Playground. Renders one segment of the video as numbered JPG frames starting at
        /// <paramref name="firstFrame"/>; returns the next free frame number.</summary>
        public static int RenderSegment(int index, string folder, int firstFrame, int stride)
        {
            Prepare();
            Directory.CreateDirectory(folder);
            var segment = Segments().ElementAt(index);
            var frame = firstFrame;
            try
            {
                var update = segment.Set();
                var frames = Mathf.RoundToInt(segment.Seconds * Fps);
                for (var f = 0; f < frames; f++, frame++)
                {
                    var view = update(f / Fps);
                    if (f % stride == 0) Render(view.From, view.At, view.Fov, 1920, 1080, $"{folder}/f{frame:D5}.jpg");
                }
            }
            finally { Clear(); }
            return frame;
        }

        public static int SegmentCount => Segments().Count();

        // ------------------------------------------------------------------ neutral renders (Edit Mode, Demo_Catalog_Lite)

        /// <summary>Moves the camera, keeping its direction, until the items under <paramref name="root"/> (not the backdrop) fill the frame.</summary>
        private static (Vector3 From, Vector3 At) Fit(Camera camera, Transform root, Vector3 from, Vector3 at, float fov, float aspect, float fill)
        {
            var corners = root.GetComponentsInChildren<MeshRenderer>()
                .Where(r => !r.name.EndsWith("_Low1") && !r.name.StartsWith("Backdrop"))
                .SelectMany(r => Enumerable.Range(0, 8).Select(i => r.transform.TransformPoint(r.localBounds.center +
                    Vector3.Scale(r.localBounds.extents, new Vector3((i & 1) * 2 - 1, (i & 2) - 1, (i & 4) / 2 - 1)))))
                .ToArray();
            var forward = (at - from).normalized;
            var rotation = Quaternion.LookRotation(forward);
            var tanV = Mathf.Tan(fov * 0.5f * Mathf.Deg2Rad);
            var tanH = tanV * aspect;
            for (var pass = 0; pass < 30; pass++)
            {
                var local = corners.Select(c => Quaternion.Inverse(rotation) * (c - from)).ToArray();
                float minU = local.Min(p => p.x / (p.z * tanH)), maxU = local.Max(p => p.x / (p.z * tanH));
                float minV = local.Min(p => p.y / (p.z * tanV)), maxV = local.Max(p => p.y / (p.z * tanV));
                var depth = local.Average(p => p.z);
                var size = Mathf.Max(maxU - minU, maxV - minV) * 0.5f / fill;
                from += rotation * new Vector3((minU + maxU) * 0.5f * tanH * depth, (minV + maxV) * 0.5f * tanV * depth, depth * (1f - size));
            }
            return (from, from + forward * 30f);
        }

        /// <summary>Edit Mode: LOD0 | LOD1 pairs, colour line-up, catalogue sheet and icon. The scene is not saved.</summary>
        public static string RenderNeutral(string folder)
        {
            Directory.CreateDirectory(folder);
            var scene = EditorSceneManager.OpenScene(FarmMachineryRelease.WorkScenePath("Demo_Catalog_Lite"));
            var camera = Camera.main;
            var sheetFrom = camera.transform.position;
            var sheetAt = sheetFrom + camera.transform.forward * 30f;
            var sheetFov = camera.fieldOfView;
            // the sheet camera is fitted for 16:9; keep its width on the 3:2 store frame
            var wide = Mathf.Atan(Mathf.Tan(sheetFov * 0.5f * Mathf.Deg2Rad) * (16f / 9f) / 1.5f) * 2f * Mathf.Rad2Deg;
            var root = scene.GetRootGameObjects().First(g => g.name == FarmMachineryPackBuilder.Config.Tag + "_Demo").transform;
            foreach (var group in root.GetComponentsInChildren<LODGroup>()) group.ForceLOD(0);
            var fitted = Fit(camera, root, sheetFrom, sheetAt, wide, 1.5f, 0.94f);
            Render(fitted.From, fitted.At, wide, 2400, 1600, $"{folder}/19_Catalog.png");
            foreach (var t in root.GetComponentsInChildren<Transform>(true).Where(t => PrefabUtility.IsOutermostPrefabInstanceRoot(t.gameObject)).ToArray())
                t.gameObject.SetActive(false);

            GameObject Show(string id, float x, float z, float yaw, int lod, string variant = null)
            {
                var go = Spawn(PrefabPath(id, variant), x, z, yaw, 0f);
                var group = go.GetComponent<LODGroup>();
                if (group != null) group.ForceLOD(lod);
                return go;
            }

            try
            {
                foreach (var (id, name, distance) in new[] { ("TRC-01", "20_LOD_CabTractor", 1f), ("TRC-02", "21_LOD_LargeTractor", 1.3f) })
                {
                    Show(id, -2.6f * distance, 0f, 215f, 0);
                    Show(id, 2.6f * distance, 0f, 215f, 1);
                    Render(V(0f, 5.6f * distance, -13.2f * distance), V(0f, 1.2f, 0f), 30f, 2400, 1600, $"{folder}/{name}.png");
                    Clear();
                }
                Show("TRC-01", -3.9f, 0f, 215f, 0);
                Show("TRC-01", 0f, 0f, 215f, 0, "Green");
                Show("TRC-01", 3.9f, 0f, 215f, 0, "Blue");
                Show("TRC-02", -5.2f, 9.6f, 215f, 0);
                Show("TRC-02", 0f, 9.6f, 215f, 0, "Green");
                Show("TRC-02", 5.2f, 9.6f, 215f, 0, "Blue");
                Render(V(0f, 16.5f, -19.5f), V(0f, 0.2f, 4.0f), 31f, 2400, 1600, $"{folder}/18_Colours.png");
                Clear();

                var backdrop = root.Find("Backdrop_Ground");
                if (backdrop != null) backdrop.gameObject.SetActive(false);
                camera.clearFlags = CameraClearFlags.SolidColor;
                camera.backgroundColor = new Color32(0x17, 0x3C, 0x45, 0xFF);
                Show("TRC-01", 0f, 0f, 218f, 0);
                Render(V(0f, 4.1f, -9.3f), V(0.05f, 1.45f, 0f), 29f, 1024, 1024, $"{folder}/01_Icon.png");
            }
            finally
            {
                Clear();
                EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);        // leave the catalogue scene unsaved
            }
            return "neutral renders done";
        }
    }
}
