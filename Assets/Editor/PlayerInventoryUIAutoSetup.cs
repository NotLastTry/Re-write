using UnityEditor;
using UnityEngine;

namespace Voxels.EditorTools
{
    /// <summary>
    /// Один раз пересобирает Canvas с хотбаром и инвентарём в Player.prefab
    /// в дефолтном виде Unity UI — без кастомных цветов и фонов.
    /// </summary>
    [InitializeOnLoad]
    public static class PlayerInventoryUIAutoSetup
    {
        const string PrefabPath = "Assets/Prefabs/Player.prefab";
        const string DoneKey = "Voxels.InventoryUIDefaultScaleRestored";

        static PlayerInventoryUIAutoSetup()
        {
            EditorApplication.delayCall += TryRun;
            EditorApplication.playModeStateChanged += OnPlayModeChanged;
        }

        static void OnPlayModeChanged(PlayModeStateChange state)
        {
            if (state == PlayModeStateChange.EnteredEditMode || state == PlayModeStateChange.EnteredPlayMode)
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

            GameObject prefab = AssetDatabase.LoadAssetAtPath<GameObject>(PrefabPath);

            if (prefab == null)
            {
                Debug.LogWarning($"[Voxels] Не найден префаб {PrefabPath} для авто-добавления UI.");
                return;
            }

            PlayerInventoryUITool.AddInventoryUI();

            GameObject updated = AssetDatabase.LoadAssetAtPath<GameObject>(PrefabPath);

            if (updated != null && updated.transform.Find("Player UI") != null)
            {
                EditorPrefs.SetBool(DoneKey, true);
                Debug.Log("[Voxels] Дефолтный Canvas с инвентарём собран в Player.prefab.");
            }
        }
    }
}
