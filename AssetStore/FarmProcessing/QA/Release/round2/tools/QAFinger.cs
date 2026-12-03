using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using UnityEditor;
using UnityEditor.Animations;
using UnityEditor.SceneManagement;
using UnityEngine;

// QA-only: content fingerprint of the imported package, for regression comparison between two exports.
public static class QAFinger
{
    const string Root = "Assets/FarmProcessing";
    static readonly CultureInfo CI = CultureInfo.InvariantCulture;
    static string N(float f) => (Mathf.Abs(f) < 0.00005f ? 0f : f).ToString("0.0000", CI);
    static string V(Vector3 v) => N(v.x) + "," + N(v.y) + "," + N(v.z);
    static string Hash(string s) { using (var m = MD5.Create()) return BitConverter.ToString(m.ComputeHash(Encoding.UTF8.GetBytes(s))).Replace("-", "").Substring(0, 12); }

    static string MeshPrint(Mesh m)
    {
        var tris = new List<string>(); var v = m.vertices; var uv = m.uv; var t = m.triangles;
        for (int i = 0; i < t.Length; i += 3)
        {
            var c = new[] { 0, 1, 2 }.Select(k => V(v[t[i + k]]) + "/" + (uv.Length > 0 ? uv[t[i + k]].x.ToString("0.000", CI) + "," + uv[t[i + k]].y.ToString("0.000", CI) : "")).ToArray();
            int s = 0; for (int k = 1; k < 3; k++) if (string.CompareOrdinal(c[k], c[s]) < 0) s = k;
            tris.Add(c[s] + "|" + c[(s + 1) % 3] + "|" + c[(s + 2) % 3]);
        }
        tris.Sort(StringComparer.Ordinal);
        return "tris=" + t.Length / 3 + " h=" + Hash(string.Join(";", tris)) + " bmin=" + V(m.bounds.min) + " bmax=" + V(m.bounds.max);
    }

    static void Tree(StringBuilder sb, string key, Transform root, Transform t)
    {
        var path = t == root ? "." : AnimationUtility.CalculateTransformPath(t, root);
        var line = new StringBuilder(key + "|" + path + "|p=" + V(t.localPosition) + " r=" + V(t.localEulerAngles) + " s=" + V(t.localScale) + " active=" + t.gameObject.activeSelf);
        var mf = t.GetComponent<MeshFilter>(); if (mf != null && mf.sharedMesh != null) line.Append(" mesh[" + MeshPrint(mf.sharedMesh) + "]");
        var mr = t.GetComponent<MeshRenderer>(); if (mr != null) line.Append(" mat=" + string.Join("+", mr.sharedMaterials.Select(m => m ? m.name : "NULL")));
        foreach (var c in t.GetComponents<BoxCollider>()) line.Append(" box=" + V(c.center) + "/" + V(c.size));
        var l = t.GetComponent<Light>(); if (l != null) line.Append(" light=" + l.type + " i=" + N(l.intensity) + " c=" + l.color);
        var cam = t.GetComponent<Camera>(); if (cam != null) line.Append(" cam fov=" + N(cam.fieldOfView) + " en=" + cam.enabled + " bg=" + cam.backgroundColor);
        var lg = t.GetComponent<LODGroup>(); if (lg != null) line.Append(" lod=" + string.Join("/", lg.GetLODs().Select(x => N(x.screenRelativeTransitionHeight) + ":" + x.renderers.Length)) + " size=" + N(lg.size));
        sb.AppendLine(line.ToString());
        foreach (Transform ch in t) Tree(sb, key, root, ch);
    }

    public static void Dump()
    {
        var outFile = Environment.GetCommandLineArgs().SkipWhile(a => a != "-qaOut").Skip(1).First();
        var sb = new StringBuilder();
        foreach (var p in AssetDatabase.FindAssets("t:Prefab", new[] { Root }).Select(AssetDatabase.GUIDToAssetPath).OrderBy(x => x, StringComparer.Ordinal))
        {
            var go = AssetDatabase.LoadAssetAtPath<GameObject>(p); Tree(sb, Path.GetFileNameWithoutExtension(p), go.transform, go.transform);
        }
        foreach (var p in AssetDatabase.FindAssets("t:AnimationClip", new[] { Root }).Select(AssetDatabase.GUIDToAssetPath).Where(x => x.EndsWith(".anim")).Distinct().OrderBy(x => x, StringComparer.Ordinal))
        {
            var c = AssetDatabase.LoadAssetAtPath<AnimationClip>(p); var st = AnimationUtility.GetAnimationClipSettings(c);
            sb.AppendLine("clip " + c.name + "|.|len=" + N(c.length) + " loop=" + st.loopTime);
            foreach (var b in AnimationUtility.GetCurveBindings(c).OrderBy(b => b.path + b.propertyName, StringComparer.Ordinal))
            {
                var cu = AnimationUtility.GetEditorCurve(c, b); var s = new StringBuilder(); for (int i = 0; i <= 200; i++) s.Append(cu.Evaluate(c.length * i / 200f).ToString("0.000", CI) + ",");
                sb.AppendLine("clip " + c.name + "|" + b.path + " " + b.propertyName + "|h=" + Hash(s.ToString()));
            }
        }
        foreach (var p in AssetDatabase.FindAssets("t:AnimatorController", new[] { Root }).Select(AssetDatabase.GUIDToAssetPath).OrderBy(x => x, StringComparer.Ordinal))
        {
            var c = AssetDatabase.LoadAssetAtPath<AnimatorController>(p);
            sb.AppendLine("controller " + c.name + "|.|" + string.Join(";", c.layers[0].stateMachine.states.Select(s => s.state.name + (c.layers[0].stateMachine.defaultState == s.state ? "*" : "") + "=" + (s.state.motion ? s.state.motion.name : "NULL")).OrderBy(x => x)));
        }
        foreach (var p in AssetDatabase.FindAssets("t:Material", new[] { Root }).Select(AssetDatabase.GUIDToAssetPath).OrderBy(x => x, StringComparer.Ordinal))
        {
            var m = AssetDatabase.LoadAssetAtPath<Material>(p);
            sb.AppendLine("material " + m.name + "|.|shader=" + m.shader.name + " tex=" + (m.mainTexture ? m.mainTexture.name : "-") + " color=" + (m.HasProperty("_BaseColor") ? m.GetColor("_BaseColor").ToString() : "-"));
        }
        foreach (var p in AssetDatabase.FindAssets("t:Scene", new[] { Root }).Select(AssetDatabase.GUIDToAssetPath).OrderBy(x => x, StringComparer.Ordinal))
        {
            var sc = EditorSceneManager.OpenScene(p, OpenSceneMode.Single); var name = "scene " + Path.GetFileNameWithoutExtension(p);
            sb.AppendLine(name + "|settings|ambient=" + RenderSettings.ambientMode + " " + RenderSettings.ambientSkyColor + " " + RenderSettings.ambientEquatorColor + " " + RenderSettings.ambientGroundColor + " fog=" + RenderSettings.fog);
            var lines = new StringBuilder();
            foreach (var g in sc.GetRootGameObjects()) Tree(lines, name + "|" + g.name + "@" + V(g.transform.position), g.transform, g.transform);
            var arr = lines.ToString().Split(new[] { '\n' }, StringSplitOptions.RemoveEmptyEntries).Select(x => x.TrimEnd('\r')).OrderBy(x => x, StringComparer.Ordinal);
            foreach (var x in arr) sb.AppendLine(x);
        }
        File.WriteAllText(outFile, sb.ToString());
        Debug.Log("[QA] fingerprint written " + outFile);
    }
}
