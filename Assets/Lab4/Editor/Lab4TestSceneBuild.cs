using System.IO;
using UnityEditor;
using UnityEngine;

namespace Lab4.EditorTools
{
    /// <summary>Собирает плеер с реальной сценой TestScene для замеров ЛР №4.</summary>
    public static class Lab4TestSceneBuild
    {
        [MenuItem("Tools/Lab4/Собрать плеер TestScene")]
        public static void Build()
        {
            Directory.CreateDirectory("Builds/Lab4TestScene");

            var options = new BuildPlayerOptions
            {
                scenes = new[] { "Assets/TestScene.unity" },
                locationPathName = Path.GetFullPath("Builds/Lab4TestScene/Lab4TestScene.exe"),
                target = BuildTarget.StandaloneWindows64,
                options = BuildOptions.Development
            };

            var report = BuildPipeline.BuildPlayer(options);
            Debug.Log("[Lab4TestScene] build: " + report.summary.result);
        }
    }
}
