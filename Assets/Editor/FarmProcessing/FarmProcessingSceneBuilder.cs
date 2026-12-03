using PackTools.Editor;
using UnityEditor;
using UnityEngine;

namespace FarmProcessing.Editor
{
    /// <summary>Farm Processing demo scenes, built by the shared PackSceneBuilder from the text layouts next to this file.</summary>
    public static class FarmProcessingSceneBuilder
    {
        private static PackConfig C => FarmProcessingPackBuilder.Config;

        /// <summary>The store-media stage is not part of the delivered pack.</summary>
        public static PackConfig MediaConfig => C.WithDemoDir("Assets/Editor/FarmProcessing/MediaStage");

        /// <summary>Path of a pack demo scene or of the media stage, by scene name.</summary>
        public static string ScenePath(string sceneName)
        {
            var path = $"{C.DemoDir}/Scenes/{sceneName}.unity";
            return System.IO.File.Exists(path) ? path : $"{MediaConfig.DemoDir}/Scenes/{sceneName}.unity";
        }

        [MenuItem("Tools/Farm Processing/Build Courtyard Scene")]
        public static string BuildCourtyard() => PackSceneBuilder.Build(C, "FarmProcessingCourtyard.txt", "Demo_WorkshopCourtyard");

        [MenuItem("Tools/Farm Processing/Build Media Scene")]
        public static string BuildMedia() => PackSceneBuilder.Build(MediaConfig, "FarmProcessingMedia.txt", "Demo_Media", savePrefabs: false);

        [MenuItem("Tools/Farm Processing/Build Media Catalog Scene")]
        public static string BuildMediaCatalog() => PackSceneBuilder.Build(MediaConfig, "FarmProcessingMediaCatalog.txt", "Demo_MediaCatalog", savePrefabs: false);

        [MenuItem("Tools/Farm Processing/Build Catalog Scene")]
        public static string BuildCatalog() => PackSceneBuilder.Build(C, "FarmProcessingCatalog.txt", "Demo_Catalog", savePrefabs: false);

        [MenuItem("Tools/Farm Processing/Build Compositions (CMP prefabs)")]
        public static string BuildCompositions() => PackSceneBuilder.Build(C, "FarmProcessingCompositions.txt", "Demo_Compositions");

        [MenuItem("Tools/Farm Processing/Build All Scenes")]
        public static string BuildAll() => string.Join("\n", BuildCatalog(), BuildCompositions(), BuildCourtyard(), BuildMedia(), BuildMediaCatalog());

        public static void Render(Camera cam, string path, int width, int height, int supersample) =>
            PackSceneBuilder.Render(cam, path, width, height, supersample);
    }
}
