using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

// QA environment only (outside the package folder): creates and assigns a URP asset in an empty project.
public static class QASetup
{
    public static void Setup()
    {
        PlayerSettings.colorSpace = ColorSpace.Linear;
        System.IO.Directory.CreateDirectory("Assets/_QA/URP");
        AssetDatabase.Refresh();
        var renderer = ScriptableObject.CreateInstance<UniversalRendererData>();
        AssetDatabase.CreateAsset(renderer, "Assets/_QA/URP/QA_Renderer.asset");
        ResourceReloader.ReloadAllNullIn(renderer, UniversalRenderPipelineAsset.packagePath);
        var urp = UniversalRenderPipelineAsset.Create(renderer);
        AssetDatabase.CreateAsset(urp, "Assets/_QA/URP/QA_URP.asset");
        EditorUtility.SetDirty(renderer);
        GraphicsSettings.defaultRenderPipeline = urp;
        int current = QualitySettings.GetQualityLevel();
        for (int i = 0; i < QualitySettings.names.Length; i++)
        {
            QualitySettings.SetQualityLevel(i, false);
            QualitySettings.renderPipeline = urp;
        }
        QualitySettings.SetQualityLevel(current, true);
        AssetDatabase.SaveAssets();
        Debug.Log("[QA] URP assigned: " + (GraphicsSettings.currentRenderPipeline != null ? GraphicsSettings.currentRenderPipeline.name : "NULL") + " colorSpace=" + PlayerSettings.colorSpace);
    }
}
