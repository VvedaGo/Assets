// STORE-10 audit: placement of pack prefab instances measured from meshes (read-only; temporary DontSave colliders).
// Contexts: the 6 CMP prefabs (instantiated in a new empty scene over a y=0 ground quad) and the 3 shipped demo scenes.
// Per instance (leaf pack prefab instance, LOD0 renderers enabled+active):
//   groundGap  = min over vertices of (v.y - groundY(x,z)), groundY from a downward ray on the ground colliders
//   sink       = max over vertices of (groundY - v.y)  (how deep the mesh goes below the ground surface)
//   boundsGap  = renderer bounds.min.y - groundY at the bounds centre
//   contact    = min ray distance (6 axis directions, 0.5 m) from sampled vertices to any OTHER mesh (ground or instance)
// Pairs: AABB overlap on all axes > 0.05 m, then mesh penetration depth (vertices of A inside closed mesh B, depth = min
// distance to B's surface along 6 axes; inside = up and down rays both hit B's back faces).
var outDir = ".work/pipeline/CottageGardenDecor/audit/unity/";
var rows = new System.Text.StringBuilder("context\tinstance\tprefab\tverts\tgroundGap\tsink\tboundsGap\tcontact\n");
var pairs = new System.Text.StringBuilder("context\tA\tB\taabbOverlap\tmeshDepthAinB\tmeshDepthBinA\tinsideA\tinsideB\n");
var log = new System.Text.StringBuilder();
var oldBack = UnityEngine.Physics.queriesHitBackfaces;
UnityEngine.Physics.queriesHitBackfaces = true;
const int GroundLayer = 31, InstLayer = 30;
var dirs = new[] { UnityEngine.Vector3.down, UnityEngine.Vector3.up, UnityEngine.Vector3.left, UnityEngine.Vector3.right, UnityEngine.Vector3.forward, UnityEngine.Vector3.back };

string PathOf(UnityEngine.Transform t, UnityEngine.Transform stop) {
  var s = t.name + "#" + t.GetSiblingIndex();
  while (t.parent != null && t.parent != stop) { t = t.parent; s = t.name + "/" + s; }
  return s;
}
bool IsPackLeaf(UnityEngine.GameObject g) {
  if (!UnityEditor.PrefabUtility.IsAnyPrefabInstanceRoot(g)) return false;
  var p = UnityEditor.PrefabUtility.GetPrefabAssetPathOfNearestInstanceRoot(g);
  return p.StartsWith("Assets/CottageGardenDecor/Art/Prefabs/") && !p.Contains("/CMP/");
}
UnityEngine.MeshCollider AddCol(UnityEngine.Transform tmp, UnityEngine.MeshFilter mf, int layer) {
  var go = new UnityEngine.GameObject("c_" + mf.name);
  go.hideFlags = UnityEngine.HideFlags.DontSave;
  go.layer = layer;
  go.transform.SetParent(tmp, false);
  go.transform.SetPositionAndRotation(mf.transform.position, mf.transform.rotation);
  go.transform.localScale = mf.transform.lossyScale;
  var mc = go.AddComponent<UnityEngine.MeshCollider>();
  mc.sharedMesh = mf.sharedMesh;
  return mc;
}

void Analyze(string ctx, UnityEngine.Transform scope, UnityEngine.MeshFilter[] grounds) {
  var tmp = new UnityEngine.GameObject("__audit_tmp");
  tmp.hideFlags = UnityEngine.HideFlags.DontSave;
  foreach (var g in grounds) AddCol(tmp.transform, g, GroundLayer);
  var insts = new System.Collections.Generic.List<UnityEngine.GameObject>();
  foreach (var t in scope.GetComponentsInChildren<UnityEngine.Transform>(false)) if (IsPackLeaf(t.gameObject)) insts.Add(t.gameObject);
  var cols = new System.Collections.Generic.List<System.Collections.Generic.List<UnityEngine.MeshCollider>>();
  var verts = new System.Collections.Generic.List<UnityEngine.Vector3[]>();
  var boxes = new System.Collections.Generic.List<UnityEngine.Bounds>();
  foreach (var inst in insts) {
    var cl = new System.Collections.Generic.List<UnityEngine.MeshCollider>();
    var vl = new System.Collections.Generic.List<UnityEngine.Vector3>();
    var b = new UnityEngine.Bounds(); var has = false;
    foreach (var r in inst.GetComponentsInChildren<UnityEngine.MeshRenderer>(false)) {
      if (!r.enabled || r.name.EndsWith("_Low1")) continue;
      if (UnityEditor.PrefabUtility.GetNearestPrefabInstanceRoot(r.gameObject) != inst) continue;
      var mf = r.GetComponent<UnityEngine.MeshFilter>(); if (mf == null || mf.sharedMesh == null) continue;
      cl.Add(AddCol(tmp.transform, mf, InstLayer));
      var m = r.transform.localToWorldMatrix;
      foreach (var v in mf.sharedMesh.vertices) vl.Add(m.MultiplyPoint3x4(v));
      if (has) b.Encapsulate(r.bounds); else { b = r.bounds; has = true; }
    }
    cols.Add(cl); verts.Add(vl.ToArray()); boxes.Add(b);
  }
  UnityEngine.Physics.SyncTransforms();
  float GroundY(UnityEngine.Vector3 p) {
    UnityEngine.RaycastHit h;
    return UnityEngine.Physics.Raycast(new UnityEngine.Vector3(p.x, 200f, p.z), UnityEngine.Vector3.down, out h, 400f, 1 << GroundLayer) ? h.point.y : float.NaN;
  }
  UnityEngine.Vector3[] Sample(UnityEngine.Vector3[] vs, int n) {
    if (vs.Length <= n) return vs;
    var s = new System.Collections.Generic.List<UnityEngine.Vector3>();
    var step = vs.Length / (float)n;
    for (float k = 0; k < vs.Length; k += step) s.Add(vs[(int)k]);
    var low = (UnityEngine.Vector3[])vs.Clone();
    System.Array.Sort(low, (a, c) => a.y.CompareTo(c.y));
    for (int k = 0; k < System.Math.Min(150, low.Length); k++) s.Add(low[k]);
    return s.ToArray();
  }
  for (int i = 0; i < insts.Count; i++) {
    var vs = verts[i];
    if (vs.Length == 0) continue;
    float gap = float.PositiveInfinity, sink = float.NegativeInfinity;
    var samp = Sample(vs, 1500);
    foreach (var v in samp) {
      var gy = GroundY(v); if (float.IsNaN(gy)) continue;
      gap = System.Math.Min(gap, v.y - gy); sink = System.Math.Max(sink, gy - v.y);
    }
    var gyc = GroundY(boxes[i].center);
    var bgap = float.IsNaN(gyc) ? float.NaN : boxes[i].min.y - gyc;
    foreach (var c in cols[i]) c.enabled = false;
    float contact = float.PositiveInfinity;
    foreach (var v in Sample(vs, 500)) {
      foreach (var d in dirs) {
        UnityEngine.RaycastHit h;
        if (UnityEngine.Physics.Raycast(v - d * 0.002f, d, out h, 0.5f, (1 << GroundLayer) | (1 << InstLayer)))
          contact = System.Math.Min(contact, h.distance - 0.002f);
      }
      if (contact <= 0f) break;
    }
    foreach (var c in cols[i]) c.enabled = true;
    var pfb = System.IO.Path.GetFileNameWithoutExtension(UnityEditor.PrefabUtility.GetPrefabAssetPathOfNearestInstanceRoot(insts[i]));
    rows.Append(ctx).Append('\t').Append(PathOf(insts[i].transform, scope)).Append('\t').Append(pfb).Append('\t').Append(vs.Length).Append('\t')
      .Append(gap.ToString("F3")).Append('\t').Append(sink.ToString("F3")).Append('\t').Append(bgap.ToString("F3")).Append('\t')
      .Append(float.IsPositiveInfinity(contact) ? ">0.5" : contact.ToString("F3")).Append('\n');
  }
  // pairs
  float InsideDepth(UnityEngine.Vector3[] vs, System.Collections.Generic.List<UnityEngine.MeshCollider> bc, UnityEngine.Bounds bb, out int inside) {
    float depth = 0f; inside = 0;
    var e = bb; e.Expand(0.01f);
    foreach (var v in Sample(vs, 2000)) {
      if (!e.Contains(v)) continue;
      float nearest(UnityEngine.Vector3 d, out bool back) {
        float best = float.PositiveInfinity; back = false;
        foreach (var c in bc) { UnityEngine.RaycastHit h;
          if (c.Raycast(new UnityEngine.Ray(v, d), out h, 50f) && h.distance < best) { best = h.distance; back = UnityEngine.Vector3.Dot(h.normal, d) > 0f; } }
        return best;
      }
      bool bu, bd;
      var du = nearest(UnityEngine.Vector3.up, out bu); var dd = nearest(UnityEngine.Vector3.down, out bd);
      if (!(bu && bd) || float.IsInfinity(du) || float.IsInfinity(dd)) continue;
      inside++;
      float m = System.Math.Min(du, dd);
      foreach (var d in dirs) { bool bx; var dx = nearest(d, out bx); m = System.Math.Min(m, dx); }
      depth = System.Math.Max(depth, m);
    }
    return depth;
  }
  int aabbPairs = 0;
  for (int i = 0; i < insts.Count; i++) for (int j = i + 1; j < insts.Count; j++) {
    var a = boxes[i]; var b = boxes[j];
    var ov = UnityEngine.Mathf.Min(UnityEngine.Mathf.Min(a.max.x, b.max.x) - UnityEngine.Mathf.Max(a.min.x, b.min.x),
      UnityEngine.Mathf.Min(a.max.y, b.max.y) - UnityEngine.Mathf.Max(a.min.y, b.min.y),
      UnityEngine.Mathf.Min(a.max.z, b.max.z) - UnityEngine.Mathf.Max(a.min.z, b.min.z));
    if (ov <= 0.05f) continue;
    aabbPairs++;
    int ia, ib;
    var dab = InsideDepth(verts[i], cols[j], b, out ia);
    var dba = InsideDepth(verts[j], cols[i], a, out ib);
    pairs.Append(ctx).Append('\t').Append(PathOf(insts[i].transform, scope)).Append('\t').Append(PathOf(insts[j].transform, scope)).Append('\t')
      .Append(ov.ToString("F3")).Append('\t').Append(dab.ToString("F3")).Append('\t').Append(dba.ToString("F3")).Append('\t').Append(ia).Append('\t').Append(ib).Append('\n');
  }
  log.Append(ctx).Append(": instances ").Append(insts.Count).Append(", ground meshes ").Append(grounds.Length).Append(" [")
    .Append(string.Join(", ", System.Linq.Enumerable.Select(grounds, g => g.name))).Append("], aabb pairs >0.05: ").Append(aabbPairs).Append('\n');
  UnityEngine.Object.DestroyImmediate(tmp);
}

try {
  // compositions
  foreach (var g in UnityEditor.AssetDatabase.FindAssets("t:Prefab", new[] { "Assets/CottageGardenDecor/Art/Prefabs/CMP" })) {
    var path = UnityEditor.AssetDatabase.GUIDToAssetPath(g);
    UnityEditor.SceneManagement.EditorSceneManager.NewScene(UnityEditor.SceneManagement.NewSceneSetup.EmptyScene, UnityEditor.SceneManagement.NewSceneMode.Single);
    var inst = (UnityEngine.GameObject)UnityEditor.PrefabUtility.InstantiatePrefab(UnityEditor.AssetDatabase.LoadAssetAtPath<UnityEngine.GameObject>(path));
    var q = new UnityEngine.GameObject("__ground"); q.hideFlags = UnityEngine.HideFlags.DontSave;
    var mesh = new UnityEngine.Mesh();
    mesh.vertices = new[] { new UnityEngine.Vector3(-100, 0, -100), new UnityEngine.Vector3(-100, 0, 100), new UnityEngine.Vector3(100, 0, 100), new UnityEngine.Vector3(100, 0, -100) };
    mesh.triangles = new[] { 0, 1, 2, 0, 2, 3 }; mesh.RecalculateNormals();
    var qmf = q.AddComponent<UnityEngine.MeshFilter>(); qmf.sharedMesh = mesh;
    Analyze("CMP/" + System.IO.Path.GetFileNameWithoutExtension(path).Replace("FMS_Garden_Comp_", ""), inst.transform, new[] { qmf });
    UnityEngine.Object.DestroyImmediate(q);
  }
  // scenes
  foreach (var sp in new[] { "Demo_CottageGarden", "Demo_Compositions", "Demo_Catalog" }) {
    var sc = UnityEditor.SceneManagement.EditorSceneManager.OpenScene("Assets/CottageGardenDecor/Demo/Scenes/" + sp + ".unity", UnityEditor.SceneManagement.OpenSceneMode.Single);
    var root = System.Linq.Enumerable.First(sc.GetRootGameObjects(), x => x.name == "CottageGardenDecor_Demo");
    var grounds = new System.Collections.Generic.List<UnityEngine.MeshFilter>();
    foreach (var mf in root.GetComponentsInChildren<UnityEngine.MeshFilter>(false)) {
      var r = mf.GetComponent<UnityEngine.MeshRenderer>(); if (r == null || !r.enabled || mf.sharedMesh == null) continue;
      var nr = UnityEditor.PrefabUtility.GetNearestPrefabInstanceRoot(mf.gameObject);
      var p = nr == null ? "" : UnityEditor.PrefabUtility.GetPrefabAssetPathOfNearestInstanceRoot(nr);
      if (p.Contains("/Art/Prefabs/")) continue;
      if (mf.name.Contains("Cloud") || mf.transform.parent != null && mf.transform.parent.name.Contains("Cloud")) continue;
      if (r.bounds.max.y > 3f) continue;
      grounds.Add(mf);
    }
    Analyze(sp, root.transform, grounds.ToArray());
  }
} finally {
  UnityEngine.Physics.queriesHitBackfaces = oldBack;
  UnityEditor.SceneManagement.EditorSceneManager.OpenScene("Assets/CottageGardenDecor/Demo/Scenes/Demo_Catalog.unity", UnityEditor.SceneManagement.OpenSceneMode.Single);
}
System.IO.File.WriteAllText(outDir + "s1_instances.tsv", rows.ToString());
System.IO.File.WriteAllText(outDir + "s1_pairs.tsv", pairs.ToString());
System.IO.File.WriteAllText(outDir + "s1_log.txt", log.ToString());
return log.ToString();
