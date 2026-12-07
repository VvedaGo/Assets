// STORE-22: LOD0/LOD1 triangles over enabled renderers in active hierarchy (prefab contents), vs all renderers.
var sb = new System.Text.StringBuilder();
var guids = UnityEditor.AssetDatabase.FindAssets("t:Prefab", new[]{"Assets/CottageGardenDecor"});
foreach (var g in guids) {
  var path = UnityEditor.AssetDatabase.GUIDToAssetPath(g);
  var root = UnityEditor.PrefabUtility.LoadPrefabContents(path);
  int all0=0, all1=0, en0=0, en1=0; var dis = new System.Collections.Generic.List<string>();
  foreach (var t in root.GetComponentsInChildren<UnityEngine.Transform>(true))
    if (!t.gameObject.activeSelf) dis.Add("inactiveGO:" + t.name);
  foreach (var r in root.GetComponentsInChildren<UnityEngine.Renderer>(true)) {
    var mf = r.GetComponent<UnityEngine.MeshFilter>(); var m = mf ? mf.sharedMesh : null;
    int n = m ? m.triangles.Length/3 : 0;
    bool low = r.name.EndsWith("_Low1");
    bool on = r.enabled && r.gameObject.activeInHierarchy;
    if (!r.enabled) dis.Add("disabledRenderer:" + r.name);
    if (low) { all1+=n; if(on) en1+=n; } else { all0+=n; if(on) en0+=n; }
  }
  var lg = root.GetComponentsInChildren<UnityEngine.LODGroup>(true).Length;
  var col = root.GetComponentsInChildren<UnityEngine.Collider>(true).Length;
  var anim = root.GetComponentsInChildren<UnityEngine.Animator>(true).Length;
  var inst = 0; foreach (var t in root.GetComponentsInChildren<UnityEngine.Transform>(true)) if (t!=root.transform && UnityEditor.PrefabUtility.IsAnyPrefabInstanceRoot(t.gameObject)) inst++;
  sb.Append(path.Replace("Assets/CottageGardenDecor/Art/Prefabs/","")).Append('\t').Append(all0).Append('\t').Append(en0).Append('\t').Append(all1).Append('\t').Append(en1)
    .Append('\t').Append(lg).Append('\t').Append(col).Append('\t').Append(anim).Append('\t').Append(inst).Append('\t').Append(string.Join(";", dis)).Append('\n');
  UnityEditor.PrefabUtility.UnloadPrefabContents(root);
}
System.IO.File.WriteAllText(".work/pipeline/CottageGardenDecor/audit/unity/s2_tris.tsv", "prefab\tlod0_all\tlod0_enabled\tlod1_all\tlod1_enabled\tlodgroups\tcolliders\tanimators\tnested_instances\tdisabled\n" + sb);
return guids.Length;
