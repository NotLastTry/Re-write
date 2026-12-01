using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Text;
using UnityEngine;
using Voxels;

namespace Lab4
{
    /// <summary>
    /// Замеры ЛР №4 в реальной сцене TestScene: навигационная сетка строится по воксельному
    /// миру, на ней сравниваются Dijkstra, A*, кэш и flow field, затем агенты идут по
    /// найденным маршрутам. Запускается только с ключом -lab4test.
    /// </summary>
    public sealed class Lab4TestSceneHarness : MonoBehaviour
    {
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

        sealed class Agent
        {
            public GameObject Go;
            public LineRenderer Line;
            public List<int> Path;
            public int Index;
            public VoxelNavGrid Grid;
        }

        readonly List<Agent> _agents = new List<Agent>();
        readonly List<Row> _rows = new List<Row>();
        VoxelEngine _engine;
        string _dir;
        int _testCenterX;
        int _testCenterZ;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Create()
        {
            if (Array.IndexOf(Environment.GetCommandLineArgs(), "-lab4test") < 0)
                return;

            new GameObject("Lab4TestSceneHarness").AddComponent<Lab4TestSceneHarness>();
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

            yield return RunTests();
            BuildDemo();

            if (Array.IndexOf(Environment.GetCommandLineArgs(), "-lab4test") >= 0)
                StartCoroutine(Capture());
        }

        IEnumerator RunTests()
        {
            int[] sizes = { 64, 128, 192 };
            const int queries = 50;
            var random = new System.Random(12345);
            var world = _engine.CurrentWorld;

            Vector3 player = Camera.main != null ? Camera.main.transform.position : Vector3.zero;
            int centerX, centerZ;
            FindTestCenter(world, player, out centerX, out centerZ);
            _testCenterX = centerX;
            _testCenterZ = centerZ;
            UnityEngine.Debug.Log("[Lab4] центр замеров: " + centerX + ", " + centerZ);

            foreach (int size in sizes)
            {
                var nav = new VoxelNavGrid(world, centerX - size / 2, centerZ - size / 2, size);
                var reachableField = new FlowField(nav.Map);
                reachableField.Build(FirstFree(nav.Map));
                var reachable = new List<int>();

                for (int i = 0; i < nav.Map.Blocked.Length; i++)
                {
                    if (!nav.Map.Blocked[i] && reachableField.DistanceTo(i) >= 0)
                        reachable.Add(i);
                }

                if (reachable.Count < queries + 1)
                {
                    UnityEngine.Debug.LogWarning("[Lab4] слишком мало проходимых клеток: " + reachable.Count);
                    continue;
                }

                var starts = new int[queries];
                var goals = new int[queries];

                for (int i = 0; i < queries; i++)
                {
                    starts[i] = reachable[random.Next(reachable.Count)];
                    goals[i] = reachable[random.Next(reachable.Count)];
                }

                var pathfinder = new Pathfinder(nav.Map);
                var path = new List<int>();

                _rows.Add(Measure(size, "Dijkstra", queries, () =>
                {
                    for (int i = 0; i < queries; i++)
                        pathfinder.Find(starts[i], goals[i], false, path);
                }, pathfinder, path));

                _rows.Add(Measure(size, "A*", queries, () =>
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

                _rows.Add(Measure(size, "A* + cache", queries, () =>
                {
                    for (int i = 0; i < queries; i++)
                        cache.TryGet(starts[i], goals[i], path);
                }, pathfinder, path));

                var field = new FlowField(nav.Map);
                int goal = goals[0];
                _rows.Add(Measure(size, "Flow field (100 agents)", 100, () =>
                {
                    field.Build(goal);
                    for (int i = 0; i < 100; i++)
                        field.Step(starts[i % queries]);
                }, pathfinder, path, 0));

                yield return null;
            }

            WriteCsv();
        }

        /// <summary>Ищет ровный участок суши рядом с игроком: там сетка не распадается на мелкие острова.</summary>
        static void FindTestCenter(World world, Vector3 player, out int centerX, out int centerZ)
        {
            centerX = Mathf.FloorToInt(player.x);
            centerZ = Mathf.FloorToInt(player.z);

            int bestScore = int.MinValue;
            int baseX = Mathf.FloorToInt(player.x);
            int baseZ = Mathf.FloorToInt(player.z);

            for (int dz = -128; dz <= 128; dz += 16)
            {
                for (int dx = -128; dx <= 128; dx += 16)
                {
                    int x = baseX + dx;
                    int z = baseZ + dz;
                    int height = world.GetSurfaceHeight(x, z);
                    if (height <= VoxelConstants.SeaLevel)
                        continue;

                    int flat = 0;
                    for (int nz = -1; nz <= 1; nz++)
                    {
                        for (int nx = -1; nx <= 1; nx++)
                        {
                            if (nx == 0 && nz == 0)
                                continue;
                            if (Mathf.Abs(world.GetSurfaceHeight(x + nx, z + nz) - height) <= 2)
                                flat++;
                        }
                    }

                    int score = flat * 1000 - (Mathf.Abs(dx) + Mathf.Abs(dz));
                    if (score > bestScore)
                    {
                        bestScore = score;
                        centerX = x;
                        centerZ = z;
                    }
                }
            }
        }

        static int FirstFree(GridMap map)
        {
            for (int i = 0; i < map.Blocked.Length; i++)
                if (!map.Blocked[i])
                    return i;

            return 0;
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

        void WriteCsv()
        {
            var csv = new StringBuilder();
            csv.AppendLine("size;algorithm;queries;total_ms;ms_per_query;avg_nodes;avg_path;alloc_kb");

            foreach (Row row in _rows)
            {
                csv.AppendLine(string.Format(CultureInfo.InvariantCulture,
                    "{0};{1};{2};{3:F2};{4:F3};{5:F1};{6:F1};{7}",
                    row.Size, row.Algorithm, row.Queries, row.TotalMs, row.TotalMs / row.Queries, row.Nodes,
                    row.PathLength, row.AllocKb));
            }

            File.WriteAllText(Path.Combine(_dir, "results_lab4.csv"), csv.ToString(), new UTF8Encoding(true));
        }

        void BuildDemo()
        {
            var world = _engine.CurrentWorld;
            int centerX = _testCenterX;
            int centerZ = _testCenterZ;

            var player = FindAnyObjectByType<Voxels.PlayerController>();
            if (player != null)
            {
                player.transform.position = new Vector3(centerX, world.GetSurfaceHeight(centerX, centerZ) + 3f, centerZ);
                player.enabled = false;
            }

            var nav = new VoxelNavGrid(world, centerX - 48, centerZ - 48, 96);
            var random = new System.Random(777);

            for (int i = 0; i < 6; i++)
            {
                int start = RandomFree(nav.Map, random);
                int goal = RandomFree(nav.Map, random);

                var pathfinder = new Pathfinder(nav.Map);
                var path = new List<int>();
                if (!pathfinder.Find(start, goal, true, path) || path.Count == 0)
                    continue;

                var go = GameObject.CreatePrimitive(PrimitiveType.Capsule);
                go.name = "Lab4Agent_" + i;
                go.transform.localScale = Vector3.one * 0.7f;
                go.transform.position = nav.WorldPosition(path[0]);
                var renderer = go.GetComponent<Renderer>();
                var agentMaterial = new Material(Shader.Find("HDRP/Lit"));
                Color agentColor = Color.Lerp(Color.green, Color.cyan, i / 6f);
                if (agentMaterial.HasProperty("_BaseColor"))
                    agentMaterial.SetColor("_BaseColor", agentColor);
                if (agentMaterial.HasProperty("_Color"))
                    agentMaterial.SetColor("_Color", agentColor);
                renderer.sharedMaterial = agentMaterial;

                var line = go.AddComponent<LineRenderer>();
                line.useWorldSpace = true;
                line.startWidth = 0.18f;
                line.endWidth = 0.18f;
                line.positionCount = path.Count;

                for (int p = 0; p < path.Count; p++)
                    line.SetPosition(p, nav.WorldPosition(path[p]) + Vector3.up * 0.2f);

                var lineMaterial = new Material(Shader.Find("HDRP/Unlit"));
                if (lineMaterial.HasProperty("_UnlitColor"))
                    lineMaterial.SetColor("_UnlitColor", new Color(1f, 0.8f, 0.2f, 1f));
                line.material = lineMaterial;

                _agents.Add(new Agent
                {
                    Go = go,
                    Line = line,
                    Path = path,
                    Index = 0,
                    Grid = nav
                });
            }

            if (Camera.main != null)
            {
                int surface = world.GetSurfaceHeight(centerX, centerZ);
                Camera.main.transform.position = new Vector3(centerX, surface + 34f, centerZ - 34f);
                Camera.main.transform.LookAt(new Vector3(centerX, surface + 1f, centerZ));
            }
        }

        static int RandomFree(GridMap map, System.Random random)
        {
            for (int attempt = 0; attempt < 5000; attempt++)
            {
                int index = random.Next(map.Blocked.Length);
                if (!map.Blocked[index])
                    return index;
            }

            return FirstFree(map);
        }

        void Update()
        {
            if (_agents.Count == 0)
                return;

            foreach (Agent agent in _agents)
            {
                if (agent.Path == null || agent.Path.Count == 0 || agent.Go == null)
                    continue;

                Vector3 target = agent.Grid.WorldPosition(agent.Path[agent.Index]);
                Vector3 position = agent.Go.transform.position;
                Vector3 delta = target - position;
                delta.y = 0f;

                float step = 6f * Time.deltaTime;
                if (delta.magnitude <= step)
                {
                    agent.Go.transform.position = target;
                    agent.Index++;

                    if (agent.Index >= agent.Path.Count)
                    {
                        agent.Index = 0;
                        agent.Path.Reverse();
                    }
                }
                else
                {
                    agent.Go.transform.position = position + delta.normalized * step;
                }
            }
        }

        IEnumerator Capture()
        {
            yield return new WaitForSeconds(3f);
            ScreenCapture.CaptureScreenshot(Path.Combine(_dir, "agents_01.png"));
            yield return new WaitForSeconds(2f);
            ScreenCapture.CaptureScreenshot(Path.Combine(_dir, "agents_02.png"));
            yield return new WaitForSeconds(2f);
            ScreenCapture.CaptureScreenshot(Path.Combine(_dir, "agents_03.png"));
            yield return new WaitForSeconds(0.5f);
            Application.Quit();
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
