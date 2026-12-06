using System.IO;
using UnityEditor;
using UnityEngine;

namespace Voxels.EditorTools
{
    /// <summary>
    /// Один раз создаёт материалы и текстуры для блоков, если их ещё нет.
    /// Дальше их можно свободно править в Assets/Materials/Blocks.
    /// </summary>
    [InitializeOnLoad]
    public static class BlockMaterialTemplateAutoSetup
    {
        const string DoneKey = "Voxels.BlockMaterialTemplatesBaseV1";
        const string MaterialFolder = "Assets/Materials/Blocks";

        static BlockMaterialTemplateAutoSetup()
        {
            EditorApplication.delayCall += TryRun;
            EditorApplication.playModeStateChanged += OnPlayModeChanged;
        }

        static void OnPlayModeChanged(PlayModeStateChange state)
        {
            if (state == PlayModeStateChange.EnteredEditMode)
                TryRun();
        }

        static void TryRun()
        {
            if (EditorPrefs.GetBool(DoneKey, false))
                return;

            if (EditorApplication.isCompiling || EditorApplication.isUpdating)
            {
                EditorApplication.delayCall += TryRun;
                return;
            }

            if (EditorApplication.isPlayingOrWillChangePlaymode)
                return;

            string[] definitions = AssetDatabase.FindAssets("t:BlockDefinition", new[] { "Assets/Resources/Blocks" });

            if (definitions.Length == 0)
                return;

            BlockMaterialTemplateTool.CreateTemplates();

            if (Directory.Exists(MaterialFolder) &&
                Directory.GetFiles(MaterialFolder, "*.mat").Length > 0)
            {
                EditorPrefs.SetBool(DoneKey, true);
                Debug.Log("[Voxels] Шаблоны материалов блоков созданы автоматически.");
            }
        }
    }
}
