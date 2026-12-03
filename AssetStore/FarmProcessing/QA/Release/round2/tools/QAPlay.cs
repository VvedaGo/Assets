using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

// QA-only Play Mode sampler of the temporary clean-import project (GUI editor, real Animator playback).
public static class QAPlay
{
    static readonly CultureInfo CI = CultureInfo.InvariantCulture;
    static string F(float f) => f.ToString("0.####", CI);
    public static string Status = "idle";
    static string label; static float duration, step, shotStep, next, nextShot; static bool doors, initialised;
    static StringBuilder samples, logs; static double realStart; static int startFrame, errors, warnings, sampleCount;
    class Part { public string anim; public Transform t; public Animator a; public Vector3 far; public Vector3 w0, p0, s0; public Quaternion r0; public float travel, angle, sMin = 1e9f, sMax = -1e9f, pos; public int toggles; public bool last; public bool sawOn, sawOff; }
    static List<Part> parts; static List<Animator> animators; static Camera cam; static Vector3 camLast; static float camPath; static List<string> camRows;
    static int doorPhase; static float doorMark;
    static int d6; static readonly float[] d6Times = { 35f, 36f, 37f, 38f, 39f, 40f, 41f };

    public static string Begin(string scene, float seconds, float sampleStep, float screenshotStep)
    {
        if (EditorApplication.isPlaying) return "already playing";
        EditorSettings.enterPlayModeOptionsEnabled = true;
        EditorSettings.enterPlayModeOptions = EnterPlayModeOptions.DisableDomainReload;
        PlayerSettings.runInBackground = true;
        doors = scene == "Doors"; label = scene; duration = seconds; step = sampleStep; shotStep = screenshotStep;
        if (doors)
        {
            EditorSceneManager.NewScene(NewSceneSetup.DefaultGameObjects, NewSceneMode.Single);
            var a = QATools.Spawn("Animated/FMS_Workshop_STA_09_Animated"); a.transform.position = new Vector3(-1.2f, 0, 0);
            var b = QATools.Spawn("Animated/FMS_Workshop_STA_11_Animated"); b.transform.position = new Vector3(1.2f, 0, 0);
            var c = Camera.main; c.fieldOfView = 30; QATools.Frame(c, new Bounds(new Vector3(0, 0.9f, 0), new Vector3(4f, 1.9f, 1.4f)), 180, 15, 0.8f);
        }
        else EditorSceneManager.OpenScene("Assets/FarmProcessing/Demo/Scenes/" + scene + ".unity", OpenSceneMode.Single);
        initialised = false; Status = "starting"; samples = new StringBuilder(); logs = new StringBuilder(); errors = warnings = sampleCount = 0;
        Application.logMessageReceived -= OnLog; Application.logMessageReceived += OnLog;
        EditorApplication.update -= Tick; EditorApplication.update += Tick;
        EditorApplication.isPlaying = true;
        return "started " + scene;
    }

    static void OnLog(string m, string st, LogType t)
    {
        if (t == LogType.Log) return;
        if (t == LogType.Warning) warnings++; else errors++;
        logs.AppendLine(t + ": " + m + "\n" + st);
    }

    static void Init()
    {
        initialised = true; next = 0; nextShot = shotStep * 0.5f; realStart = EditorApplication.timeSinceStartup; startFrame = Time.frameCount;
        cam = Camera.main; camLast = cam.transform.position; camPath = 0; camRows = new List<string>();
        animators = UnityEngine.Object.FindObjectsByType<Animator>(FindObjectsSortMode.None).OrderBy(a => a.name, StringComparer.Ordinal).ToList();
        parts = new List<Part>();
        foreach (var a in animators.Where(a => a.GetComponent<Camera>() == null && a.GetComponentInChildren<Camera>() == null))
        {
            foreach (var mf in a.GetComponentsInChildren<MeshFilter>(true).Where(m => !m.name.EndsWith("_Low1")))
            {
                var vs = mf.sharedMesh.vertices; var far = vs[0]; foreach (var v in vs) if (v.sqrMagnitude + Mathf.Abs(v.x) > far.sqrMagnitude + Mathf.Abs(far.x)) far = v;
                var p = new Part { anim = a.name, a = a, t = mf.transform, far = far };
                p.p0 = p.t.localPosition; p.r0 = p.t.localRotation; p.s0 = p.t.localScale; p.w0 = a.transform.InverseTransformPoint(p.t.TransformPoint(far)); p.last = p.t.gameObject.activeInHierarchy;
                parts.Add(p);
            }
        }
        samples.Append("time;frame;object;part;px;py;pz;ex;ey;ez;sy;active;travel_mm\n");
        doorPhase = 0; doorMark = 0; d6 = 0;
    }

    static void Tick()
    {
        if (!EditorApplication.isPlaying) return;
        EditorApplication.QueuePlayerLoopUpdate();
        if (Time.frameCount < 3) return;
        if (!initialised) { Init(); Status = "playing"; }
        float t = Time.timeSinceLevelLoad;
        foreach (var p in parts)
        {
            bool on = p.t.gameObject.activeInHierarchy; if (on != p.last) { p.toggles++; p.last = on; }
            if (on) p.sawOn = true; else p.sawOff = true;
            var w = p.a.transform.InverseTransformPoint(p.t.TransformPoint(p.far));
            p.travel = Mathf.Max(p.travel, (w - p.w0).magnitude);
            p.angle = Mathf.Max(p.angle, Quaternion.Angle(p.t.localRotation, p.r0));
            p.pos = Mathf.Max(p.pos, (p.t.localPosition - p.p0).magnitude);
            p.sMin = Mathf.Min(p.sMin, p.t.localScale.y); p.sMax = Mathf.Max(p.sMax, p.t.localScale.y);
        }
        camPath += (cam.transform.position - camLast).magnitude; camLast = cam.transform.position;
        if (t >= next)
        {
            next += step; sampleCount++;
            foreach (var p in parts)
            {
                var lp = p.t.localPosition; var e = p.t.localEulerAngles;
                samples.Append(F(t) + ";" + Time.frameCount + ";" + p.anim + ";" + p.t.name + ";" + F(lp.x) + ";" + F(lp.y) + ";" + F(lp.z) + ";" + F(e.x) + ";" + F(e.y) + ";" + F(e.z) + ";" + F(p.t.localScale.y) + ";" + (p.t.gameObject.activeInHierarchy ? 1 : 0) + ";" + F((p.a.transform.InverseTransformPoint(p.t.TransformPoint(p.far)) - p.w0).magnitude * 1000) + "\n");
            }
            camRows.Add(F(t) + ";" + F(cam.transform.position.x) + ";" + F(cam.transform.position.y) + ";" + F(cam.transform.position.z) + ";" + F(cam.transform.eulerAngles.x) + ";" + F(cam.transform.eulerAngles.y) + ";" + F(cam.fieldOfView));
        }
        if (shotStep > 0 && t >= nextShot)
        {
            nextShot += shotStep;
            QATools.Shot(cam, 960, 540, QATools.Out + "/play/" + label + "/t" + ((int)Math.Round(t * 10)).ToString("0000") + ".jpg");
        }
        if (label == "Demo_WorkshopCourtyard" && d6 < d6Times.Length && t >= d6Times[d6]) { QATools.Shot(cam, 1280, 720, QATools.Out + "/play/D6/t" + ((int)d6Times[d6]) + ".jpg"); d6++; }
        if (doors) Doors(t);
        if (t >= duration) Finish(t);
    }

    static void Doors(float t)
    {
        void Log(string what)
        {
            foreach (var p in parts.Where(p => p.t.name.EndsWith("_Door") || p.t.name.Contains("_Rack")))
            {
                var st = p.a.GetCurrentAnimatorStateInfo(0);
                var name = new[] { "DoorCycle", "SmokerCycle", "DoorOpen", "DoorClose" }.FirstOrDefault(n => st.IsName(n)) ?? "?";
                logs.AppendLine("DOOR " + what + " t=" + F(t) + " " + p.t.name + " state=" + name + " norm=" + F(st.normalizedTime) + " eulerY=" + F(Mathf.DeltaAngle(0, p.t.localEulerAngles.y)) + " posZ=" + F(p.t.localPosition.z));
            }
        }
        void Colliders(string what)
        {
            var sm = animators.First(a => a.name.Contains("STA_11"));
            var hits = Physics.OverlapBox(sm.transform.position + new Vector3(0, 0.85f, 0.75f), new Vector3(0.25f, 0.3f, 0.18f)).Where(h => h.transform.IsChildOf(sm.transform)).ToArray();
            var cols = sm.GetComponentsInChildren<BoxCollider>(); var cb = cols[0].bounds; foreach (var c in cols) cb.Encapsulate(c.bounds);
            logs.AppendLine("COLLIDER " + what + " t=" + F(t) + " boxes=" + cols.Length + " frontHits=" + hits.Length + " zRange=" + F(cb.min.z - sm.transform.position.z) + ".." + F(cb.max.z - sm.transform.position.z));
        }
        void PlayAll(string s) { foreach (var a in animators.Where(a => a.GetComponent<Camera>() == null)) a.Play(s, 0, 0f); doorMark = t; }
        void Pic(string n) => QATools.Shot(cam, 960, 540, QATools.Out + "/play/Doors/" + n + ".jpg");
        if (doorPhase == 0 && t > 0.6f) { Log("default-state"); Pic("0_default"); PlayAll("DoorOpen"); doorPhase = 1; }
        else if (doorPhase == 1 && t - doorMark > 0.5f) { Log("opening-mid"); Pic("1_open_mid"); doorPhase = 2; }
        else if (doorPhase == 2 && t - doorMark > 2.0f) { Log("open-end"); Colliders("open-end"); Pic("2_open_end"); doorPhase = 3; }
        else if (doorPhase == 3 && t - doorMark > 3.5f) { Log("open-held"); PlayAll("DoorClose"); doorPhase = 4; }
        else if (doorPhase == 4 && t - doorMark > 0.5f) { Log("closing-mid"); Pic("3_close_mid"); doorPhase = 5; }
        else if (doorPhase == 5 && t - doorMark > 2.0f) { Log("close-end"); Colliders("close-end"); Pic("4_close_end"); doorPhase = 6; }
        else if (doorPhase == 6 && t - doorMark > 3.5f) { Log("close-held"); Colliders("close-held"); PlayAll("DoorOpen"); doorPhase = 7; }
        else if (doorPhase == 7 && t - doorMark > 2.0f) { Log("reopen-end"); doorPhase = 8; }
    }

    static void Finish(float t)
    {
        var dir = QATools.Out + "/play/" + label; Directory.CreateDirectory(dir);
        var sum = new StringBuilder();
        sum.AppendLine(label + " gameTime=" + F(t) + " realSeconds=" + F((float)(EditorApplication.timeSinceStartup - realStart)) + " frames=" + (Time.frameCount - startFrame) + " samples=" + sampleCount + " batchMode=" + Application.isBatchMode + " errors=" + errors + " warnings=" + warnings);
        sum.AppendLine("animators=" + animators.Count + " cameraPathLength_m=" + F(camPath));
        foreach (var a in animators)
        {
            var st = a.GetCurrentAnimatorStateInfo(0);
            sum.AppendLine("  " + a.name + " enabled=" + a.enabled + " normalizedTime=" + F(st.normalizedTime) + " length=" + F(st.length) + " loop=" + st.loop);
        }
        sum.AppendLine("part;maxTravel_mm;maxLocalMove_mm;maxLocalAngle_deg;scaleY_min;scaleY_max;activeToggles;seenOn;seenOff");
        foreach (var p in parts) sum.AppendLine(p.t.name.Replace("FMS_Workshop_", "") + ";" + F(p.travel * 1000) + ";" + F(p.pos * 1000) + ";" + F(p.angle) + ";" + F(p.sMin) + ";" + F(p.sMax) + ";" + p.toggles + ";" + p.sawOn + ";" + p.sawOff);
        File.WriteAllText(dir + "/summary.txt", sum.ToString());
        File.WriteAllText(dir + "/samples.csv", samples.ToString());
        File.WriteAllText(dir + "/camera.csv", "time;x;y;z;pitch;yaw;fov\n" + string.Join("\n", camRows));
        File.WriteAllText(dir + "/logs.txt", logs.ToString());
        Application.logMessageReceived -= OnLog; EditorApplication.update -= Tick; Status = "done " + label;
        EditorApplication.isPlaying = false;
    }
}
