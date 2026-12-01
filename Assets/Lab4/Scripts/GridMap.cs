using UnityEngine;

namespace Lab4
{
    /// <summary>Сетчатая карта: 1 — препятствие, 0 — проходимая клетка.</summary>
    public sealed class GridMap
    {
        public readonly int Width;
        public readonly int Height;
        public readonly bool[] Blocked;

        public GridMap(int width, int height)
        {
            Width = width;
            Height = height;
            Blocked = new bool[width * height];
        }

        public int Index(int x, int y) => y * Width + x;

        public bool InBounds(int x, int y) => x >= 0 && y >= 0 && x < Width && y < Height;

        public bool IsBlocked(int x, int y) => !InBounds(x, y) || Blocked[y * Width + x];

        public static GridMap Generate(int width, int height, float density, System.Random random)
        {
            var map = new GridMap(width, height);

            for (int y = 0; y < height; y++)
            {
                for (int x = 0; x < width; x++)
                {
                    bool border = x == 0 || y == 0 || x == width - 1 || y == height - 1;
                    map.Blocked[y * width + x] = border || random.NextDouble() < density;
                }
            }

            return map;
        }

        public int RandomFree(System.Random random)
        {
            for (int attempt = 0; attempt < 10000; attempt++)
            {
                int index = random.Next(Blocked.Length);
                if (!Blocked[index])
                    return index;
            }

            return 0;
        }
    }
}
