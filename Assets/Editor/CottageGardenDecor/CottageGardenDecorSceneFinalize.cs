using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace CottageGardenDecor.Editor
{
    /// <summary>
    /// Shipping state of the three demo scenes (Э14 release check): the builders create one camera per media shot (Cam_*) and
    /// per-shot cloud groups; the saved scenes must ship with ONE active "Main Camera" (tag MainCamera, AudioListener, URP post on)
    /// and no media-only helpers. Finalize() replaces the shot cameras by that one camera framed like the main shot and removes the
    /// media-only objects, then saves the scene. The builders call it after rendering (media renders keep their own cameras).
    /// </summary>
    public static class CottageGardenDecorSceneFinalize
    {
        private static string Scenes => CottageGardenDecorPackBuilder.Config.DemoDir + "/Scenes";

        [MenuItem("Tools/Cottage Garden Decor/Finalize Demo Scenes (one Main Camera)")]
        public static string FinalizeAll()
        {
            var log = new System.Text.StringBuilder();
            log.AppendLine(Finalize("Demo_CottageGarden"));
            log.AppendLine(Finalize("Demo_Compositions"));
            log.AppendLine(Finalize("Demo_Catalog"));
            return log.ToString();
        }

        public static string Finalize(string sceneName)
        {
            var scene = EditorSceneManager.OpenScene($"{Scenes}/{sceneName}.unity", OpenSceneMode.Single);
            var root = GameObject.Find(CottageGardenDecorPackBuilder.Config.Tag + "_Demo").transform;
            var cams = Object.FindObjectsByType<Camera>(FindObjectsInactive.Include, FindObjectsSortMode.None);
            var before = cams.Length;
            var template = cams.FirstOrDefault(c => c.name == "Cam_Hero") ?? cams.FirstOrDefault(c => c.name == "Cam_Catalog") ?? cams.FirstOrDefault();

            var main = new GameObject("Main Camera");
            main.tag = "MainCamera";
            var cam = main.AddComponent<Camera>();
            cam.nearClipPlane = 0.3f; cam.farClipPlane = 600;
            if (template != null)
            {
                main.transform.SetPositionAndRotation(template.transform.position, template.transform.rotation);
                cam.fieldOfView = template.fieldOfView; cam.clearFlags = template.clearFlags; cam.backgroundColor = template.backgroundColor;
            }
            var extra = "";
            if (sceneName == "Demo_Compositions")
            {
                // vignettes are 40 m apart for the shot renders; the shipped scene shows them in two rows (CMP-01..04 at the back,
                // CMP-05, CMP-06 and the modular set in front; U-FIX-03: one long row left ~75 % of the frame empty), plinths 2 m
                // apart, then the Main Camera is fitted to the meshes (16:9, 4 % margin)
                var plinths = root.Cast<Transform>().Where(t => t.name.StartsWith("Plinth_")).OrderBy(t => t.name, System.StringComparer.Ordinal).ToList();
                var groups = root.Cast<Transform>().Where(t => t.name.Contains("_Comp_") || t.name.StartsWith("Group_")).ToList();
                var pairs = plinths.Select(pl => (pl, g: groups.OrderBy(t => XZ(Bounds(t).center - Bounds(pl).center)).First())).ToList();
                var rows = new[] { pairs.Take(4).ToList(), pairs.Skip(4).ToList() };
                var zBack = 0f;
                for (var r = 0; r < rows.Length; r++)
                {
                    var width = rows[r].Sum(p => Bounds(p.pl).size.x) + 2f * (rows[r].Count - 1);
                    var depth = rows[r].Max(p => Bounds(p.pl).size.z);
                    var x = -width / 2;
                    foreach (var (pl, g) in rows[r])
                    {
                        var pb = Bounds(pl);
                        var d = new Vector3(x - pb.min.x, 0, zBack - depth / 2 - pb.center.z);   // row centre line, plinth centred on it
                        pl.position += d;
                        g.position += d;
                        x += pb.size.x + 2f;
                    }
                    zBack -= depth + 2f;
                }
                cam.fieldOfView = 30; cam.clearFlags = CameraClearFlags.Skybox;
                extra = Fit(cam, MeshPoints(root), -10, 40, 0.04f);
            }
            if (sceneName == "Demo_Catalog")
            {
                // U-FIX-04: the Main Camera frames the 60 single items and their labels (front view), close enough to read the
                // ID labels; the six composition prefabs are the row in front of it (and the subject of Demo_Compositions)
                var items = root.Cast<Transform>().Where(t => PrefabUtility.IsAnyPrefabInstanceRoot(t.gameObject)
                    && !PrefabUtility.GetPrefabAssetPathOfNearestInstanceRoot(t.gameObject).Contains("/CMP/")
                    && !t.name.StartsWith("FMS_Garden_Demo_")).ToList();
                var labels = root.Find("ID_Labels");
                var pts = items.SelectMany(t => MeshPoints(t)).ToList();
                if (labels != null) pts.AddRange(labels.Cast<Transform>().Where(l => !l.name.StartsWith("Label_CMP")).SelectMany(l => MeshPoints(l)));
                cam.clearFlags = CameraClearFlags.SolidColor;
                cam.backgroundColor = CottageGardenDecorCatalogScene.DemoFloorBackground;
                cam.fieldOfView = 28;
                extra = Fit(cam, pts, 0, CottageGardenDecorCatalogScene.LabelViewPitch, 0.03f) + $"; {items.Count} items";
            }
            var data = main.AddComponent<UniversalAdditionalCameraData>();
            data.renderPostProcessing = true;
            data.antialiasing = AntialiasingMode.SubpixelMorphologicalAntiAliasing;
            main.AddComponent<AudioListener>();

            foreach (var c in cams) Object.DestroyImmediate(c.gameObject);
            foreach (var l in Object.FindObjectsByType<AudioListener>(FindObjectsInactive.Include, FindObjectsSortMode.None))
                if (l.gameObject != main) Object.DestroyImmediate(l);

            // media-only helpers: per-shot cloud groups of the other shots / empty groups, wireframe overlays
            var removed = new System.Collections.Generic.List<string>();
            foreach (Transform t in root.Cast<Transform>().ToList())
                if (t.name.StartsWith("Clouds_") && (!t.gameObject.activeSelf || t.childCount == 0)) { removed.Add(t.name); Object.DestroyImmediate(t.gameObject); }
            foreach (var w in root.GetComponentsInChildren<Transform>(true).Where(t => t.name == "Wire").ToList()) { removed.Add("Wire"); Object.DestroyImmediate(w.gameObject); }

            if (sceneName == "Demo_CottageGarden") extra = CottageGardenDecorDemoTour.Apply(root, cam).Replace("\n", "; ");

            EditorSceneManager.MarkSceneDirty(scene);
            EditorSceneManager.SaveScene(scene);
            var after = Object.FindObjectsByType<Camera>(FindObjectsInactive.Include, FindObjectsSortMode.None).Length;
            return $"{sceneName}: cameras {before} -> {after} (Main Camera, tag MainCamera, AudioListener); removed [{string.Join(", ", removed)}] {extra}";
        }

        private static float XZ(Vector3 v) => new Vector2(v.x, v.z).magnitude;

        /// <summary>Camera at yaw/pitch, distance and target so the points fill a 16:9 frame up to the margin on the binding side,
        /// centred. Returns the frame share for the log.</summary>
        public static string Fit(Camera cam, List<Vector3> pts, float yaw, float pitch, float margin)
        {
            cam.aspect = 16f / 9f;
            var rot = Quaternion.Euler(pitch, yaw, 0);
            var fwd = rot * Vector3.forward;
            var b = new Bounds(pts[0], Vector3.zero); foreach (var p in pts) b.Encapsulate(p);
            var target = b.center;
            Rect v = default;
            for (var pass = 0; pass < 5; pass++)
            {
                float lo = 1, hi = 600;
                for (var i = 0; i < 40; i++)
                {
                    var d = (lo + hi) / 2;
                    cam.transform.SetPositionAndRotation(target - fwd * d, rot);
                    v = Viewport(cam, pts);
                    if (v.xMin >= margin && v.xMax <= 1 - margin && v.yMin >= margin && v.yMax <= 1 - margin) hi = d; else lo = d;
                }
                cam.transform.SetPositionAndRotation(target - fwd * hi, rot);
                v = Viewport(cam, pts);
                var h = 2 * hi * Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad); var w = h * cam.aspect;
                target += cam.transform.right * ((v.center.x - 0.5f) * w) + cam.transform.up * ((v.center.y - 0.5f) * h);
            }
            v = Viewport(cam, pts);
            cam.ResetAspect();
            return $"fit: x {v.xMin:P0}-{v.xMax:P0} y {v.yMin:P0}-{v.yMax:P0}, cam {cam.transform.position.ToString("F2")} rot ({pitch}, {yaw})";
        }

        private static Rect Viewport(Camera cam, List<Vector3> pts)
        {
            float x0 = 9, x1 = -9, y0 = 9, y1 = -9;
            foreach (var p in pts)
            {
                var q = cam.WorldToViewportPoint(p);
                if (q.z <= 0) return Rect.MinMaxRect(-1, -1, 2, 2);
                x0 = Mathf.Min(x0, q.x); x1 = Mathf.Max(x1, q.x); y0 = Mathf.Min(y0, q.y); y1 = Mathf.Max(y1, q.y);
            }
            return Rect.MinMaxRect(x0, y0, x1, y1);
        }

        /// <summary>World vertices (every 2nd) of the triangle meshes under t, LOD1 nodes and media wire overlays excluded.</summary>
        private static List<Vector3> MeshPoints(Transform t)
        {
            var pts = new List<Vector3>();
            foreach (var mf in t.GetComponentsInChildren<MeshFilter>())
            {
                if (mf.sharedMesh == null || mf.name.EndsWith("_Low1") || mf.name == "Wire") continue;
                var m = mf.transform.localToWorldMatrix; var vs = mf.sharedMesh.vertices;
                for (var i = 0; i < vs.Length; i += 2) pts.Add(m.MultiplyPoint3x4(vs[i]));
            }
            foreach (var tm in t.GetComponentsInChildren<TextMesh>())
                { var rb = tm.GetComponent<Renderer>().bounds; pts.Add(rb.min); pts.Add(rb.max); }
            return pts;
        }

        private static Bounds Bounds(Transform t)
        {
            var rs = t.GetComponentsInChildren<Renderer>().Where(r => !(r is ParticleSystemRenderer)).ToArray();
            var b = rs[0].bounds;
            foreach (var r in rs) b.Encapsulate(r.bounds);
            return b;
        }
    }
}
