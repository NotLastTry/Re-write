using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Text;
using UnityEngine;
using UnityEngine.Profiling;
using Voxels;

namespace Lab5
{
    /// <summary>
    /// Замеры ЛР №5 в реальной сцене TestScene: object pooling против Instantiate/Destroy,
    /// утечка текстур и её исправление, потоковая загрузка и стоимость форматов текстур.
    /// Запускается только с ключом -lab5test.
    /// </summary>
    public sealed class Lab5TestSceneHarness : MonoBehaviour
    {
        struct Row
        {
            public string Test;
            public int Count;
            public double Ms;
            public long GcKb;
            public long MonoKb;
            public long AllocKb;
            public string Note;
        }

        readonly List<Row> _rows = new List<Row>();
        VoxelEngine _engine;
        string _dir;
        GameObject _prefab;
        Transform _root;
        Vector3 _center;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Create()
        {
            if (Array.IndexOf(Environment.GetCommandLineArgs(), "-lab5test") < 0)
                return;

            new GameObject("Lab5TestSceneHarness").AddComponent<Lab5TestSceneHarness>();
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

            Vector3 player = Camera.main != null ? Camera.main.transform.position : Vector3.zero;
            _center = player;
            _root = new GameObject("Lab5Root").transform;
            _prefab = CreatePrefab();

            yield return TestNaive(1000);
            yield return TestPooled(1000);
            yield return TestExpanding(1000);
            yield return TestLeak();
            yield return TestStreaming();
            yield return TestFormats();

            WriteCsv();

            StartCoroutine(DemoAndCapture());
        }

        GameObject CreatePrefab()
        {
            var go = GameObject.CreatePrimitive(PrimitiveType.Cube);
            go.name = "Lab5Cube";
            go.transform.localScale = Vector3.one * 0.5f;
            var collider = go.GetComponent<Collider>();
            if (collider != null)
                DestroyImmediate(collider);

            var material = new Material(Shader.Find("HDRP/Lit"));
            if (material.HasProperty("_BaseColor"))
                material.SetColor("_BaseColor", new Color(0.9f, 0.55f, 0.2f));
            go.GetComponent<Renderer>().sharedMaterial = material;
            go.SetActive(false);
            return go;
        }

        Vector3 RandomPosition()
        {
            var random = new System.Random(Environment.TickCount);
            return _center + new Vector3(
                (float)(random.NextDouble() * 40.0 - 20.0),
                1f,
                (float)(random.NextDouble() * 40.0 - 20.0));
        }

        long Mono => Profiler.GetMonoUsedSizeLong() / 1024;
        long Alloc => Profiler.GetTotalAllocatedMemoryLong() / 1024;
        long Gc => GC.GetTotalMemory(false) / 1024;

        IEnumerator TestNaive(int count)
        {
            var root = new GameObject("Naive").transform;
            long gc0 = Gc, mono0 = Mono, alloc0 = Alloc;

            var watch = Stopwatch.StartNew();
            for (int i = 0; i < count; i++)
                Instantiate(_prefab, RandomPosition(), Quaternion.identity, root).SetActive(true);
            watch.Stop();

            long gc1 = Gc, mono1 = Mono, alloc1 = Alloc;
            AddRow("Instantiate+Destroy", count, watch.Elapsed.TotalMilliseconds, gc1 - gc0, mono1 - mono0, alloc1 - alloc0, "создание");
            yield return null;

            foreach (Transform child in root)
                Destroy(child.gameObject);

            yield return null;
            Resources.UnloadUnusedAssets();
            GC.Collect();
            yield return null;

            AddRow("Instantiate+Destroy", count, 0, Gc - gc0, Mono - mono0, Alloc - alloc0, "после удаления");
            Destroy(root.gameObject);
        }

        IEnumerator TestPooled(int count)
        {
            long gc0 = Gc, mono0 = Mono, alloc0 = Alloc;
            var pool = new SimplePool(_prefab, _root, count);

            var watch = Stopwatch.StartNew();
            for (int i = 0; i < count; i++)
                pool.Get(RandomPosition());
            watch.Stop();

            AddRow("Пул (фиксированный)", count, watch.Elapsed.TotalMilliseconds, Gc - gc0, Mono - mono0, Alloc - alloc0,
                "выдача " + pool.Created + " объектов");

            watch.Restart();
            foreach (Transform child in _root)
                child.gameObject.SetActive(false);
            watch.Stop();

            yield return null;
        }

        IEnumerator TestExpanding(int count)
        {
            long gc0 = Gc, mono0 = Mono, alloc0 = Alloc;
            var pool = new SimplePool(_prefab, _root, 50);

            var watch = Stopwatch.StartNew();
            for (int i = 0; i < count; i++)
                pool.Get(RandomPosition());
            watch.Stop();

            AddRow("Пул (расширяемый)", count, watch.Elapsed.TotalMilliseconds, Gc - gc0, Mono - mono0, Alloc - alloc0,
                "создано " + pool.Created);

            foreach (Transform child in _root)
                child.gameObject.SetActive(false);

            yield return null;
            Resources.UnloadUnusedAssets();
            GC.Collect();
            yield return null;
        }

        IEnumerator TestLeak()
        {
            var textures = new List<Texture2D>();
            long gc0 = Gc, mono0 = Mono, alloc0 = Alloc;

            for (int i = 0; i < 8; i++)
            {
                var texture = new Texture2D(512, 512, TextureFormat.RGBA32, false);
                texture.SetPixels32(new Color32[512 * 512]);
                texture.Apply();
                textures.Add(texture);
            }

            AddRow("Утечка: 8 текстур 512x512", 8, 0, Gc - gc0, Mono - mono0, Alloc - alloc0, "текстуры в списке");

            Resources.UnloadUnusedAssets();
            GC.Collect();
            yield return null;

            AddRow("Утечка: UnloadUnusedAssets", 8, 0, Gc - gc0, Mono - mono0, Alloc - alloc0, "ссылки в списке держат память");

            foreach (Texture2D texture in textures)
                Destroy(texture);
            textures.Clear();

            Resources.UnloadUnusedAssets();
            GC.Collect();
            yield return null;

            AddRow("После исправления", 8, 0, Gc - gc0, Mono - mono0, Alloc - alloc0, "ссылки очищены, текстуры уничтожены");
            yield return null;
        }

        IEnumerator TestStreaming()
        {
            long gc0 = Gc, mono0 = Mono, alloc0 = Alloc;
            long peak = 0;
            var all = new List<Texture2D>();

            for (int i = 0; i < 8; i++)
            {
                var texture = new Texture2D(1024, 1024, TextureFormat.RGBA32, false);
                texture.Apply();
                all.Add(texture);
                peak = Math.Max(peak, Alloc - alloc0);
            }

            AddRow("Все текстуры сразу (8x1024x1024)", 8, 0, Gc - gc0, Mono - mono0, peak, "пик памяти");

            foreach (Texture2D texture in all)
                Destroy(texture);
            all.Clear();
            Resources.UnloadUnusedAssets();
            GC.Collect();
            yield return null;

            long peakStream = 0;
            for (int i = 0; i < 8; i++)
            {
                var texture = new Texture2D(1024, 1024, TextureFormat.RGBA32, false);
                texture.Apply();
                peakStream = Math.Max(peakStream, Alloc - alloc0);
                Destroy(texture);
                texture = null;
                Resources.UnloadUnusedAssets();
                GC.Collect();
                yield return null;
            }

            AddRow("Потоковая загрузка по одной", 8, 0, Gc - gc0, Mono - mono0, peakStream, "пик памяти");
        }

        IEnumerator TestFormats()
        {
            long gc0 = Gc, mono0 = Mono, alloc0 = Alloc;
            var textures = new List<Texture2D>();

            for (int i = 0; i < 4; i++)
            {
                var texture = new Texture2D(1024, 1024, TextureFormat.RGBA32, false);
                texture.Apply();
                textures.Add(texture);
            }

            AddRow("RGBA32 4x1024x1024", 4, 0, Gc - gc0, Mono - mono0, Alloc - alloc0, "без сжатия");
            foreach (Texture2D texture in textures)
                Destroy(texture);
            textures.Clear();
            Resources.UnloadUnusedAssets();
            GC.Collect();
            yield return null;

            gc0 = Gc; mono0 = Mono; alloc0 = Alloc;
            for (int i = 0; i < 4; i++)
            {
                var texture = new Texture2D(1024, 1024, TextureFormat.RGB565, false);
                texture.Apply();
                textures.Add(texture);
            }

            AddRow("RGB565 4x1024x1024", 4, 0, Gc - gc0, Mono - mono0, Alloc - alloc0, "16 бит вместо 32");
            foreach (Texture2D texture in textures)
                Destroy(texture);
            textures.Clear();
            Resources.UnloadUnusedAssets();
            GC.Collect();
            yield return null;

            gc0 = Gc; mono0 = Mono; alloc0 = Alloc;
            for (int i = 0; i < 4; i++)
            {
                var texture = new Texture2D(1024, 1024, TextureFormat.RGBA32, true);
                texture.Apply();
                textures.Add(texture);
            }

            AddRow("RGBA32 + мипмапы", 4, 0, Gc - gc0, Mono - mono0, Alloc - alloc0, "мипмапы +33%");
            foreach (Texture2D texture in textures)
                Destroy(texture);
            textures.Clear();
            Resources.UnloadUnusedAssets();
            GC.Collect();
            yield return null;
        }

        void AddRow(string test, int count, double ms, long gcKb, long monoKb, long allocKb, string note)
        {
            _rows.Add(new Row
            {
                Test = test,
                Count = count,
                Ms = ms,
                GcKb = gcKb,
                MonoKb = monoKb,
                AllocKb = allocKb,
                Note = note
            });

            UnityEngine.Debug.Log(string.Format(CultureInfo.InvariantCulture,
                "[Lab5] {0} ({1}): {2:F2} мс, GC {3} КБ, Mono {4} КБ, Alloc {5} КБ — {6}",
                test, count, ms, gcKb, monoKb, allocKb, note));
        }

        void WriteCsv()
        {
            var csv = new StringBuilder();
            csv.AppendLine("test;count;ms;gc_kb;mono_kb;alloc_kb;note");

            foreach (Row row in _rows)
            {
                csv.AppendLine(string.Format(CultureInfo.InvariantCulture,
                    "{0};{1};{2:F2};{3};{4};{5};{6}",
                    row.Test, row.Count, row.Ms, row.GcKb, row.MonoKb, row.AllocKb, row.Note));
            }

            File.WriteAllText(Path.Combine(_dir, "results_lab5.csv"), csv.ToString(), new UTF8Encoding(true));
        }

        IEnumerator DemoAndCapture()
        {
            var pool = new SimplePool(_prefab, _root, 300);
            Vector3 center = Camera.main != null
                ? Camera.main.transform.position + Camera.main.transform.forward * 18f
                : _center;

            var random = new System.Random(5555);
            for (int i = 0; i < 300; i++)
            {
                Vector3 position = center + new Vector3(
                    (float)(random.NextDouble() * 16.0 - 8.0),
                    (float)(random.NextDouble() * 10.0 - 5.0),
                    (float)(random.NextDouble() * 16.0 - 8.0));
                pool.Get(position);
            }

            if (Camera.main != null)
                Camera.main.transform.LookAt(center);

            yield return new WaitForSeconds(2f);
            ScreenCapture.CaptureScreenshot(Path.Combine(_dir, "pool_01.png"));
            yield return new WaitForSeconds(2f);
            ScreenCapture.CaptureScreenshot(Path.Combine(_dir, "pool_02.png"));
            yield return new WaitForSeconds(1f);
            Application.Quit();
        }

        string OutputDir()
        {
            string[] args = Environment.GetCommandLineArgs();
            for (int i = 0; i < args.Length - 1; i++)
                if (args[i] == "-lab5out")
                    return args[i + 1];

            return Path.Combine(Directory.GetCurrentDirectory(), "Docs", "lab5", "captures");
        }
    }
}
