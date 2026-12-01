using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Lab4.EditorTools
{
    public static class Lab4Setup
    {
        const string ScenePath = "Assets/Lab4/Lab4.unity";

        [MenuItem("Tools/Lab4/Создать сцену и собрать плеер")]
        public static void BuildAll()
        {
            if (!File.Exists(ScenePath))
            {
                var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
                var root = new GameObject("Lab4Bootstrap");
                root.AddComponent<Lab4Bootstrap>();
                EditorSceneManager.SaveScene(scene, ScenePath);
            }

            BuildPlayer();
        }

        [MenuItem("Tools/Lab4/Собрать плеер")]
        public static void BuildPlayer()
        {
            Directory.CreateDirectory("Builds/Lab4");

            var options = new BuildPlayerOptions
            {
                scenes = new[] { ScenePath },
                locationPathName = Path.GetFullPath("Builds/Lab4/Lab4.exe"),
                target = BuildTarget.StandaloneWindows64,
                options = BuildOptions.Development
            };

            var report = BuildPipeline.BuildPlayer(options);
            Debug.Log("[Lab4] build: " + report.summary.result);
        }
    }
}
