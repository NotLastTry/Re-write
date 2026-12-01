using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Text;
using Unity.Profiling;
using UnityEngine;
using Voxels;

namespace Lab3
{
    /// <summary>
    /// Замеры ЛР №3 в реальной сцене TestScene: LOD чанков, тени, дополнительные источники
    /// и полное отключение света. Запускается только с ключом -lab3test в собранном плеере.
    /// </summary>
    public sealed class Lab3TestSceneHarness : MonoBehaviour
    {
        public struct Row
        {
            public string Config;
            public float Fps;
            public float AvgMs;
            public float P95Ms;
            public float GpuMs;
            public long Triangles;
        }

        readonly List<Row> _rows = new List<Row>();
        readonly List<Light> _sceneLights = new List<Light>();
        readonly List<GameObject> _addedLights = new List<GameObject>();

        VoxelEngine _engine;
        string _dir;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Create()
        {
            if (System.Array.IndexOf(System.Environment.GetCommandLineArgs(), "-lab3test") < 0)
                return;

            new GameObject("Lab3TestSceneHarness").AddComponent<Lab3TestSceneHarness>();
        }

        IEnumerator Start()
        {
            Application.runInBackground = true;
            QualitySettings.vSyncCount = 0;

            _dir = OutputDir();
            Directory.CreateDirectory(_dir);

            for (int i = 0; i < 1200 && _engine == null; i++)
            {
                _engine = FindAnyObjectByType<VoxelEngine>();
                yield return null;
            }

            while (_engine == null || _engine.CurrentWorld == null || _engine.CurrentWorld.ChunkCount == 0)
                yield return new WaitForSeconds(0.5f);

            yield return new WaitForSeconds(2f);

            gameObject.AddComponent<Lab3LodController>();

            _sceneLights.AddRange(FindObjectsByType<Light>(FindObjectsSortMode.None));

            yield return Run("baseline_lod_off", () => Lab3LodController.Enabled = false);
            yield return Run("lod_on", () => Lab3LodController.Enabled = true);
            yield return Run("occlusion_off", () => { if (Camera.main != null) Camera.main.useOcclusionCulling = false; });
            yield return Run("shadows_off", SetShadowsOff);
            yield return Run("extra_lights", AddExtraLights);
            yield return Run("ambient_only", SetAmbient);

            WriteCsv();
            yield return new WaitForSeconds(0.5f);
            Application.Quit();
        }

        IEnumerator Run(string name, System.Action setup)
        {
            ResetState();
            setup?.Invoke();

            yield return new WaitForSeconds(1f);

            var samples = new List<float>(256);
            float start = Time.unscaledTime;
            float gpuSum = 0f;
            int gpuCount = 0;
            bool shot = false;

            while (Time.unscaledTime - start < 3f)
            {
                samples.Add(Time.unscaledDeltaTime);

                FrameTimingManager.CaptureFrameTimings();
                var timing = new FrameTiming[1];
                if (FrameTimingManager.GetLatestTimings(1, timing) > 0)
                {
                    gpuSum += (float)timing[0].gpuFrameTime;
                    gpuCount++;
                }

                if (!shot && Time.unscaledTime - start > 1.5f)
                {
                    shot = true;
                    ScreenCapture.CaptureScreenshot(Path.Combine(_dir, name + ".png"));
                }

                yield return null;
            }

            samples.Sort();
            float sum = 0f;
            foreach (float sample in samples)
                sum += sample;

            float avg = sum / Mathf.Max(1, samples.Count);
            float p95 = samples.Count > 0
                ? samples[Mathf.Clamp(Mathf.RoundToInt(samples.Count * 0.95f), 0, samples.Count - 1)]
                : 0f;

            var row = new Row
            {
                Config = name,
                Fps = 1f / Mathf.Max(0.0001f, avg),
                AvgMs = avg * 1000f,
                P95Ms = p95 * 1000f,
                GpuMs = gpuCount > 0 ? gpuSum / gpuCount : 0f,
                Triangles = CountTriangles()
            };
            _rows.Add(row);

            Debug.Log(string.Format(CultureInfo.InvariantCulture,
                "[Lab3TestScene] {0}: {1:F1} FPS, {2:F2} ms (p95 {3:F2}), gpu {4:F2} ms, chunks {5}, tris {6}",
                row.Config, row.Fps, row.AvgMs, row.P95Ms, row.GpuMs,
                _engine != null && _engine.CurrentWorld != null ? _engine.CurrentWorld.ChunkCount : 0,
                row.Triangles));
        }

        long CountTriangles()
        {
            long total = 0;
            if (_engine == null || _engine.CurrentWorld == null)
                return 0;

            foreach (var pair in _engine.CurrentWorld.Chunks)
            {
                var filter = pair.Value != null ? pair.Value.GetComponent<MeshFilter>() : null;
                var mesh = filter != null ? filter.sharedMesh : null;
                if (mesh != null)
                    total += mesh.triangles.Length / 3;
            }

            return total;
        }

        void ResetState()
        {
            RemoveExtraLights();
            SetAllLights(true);
            SetShadows(true);
            Lab3LodController.Enabled = true;
            if (Camera.main != null)
                Camera.main.useOcclusionCulling = true;
        }

        void SetAllLights(bool enabled)
        {
            foreach (Light light in _sceneLights)
            {
                if (light != null)
                    light.enabled = enabled;
            }
        }

        void SetShadows(bool enabled)
        {
            foreach (Light light in _sceneLights)
            {
                if (light != null)
                    light.shadows = enabled ? LightShadows.Soft : LightShadows.None;
            }
        }

        void SetShadowsOff()
        {
            SetShadows(false);
        }

        void SetAmbient()
        {
            SetAllLights(false);
        }

        void AddExtraLights()
        {
            Vector3 center = _engine != null && _engine.CurrentWorld != null
                ? Camera.main.transform.position
                : Vector3.zero;

            for (int i = 0; i < 4; i++)
            {
                var go = new GameObject("Lab3_Point_" + i);
                go.transform.position = center + new Vector3(
                    (i % 2 == 0 ? -1f : 1f) * 10f,
                    4f,
                    (i < 2 ? -1f : 1f) * 10f);

                var light = go.AddComponent<Light>();
                light.type = LightType.Point;
                light.range = 30f;
                light.intensity = 4f;
                light.shadows = LightShadows.Soft;

                _addedLights.Add(go);
            }
        }

        void RemoveExtraLights()
        {
            foreach (GameObject light in _addedLights)
            {
                if (light != null)
                    Destroy(light);
            }

            _addedLights.Clear();
        }

        string OutputDir()
        {
            string[] args = System.Environment.GetCommandLineArgs();
            for (int i = 0; i < args.Length - 1; i++)
                if (args[i] == "-lab3out")
                    return args[i + 1];

            return Path.Combine(Directory.GetCurrentDirectory(), "Docs", "lab3", "captures");
        }

        void WriteCsv()
        {
            var csv = new StringBuilder();
            csv.AppendLine("config;fps;avg_ms;p95_ms;gpu_ms;triangles");
            foreach (Row row in _rows)
            {
                csv.AppendLine(string.Format(CultureInfo.InvariantCulture,
                    "{0};{1:F1};{2:F2};{3:F2};{4:F2};{5}",
                    row.Config, row.Fps, row.AvgMs, row.P95Ms, row.GpuMs, row.Triangles));
            }

            File.WriteAllText(Path.Combine(_dir, "results_testscene.csv"), csv.ToString());
        }
    }
}
