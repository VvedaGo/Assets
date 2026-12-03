using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEngine;
using static FarmMachinery.Editor.FarmMachineryCatalog;

namespace FarmMachinery.Editor
{
    /// <summary>
    /// Glass panes of the reworked models are FBX nodes "&lt;part&gt;_Glass". After PackPrefabBuilder (one atlas material per prefab)
    /// each pane gets the transparent URP/Lit glass material, moves under its part (a door pane turns with the door) and stays
    /// in both LOD levels.
    /// </summary>
    public static class FarmMachineryGlass
    {
        public const string Suffix = "_Glass";
        public const string MaterialName = "M_FarmMachinery_Glass";

        public static string MaterialPath => $"{FarmMachineryPackBuilder.Config.MaterialDir}/{MaterialName}.mat";

        public static bool IsGlass(Renderer renderer) => renderer.name.EndsWith(Suffix);

        public static string Apply()
        {
            var log = new StringBuilder("[FarmMachinery] glass\n");
            foreach (var item in Items)
            {
                var path = BasePath(item.Id);
                if (!File.Exists(path)) continue;
                var root = PrefabUtility.LoadPrefabContents(path);
                try
                {
                    var panes = root.GetComponentsInChildren<MeshRenderer>(true).Where(IsGlass).ToArray();
                    if (panes.Length == 0) continue;
                    var material = Material();
                    foreach (var pane in panes)
                    {
                        var partName = pane.name.Substring(0, pane.name.Length - Suffix.Length);
                        pane.transform.SetParent(Require(root, partName), true);
                        pane.sharedMaterials = Enumerable.Repeat(material, pane.sharedMaterials.Length).ToArray();
                        pane.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                    }
                    var group = root.GetComponent<LODGroup>();
                    if (group != null)
                    {
                        var levels = group.GetLODs();
                        for (var i = 0; i < levels.Length; i++)
                            levels[i].renderers = levels[i].renderers.Where(r => r != null && !IsGlass(r)).Concat(panes).ToArray();
                        group.SetLODs(levels);
                        group.RecalculateBounds();
                    }
                    PrefabUtility.SaveAsPrefabAsset(root, path);
                    log.AppendLine($"{item.Id}: {panes.Length} panes");
                }
                finally { PrefabUtility.UnloadPrefabContents(root); }
            }
            AssetDatabase.SaveAssets();
            Debug.Log(log.ToString());
            return log.ToString();
        }

        private static Material Material()
        {
            var material = AssetDatabase.LoadAssetAtPath<Material>(MaterialPath);
            if (material == null)
            {
                material = new Material(Shader.Find("Universal Render Pipeline/Lit"));
                AssetDatabase.CreateAsset(material, MaterialPath);
            }
            material.SetFloat("_Surface", 1f);                     // transparent, alpha blend, specular kept on the pane
            material.SetFloat("_Blend", 0f);
            material.SetFloat("_BlendModePreserveSpecular", 1f);
            material.SetFloat("_SrcBlend", (float)UnityEngine.Rendering.BlendMode.One);
            material.SetFloat("_DstBlend", (float)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha);
            material.SetFloat("_SrcBlendAlpha", (float)UnityEngine.Rendering.BlendMode.One);
            material.SetFloat("_DstBlendAlpha", (float)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha);
            material.SetFloat("_ZWrite", 0f);
            material.SetFloat("_ReceiveShadows", 0f);
            material.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
            material.EnableKeyword("_ALPHAPREMULTIPLY_ON");
            material.EnableKeyword("_RECEIVE_SHADOWS_OFF");
            material.SetOverrideTag("RenderType", "Transparent");
            material.SetShaderPassEnabled("DepthOnly", false);
            material.SetShaderPassEnabled("ShadowCaster", false);
            material.renderQueue = (int)UnityEngine.Rendering.RenderQueue.Transparent;
            material.SetColor("_BaseColor", new Color(0.50f, 0.72f, 0.84f, 0.22f));
            material.SetFloat("_Metallic", 0f);
            material.SetFloat("_Smoothness", 0.88f);
            material.enableInstancing = true;
            EditorUtility.SetDirty(material);
            return material;
        }
    }
}
