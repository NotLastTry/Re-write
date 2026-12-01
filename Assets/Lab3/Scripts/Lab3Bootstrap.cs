using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Text;
using UnityEngine;
using Unity.Profiling;
using UnityEngine.Rendering;

namespace Lab3
{
    /// <summary>
    /// Замеры для ЛР №3: по очереди включает конфигурации (LOD, instancing, occlusion,
    /// освещение), снимает FPS, кадровое время, батчи, SetPass, треугольники и GPU-время,
    /// сохраняет CSV и скриншоты каждой конфигурации.
    /// </summary>
    public sealed class Lab3Bootstrap : MonoBehaviour
    {
        public static Lab3Bootstrap Instance { get; private set; }

        [System.Serializable]
        public struct Row
        {
            public string Config;
            public float Fps;
            public float AvgMs;
            public float P95Ms;
            public int Batches;
            public int SetPass;
            public int Triangles;
            public float GpuMs;
        }

        readonly List<Row> _rows = new List<Row>();
        readonly List<Light> _lights = new List<Light>();
        readonly List<LODGroup> _lodGroups = new List<LODGroup>();

        Camera _camera;
        Transform _realtimeRoot;
        Transform _bakedRoot;
        Material _material;
        LightmapData[] _bakedLightmaps;
        bool _baked;

        void Awake()
        {
            Instance = this;
            Application.runInBackground = true;
            QualitySettings.vSyncCount = 0;

            _camera = Camera.main;

            _lodGroups.AddRange(FindObjectsByType<LODGroup>(FindObjectsSortMode.None));

            var realtime = GameObject.Find("RealtimeLights");
            if (realtime != null)
            {
                _realtimeRoot = realtime.transform;
                _lights.AddRange(_realtimeRoot.GetComponentsInChildren<Light>(true));
            }

            var baked = GameObject.Find("BakedLights");
            if (baked != null)
                _bakedRoot = baked.transform;

            foreach (Renderer renderer in FindObjectsByType<Renderer>(FindObjectsSortMode.None))
            {
                if (renderer.sharedMaterial != null && renderer.sharedMaterial.name.StartsWith("PillarMat"))
                {
                    _material = renderer.sharedMaterial;
                    break;
                }
            }

            UnityEngine.Profiling.Profiler.enabled = true;   // в development-билде включает сбор счётчиков
            foreach (string counterName in new[] { "Batches", "SetPass Calls", "Triangles", "Draw Calls", "Visible Batches" })
            {
                ProfilerRecorder probe = ProfilerRecorder.StartNew(ProfilerCategory.Render, counterName);
                Debug.Log("[Counter] " + counterName + ": " + probe.Valid);
                probe.Dispose();
            }

            _bakedLightmaps = LightmapSettings.lightmaps;
            _baked = _bakedLightmaps != null && _bakedLightmaps.Length > 0;

            StartCoroutine(RunAll());
        }

        IEnumerator RunAll()
        {
            string dir = OutputDir();
            Directory.CreateDirectory(dir);

            yield return new WaitForSeconds(1.5f);

            yield return Run("baseline", dir, null);
            yield return Run("lod_off", dir, () => SetLod(false));
            yield return Run("instancing_off", dir, () => SetInstancing(false));
            yield return Run("occlusion_off", dir, () => _camera.useOcclusionCulling = false);
            yield return Run("shadows_off", dir, () => SetShadows(false));
            yield return Run("two_lights", dir, () => SetLightCount(2));
            yield return Run("ambient_only", dir, SetAmbient);

            if (_baked)
                yield return Run("baked", dir, () => SetBaked(true));

            WriteCsv(dir);

            yield return new WaitForSeconds(0.5f);
            Application.Quit();
        }

        IEnumerator Run(string name, string dir, System.Action setup)
        {
            ResetState();
            setup?.Invoke();

            yield return new WaitForSeconds(1f);

            ProfilerRecorder batches = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Batches");
            ProfilerRecorder setPass = ProfilerRecorder.StartNew(ProfilerCategory.Render, "SetPass Calls");
            ProfilerRecorder triangles = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Triangles");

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
                    ScreenCapture.CaptureScreenshot(Path.Combine(dir, name + ".png"));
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

            _rows.Add(new Row
            {
                Config = name,
                Fps = 1f / Mathf.Max(0.0001f, avg),
                AvgMs = avg * 1000f,
                P95Ms = p95 * 1000f,
                Batches = batches.Valid ? (int)batches.LastValue : 0,
                SetPass = setPass.Valid ? (int)setPass.LastValue : 0,
                Triangles = triangles.Valid ? (int)triangles.LastValue : 0,
                GpuMs = gpuCount > 0 ? gpuSum / gpuCount : 0f
            });

            Row row = _rows[_rows.Count - 1];
            Debug.Log(string.Format(CultureInfo.InvariantCulture,
                "[Lab3] {0}: {1:F1} FPS, {2:F2} ms (p95 {3:F2}), batches {4}, setpass {5}, tris {6}, gpu {7:F2} ms",
                row.Config, row.Fps, row.AvgMs, row.P95Ms, row.Batches, row.SetPass, row.Triangles, row.GpuMs));

            batches.Dispose();
            setPass.Dispose();
            triangles.Dispose();
        }

        void ResetState()
        {
            SetLod(true);
            SetInstancing(true);
            SetShadows(true);
            SetLightCount(4);
            SetBaked(false);
            _camera.useOcclusionCulling = true;
        }

        void SetLod(bool enabled)
        {
            foreach (LODGroup group in _lodGroups)
                group.enabled = enabled;
        }

        void SetInstancing(bool enabled)
        {
            if (_material != null)
                _material.enableInstancing = enabled;
        }

        void SetShadows(bool enabled)
        {
            foreach (Light light in _lights)
                light.shadows = enabled ? LightShadows.Soft : LightShadows.None;
        }

        void SetLightCount(int count)
        {
            int index = 0;
            foreach (Light light in _lights)
            {
                if (light.type == LightType.Directional)
                    continue;

                light.enabled = index < count;
                index++;
            }
        }

        void SetAmbient()
        {
            if (_realtimeRoot != null)
                _realtimeRoot.gameObject.SetActive(false);
            if (_bakedRoot != null)
                _bakedRoot.gameObject.SetActive(false);
            LightmapSettings.lightmaps = new LightmapData[0];
        }

        void SetBaked(bool baked)
        {
            if (!_baked)
                return;

            if (_realtimeRoot != null)
                _realtimeRoot.gameObject.SetActive(!baked);
            if (_bakedRoot != null)
                _bakedRoot.gameObject.SetActive(baked);

            LightmapSettings.lightmaps = baked ? _bakedLightmaps : new LightmapData[0];
        }

        string OutputDir()
        {
            string[] args = System.Environment.GetCommandLineArgs();
            for (int i = 0; i < args.Length - 1; i++)
                if (args[i] == "-lab3out")
                    return args[i + 1];

            return Path.Combine(Directory.GetCurrentDirectory(), "Docs", "lab3", "captures");
        }

        void WriteCsv(string dir)
        {
            var csv = new StringBuilder();
            csv.AppendLine("config;fps;avg_ms;p95_ms;batches;setpass;triangles;gpu_ms");
            foreach (Row row in _rows)
            {
                csv.AppendLine(string.Format(CultureInfo.InvariantCulture,
                    "{0};{1:F1};{2:F2};{3:F2};{4};{5};{6};{7:F2}",
                    row.Config, row.Fps, row.AvgMs, row.P95Ms, row.Batches, row.SetPass, row.Triangles, row.GpuMs));
            }

            File.WriteAllText(Path.Combine(dir, "results.csv"), csv.ToString());
        }
    }
}
