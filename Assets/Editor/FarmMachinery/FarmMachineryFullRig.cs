using System.Collections.Generic;
using UnityEngine;

namespace FarmMachinery.Editor
{
    /// <summary>
    /// Moving parts of the Full models (angles checked in Blender, see .work/models/FarmMachinery/&lt;ID&gt;_*/build.py), shared
    /// by the playable variants, the animation clips and the compound colliders. Angles and axes are Unity local values.
    /// </summary>
    public static class FarmMachineryFullRig
    {
        public sealed class Move
        {
            public string Part;
            public Vector3 Axis = Vector3.right;
            public float Angle, Delay;
            public Vector3 Shift;
        }

        public sealed class Spin
        {
            public string Part;
            public Vector3 Axis;
            /// <summary>Multiple of 180, so that the 2 s Work clip loops without a jump.</summary>
            public float Speed;
        }

        public sealed class Slide
        {
            public string Part;
            public Vector3 Travel;
            public float Hertz;
        }

        public sealed class Group
        {
            public string Label;
            public Move[] Moves;
            public float Seconds = 2.5f;
        }

        public enum Kind { Harvester, Header, Towed, Static }

        public sealed class Rig
        {
            public string Id, Name;
            public Kind Kind;
            public string[] Variants = { null };
            public Spin[] Spins = new Spin[0];
            public Slide[] Slides = new Slide[0];
            /// <summary>Harvester: door, unload, service. Header, towed and static: one Action group.</summary>
            public Group Door, Unload, Service, Action;
            public string[] Rams = new string[0];
            public string[] Wheels = new string[0];
            public bool RunWhenMoving, Running;
        }

        private static Move M(string part, Vector3 axis, float angle, float delay = 0f) => new Move { Part = part, Axis = axis, Angle = angle, Delay = delay };
        private static Spin S(string part, Vector3 axis, float speed) => new Spin { Part = part, Axis = axis, Speed = speed };
        private static Group G(string label, params Move[] moves) => new Group { Label = label, Moves = moves };

        private static readonly Vector3 X = Vector3.right, Y = Vector3.up, Z = Vector3.forward;
        private static readonly string[] Four = { "Wheel_FL", "Wheel_FR", "Wheel_RL", "Wheel_RR" };
        private static readonly string[] Two = { "Wheel_L", "Wheel_R" };
        private static readonly string[] Colours = { null, "Green", "Blue" };

        private static Spin[] Numbered(string prefix, int count, Vector3 axis, float speed, bool alternate, params Spin[] more)
        {
            var list = new List<Spin>();
            for (var i = 1; i <= count; i++) list.Add(S($"{prefix}_{i:00}", axis, alternate && i % 2 == 0 ? -speed : speed));
            list.AddRange(more);
            return list.ToArray();
        }

        private static Move[] Snouts()
        {
            var moves = new Move[7];
            for (var i = 0; i < 7; i++) moves[i] = M($"Snout_{i + 1}", Vector3.right, -35, 0.04f * i);
            return moves;
        }

        public static IReadOnlyList<Rig> Rigs => _rigs ?? (_rigs = Create());
        private static Rig[] _rigs;

        private static Rig[] Create() => new[]
        {
            new Rig
            {
                Id = "HRV-01", Name = "Combine harvester", Kind = Kind.Harvester, Variants = Colours, Wheels = Four,
                Door = G("door", M("Door_L", Y, 75)),
                Unload = G("unload auger", M("Auger_Unload", Y, -95)),
                Service = G("tank covers and side panels", M("Tank_Cover_L", Z, -100), M("Tank_Cover_R", Z, 100, 0.1f), M("Panel_L", Z, -65, 0.3f), M("Panel_R", Z, 65, 0.3f)),
                Spins = new[] { S("Pulley_L", X, 360), S("Pulley_R", X, 360), S("Screen_Rotor", Y, 540), S("Spreader_L", Y, 720), S("Spreader_R", Y, -720) },
                Rams = new[] { "Piston_L", "Piston_R" },
            },
            new Rig
            {
                Id = "HRV-03", Name = "Forage harvester", Kind = Kind.Harvester, Variants = Colours, Wheels = Four,
                Door = G("door", M("Door_L", Y, 75)),
                Unload = G("silage spout", M("Spout", Y, -75), M("Spout_Tip", X, -20, 0.4f)),
                Service = G("side panels", M("Panel_L", Z, -65), M("Panel_R", Z, 65, 0.1f)),
                Spins = new[] { S("Pulley_L", X, 360), S("Pulley_R", X, 360), S("Screen_Rotor", Y, 540), S("Roll_Upper", X, -360), S("Roll_Lower", X, 360) },
                Rams = new[] { "Piston_L", "Piston_R", "Piston_Tip" },
            },
            new Rig
            {
                Id = "ATT-03", Name = "Grain header", Kind = Kind.Header,
                Action = G("reel lift", M("Reel_Arm", X, -14)),
                Spins = new[] { S("Reel", X, 180), S("Auger_Cross", X, 360) },
                Slides = new[] { new Slide { Part = "Knife", Travel = new Vector3(0.04f, 0f, 0f), Hertz = 3f } },
                Rams = new[] { "Piston_L", "Piston_R" },
            },
            new Rig
            {
                Id = "ATT-04", Name = "Corn header", Kind = Kind.Header,
                Action = G("divider hoods", Snouts()),
                Spins = Numbered("StalkRoll", 12, new Vector3(0f, 0.176f, -0.984f), 360, true, S("Auger_Cross", X, 360)),
            },
            new Rig
            {
                Id = "ATT-05", Name = "Pickup header", Kind = Kind.Header,
                Action = G("wind guard", M("Guard", X, -30)),
                Spins = new[] { S("Pickup", X, 360), S("Auger_Cross", X, 360) },
            },
            new Rig
            {
                Id = "TRL-04", Name = "Header trailer", Kind = Kind.Towed, Wheels = Four,
                Action = G("latches, boards and stand", M("Latches_L", Z, -180), M("Latches_R", Z, 180), M("Board_L", Y, 180, 0.2f), M("Board_R", Y, -180, 0.2f), M("Jack", X, 90)),
            },
            new Rig
            {
                Id = "TRL-05", Name = "Grain cart", Kind = Kind.Towed, Wheels = Two, Variants = new[] { null, "Full" },
                Action = G("unload auger", M("Auger_Unload", Y, -150), M("Spout_Flap", Z, 60, 0.7f), M("Jack", X, 90)),
                Spins = new[] { S("Floor_Auger", Z, 360) },
            },
            new Rig
            {
                Id = "TRL-06", Name = "Bale trailer", Kind = Kind.Towed, Wheels = Four, Variants = new[] { null, "Loaded" },
                Action = G("racks, stakes and stand", M("Rack_Front", X, -86), M("Rack_Rear", X, 86), M("Stakes_L", Z, 90, 0.3f), M("Stakes_R", Z, -90, 0.3f), M("Jack", X, 90)),
                Spins = new[] { S("Winch", X, 180) },
            },
            new Rig
            {
                Id = "EQP-01", Name = "Grain auger", Kind = Kind.Towed, Wheels = Two, Running = true,
                Action = G("stand", M("Jack", X, 90)),
                Spins = new[] { S("Intake_Screw", Z, 360), S("Pulley_Motor", X, 720), S("Pulley_Drive", X, 360) },
            },
            new Rig
            {
                Id = "HRV-02", Name = "Round baler", Kind = Kind.Towed, Wheels = Two, RunWhenMoving = true,
                Action = G("tailgate", M("Tailgate", X, 80), M("Pickup", X, -8)),
                Spins = Numbered("Roller", 10, X, 360, false, S("Pickup_Rotor", X, 360), S("Net_Roll", X, 180)),
                Rams = new[] { "Piston_L", "Piston_R" },
            },
            new Rig
            {
                Id = "IMP-07", Name = "Hay rake", Kind = Kind.Towed, Wheels = Two, RunWhenMoving = true,
                Action = G("rake arms", M("Arm_L", Z, 90), M("Arm_R", Z, -90), M("Jack", X, 90)),
                Spins = new[] { S("Rotor_L", X, 180), S("Rotor_R", X, -180) },
            },
            new Rig
            {
                Id = "EQP-02", Name = "Grain bin", Kind = Kind.Static, Running = true,
                Action = new Group
                {
                    Label = "door, hatch and level gauge", Seconds = 3f,
                    Moves = new[] { M("Door", Y, -90), M("Roof_Hatch", Z, -65, 0.2f), new Move { Part = "Level_Marker", Shift = new Vector3(0f, 2.2f, 0f) } },
                },
                Spins = new[] { S("Vent_Turbine", Y, 360), S("Fan_Rotor", new Vector3(0.7071f, 0f, -0.7071f), 720), S("Unload_Screw", new Vector3(0.617f, 0.489f, 0.617f).normalized, 360) },
            },
        };

        /// <summary>Compound colliders of the base prefabs: x0, x1, y0, y1, z0, z1 in root space. The first box is the main body.</summary>
        public static readonly Dictionary<string, float[][]> Boxes = new Dictionary<string, float[][]>
        {
            ["HRV-01"] = new[] { B(-1.45f, 1.45f, 0.6f, 3.45f, -4.2f, 1.46f), B(-1.42f, 1.42f, 1.9f, 3.65f, 1.46f, 3.15f), B(-1.8f, 1.8f, 0f, 1.8f, 0.3f, 2.1f), B(-0.8f, 0.8f, 0.4f, 1.85f, 2.3f, 4.2f) },
            ["HRV-03"] = new[] { B(-1.28f, 1.28f, 0.75f, 3.0f, -3.26f, 0.54f), B(-1.4f, 1.4f, 2.1f, 3.6f, 0.54f, 3.18f), B(-1.75f, 1.75f, 0f, 2.1f, 0.54f, 2.55f), B(-1.75f, 1.75f, 0f, 1.2f, -2.5f, -1.2f), B(-0.8f, 0.8f, 0.35f, 1.75f, 2.55f, 2.94f), B(-0.35f, 0.35f, 3.0f, 4.87f, -2.8f, 0.4f) },
            ["TRL-04"] = new[] { B(-1.1f, 1.1f, 0f, 1.02f, -3.61f, 2.15f), B(-0.45f, 0.45f, 0.4f, 0.65f, 2.15f, 3.6f) },
            ["TRL-05"] = new[] { B(-1.45f, 1.45f, 0.8f, 3.0f, -3.4f, 0.5f), B(-1.82f, 1.82f, 0f, 2.0f, -2.65f, -0.55f), B(-0.55f, 0.55f, 0.45f, 1.0f, 0.5f, 3.4f), B(-1.4f, 1.45f, 1.0f, 3.6f, 0.5f, 1.0f) },
            ["TRL-06"] = new[] { B(-1.26f, 1.26f, 0f, 1.05f, -4.4f, 2.94f), B(-1.2f, 1.2f, 1.05f, 2.3f, 2.83f, 2.94f), B(-1.2f, 1.2f, 1.05f, 2.3f, -4.24f, -4.13f), B(-0.75f, 0.75f, 0.45f, 0.95f, 2.94f, 4.5f) },
            ["EQP-01"] = new[] { B(-0.7f, 0.7f, 0.4f, 1.35f, 2.9f, 4.3f), B(-0.35f, 0.35f, 0.8f, 2.1f, 0.9f, 3.0f), B(-0.8f, 0.8f, 0f, 3.2f, -1.4f, 0.9f), B(-0.35f, 0.35f, 2.9f, 4.1f, -3.2f, -1.4f), B(-0.35f, 0.35f, 3.7f, 5.01f, -5.36f, -3.2f), B(-0.1f, 0.1f, 0f, 0.65f, 4.3f, 5.36f) },
            ["EQP-02"] = new[] { B(-2.9f, 2.9f, 0f, 4.4f, -1.9f, 1.9f), B(-1.9f, 1.9f, 0f, 4.4f, -3.0f, 3.0f), B(-1.9f, 1.9f, 4.4f, 5.3f, -1.9f, 1.9f), B(-0.5f, 0.5f, 5.3f, 6.0f, -0.5f, 0.5f), B(-3.19f, -2.9f, 0f, 5.2f, -0.5f, 0.5f) },
            ["HRV-02"] = new[] { B(-0.86f, 0.86f, 0.55f, 2.45f, -1.82f, 0f), B(-1.36f, 1.36f, 0f, 1.12f, -1.3f, -0.1f), B(-0.86f, 0.86f, 0.15f, 1.1f, 0f, 1.3f), B(-0.5f, 0.5f, 0f, 1.1f, 1.3f, 2.26f), B(-0.7f, 0.7f, 0.18f, 0.6f, -2.26f, -1.82f) },
            ["IMP-07"] = new[] { B(-0.96f, 0.96f, 0f, 1.4f, -2.3f, 0.7f), B(-0.7f, 0.7f, 0f, 0.9f, 0.7f, 2.3f), B(-1.46f, -0.7f, 1.4f, 3.39f, -1.9f, 0.3f), B(0.7f, 1.46f, 1.4f, 3.39f, -1.9f, 0.3f) },
        };

        private static float[] B(float x0, float x1, float y0, float y1, float z0, float z1) => new[] { x0, x1, y0, y1, z0, z1 };
    }
}
