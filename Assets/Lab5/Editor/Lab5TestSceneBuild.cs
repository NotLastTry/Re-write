using System.IO;
using UnityEditor;
using UnityEngine;

namespace Lab5.EditorTools
{
    /// <summary>Собирает плеер с реальной сценой TestScene для замеров ЛР №5.</summary>
    public static class Lab5TestSceneBuild
    {
        [MenuItem("Tools/Lab5/Собрать плеер TestScene")]
        public static void Build()
        {
            Directory.CreateDirectory("Builds/Lab5TestScene");

            var options = new BuildPlayerOptions
            {
                scenes = new[] { "Assets/TestScene.unity" },
                locationPathName = Path.GetFullPath("Builds/Lab5TestScene/Lab5TestScene.exe"),
                target = BuildTarget.StandaloneWindows64,
                options = BuildOptions.Development
            };

            var report = BuildPipeline.BuildPlayer(options);
            Debug.Log("[Lab5TestScene] build: " + report.summary.result);
        }
    }
}
