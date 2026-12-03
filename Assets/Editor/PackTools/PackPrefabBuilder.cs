using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using System.Text.RegularExpressions;
using UnityEditor;
using UnityEngine;

namespace PackTools.Editor
{
    /// <summary>
    /// Shared pack importer (origin: Farm Processing, 2026-11-20): model import settings, one URP/Lit material per atlas,
    /// single-item prefabs in Art/Prefabs/&lt;Category&gt; with a BoxCollider, a LODGroup when the FBX carries "&lt;part&gt;_LOD1"
    /// children (Tools/blender/make_lod1.py), and .work/ImportReport_<Tag>.txt (tris, parts, LOD1, size, issues).
    /// The atlas of each FBX is read from the FBX bytes. Idempotent: GUIDs of prefabs and materials are kept.
    /// </summary>
    public static class PackPrefabBuilder
    {
        private static PackConfig C;
        private static string ModelDir => C.ModelDir;
        private static string MaterialDir => C.MaterialDir;
        private static string TextureDir => C.TextureDir;
        private static string PrefabDir => C.PrefabDir;
        private static string ReportPath => C.ReportPath;
        private static Regex TextureName;

        public static string Build(PackConfig config)
        {
            C = config;
            TextureName = new Regex(config.TextureRegex, RegexOptions.Compiled);
            Directory.CreateDirectory(MaterialDir);
            Directory.CreateDirectory(Path.GetDirectoryName(ReportPath));
            var duplicates = ShareAtlases();
            ConfigureTextures();
            ConfigureModels();

            var report = new StringBuilder();
            var lines = new List<string>();
            foreach (var guid in AssetDatabase.FindAssets("t:Model", new[] { ModelDir }).OrderBy(AssetDatabase.GUIDToAssetPath))
                lines.Add(BuildSingle(AssetDatabase.GUIDToAssetPath(guid)));

            AssetDatabase.SaveAssets();
            var removed = RemoveDuplicates(duplicates);
            report.AppendLine($"[{C.Tag}] {lines.Count} prefabs, {lines.Count(l => l.Contains(" ! "))} with issues");
            report.AppendLine($"atlases {AssetDatabase.FindAssets("t:Texture2D", new[] { TextureDir }).Length}, " +
                              $"materials {AssetDatabase.FindAssets("t:Material", new[] { MaterialDir }).Length}" +
                              (removed > 0 ? $" ({removed} duplicate files removed in this run)" : ""));
            foreach (var group in C.SharedAtlases) report.AppendLine($"shared atlas {group.Key}: {string.Join(" ", group.Value)}");
            foreach (var l in lines) report.AppendLine(l);
            File.WriteAllText(ReportPath, report.ToString());
            // report lives outside Assets/ (see PackConfig.ReportPath), nothing to import
            Debug.Log(report.ToString());
            return report.ToString();
        }

        private static string AtlasName(string token) => $"T_{C.Tag}_{token}_BaseColor";
        private static string AtlasPath(string token) => $"{TextureDir}/{AtlasName(token)}.png";
        private static string MaterialPath(string token) => $"{MaterialDir}/M_{C.Tag}_{token}.mat";

        /// <summary>
        /// Gives every group of identical atlases one texture and one material under the shared name (renamed from the
        /// first member, so its GUIDs stay) and returns the member tokens whose own files are now redundant. A member
        /// copied in again (a re-export) is picked up the same way; if its pixels changed the build stops.
        /// </summary>
        private static List<string> ShareAtlases()
        {
            var redundant = new List<string>();
            foreach (var group in C.SharedAtlases)
                foreach (var token in group.Value)
                {
                    if (!File.Exists(AtlasPath(token))) continue;
                    if (!File.Exists(AtlasPath(group.Key)))
                    {
                        Rename(AtlasPath(token), AtlasPath(group.Key));
                        if (File.Exists(MaterialPath(token)) && !File.Exists(MaterialPath(group.Key)))
                            Rename(MaterialPath(token), MaterialPath(group.Key));
                        continue;
                    }
                    if (!File.ReadAllBytes(AtlasPath(token)).SequenceEqual(File.ReadAllBytes(AtlasPath(group.Key))))
                        throw new System.InvalidOperationException(
                            $"{AtlasName(token)} differs from the shared atlas {group.Key}: take {token} out of PackConfig.SharedAtlases");
                    redundant.Add(token);
                }
            return redundant;
        }

        private static void Rename(string from, string to)
        {
            var error = AssetDatabase.MoveAsset(from, to);
            if (!string.IsNullOrEmpty(error)) throw new System.InvalidOperationException($"{from} -> {to}: {error}");
        }

        /// <summary>Deletes the redundant materials, then textures; refuses while any text asset still names the GUID.</summary>
        private static int RemoveDuplicates(List<string> tokens)
        {
            var removed = 0;
            foreach (var path in tokens.Select(MaterialPath).Concat(tokens.Select(AtlasPath)).Where(File.Exists))
            {
                var guid = AssetDatabase.AssetPathToGUID(path);
                var users = Directory.EnumerateFiles("Assets", "*", SearchOption.AllDirectories)
                    .Where(f => new[] { ".prefab", ".unity", ".mat", ".asset", ".anim", ".controller", ".meta" }.Contains(Path.GetExtension(f)))
                    .Where(f => f.Replace('\\', '/') != path && f.Replace('\\', '/') != path + ".meta" && File.ReadAllText(f).Contains(guid))
                    .Take(3).ToArray();
                if (users.Length > 0) throw new System.InvalidOperationException($"{path} is still used by {string.Join(", ", users)}");
                AssetDatabase.DeleteAsset(path);
                removed++;
            }
            return removed;
        }

        private static void ConfigureTextures()
        {
            foreach (var guid in AssetDatabase.FindAssets("t:Texture2D", new[] { TextureDir }))
            {
                var importer = (TextureImporter)AssetImporter.GetAtPath(AssetDatabase.GUIDToAssetPath(guid));
                if (importer.filterMode == FilterMode.Point && !importer.mipmapEnabled) continue;
                importer.filterMode = FilterMode.Point;          // flat-colour atlas cells must not bleed
                importer.mipmapEnabled = false;
                importer.textureCompression = TextureImporterCompression.Uncompressed;
                importer.SaveAndReimport();
            }
        }

        private static void ConfigureModels()
        {
            foreach (var guid in AssetDatabase.FindAssets("t:Model", new[] { ModelDir }))
            {
                var importer = (ModelImporter)AssetImporter.GetAtPath(AssetDatabase.GUIDToAssetPath(guid));
                if (importer.materialImportMode == ModelImporterMaterialImportMode.None && !importer.isReadable) continue;
                importer.materialImportMode = ModelImporterMaterialImportMode.None;   // URP materials are assigned by Build()
                importer.importCameras = false;
                importer.importLights = false;
                importer.importAnimation = false;
                importer.animationType = ModelImporterAnimationType.None;
                importer.isReadable = false;
                importer.meshCompression = ModelImporterMeshCompression.Off;
                importer.importNormals = ModelImporterNormals.Import;               // flat-shaded facets as authored
                importer.SaveAndReimport();
            }
        }

        private static string BuildSingle(string modelPath)
        {
            var category = Path.GetFileName(Path.GetDirectoryName(modelPath));
            var model = AssetDatabase.LoadAssetAtPath<GameObject>(modelPath);
            var texture = TextureName.Matches(File.ReadAllText(modelPath, Encoding.GetEncoding(28591))).Select(m => m.Value).FirstOrDefault();
            if (texture != null)
                foreach (var group in C.SharedAtlases)
                    if (group.Value.Any(token => AtlasName(token) == texture)) texture = AtlasName(group.Key);

            var dir = $"{PrefabDir}/{category}";
            Directory.CreateDirectory(dir);

            var instance = (GameObject)PrefabUtility.InstantiatePrefab(model);
            PrefabUtility.UnpackPrefabInstance(instance, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
            instance.name = model.name;

            var issues = new List<string>();
            var material = texture != null ? UrpMaterial(texture) : null;
            if (material == null) issues.Add("no texture in FBX");

            foreach (var r in instance.GetComponentsInChildren<Renderer>(true))
                r.sharedMaterials = Enumerable.Repeat(material, r.sharedMaterials.Length).ToArray();

            // LOD1 parts are exported as direct children of the root ("<part>_Low1"); move each under its part so it
            // follows the moving part, and build a LODGroup (LOD0 = parts, LOD1 = *_Low1).
            var lod1 = instance.GetComponentsInChildren<Renderer>(true).Where(r => r.name.EndsWith("_Low1")).ToArray();
            foreach (var r in lod1)
            {
                var partName = r.name.Substring(0, r.name.Length - 5);
                var part = instance.GetComponentsInChildren<Transform>(true).FirstOrDefault(t => t.name == partName);   // parts can be nested (e.g. a crank under a stone)
                if (part != null) r.transform.SetParent(part, true);
            }
            // a model authored with its root off the origin (hanging items: root at the hang point) gets an identity prefab
            // root; the offset moves into the children, so the pivot is the FBX origin (below the item, on the ground)
            var offset = instance.transform.localPosition;
            if (offset.sqrMagnitude > 1e-10f && instance.GetComponent<Renderer>() == null)
            {
                foreach (Transform child in instance.transform) child.localPosition += offset;
                instance.transform.localPosition = Vector3.zero;
            }
            var renderers = instance.GetComponentsInChildren<Renderer>(true).Where(r => !r.name.EndsWith("_Low1")).ToArray();
            if (lod1.Length > 0)
            {
                var group = instance.AddComponent<LODGroup>();
                group.SetLODs(new[] { new LOD(C.Lod0Height, renderers), new LOD(C.CullHeight, lod1) });
                group.RecalculateBounds();
            }

            var bounds = Union(renderers);
            if (C.ColliderGroups.TryGetValue(model.name, out var groups))
                foreach (var group in groups)
                    AddBox(instance, Union(group.Select(part =>
                        renderers.FirstOrDefault(r => r.name == $"{model.name}_{part}") ??
                        throw new System.InvalidOperationException($"collider group of {model.name}: no part {part}")).ToArray()));
            else AddBox(instance, bounds);
            if (C.PartColliders.TryGetValue(model.name, out var panels))
                foreach (var panel in panels) AddPartBox(renderers, $"{model.name}_{panel.Part}", panel.Yaw);

            var tris = renderers.Sum(r => r.GetComponent<MeshFilter>().sharedMesh.triangles.Length / 3);
            var lod1Tris = lod1.Sum(r => r.GetComponent<MeshFilter>().sharedMesh.triangles.Length / 3);
            var rootRot = instance.transform.localEulerAngles;
            if (rootRot.sqrMagnitude > 0.01f) issues.Add($"root rotation {rootRot}");
            if (instance.transform.localPosition.sqrMagnitude > 1e-10f) issues.Add($"root position {instance.transform.localPosition}");
            if (Mathf.Abs(bounds.min.y) > 0.005f) issues.Add($"min Y {bounds.min.y:F3}");
            if ((instance.transform.localScale - Vector3.one).sqrMagnitude > 1e-6f) issues.Add($"root scale {instance.transform.localScale}");

            var boxes = instance.GetComponentsInChildren<BoxCollider>(true);
            var onParts = boxes.Count(b => b.gameObject != instance);

            PrefabUtility.SaveAsPrefabAsset(instance, $"{dir}/{model.name}.prefab");
            Object.DestroyImmediate(instance);

            var parts = renderers.Length > 1 ? $"  parts {renderers.Length}" : "";
            if (lod1Tris > 0) parts += $"  LOD1 {lod1Tris}";
            if (boxes.Length > 1) parts += $"  colliders {boxes.Length}" + (onParts > 0 ? $" ({onParts} on moving parts)" : "");
            return $"{category}/{model.name}  tris {tris}{parts}  size {bounds.size.x:F2}x{bounds.size.y:F2}x{bounds.size.z:F2}" +
                   (issues.Count > 0 ? "  ! " + string.Join(", ", issues) : "");
        }

        private static Bounds Union(Renderer[] renderers)
        {
            var bounds = renderers[0].bounds;
            foreach (var r in renderers.Skip(1)) bounds.Encapsulate(r.bounds);
            return bounds;
        }

        private static void AddBox(GameObject root, Bounds bounds)
        {
            var box = root.AddComponent<BoxCollider>();
            box.center = bounds.center - root.transform.position;
            box.size = bounds.size;
        }

        private static void AddPartBox(Renderer[] renderers, string partName, float yaw)
        {
            var part = renderers.FirstOrDefault(r => r.name == partName) ??
                       throw new System.InvalidOperationException($"part collider: no part {partName}");
            var holder = new GameObject(partName + "_Collider").transform;
            holder.SetParent(part.transform, false);
            holder.localRotation = Quaternion.Euler(0, yaw, 0);
            var toHolder = Quaternion.Inverse(holder.localRotation);
            var points = part.GetComponent<MeshFilter>().sharedMesh.vertices.Select(v => toHolder * v).ToArray();
            var bounds = new Bounds(points[0], Vector3.zero);
            foreach (var p in points) bounds.Encapsulate(p);
            var box = holder.gameObject.AddComponent<BoxCollider>();
            box.center = bounds.center;
            box.size = bounds.size;
        }

        private static Material UrpMaterial(string texName)
        {
            var matName = texName.Replace("T_", "M_").Replace("_BaseColor", "");
            var path = $"{MaterialDir}/{matName}.mat";
            var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (mat == null)
            {
                mat = new Material(Shader.Find("Universal Render Pipeline/Lit"));
                AssetDatabase.CreateAsset(mat, path);
            }
            mat.SetTexture("_BaseMap", AssetDatabase.LoadAssetAtPath<Texture2D>($"{TextureDir}/{texName}.png"));
            mat.SetColor("_BaseColor", Color.white);
            mat.SetFloat("_Metallic", 0f);
            mat.SetFloat("_Smoothness", C.Smoothness);
            mat.enableInstancing = true;
            EditorUtility.SetDirty(mat);
            return mat;
        }
    }
}
