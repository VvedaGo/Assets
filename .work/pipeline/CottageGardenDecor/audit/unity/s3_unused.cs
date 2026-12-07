// STORE-09: pack files not reached by dependencies of the pack prefabs + scenes (+ Documentation as roots).
var roots = new System.Collections.Generic.List<string>();
foreach (var g in UnityEditor.AssetDatabase.FindAssets("t:Prefab", new[]{"Assets/CottageGardenDecor/Art/Prefabs"})) roots.Add(UnityEditor.AssetDatabase.GUIDToAssetPath(g));
int nPrefabs = roots.Count;
foreach (var g in UnityEditor.AssetDatabase.FindAssets("t:Scene", new[]{"Assets/CottageGardenDecor"})) roots.Add(UnityEditor.AssetDatabase.GUIDToAssetPath(g));
foreach (var f in System.IO.Directory.GetFiles("Assets/CottageGardenDecor/Documentation")) if (!f.EndsWith(".meta")) roots.Add(f.Replace(System.IO.Path.DirectorySeparatorChar,'/'));
var used = new System.Collections.Generic.HashSet<string>(UnityEditor.AssetDatabase.GetDependencies(roots.ToArray(), true));
var sb = new System.Text.StringBuilder();
int total = 0, unused = 0;
foreach (var f in System.IO.Directory.GetFiles("Assets/CottageGardenDecor", "*", System.IO.SearchOption.AllDirectories)) {
  if (f.EndsWith(".meta")) continue; total++;
  var p = f.Replace(System.IO.Path.DirectorySeparatorChar,'/');
  if (!used.Contains(p)) { unused++; sb.Append(p).Append('\n'); }
}
var outside = new System.Text.StringBuilder();
foreach (var u in used) if (!u.StartsWith("Assets/CottageGardenDecor/")) outside.Append(u).Append('\n');
System.IO.File.WriteAllText(".work/pipeline/CottageGardenDecor/audit/unity/s3_unused.txt", "roots " + roots.Count + " (prefabs " + nPrefabs + ")\nfiles " + total + " unused " + unused + "\n--- unused\n" + sb + "--- deps outside pack\n" + outside);
return roots.Count + " " + total + " " + unused;
