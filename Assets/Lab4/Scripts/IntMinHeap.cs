namespace Lab4
{
    /// <summary>
    /// Двоичная мин-куча с уменьшением ключа: используется и в A*, и в Dijkstra.
    /// Позиции узлов хранятся отдельным массивом, чтобы не искать узел в куче.
    /// </summary>
    public sealed class IntMinHeap
    {
        readonly int[] _nodes;
        readonly int[] _priority;
        readonly int[] _position;
        int _count;

        public IntMinHeap(int capacity, int nodeCount)
        {
            _nodes = new int[capacity];
            _priority = new int[capacity];
            _position = new int[nodeCount];

            for (int i = 0; i < nodeCount; i++)
                _position[i] = -1;
        }

        public bool IsEmpty => _count == 0;

        public void Clear()
        {
            for (int i = 0; i < _count; i++)
                _position[_nodes[i]] = -1;

            _count = 0;
        }

        public void PushOrUpdate(int node, int priority)
        {
            int position = _position[node];

            if (position >= 0)
            {
                _priority[position] = priority;
                SiftUp(position);
                return;
            }

            position = _count++;
            _nodes[position] = node;
            _priority[position] = priority;
            _position[node] = position;
            SiftUp(position);
        }

        public int Pop()
        {
            int result = _nodes[0];
            _position[result] = -1;
            _count--;

            if (_count > 0)
            {
                _nodes[0] = _nodes[_count];
                _priority[0] = _priority[_count];
                _position[_nodes[0]] = 0;
                SiftDown(0);
            }

            return result;
        }

        void SiftUp(int position)
        {
            int node = _nodes[position];
            int priority = _priority[position];

            while (position > 0)
            {
                int parent = (position - 1) >> 1;
                if (_priority[parent] <= priority)
                    break;

                _nodes[position] = _nodes[parent];
                _priority[position] = _priority[parent];
                _position[_nodes[position]] = position;
                position = parent;
            }

            _nodes[position] = node;
            _priority[position] = priority;
            _position[node] = position;
        }

        void SiftDown(int position)
        {
            int node = _nodes[position];
            int priority = _priority[position];
            int count = _count;

            while (true)
            {
                int left = position * 2 + 1;
                if (left >= count)
                    break;

                int right = left + 1;
                int child = right < count && _priority[right] < _priority[left] ? right : left;

                if (_priority[child] >= priority)
                    break;

                _nodes[position] = _nodes[child];
                _priority[position] = _priority[child];
                _position[_nodes[position]] = position;
                position = child;
            }

            _nodes[position] = node;
            _priority[position] = priority;
            _position[node] = position;
        }
    }
}
