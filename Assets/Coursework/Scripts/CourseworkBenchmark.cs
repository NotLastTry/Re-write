using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Text;
using UnityEngine;
using UnityEngine.Profiling;
using UnityEngine.Rendering;
using UnityEngine.Rendering.HighDefinition;
using Voxels;

namespace Coursework
{
    /// <summary>
    /// Единый маршрут замеров для курсовой: старт мира, простой, ходьба, телепорт
    /// (стриминг), правка блоков. Пишет CSV с кадровым временем, GPU-временем и памятью.
    /// Запускается только с ключом -bench, чтобы не мешать обычной игре.
    /// </summary>
    public sealed class CourseworkBenchmark : MonoBehaviour
    {
        struct Row
        {
            public string Phase;
            public int Frames;
            public double AvgMs;
            public double P95Ms;
            public double MaxMs;
            public double GpuMs;
            public long GcKb;
            public long MonoKb;
            public long AllocKb;
            public int Submeshes;
            public float TotalAllocMb;
        }

        readonly List<Row> _rows = new List<Row>();
        VoxelEngine _engine;
        World _world;
        Transform _player;
        Vector3 _walkDirection;
        string _dir;
        float _loadMs;
        long _startAllocKb;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Create()
        {
            if (Array.IndexOf(Environment.GetCommandLineArgs(), "-bench") < 0)
                return;

            new GameObject("CourseworkBenchmark").AddComponent<CourseworkBenchmark>();
        }

        IEnumerator Start()
        {
            Application.runInBackground = true;
            QualitySettings.vSyncCount = 0;

            _dir = OutputDir();
            Directory.CreateDirectory(_dir);

            yield return new WaitForSeconds(1f);

            _engine = FindAnyObjectByType<VoxelEngine>();
            if (_engine == null)
            {
                UnityEngine.Debug.LogError("[Coursework] VoxelEngine не найден");
                Application.Quit();
                yield break;
            }

            TrySetDebugTimings(HasArg("-timings"));

            _startAllocKb = Profiler.GetTotalAllocatedMemoryLong() / 1024;
            float started = Time.realtimeSinceStartup;
            _engine.StartNewWorld("coursework_bench", 1337);
            _loadMs = (Time.realtimeSinceStartup - started) * 1000f;

            float deadline = Time.realtimeSinceStartup + 90f;
            while ((_engine.CurrentWorld == null || _engine.PendingColumns > 0 || PendingMeshes(_engine.CurrentWorld) > 0) && Time.realtimeSinceStartup < deadline)
                yield return null;

            _world = _engine.CurrentWorld;
            _player = FindPlayer();

            if (_player != null)
            {
                var controller = _player.GetComponent<PlayerController>();
                if (controller != null)
                    controller.enabled = false;

                _walkDirection = _player.forward;
            }

            ApplyDiagnostics();

            yield return new WaitForSeconds(2f);

            yield return Run("idle", 5f, null);
            yield return Run("walk", 8f, Walk);
            yield return Run("view", 6f, ViewFromAbove);
            UnityEngine.Debug.Log("[Coursework] triangles: " + CountTriangles());
            yield return Run("teleport", 8f, Teleport);
            yield return Run("edit", 6f, Edit);

            WriteCsv();

            yield return Capture();
            Application.Quit();
        }

        static void TrySetDebugTimings(bool value)
        {
            System.Reflection.FieldInfo field = typeof(World).GetField("DebugTimings");
            field?.SetValue(null, value);
        }

        static int PendingMeshes(World world)
        {
            System.Reflection.PropertyInfo property = typeof(World).GetProperty("PendingMeshes");
            return property != null ? (int)property.GetValue(world) : 0;
        }

        static bool HasArg(string arg)
        {
            return Array.IndexOf(Environment.GetCommandLineArgs(), arg) >= 0;
        }

        void ApplyDiagnostics()
        {
            bool noClouds = HasArg("-noclouds");
            bool noSsao = HasArg("-nossao");
            bool noSsgi = HasArg("-nossgi");

            if (!noClouds && !noSsao && !noSsgi)
                return;

            foreach (Volume volume in FindObjectsByType<Volume>(FindObjectsSortMode.None))
            {
                if (volume.sharedProfile == null)
                    continue;

                if (noClouds && volume.sharedProfile.TryGet<VolumetricClouds>(out VolumetricClouds clouds))
                    clouds.active = false;
                if (noSsao && volume.sharedProfile.TryGet<ScreenSpaceAmbientOcclusion>(out ScreenSpaceAmbientOcclusion ssao))
                    ssao.active = false;
                if (noSsgi && volume.sharedProfile.TryGet<GlobalIllumination>(out GlobalIllumination gi))
                    gi.active = false;
            }

            UnityEngine.Debug.Log("[Coursework] диагностика: noclouds=" + noClouds + " nossao=" + noSsao + " nossgi=" + noSsgi);
        }

        Transform FindPlayer()
        {
            var controller = FindAnyObjectByType<PlayerController>();
            if (controller != null)
                return controller.transform;

            return Camera.main != null ? Camera.main.transform : null;
        }

        IEnumerator Run(string phase, float duration, Action<float> tick)
        {
            var frames = new List<float>(256);
            float gpuSum = 0f;
            int gpuCount = 0;
            long gc0 = GC.GetTotalMemory(false);
            long mono0 = Profiler.GetMonoUsedSizeLong();
            long alloc0 = Profiler.GetTotalAllocatedMemoryLong();

            float start = Time.unscaledTime;
            bool started = false;

            while (Time.unscaledTime - start < duration)
            {
                if (!started && phase == "teleport")
                {
                    started = true;
                    TeleportOnce();
                }
                else if (!started && phase == "view")
                {
                    started = true;
                    PrepareView();
                }

                tick?.Invoke(Time.unscaledDeltaTime);
                frames.Add(Time.unscaledDeltaTime);

                FrameTimingManager.CaptureFrameTimings();
                var timing = new FrameTiming[1];
                if (FrameTimingManager.GetLatestTimings(1, timing) > 0)
                {
                    gpuSum += (float)timing[0].gpuFrameTime;
                    gpuCount++;
                }

                yield return null;
            }

            frames.Sort();
            float sum = 0f;
            foreach (float frame in frames)
                sum += frame;

            float avg = sum / Mathf.Max(1, frames.Count);
            float p95 = frames.Count > 0
                ? frames[Mathf.Clamp(Mathf.RoundToInt(frames.Count * 0.95f), 0, frames.Count - 1)]
                : 0f;

            var row = new Row
            {
                Phase = phase,
                Frames = frames.Count,
                AvgMs = avg * 1000f,
                P95Ms = p95 * 1000f,
                MaxMs = frames.Count > 0 ? frames[frames.Count - 1] * 1000f : 0f,
                GpuMs = gpuCount > 0 ? gpuSum / gpuCount : 0f,
                GcKb = Math.Max(0, (GC.GetTotalMemory(false) - gc0) / 1024),
                MonoKb = Math.Max(0, (Profiler.GetMonoUsedSizeLong() - mono0) / 1024),
                AllocKb = Math.Max(0, (Profiler.GetTotalAllocatedMemoryLong() - alloc0) / 1024),
                Submeshes = CountSubmeshes(),
                TotalAllocMb = Profiler.GetTotalAllocatedMemoryLong() / 1048576f
            };

            _rows.Add(row);

            UnityEngine.Debug.Log(string.Format(CultureInfo.InvariantCulture,
                "[Coursework] {0}: {1:F1} FPS, кадр {2:F2} мс (p95 {3:F2}, max {4:F2}), GPU {5:F2} мс, GC {6} КБ, Mono {7} КБ, Alloc {8} КБ",
                row.Phase, 1000f / Mathf.Max(0.0001f, (float)row.AvgMs), row.AvgMs, row.P95Ms, row.MaxMs,
                row.GpuMs, row.GcKb, row.MonoKb, row.AllocKb) +
                ", подмешей " + row.Submeshes + ", память " + row.TotalAllocMb.ToString("F0") + " МБ");
        }

        void Walk(float dt)
        {
            if (_player == null || _world == null)
                return;

            Vector3 position = _player.position + _walkDirection * (6f * dt);
            position.y = _world.GetSurfaceHeight(Mathf.FloorToInt(position.x), Mathf.FloorToInt(position.z)) + 1.2f;
            _player.position = position;
        }

        void Teleport(float dt)
        {
        }

        int CountSubmeshes()
        {
            int total = 0;

            if (_engine == null || _engine.CurrentWorld == null)
                return 0;

            foreach (var pair in _engine.CurrentWorld.Chunks)
            {
                MeshFilter filter = pair.Value != null ? pair.Value.GetComponent<MeshFilter>() : null;
                Mesh mesh = filter != null ? filter.sharedMesh : null;

                if (mesh != null)
                    total += mesh.subMeshCount;
            }

            return total;
        }

        long CountTriangles()
        {
            long total = 0;

            if (_engine == null || _engine.CurrentWorld == null)
                return 0;

            foreach (var pair in _engine.CurrentWorld.Chunks)
            {
                MeshFilter filter = pair.Value != null ? pair.Value.GetComponent<MeshFilter>() : null;
                Mesh mesh = filter != null ? filter.sharedMesh : null;

                if (mesh != null)
                    total += mesh.triangles.Length / 3;
            }

            return total;
        }

        void ViewFromAbove(float dt)
        {
        }

        void PrepareView()
        {
            if (_player == null || _world == null)
                return;

            int x = Mathf.FloorToInt(_player.position.x);
            int z = Mathf.FloorToInt(_player.position.z);
            int height = _world.GetSurfaceHeight(x, z) + 70;

            _player.position = new Vector3(x, height, z - 50f);

            if (Camera.main != null)
                Camera.main.transform.rotation = Quaternion.Euler(55f, 0f, 0f);
        }

        void TeleportOnce()
        {
            if (_player == null || _world == null)
                return;

            Vector3 position = _player.position;
            position.x += 300f;
            position.z += 120f;
            position.y = _world.GetSurfaceHeight(Mathf.FloorToInt(position.x), Mathf.FloorToInt(position.z)) + 1.2f;
            _player.position = position;
        }

        void Edit(float dt)
        {
            if (_world == null)
                return;

            Vector3 position = _player != null ? _player.position : Vector3.zero;

            for (int i = 0; i < 5; i++)
            {
                int x = Mathf.FloorToInt(position.x) + UnityEngine.Random.Range(-6, 7);
                int z = Mathf.FloorToInt(position.z) + UnityEngine.Random.Range(-6, 7);
                int y = _world.GetSurfaceHeight(x, z) + 1;

                _world.SetBlock(x, y, z, BlockType.Stone);
                _world.SetBlock(x, y + 1, z, BlockType.Air);
            }
        }

        void WriteCsv()
        {
            var csv = new StringBuilder();
            csv.AppendLine("phase;frames;avg_ms;p95_ms;max_ms;gpu_ms;gc_kb;mono_kb;alloc_kb;submeshes;total_alloc_mb;load_ms;start_alloc_kb");

            foreach (Row row in _rows)
            {
                csv.AppendLine(string.Format(CultureInfo.InvariantCulture,
                    "{0};{1};{2:F2};{3:F2};{4:F2};{5:F2};{6};{7};{8};{9};{10:F0};{11:F0};{12}",
                    row.Phase, row.Frames, row.AvgMs, row.P95Ms, row.MaxMs, row.GpuMs,
                    row.GcKb, row.MonoKb, row.AllocKb, row.Submeshes, row.TotalAllocMb, _loadMs, _startAllocKb));
            }

            File.WriteAllText(Path.Combine(_dir, "results.csv"), csv.ToString(), new UTF8Encoding(true));
            UnityEngine.Debug.Log("[Coursework] загрузка мира: " + _loadMs.ToString("F0", CultureInfo.InvariantCulture) + " мс");
        }

        IEnumerator Capture()
        {
            yield return new WaitForSeconds(1f);
            ScreenCapture.CaptureScreenshot(Path.Combine(_dir, "shot_01.png"));
            yield return new WaitForSeconds(1f);
            ScreenCapture.CaptureScreenshot(Path.Combine(_dir, "shot_02.png"));
            yield return new WaitForSeconds(0.5f);
        }

        string OutputDir()
        {
            string[] args = Environment.GetCommandLineArgs();
            for (int i = 0; i < args.Length - 1; i++)
                if (args[i] == "-benchout")
                    return args[i + 1];

            return Path.Combine(Directory.GetCurrentDirectory(), "Docs", "coursework", "measure");
        }
    }
}
