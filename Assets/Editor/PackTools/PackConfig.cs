using System.Collections.Generic;
using UnityEngine;

namespace PackTools.Editor
{
    /// <summary>
    /// Per-pack settings for the shared pack tools (PackPrefabBuilder, PackSceneBuilder). A pack keeps a tiny wrapper with
    /// its menu items and one PackConfig (see Tools/README.md). Folder layout under Root:
    ///   Art/Models/&lt;Category&gt;/*.fbx, Art/Textures/*.png, Art/Materials, Art/Prefabs/&lt;Category&gt;, Demo/Scenes, Documentation.
    /// </summary>
    public sealed class PackConfig
    {
        /// <summary>Pack root, e.g. "Assets/FarmProcessing".</summary>
        public string Root;
        /// <summary>Short tag for logs, e.g. "FarmProcessing".</summary>
        public string Tag;
        /// <summary>Regex that finds the atlas name inside an FBX, e.g. T_FarmProcessing_[A-Za-z0-9]+_BaseColor.</summary>
        public string TextureRegex;
        /// <summary>Prefab/asset name prefix in front of the ID with '_' (STA-05 -> FMS_Workshop_STA_05).</summary>
        public string Prefix = "FMS_";
        /// <summary>Folder with the scene layout text files.</summary>
        public string LayoutDir;
        /// <summary>Floor fill codes for the 'floor' layout directive (code -> item ID).</summary>
        public Dictionary<string, string> FloorTiles = new Dictionary<string, string>();
        /// <summary>Folder under %TEMP% where scene shots are rendered.</summary>
        public string RenderTempDir = "pack_scene";
        public Color Backdrop = new Color32(0x17, 0x3C, 0x45, 0xFF);
        /// <summary>LODGroup screen heights: LOD0 down to this, LOD1 down to CullHeight.</summary>
        public float Lod0Height = 0.25f, CullHeight = 0.015f;
        public float Smoothness = 0.15f;
        /// <summary>
        /// Models that need a tighter fit than one box: model name -> groups of part names ("Frame" for
        /// &lt;model&gt;_Frame). Each group becomes one BoxCollider on the prefab root; parts left out get none.
        /// </summary>
        public Dictionary<string, string[][]> ColliderGroups = new Dictionary<string, string[][]>();
        /// <summary>
        /// Moving panels that get their own BoxCollider on the part, so it follows the animation: model name -> parts.
        /// The box lives on a child "&lt;part&gt;_Collider" turned by Yaw degrees about the part's Y axis, so a panel modelled
        /// swung open still gets a thin box.
        /// </summary>
        public Dictionary<string, PartBox[]> PartColliders = new Dictionary<string, PartBox[]>();

        public sealed class PartBox
        {
            public string Part; public float Yaw;
            public PartBox(string part, float yaw) { Part = part; Yaw = yaw; }
        }
        /// <summary>
        /// Byte-identical atlases shared by several models: shared name -> atlas tokens of the members
        /// (T_&lt;Tag&gt;_&lt;token&gt;_BaseColor). The first member's texture and material become T_/M_&lt;Tag&gt;_&lt;shared name&gt; and
        /// keep their GUIDs; the other copies are removed after the prefabs stop using them (PackPrefabBuilder).
        /// </summary>
        public Dictionary<string, string[]> SharedAtlases = new Dictionary<string, string[]>();
        /// <summary>Scenes with the same backdrop colour share one material: scene name -> suffix of M_Demo_Backdrop_.</summary>
        public Dictionary<string, string> BackdropNames = new Dictionary<string, string>();

        public string ModelDir => Root + "/Art/Models";
        public string MaterialDir => Root + "/Art/Materials";
        public string TextureDir => Root + "/Art/Textures";
        public string PrefabDir => Root + "/Art/Prefabs";
        public string DemoDir => demoDir ?? Root + "/Demo";
        private string demoDir;
        /// <summary>The same pack with scenes and demo materials in another folder, e.g. a capture stage outside the pack.</summary>
        public PackConfig WithDemoDir(string dir)
        {
            var copy = (PackConfig)MemberwiseClone();
            copy.demoDir = dir;
            return copy;
        }
        public string ReportPath => ".work/ImportReport_" + Tag + ".txt";   // outside Assets: the Asset Store validator takes any .txt under the pack for documentation

        /// <summary>
        /// Prefab path of a catalogue ID: category = the part before the first '-' (STA-05 -> Art/Prefabs/STA/...).
        /// "ID@Variant" names a prefab variant in its own folder (STA-05@Animated -> Art/Prefabs/Animated/..._STA_05_Animated).
        /// </summary>
        public string PrefabPath(string id)
        {
            var at = id.IndexOf('@');
            if (at > 0)
            {
                var variant = id.Substring(at + 1);
                return $"{PrefabDir}/{variant}/{Prefix}{id.Substring(0, at).Replace('-', '_')}_{variant}.prefab";
            }
            var dash = id.IndexOf('-');
            var category = dash > 0 ? id.Substring(0, dash) : id;
            return $"{PrefabDir}/{category}/{Prefix}{id.Replace('-', '_')}.prefab";
        }
    }
}
