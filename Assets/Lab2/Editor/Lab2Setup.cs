using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Lab2.EditorTools
{
    /// <summary>
    /// Готовит ассеты прототипа: материалы, префабы пуль/целей/эффекта и сцену Lab2.
    /// Запускается из командной строки (или из меню), чтобы не собирать сцену руками.
    /// </summary>
    public static class Lab2Setup
    {
        const string ResourcesDir = "Assets/Lab2/Resources";
        const string ScenePath = "Assets/Lab2/Lab2.unity";

        [MenuItem("Tools/Lab2/Создать ассеты и сцену")]
        public static void EnsureAssets()
        {
            Directory.CreateDirectory(ResourcesDir);
            AssetDatabase.Refresh();

            EnsurePrefab("Bullet", PrimitiveType.Sphere, Vector3.one * 0.35f,
                new Color(1f, 0.82f, 0.2f), typeof(Bullet));
            EnsurePrefab("Target", PrimitiveType.Cube, Vector3.one * 1.2f,
                new Color(0.9f, 0.25f, 0.25f), typeof(Target));
            EnsurePrefab("HitEffect", PrimitiveType.Sphere, Vector3.one * 0.4f,
                new Color(0.3f, 0.8f, 1f), typeof(HitEffect));

            if (!File.Exists(ScenePath))
            {
                var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
                var root = new GameObject("Lab2Bootstrap");
                root.AddComponent<Lab2Bootstrap>();
                EditorSceneManager.SaveScene(scene, ScenePath);
            }

            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();
        }

        [MenuItem("Tools/Lab2/Собрать плеер прототипа")]
        public static void BuildPlayer()
        {
            EnsureAssets();
            var options = new BuildPlayerOptions
            {
                scenes = new[] { ScenePath },
                locationPathName = Path.GetFullPath("Builds/Lab2/Lab2.exe"),
                target = BuildTarget.StandaloneWindows64,
                options = BuildOptions.Development
            };
            Directory.CreateDirectory(Path.GetDirectoryName(options.locationPathName));
            var report = BuildPipeline.BuildPlayer(options);
            Debug.Log("[Lab2Setup] build: " + report.summary.result);
        }

        static GameObject EnsurePrefab(string name, PrimitiveType type, Vector3 scale, Color color, System.Type component)
        {
            string path = ResourcesDir + "/" + name + ".prefab";
            if (File.Exists(path))
                return AssetDatabase.LoadAssetAtPath<GameObject>(path);

            string materialPath = ResourcesDir + "/" + name + "Mat.mat";
            var material = AssetDatabase.LoadAssetAtPath<Material>(materialPath);
            if (material == null)
            {
                Shader shader = Shader.Find("HDRP/Lit");
                if (shader == null)
                    shader = Shader.Find("Standard");

                material = new Material(shader) { name = name + "Mat" };
                if (material.HasProperty("_BaseColor"))
                    material.SetColor("_BaseColor", color);
                if (material.HasProperty("_Color"))
                    material.SetColor("_Color", color);
                AssetDatabase.CreateAsset(material, materialPath);
            }

            GameObject instance = GameObject.CreatePrimitive(type);
            instance.name = name;
            instance.transform.localScale = scale;

            var collider = instance.GetComponent<Collider>();
            if (collider != null)
                Object.DestroyImmediate(collider);

            instance.GetComponent<Renderer>().sharedMaterial = material;
            instance.AddComponent(component);

            PrefabUtility.SaveAsPrefabAsset(instance, path);
            Object.DestroyImmediate(instance);
            return AssetDatabase.LoadAssetAtPath<GameObject>(path);
        }
    }
}
