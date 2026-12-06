using System.IO;
using UnityEditor;
using UnityEngine;

namespace Coursework.EditorTools
{
    /// <summary>Собирает релизный билд TestScene для замеров курсовой.</summary>
    public static class CourseworkBuild
    {
        [MenuItem("Tools/Coursework/Собрать билд (before)")]
        public static void BuildBefore()
        {
            Build("Builds/Coursework/Before");
        }

        [MenuItem("Tools/Coursework/Собрать билд (after)")]
        public static void BuildAfter()
        {
            Build("Builds/Coursework/After");
        }

        static void Build(string directory)
        {
            Directory.CreateDirectory(directory);

            var options = new BuildPlayerOptions
            {
                scenes = new[] { "Assets/TestScene.unity" },
                locationPathName = Path.GetFullPath(directory + "/Re-write.exe"),
                target = BuildTarget.StandaloneWindows64,
                options = BuildOptions.None
            };

            var report = BuildPipeline.BuildPlayer(options);
            Debug.Log("[Coursework] build: " + report.summary.result +
                      ", size: " + report.summary.totalSize + " байт");
        }
    }
}
