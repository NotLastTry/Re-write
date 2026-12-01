using System.IO;
using UnityEditor;
using UnityEngine;

namespace Lab3.EditorTools
{
    /// <summary>Собирает плеер с реальной сценой TestScene для замеров ЛР №3.</summary>
    public static class Lab3TestSceneBuild
    {
        [MenuItem("Tools/Lab3/Собрать плеер TestScene")]
        public static void Build()
        {
            Directory.CreateDirectory("Builds/Lab3TestScene");

            var options = new BuildPlayerOptions
            {
                scenes = new[] { "Assets/TestScene.unity" },
                locationPathName = Path.GetFullPath("Builds/Lab3TestScene/Lab3TestScene.exe"),
                target = BuildTarget.StandaloneWindows64,
                options = BuildOptions.Development
            };

            var report = BuildPipeline.BuildPlayer(options);
            Debug.Log("[Lab3TestScene] build: " + report.summary.result);
        }
    }
}
