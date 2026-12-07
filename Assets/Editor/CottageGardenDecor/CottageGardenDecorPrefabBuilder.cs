using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using System.Text.RegularExpressions;
using PackTools.Editor;
using UnityEditor;
using UnityEngine;

namespace CottageGardenDecor.Editor
{
    /// <summary>
    /// Pack-local copy of the shared PackPrefabBuilder (Assets/Editor/PackTools, this branch) with one difference: no automatic
    /// bounds BoxCollider; instead the per-model collider set of <see cref="CottageGardenDecorColliders"/> is added to the
    /// instance BEFORE the prefab is saved (STORE-21: added in the same save, so the file IDs of the collider components stay
    /// stable across rebuilds and composition prefabs never collect removed-component overrides). This is the BeforeSave idea
    /// of the shared builder on the Farm-Machinery branch; once that hook is on master this copy can go and the wrapper can call
    /// PackPrefabBuilder.Build with Config.BeforeSave = CottageGardenDecorColliders.Apply.
    /// Everything else (import settings, URP material per atlas, LOD1 pairing of "&lt;part&gt;_Low1", report) is the shared logic.
    /// </summary>
    public static class CottageGardenDecorPrefabBuilder
    {
        private static PackConfig C;
        private static Regex TextureName;

        public static string Build(PackConfig config)
        {
            C = config;
            TextureName = new Regex(config.TextureRegex, RegexOptions.Compiled);
            Directory.CreateDirectory(C.MaterialDir);
            Directory.CreateDirectory(Path.GetDirectoryName(C.ReportPath));
            ConfigureTextures();
            ConfigureModels();

            var lines = new List<string>();
            foreach (var guid in AssetDatabase.FindAssets("t:Model", new[] { C.ModelDir }).OrderBy(AssetDatabase.GUIDToAssetPath))
                lines.Add(BuildSingle(AssetDatabase.GUIDToAssetPath(guid)));

            AssetDatabase.SaveAssets();
            var report = new StringBuilder();
            report.AppendLine($"[{C.Tag}] {lines.Count} prefabs, {lines.Count(l => l.Contains(" ! "))} with issues");
            foreach (var l in lines) report.AppendLine(l);
            return report.ToString();
        }

        private static void ConfigureTextures()
        {
            foreach (var guid in AssetDatabase.FindAssets("t:Texture2D", new[] { C.TextureDir }))
            {
                var importer = (TextureImporter)AssetImporter.GetAtPath(AssetDatabase.GUIDToAssetPath(guid));
                if (importer.filterMode == FilterMode.Point && !importer.mipmapEnabled) continue;
                importer.filterMode = FilterMode.Point;
                importer.mipmapEnabled = false;
                importer.textureCompression = TextureImporterCompression.Uncompressed;
                importer.SaveAndReimport();
            }
        }

        private static void ConfigureModels()
        {
            foreach (var guid in AssetDatabase.FindAssets("t:Model", new[] { C.ModelDir }))
            {
                var importer = (ModelImporter)AssetImporter.GetAtPath(AssetDatabase.GUIDToAssetPath(guid));
                if (importer.materialImportMode == ModelImporterMaterialImportMode.None && !importer.isReadable) continue;
                importer.materialImportMode = ModelImporterMaterialImportMode.None;
                importer.importCameras = false;
                importer.importLights = false;
                importer.importAnimation = false;
                importer.animationType = ModelImporterAnimationType.None;
                importer.isReadable = false;
                importer.meshCompression = ModelImporterMeshCompression.Off;
                importer.importNormals = ModelImporterNormals.Import;
                importer.SaveAndReimport();
            }
        }

        private static string BuildSingle(string modelPath)
        {
            var category = Path.GetFileName(Path.GetDirectoryName(modelPath));
            var model = AssetDatabase.LoadAssetAtPath<GameObject>(modelPath);
            var texture = TextureName.Matches(File.ReadAllText(modelPath, Encoding.GetEncoding(28591))).Select(m => m.Value).FirstOrDefault();

            var dir = $"{C.PrefabDir}/{category}";
            Directory.CreateDirectory(dir);

            var instance = (GameObject)PrefabUtility.InstantiatePrefab(model);
            PrefabUtility.UnpackPrefabInstance(instance, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
            instance.name = model.name;

            var issues = new List<string>();
            var material = texture != null ? UrpMaterial(texture) : null;
            if (material == null) issues.Add("no texture in FBX");

            foreach (var r in instance.GetComponentsInChildren<Renderer>(true))
                r.sharedMaterials = Enumerable.Repeat(material, r.sharedMaterials.Length).ToArray();

            // LOD1 parts come as direct children of the root ("<part>_Low1"): move each under its part (follows a moving part),
            // LODGroup LOD0 = parts, LOD1 = *_Low1. A _Low1 without its part is an issue (stale node names).
            var lod1 = instance.GetComponentsInChildren<Renderer>(true).Where(r => r.name.EndsWith("_Low1")).ToArray();
            var unpaired = new List<string>();
            foreach (var r in lod1)
            {
                var partName = r.name.Substring(0, r.name.Length - 5);
                var part = instance.GetComponentsInChildren<Transform>(true).FirstOrDefault(t => t.name == partName);
                if (part != null) r.transform.SetParent(part, true);
                else unpaired.Add(r.name);
            }
            if (unpaired.Count > 0) issues.Add("LOD1 without part: " + string.Join("/", unpaired));
            var renderers = instance.GetComponentsInChildren<Renderer>(true).Where(r => !r.name.EndsWith("_Low1")).ToArray();
            if (lod1.Length > 0)
            {
                var group = instance.AddComponent<LODGroup>();
                group.SetLODs(new[] { new LOD(C.Lod0Height, renderers), new LOD(C.CullHeight, lod1) });
                group.RecalculateBounds();
            }

            var bounds = renderers[0].bounds;
            foreach (var r in renderers.Skip(1)) bounds.Encapsulate(r.bounds);

            var tris = renderers.Sum(r => r.GetComponent<MeshFilter>().sharedMesh.triangles.Length / 3);
            var lod1Tris = lod1.Sum(r => r.GetComponent<MeshFilter>().sharedMesh.triangles.Length / 3);
            var rootRot = instance.transform.localEulerAngles;
            if (rootRot.sqrMagnitude > 0.01f) issues.Add($"root rotation {rootRot}");
            if (Mathf.Abs(bounds.min.y) > 0.005f) issues.Add($"min Y {bounds.min.y:F3}");
            if ((instance.transform.localScale - Vector3.one).sqrMagnitude > 1e-6f) issues.Add($"root scale {instance.transform.localScale}");

            // BeforeSave (STORE-21): pack collider set, in the same save as the rest of the prefab
            var colliders = CottageGardenDecorColliders.Apply(instance, out var colliderIssue);
            if (colliderIssue != null) issues.Add(colliderIssue);

            PrefabUtility.SaveAsPrefabAsset(instance, $"{dir}/{model.name}.prefab");
            Object.DestroyImmediate(instance);

            var parts = renderers.Length > 1 ? $"  parts {renderers.Length}" : "";
            if (lod1Tris > 0) parts += $"  LOD1 {lod1Tris} ({lod1.Length} pairs)";
            return $"{category}/{model.name}  tris {tris}{parts}  size {bounds.size.x:F2}x{bounds.size.y:F2}x{bounds.size.z:F2}  colliders {colliders}" +
                   (issues.Count > 0 ? "  ! " + string.Join(", ", issues) : "");
        }

        private static Material UrpMaterial(string texName)
        {
            var matName = texName.Replace("T_", "M_").Replace("_BaseColor", "");
            var path = $"{C.MaterialDir}/{matName}.mat";
            var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (mat == null)
            {
                mat = new Material(Shader.Find("Universal Render Pipeline/Lit"));
                AssetDatabase.CreateAsset(mat, path);
            }
            mat.SetTexture("_BaseMap", AssetDatabase.LoadAssetAtPath<Texture2D>($"{C.TextureDir}/{texName}.png"));
            mat.SetColor("_BaseColor", Color.white);
            mat.SetFloat("_Metallic", 0f);
            mat.SetFloat("_Smoothness", C.Smoothness);
            mat.enableInstancing = true;
            EditorUtility.SetDirty(mat);
            return mat;
        }
    }
}
