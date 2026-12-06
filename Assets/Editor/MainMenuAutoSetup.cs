using UnityEditor;
using UnityEngine;

namespace Voxels.EditorTools
{
    /// <summary>Автоматически создаёт Assets/Resources/MainMenu.prefab при компиляции.</summary>
    [InitializeOnLoad]
    public static class MainMenuAutoSetup
    {
        const string PrefabPath = "Assets/Resources/MainMenu.prefab";

        static MainMenuAutoSetup()
        {
            EditorApplication.delayCall += TryRun;
        }

        static void TryRun()
        {
            if (AssetDatabase.LoadAssetAtPath<GameObject>(PrefabPath) != null)
                return;

            if (EditorApplication.isCompiling || EditorApplication.isUpdating)
            {
                EditorApplication.delayCall += TryRun;
                return;
            }

            if (EditorApplication.isPlayingOrWillChangePlaymode)
                return;

            MainMenuPrefabTool.CreatePrefab();
        }
    }
}
