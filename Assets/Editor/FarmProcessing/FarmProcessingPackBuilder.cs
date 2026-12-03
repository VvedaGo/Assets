using System.Collections.Generic;
using PackTools.Editor;
using UnityEditor;

namespace FarmProcessing.Editor
{
    /// <summary>Farm Processing settings and menu for the shared PackTools (Assets/Editor/PackTools, Tools/README.md).</summary>
    public static class FarmProcessingPackBuilder
    {
        public static readonly PackConfig Config = new PackConfig
        {
            Root = "Assets/FarmProcessing",
            Tag = "FarmProcessing",
            TextureRegex = @"T_FarmProcessing_[A-Za-z0-9]+_BaseColor",
            Prefix = "FMS_Workshop_",
            LayoutDir = "Assets/Editor/FarmProcessing",
            RenderTempDir = "FarmProcessing_scene",
            FloorTiles = new Dictionary<string, string> { { "W", "MOD-01" }, { "S", "MOD-02" }, { "P", "MOD-02_Plain" } },
            // byte-identical flat palettes (Asset Store 2.1.c: no redundant files)
            SharedAtlases = new Dictionary<string, string[]>
            {
                { "Workshop", new[] { "FUR03", "FUR04", "FUR06", "FUR07", "FUR11", "FUR12", "MOD01", "MOD07", "MOD09", "MOD11", "MOD12", "PRD01",
                                      "TOL01", "TOL02", "TOL03", "TOL04", "TOL05", "TOL06", "TOL07", "TOL09", "TOL11", "TOL12", "TOL13", "TOL14",
                                      "TOL15", "TOL16" } },
                { "Worktop", new[] { "FUR01", "FUR09", "MOD10" } },
                { "Walls", new[] { "MOD03", "MOD04", "MOD05" } },
            },
            BackdropNames = new Dictionary<string, string> { { "Demo_Catalog", "Light" }, { "Demo_Compositions", "Light" } },
            // lever press: the stone hangs far beside the table, one box would be mostly air
            ColliderGroups = new Dictionary<string, string[][]>
            {
                { "FMS_Workshop_STA_02", new[] { new[] { "Frame", "Mould", "Cheese", "Plate" }, new[] { "Pail" }, new[] { "Lever" }, new[] { "Weight" } } },
                // smoker: cabinet and racks on the root; the door, modelled 100 degrees open, gets its own box below
                { "FMS_Workshop_STA_11", new[] { new[] { "Body", "Rack_1", "Rack_2" } } },
            },
            PartColliders = new Dictionary<string, PackConfig.PartBox[]>
            {
                { "FMS_Workshop_STA_11", new[] { new PackConfig.PartBox("Door", 100f) } },   // +100: aligned with the closed door
            },
        };

        [MenuItem("Tools/Farm Processing/Build Prefabs")]
        public static string Build() => PackPrefabBuilder.Build(Config);
    }
}
