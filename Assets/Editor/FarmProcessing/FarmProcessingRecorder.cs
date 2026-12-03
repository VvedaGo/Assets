using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using PackTools.Editor;
using UnityEditor;
using UnityEditor.Animations;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace FarmProcessing.Editor
{
    /// <summary>
    /// Deterministic video capture without Play mode: frame i shows the time start + i / fps, every Animator of the scene
    /// is posed from the clip of its default state (as in Play mode, where they all start at 0), one camera is rendered to
    /// a PNG sequence. The scene is not saved. Encode with the ffmpeg line returned.
    /// </summary>
    public static class FarmProcessingRecorder
    {
        [MenuItem("Tools/Farm Processing/Record Demo Tour (PNG sequence)")]
        public static void RecordTourMenu() => Debug.Log(Record("Demo_WorkshopCourtyard", PackPlayCamera.CameraName, TourLength("Demo_WorkshopCourtyard"), 30, 1920, 1080));

        /// <summary>Length in seconds of the camera tour of a pack demo scene.</summary>
        public static float TourLength(string sceneName) => AssetDatabase.LoadAssetAtPath<AnimationClip>(
            $"{FarmProcessingPackBuilder.Config.DemoDir}/Animations/{sceneName}_CameraTour.anim").length;

        /// <param name="sceneName">A pack demo scene or the media stage: Demo_WorkshopCourtyard, Demo_Media, ...</param>
        /// <param name="cameraName">"Main Camera" (the animated tour) or a framing camera such as "Cam_Hero".</param>
        /// <param name="outDir">Folder for frame_00000.png ...; default %TEMP%/FarmProcessing_video/scene_camera.</param>
        public static string Record(string sceneName, string cameraName, float seconds, int fps, int width, int height,
                                    string outDir = null, float start = 0f, int supersample = 2)
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode) throw new InvalidOperationException("stop Play mode first");
            if (EditorSceneManager.GetActiveScene().isDirty) throw new InvalidOperationException("the open scene has unsaved changes");
            var scenePath = FarmProcessingSceneBuilder.ScenePath(sceneName);
            EditorSceneManager.OpenScene(scenePath);
            var cam = UnityEngine.Object.FindObjectsByType<Camera>(FindObjectsInactive.Include, FindObjectsSortMode.None)
                .FirstOrDefault(c => c.name == cameraName);
            if (cam == null) throw new ArgumentException($"no camera '{cameraName}' in {sceneName}");
            if (string.IsNullOrEmpty(outDir))
                outDir = Path.Combine(Path.GetTempPath(), "FarmProcessing_video", $"{sceneName}_{cameraName.Replace(' ', '_')}");
            Directory.CreateDirectory(outDir);
            foreach (var old in Directory.GetFiles(outDir, "frame_?????.png")) File.Delete(old);

            var actors = Actors();
            var frames = Mathf.RoundToInt(seconds * fps);
            AnimationMode.StartAnimationMode();
            try
            {
                for (var i = 0; i < frames; i++)
                {
                    Sample(actors, start + i / (float)fps);
                    PackSceneBuilder.Render(cam, Path.Combine(outDir, $"frame_{i:00000}.png"), width, height, supersample);
                }
            }
            finally
            {
                AnimationMode.StopAnimationMode();
                cam.ResetAspect();
                EditorSceneManager.OpenScene(scenePath);                 // drop anything the capture touched
            }
            var dir = outDir.Replace('\\', '/');
            return $"{frames} frames ({actors.Count} animators) -> {dir}\n" +
                   $"ffmpeg -y -framerate {fps} -i \"{dir}/frame_%05d.png\" -c:v libx264 -pix_fmt yuv420p -crf 18 \"{dir}.mp4\"";
        }

        public static List<KeyValuePair<Animator, AnimationClip>> Actors()
        {
            var list = new List<KeyValuePair<Animator, AnimationClip>>();
            foreach (var a in UnityEngine.Object.FindObjectsByType<Animator>(FindObjectsSortMode.None))
            {
                var controller = a.runtimeAnimatorController as AnimatorController;
                var clip = controller != null ? controller.layers[0].stateMachine.defaultState.motion as AnimationClip : null;
                if (clip != null) list.Add(new KeyValuePair<Animator, AnimationClip>(a, clip));
            }
            return list;
        }

        /// <summary>Poses all actors at time t; call between AnimationMode.StartAnimationMode and StopAnimationMode.</summary>
        public static void Sample(List<KeyValuePair<Animator, AnimationClip>> actors, float t)
        {
            AnimationMode.BeginSampling();
            foreach (var a in actors)
            {
                var clip = a.Value;
                AnimationMode.SampleAnimationClip(a.Key.gameObject, clip, clip.isLooping ? Mathf.Repeat(t, clip.length) : Mathf.Min(t, clip.length));
            }
            AnimationMode.EndSampling();
        }
    }
}
