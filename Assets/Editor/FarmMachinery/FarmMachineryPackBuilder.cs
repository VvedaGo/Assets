using System.Text;
using PackTools.Editor;
using UnityEditor;

namespace FarmMachinery.Editor
{
    /// <summary>Farm Machinery settings and menu for the shared PackTools (Assets/Editor/PackTools, Tools/README.md).</summary>
    public static class FarmMachineryPackBuilder
    {
        public static readonly PackConfig Config = new PackConfig
        {
            Root = FarmMachineryRelease.LiteRoot,   // working root: Full-only items are staged in for every build (FarmMachineryRelease.Staged)
            Tag = "FarmMachinery",
            TextureRegex = @"T_FarmMachinery_[A-Za-z0-9]+_BaseColor",
            Prefix = FarmMachineryCatalog.Prefix,
            PrefabNames = FarmMachineryCatalog.PrefabNames(),   // prefabs are named after the FBX, layouts use IDs (see FarmMachineryCatalog)
            LayoutDir = "planning/FarmMachinery/layouts",
            RenderTempDir = "farmmachinery_scene",
            BeforeSave = prefab => { FarmMachineryGlass.Apply(prefab); FarmMachineryColliders.Apply(prefab); },
        };

        [MenuItem("Tools/Farm Machinery/Build Prefabs")]
        public static string Build() => FarmMachineryRelease.Staged(() => PackPrefabBuilder.Build(Config));

        /// <summary>Base prefabs (shared builder, then glass) → variants → compositions → playable variants → checks. Everything after
        /// the bases depends on them, so rerun after every Build Prefabs.</summary>
        [MenuItem("Tools/Farm Machinery/Build All")]
        public static string BuildAll() => FarmMachineryRelease.Staged(() => new StringBuilder()
            .AppendLine(Build())
            .AppendLine(FarmMachineryVariants.Build())
            .AppendLine(FarmMachineryCompositions.Build())
            .AppendLine(FarmMachineryPlayable.BuildPrefabs())
            .AppendLine(FarmMachineryAnimations.Build())
            .AppendLine(FarmMachineryChecks.Run())
            .ToString());
    }
}
