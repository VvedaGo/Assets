// STORE-08 recheck: cameras, staging leftovers, component types, inactive objects; one Game-view-like render per scene
// (Main Camera, 1920x1080, HDR target with the project's URP settings unchanged, no supersampling, no look overrides).
var outDir = ".work/pipeline/CottageGardenDecor/audit/";
System.IO.Directory.CreateDirectory(outDir + "scenes");
var sb = new System.Text.StringBuilder();
var async = UnityEditor.ShaderUtil.allowAsyncCompilation;
UnityEditor.ShaderUtil.allowAsyncCompilation = false;
try {
  foreach (var sp in new[] { "Demo_CottageGarden", "Demo_Compositions", "Demo_Catalog" }) {
    var sc = UnityEditor.SceneManagement.EditorSceneManager.OpenScene("Assets/CottageGardenDecor/Demo/Scenes/" + sp + ".unity", UnityEditor.SceneManagement.OpenSceneMode.Single);
    sb.Append("== ").Append(sp).Append('\n');
    var all = new System.Collections.Generic.List<UnityEngine.Transform>();
    foreach (var r in sc.GetRootGameObjects()) all.AddRange(r.GetComponentsInChildren<UnityEngine.Transform>(true));
    UnityEngine.Camera main = null; int enabledMain = 0, enabledCams = 0, listeners = 0;
    foreach (var t in all) {
      foreach (var c in t.GetComponents<UnityEngine.Camera>()) {
        var on = c.enabled && c.gameObject.activeInHierarchy;
        sb.Append("camera ").Append(c.name).Append(" tag=").Append(c.tag).Append(" enabled=").Append(on)
          .Append(" pos=").Append(c.transform.position.ToString("F2")).Append(" fov=").Append(c.fieldOfView.ToString("F1"))
          .Append(" hdr=").Append(c.allowHDR).Append(" clear=").Append(c.clearFlags).Append('\n');
        if (on) { enabledCams++; if (c.CompareTag("MainCamera")) { enabledMain++; main = c; } }
      }
      foreach (var l in t.GetComponents<UnityEngine.AudioListener>()) if (l.enabled && l.gameObject.activeInHierarchy) listeners++;
    }
    sb.Append("enabled cameras ").Append(enabledCams).Append(", enabled MainCamera ").Append(enabledMain).Append(", audio listeners ").Append(listeners).Append('\n');
    var inactive = new System.Collections.Generic.List<string>();
    var types = new System.Collections.Generic.SortedDictionary<string, int>();
    var suspicious = new System.Collections.Generic.List<string>();
    var rx = new System.Text.RegularExpressions.Regex("(?i)media|shot|staging|stage|turntable|backdrop|plate|label|marker|temp|tmp|cam_|render|reference|ref_|debug|test");
    foreach (var t in all) {
      if (!t.gameObject.activeSelf) inactive.Add(t.name);
      foreach (var comp in t.GetComponents<UnityEngine.Component>()) {
        var n = comp == null ? "<missing script>" : comp.GetType().FullName;
        types[n] = types.ContainsKey(n) ? types[n] + 1 : 1;
      }
      if (rx.IsMatch(t.name) && (t.parent == null || !rx.IsMatch(t.parent.name))) suspicious.Add(t.name + " (children " + t.childCount + ")");
    }
    sb.Append("objects ").Append(all.Count).Append(", inactive ").Append(inactive.Count).Append(inactive.Count > 0 ? ": " + string.Join(", ", inactive) : "").Append('\n');
    sb.Append("name matches (staging/label/backdrop...): ").Append(suspicious.Count == 0 ? "none" : string.Join(", ", suspicious)).Append('\n');
    sb.Append("component types: ");
    foreach (var kv in types) sb.Append(kv.Key.Replace("UnityEngine.", "")).Append('=').Append(kv.Value).Append("; ");
    sb.Append('\n');
    var lights = new System.Collections.Generic.List<string>();
    foreach (var t in all) foreach (var lt in t.GetComponents<UnityEngine.Light>())
      lights.Add(lt.name + " " + lt.type + " i=" + lt.intensity.ToString("F2") + " on=" + (lt.enabled && lt.gameObject.activeInHierarchy));
    sb.Append("lights: ").Append(string.Join(" | ", lights)).Append('\n');
    sb.Append("ambient: mode=").Append(UnityEngine.RenderSettings.ambientMode).Append(" sky=").Append(UnityEngine.RenderSettings.ambientSkyColor).Append(" skybox=")
      .Append(UnityEngine.RenderSettings.skybox == null ? "none" : UnityEngine.RenderSettings.skybox.name).Append(" fog=").Append(UnityEngine.RenderSettings.fog).Append('\n');
    if (main != null) {
      int w = 1920, h = 1080;
      var urp = (UnityEngine.Rendering.Universal.UniversalRenderPipelineAsset)UnityEngine.Rendering.GraphicsSettings.currentRenderPipeline;
      var rt = new UnityEngine.RenderTexture(w, h, 24, UnityEngine.RenderTextureFormat.DefaultHDR) { antiAliasing = System.Math.Max(1, urp.msaaSampleCount) };
      var fin = new UnityEngine.RenderTexture(w, h, 0, UnityEngine.RenderTextureFormat.ARGB32, UnityEngine.RenderTextureReadWrite.sRGB);
      var tex = new UnityEngine.Texture2D(w, h, UnityEngine.TextureFormat.RGB24, false);
      var oldAspect = main.aspect;
      try {
        main.targetTexture = rt; main.aspect = w / (float)h; main.Render();
        UnityEngine.Graphics.Blit(rt, fin);
        UnityEngine.RenderTexture.active = fin;
        tex.ReadPixels(new UnityEngine.Rect(0, 0, w, h), 0, 0);
        System.IO.File.WriteAllBytes(outDir + "scenes/" + sp + "_1920x1080.png", tex.EncodeToPNG());
        // exposure stats: share of near-white (all channels >= 250) and near-black pixels
        var px = tex.GetPixels32(); int white = 0, black = 0; double lum = 0;
        foreach (var p in px) { if (p.r >= 250 && p.g >= 250 && p.b >= 250) white++; if (p.r <= 5 && p.g <= 5 && p.b <= 5) black++; lum += 0.2126 * p.r + 0.7152 * p.g + 0.0722 * p.b; }
        sb.Append("render: clipped white ").Append((100.0 * white / px.Length).ToString("F2")).Append("%, black ").Append((100.0 * black / px.Length).ToString("F2"))
          .Append("%, mean luma ").Append((lum / px.Length).ToString("F1")).Append(", msaa ").Append(urp.msaaSampleCount).Append(", hdr ").Append(urp.supportsHDR).Append('\n');
      } finally {
        main.targetTexture = null; main.aspect = oldAspect; UnityEngine.RenderTexture.active = null;
        UnityEngine.Object.DestroyImmediate(rt); UnityEngine.Object.DestroyImmediate(fin); UnityEngine.Object.DestroyImmediate(tex);
      }
    }
    sb.Append("scene dirty after checks: ").Append(sc.isDirty).Append('\n');
  }
} finally {
  UnityEditor.ShaderUtil.allowAsyncCompilation = async;
  UnityEditor.SceneManagement.EditorSceneManager.OpenScene("Assets/CottageGardenDecor/Demo/Scenes/Demo_Catalog.unity", UnityEditor.SceneManagement.OpenSceneMode.Single);
}
System.IO.File.WriteAllText(outDir + "unity/s5_scenes.txt", sb.ToString());
return sb.ToString();
