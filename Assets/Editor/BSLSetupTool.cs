using UnityEditor;
using UnityEngine;
using Voxels;

namespace Voxels.EditorTools
{
    /// <summary>Создаёт объект BSL Environment и подставляет солнце и материал воды.</summary>
    public static class BSLSetupTool
    {
        [MenuItem("Tools/Voxels/Create BSL Environment")]
        static void CreateEnvironment()
        {
            var go = new GameObject("BSL Environment");
            var environment = go.AddComponent<BSLEnvironment>();

            var serialized = new SerializedObject(environment);

            Light sun = null;

            Light[] lights = Object.FindObjectsByType<Light>(FindObjectsInactive.Exclude);

            foreach (Light light in lights)
            {
                if (light.type == LightType.Directional)
                {
                    sun = light;
                    break;
                }
            }

            if (sun != null)
                serialized.FindProperty("_sun").objectReferenceValue = sun;

            Material water = AssetDatabase.LoadAssetAtPath<Material>("Assets/Voxels/Water.mat");
            if (water != null)
                serialized.FindProperty("_waterMaterial").objectReferenceValue = water;

            serialized.ApplyModifiedPropertiesWithoutUndo();

            Selection.activeObject = go;
            Debug.Log("[Voxels] BSL Environment создан. Настрой параметры в инспекторе.");
        }
    }
}
