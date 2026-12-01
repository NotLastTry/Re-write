using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Text;
using UnityEngine;
using UnityEngine.UI;

namespace Lab4
{
    /// <summary>
    /// Прототип-лабиринт: сетка с препятствиями, агент ищет путь к цели.
    /// В режиме -lab4test сначала прогоняются замеры (Dijkstra, A*, кэш, flow field),
    /// затем демонстрация с анимацией агента и скриншотами.
    /// </summary>
    public sealed class Lab4Bootstrap : MonoBehaviour
    {
        const int DemoSize = 101;
        const int TextureSize = 256;

        Texture2D _texture;
        Color32[] _pixels;
        GridMap _map;
        List<int> _path;
        Pathfinder _pathfinder;
        int _agent;
        int _goal;
        int _pathIndex;
        float _moveTimer;
        string _outDir;

        void Awake()
        {
            Application.runInBackground = true;
            QualitySettings.vSyncCount = 0;
        }

        IEnumerator Start()
        {
            BuildCamera();
            BuildUI();

            bool test = Array.IndexOf(Environment.GetCommandLineArgs(), "-lab4test") >= 0;
            _outDir = OutputDir();
            Directory.CreateDirectory(_outDir);

            if (test)
                yield return RunTests();

            BuildDemo();

            if (test)
                StartCoroutine(Capture());
        }

        void BuildCamera()
        {
            var cameraObject = new GameObject("Main Camera");
            cameraObject.tag = "MainCamera";
            var camera = cameraObject.AddComponent<Camera>();
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = new Color(0.02f, 0.02f, 0.03f);
            camera.cullingMask = 0;
        }

        void BuildUI()
        {
            var canvasObject = new GameObject("Canvas");
            var canvas = canvasObject.AddComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;

            var scaler = canvasObject.AddComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution = new Vector2(1600f, 900f);
            canvasObject.AddComponent<GraphicRaycaster>();

            var imageObject = new GameObject("Maze", typeof(RectTransform));
            imageObject.transform.SetParent(canvasObject.transform, false);

            var rect = imageObject.GetComponent<RectTransform>();
            rect.anchorMin = new Vector2(0.5f, 0.5f);
            rect.anchorMax = new Vector2(0.5f, 0.5f);
            rect.pivot = new Vector2(0.5f, 0.5f);
            rect.sizeDelta = new Vector2(820f, 820f);

            _texture = new Texture2D(TextureSize, TextureSize, TextureFormat.RGBA32, false)
            {
                filterMode = FilterMode.Point
            };
            _pixels = new Color32[TextureSize * TextureSize];

            var image = imageObject.AddComponent<RawImage>();
            image.texture = _texture;
        }

        void BuildDemo()
        {
            _map = GridMap.Generate(DemoSize, DemoSize, 0.26f, new System.Random(4242));
            _pathfinder = new Pathfinder(_map);
            _path = new List<int>();

            _agent = _map.RandomFree(new System.Random(7));
            _goal = _map.RandomFree(new System.Random(99));
            _pathfinder.Find(_agent, _goal, true, _path);
            _pathIndex = 0;

            Draw();
        }

        void Update()
        {
            if (_map == null || _path == null || _path.Count == 0)
                return;

            _moveTimer += Time.deltaTime;
            if (_moveTimer < 0.03f)
                return;

            _moveTimer = 0f;

            if (_pathIndex < _path.Count - 1)
                _pathIndex++;
            else
            {
                _agent = _goal;
                _goal = PickNewGoal();
                _pathfinder.Find(_agent, _goal, true, _path);
                _pathIndex = 0;
            }

            Draw();
        }

        int PickNewGoal()
        {
            var random = new System.Random(_goal * 31 + _agent);
            return _map.RandomFree(random);
        }

        void Draw()
        {
            int width = _map.Width;
            int height = _map.Height;

            for (int y = 0; y < TextureSize; y++)
            {
                for (int x = 0; x < TextureSize; x++)
                {
                    int mx = x * width / TextureSize;
                    int my = y * height / TextureSize;
                    Color32 color = _map.Blocked[my * width + mx]
                        ? new Color32(96, 102, 118, 255)
                        : new Color32(16, 18, 22, 255);
                    _pixels[y * TextureSize + x] = color;
                }
            }

            if (_path != null && _path.Count > 0)
            {
                for (int i = 0; i < _path.Count; i++)
                {
                    int node = _path[i];
                    int mx = node % width;
                    int my = node / width;
                    int px = mx * TextureSize / width;
                    int py = my * TextureSize / height;
                    Paint(px, py, new Color32(255, 186, 70, 255));
                }
            }

            PaintNode(_agent, new Color32(80, 220, 120, 255));
            PaintNode(_goal, new Color32(230, 80, 80, 255));

            if (_path != null && _pathIndex < _path.Count)
                PaintNode(_path[_pathIndex], new Color32(255, 245, 140, 255));

            _texture.SetPixels32(_pixels);
            _texture.Apply(false);
        }

        void PaintNode(int node, Color32 color)
        {
            int mx = node % _map.Width;
            int my = node / _map.Width;
            int px = mx * TextureSize / _map.Width;
            int py = my * TextureSize / _map.Height;

            int radius = Mathf.Max(1, TextureSize / _map.Width);
            for (int y = -radius; y <= radius; y++)
            {
                for (int x = -radius; x <= radius; x++)
                {
                    int tx = px + x;
                    int ty = py + y;
                    if (tx >= 0 && ty >= 0 && tx < TextureSize && ty < TextureSize)
                        _pixels[ty * TextureSize + tx] = color;
                }
            }
        }

        void Paint(int px, int py, Color32 color)
        {
            if (px >= 0 && py >= 0 && px < TextureSize && py < TextureSize)
                _pixels[py * TextureSize + px] = color;
        }

        IEnumerator Capture()
        {
            yield return new WaitForSeconds(3f);
            ScreenCapture.CaptureScreenshot(Path.Combine(_outDir, "maze_01.png"));
            yield return new WaitForSeconds(2f);
            ScreenCapture.CaptureScreenshot(Path.Combine(_outDir, "maze_02.png"));
            yield return new WaitForSeconds(2f);
            ScreenCapture.CaptureScreenshot(Path.Combine(_outDir, "maze_03.png"));
            yield return new WaitForSeconds(0.5f);
            Application.Quit();
        }

        // ------------------------------------------------------------------ замеры
        struct Row
        {
            public int Size;
            public string Algorithm;
            public int Queries;
            public double TotalMs;
            public double Nodes;
            public double PathLength;
            public long AllocKb;
        }

        IEnumerator RunTests()
        {
            int[] sizes = { 50, 100, 200, 400 };
            const int queries = 50;
            var rows = new List<Row>();
            var random = new System.Random(12345);

            foreach (int size in sizes)
            {
                var map = GridMap.Generate(size, size, 0.25f, random);
                // Пары берём из одной связной компоненты, иначе часть запросов
                // на большой карте просто не имеет пути и портит средние.
                var reachableField = new FlowField(map);
                reachableField.Build(map.RandomFree(random));

                var reachable = new List<int>();
                for (int i = 0; i < map.Blocked.Length; i++)
                {
                    if (!map.Blocked[i] && reachableField.DistanceTo(i) >= 0)
                        reachable.Add(i);
                }

                var starts = new int[queries];
                var goals = new int[queries];

                for (int i = 0; i < queries; i++)
                {
                    starts[i] = reachable[random.Next(reachable.Count)];
                    goals[i] = reachable[random.Next(reachable.Count)];
                }

                var pathfinder = new Pathfinder(map);
                var path = new List<int>();

                rows.Add(Measure(size, "Dijkstra", queries, () =>
                {
                    for (int i = 0; i < queries; i++)
                        pathfinder.Find(starts[i], goals[i], false, path);
                }, pathfinder, path));

                rows.Add(Measure(size, "A*", queries, () =>
                {
                    for (int i = 0; i < queries; i++)
                        pathfinder.Find(starts[i], goals[i], true, path);
                }, pathfinder, path));

                var cache = new PathCache();
                for (int i = 0; i < queries; i++)
                {
                    if (!cache.TryGet(starts[i], goals[i], path))
                    {
                        pathfinder.Find(starts[i], goals[i], true, path);
                        cache.Add(starts[i], goals[i], path);
                    }
                }

                rows.Add(Measure(size, "A* + cache", queries, () =>
                {
                    for (int i = 0; i < queries; i++)
                        cache.TryGet(starts[i], goals[i], path);
                }, pathfinder, path));

                var field = new FlowField(map);
                int goal = goals[0];
                var fieldRows = Measure(size, "Flow field (100 agents)", 100, () =>
                {
                    field.Build(goal);
                    for (int i = 0; i < 100; i++)
                        field.Step(starts[i % queries]);
                }, pathfinder, path, 0);
                rows.Add(fieldRows);

                yield return null;
            }

            WriteCsv(rows);
        }

        Row Measure(int size, string algorithm, int queries, Action action, Pathfinder pathfinder, List<int> path, int nodesOverride = -1)
        {
            long before = GC.GetTotalMemory(true);
            var watch = Stopwatch.StartNew();
            action();
            watch.Stop();
            long after = GC.GetTotalMemory(true);

            var row = new Row
            {
                Size = size,
                Algorithm = algorithm,
                Queries = queries,
                TotalMs = watch.Elapsed.TotalMilliseconds,
                Nodes = nodesOverride >= 0 ? nodesOverride : pathfinder.LastExpanded,
                PathLength = path.Count,
                AllocKb = Math.Max(0, (after - before) / 1024)
            };

            UnityEngine.Debug.Log(string.Format(CultureInfo.InvariantCulture,
                "[Lab4] {0}x{0} {1}: {2:F2} мс на {3} запросов ({4:F3} мс/запрос), узлов {5}, память {6} КБ",
                row.Size, row.Algorithm, row.TotalMs, row.Queries, row.TotalMs / row.Queries, row.Nodes, row.AllocKb));

            return row;
        }

        void WriteCsv(List<Row> rows)
        {
            var csv = new StringBuilder();
            csv.AppendLine("size;algorithm;queries;total_ms;ms_per_query;avg_nodes;avg_path;alloc_kb");

            foreach (Row row in rows)
            {
                csv.AppendLine(string.Format(CultureInfo.InvariantCulture,
                    "{0};{1};{2};{3:F2};{4:F3};{5:F1};{6:F1};{7}",
                    row.Size, row.Algorithm, row.Queries, row.TotalMs, row.TotalMs / row.Queries, row.Nodes,
                    row.PathLength, row.AllocKb));
            }

            File.WriteAllText(Path.Combine(_outDir, "results_lab4.csv"), csv.ToString(), new UTF8Encoding(true));
        }

        string OutputDir()
        {
            string[] args = Environment.GetCommandLineArgs();
            for (int i = 0; i < args.Length - 1; i++)
                if (args[i] == "-lab4out")
                    return args[i + 1];

            return Path.Combine(Directory.GetCurrentDirectory(), "Docs", "lab4", "captures");
        }
    }
}
