using System.Collections.Generic;

namespace Lab4
{
    /// <summary>
    /// Поиск пути на сетке: Dijkstra (эвристика 0) и A* (манхэттенская эвристика).
    /// Массивы и куча переиспользуются между запросами — на запрос не выделяется память.
    /// </summary>
    public sealed class Pathfinder
    {
        static readonly int[] Dx = { 1, -1, 0, 0 };
        static readonly int[] Dy = { 0, 0, 1, -1 };

        readonly GridMap _map;
        readonly int[] _g;
        readonly int[] _parent;
        readonly int[] _stamp;
        readonly IntMinHeap _heap;
        int _currentStamp;

        public Pathfinder(GridMap map)
        {
            _map = map;
            int count = map.Blocked.Length;
            _g = new int[count];
            _parent = new int[count];
            _stamp = new int[count];
            _heap = new IntMinHeap(count, count);
        }

        /// <summary>Сколько узлов было раскрыто в последнем запросе.</summary>
        public int LastExpanded { get; private set; }

        public bool Find(int start, int goal, bool useHeuristic, List<int> path)
        {
            path.Clear();
            _currentStamp++;
            _heap.Clear();
            LastExpanded = 0;

            _g[start] = 0;
            _parent[start] = -1;
            _stamp[start] = _currentStamp;
            _heap.PushOrUpdate(start, useHeuristic ? Heuristic(start, goal) : 0);

            while (!_heap.IsEmpty)
            {
                int current = _heap.Pop();

                if (current == goal)
                {
                    Reconstruct(start, goal, path);
                    return true;
                }

                LastExpanded++;

                int cx = current % _map.Width;
                int cy = current / _map.Width;

                for (int direction = 0; direction < 4; direction++)
                {
                    int nx = cx + Dx[direction];
                    int ny = cy + Dy[direction];

                    if (_map.IsBlocked(nx, ny))
                        continue;

                    int next = ny * _map.Width + nx;

                    if (_stamp[next] == _currentStamp && _g[current] + 1 >= _g[next])
                        continue;

                    _stamp[next] = _currentStamp;
                    _g[next] = _g[current] + 1;
                    _parent[next] = current;

                    int priority = _g[next] + (useHeuristic ? Heuristic(next, goal) : 0);
                    _heap.PushOrUpdate(next, priority);
                }
            }

            return false;
        }

        void Reconstruct(int start, int goal, List<int> path)
        {
            int node = goal;

            while (node != start)
            {
                path.Add(node);
                node = _parent[node];
            }

            path.Add(start);
            path.Reverse();
        }

        int Heuristic(int node, int goal)
        {
            int x = node % _map.Width;
            int y = node / _map.Width;
            int gx = goal % _map.Width;
            int gy = goal / _map.Width;

            return System.Math.Abs(x - gx) + System.Math.Abs(y - gy);
        }
    }

    /// <summary>Кэш найденных путей по паре (старт, цель).</summary>
    public sealed class PathCache
    {
        readonly Dictionary<long, List<int>> _paths = new Dictionary<long, List<int>>();

        public int Hits { get; private set; }
        public int Count => _paths.Count;

        public bool TryGet(int start, int goal, List<int> path)
        {
            if (_paths.TryGetValue(Key(start, goal), out List<int> cached))
            {
                path.Clear();
                path.AddRange(cached);
                Hits++;
                return true;
            }

            return false;
        }

        public void Add(int start, int goal, List<int> path)
        {
            _paths[Key(start, goal)] = new List<int>(path);
        }

        static long Key(int start, int goal) => ((long)start << 32) | (uint)goal;
    }

    /// <summary>
    /// Flow field: один BFS от цели строит поле расстояний, и каждый агент делает
    /// один шаг по градиенту. Один просчёт на всех агентов вместо запроса на каждого.
    /// </summary>
    public sealed class FlowField
    {
        readonly GridMap _map;
        readonly int[] _distance;
        readonly Queue<int> _queue = new Queue<int>();

        public FlowField(GridMap map)
        {
            _map = map;
            _distance = new int[map.Blocked.Length];
        }

        public void Build(int goal)
        {
            for (int i = 0; i < _distance.Length; i++)
                _distance[i] = -1;

            _queue.Clear();
            _distance[goal] = 0;
            _queue.Enqueue(goal);

            while (_queue.Count > 0)
            {
                int current = _queue.Dequeue();
                int cx = current % _map.Width;
                int cy = current / _map.Width;

                for (int direction = 0; direction < 4; direction++)
                {
                    int nx = cx + (direction == 0 ? 1 : direction == 1 ? -1 : 0);
                    int ny = cy + (direction == 2 ? 1 : direction == 3 ? -1 : 0);

                    if (_map.IsBlocked(nx, ny))
                        continue;

                    int next = ny * _map.Width + nx;
                    if (_distance[next] >= 0)
                        continue;

                    _distance[next] = _distance[current] + 1;
                    _queue.Enqueue(next);
                }
            }
        }

        /// <summary>Шаг агента: сосед с меньшим расстоянием до цели.</summary>
        public int Step(int node)
        {
            int cx = node % _map.Width;
            int cy = node / _map.Width;
            int best = node;
            int bestDistance = _distance[node];

            for (int direction = 0; direction < 4; direction++)
            {
                int nx = cx + (direction == 0 ? 1 : direction == 1 ? -1 : 0);
                int ny = cy + (direction == 2 ? 1 : direction == 3 ? -1 : 0);

                if (_map.IsBlocked(nx, ny))
                    continue;

                int next = ny * _map.Width + nx;
                if (_distance[next] >= 0 && _distance[next] < bestDistance)
                {
                    best = next;
                    bestDistance = _distance[next];
                }
            }

            return best;
        }

        public int DistanceTo(int node) => _distance[node];
    }
}
