using UnityEngine;
using Voxels;

namespace Lab4
{
    /// <summary>
    /// Навигационная сетка, построенная по реальному воксельному миру TestScene:
    /// клетка проходима, если на поверхности твёрдый блок, над ним два блока воздуха
    /// и перепад высоты с соседями не больше одного блока.
    /// </summary>
    public sealed class VoxelNavGrid
    {
        public readonly GridMap Map;
        public readonly int[] Heights;
        public readonly int OriginX;
        public readonly int OriginZ;
        public readonly int Size;

        public VoxelNavGrid(World world, int originX, int originZ, int size)
        {
            Size = size;
            OriginX = originX;
            OriginZ = originZ;
            Map = new GridMap(size, size);
            Heights = new int[size * size];

            for (int z = 0; z < size; z++)
            {
                for (int x = 0; x < size; x++)
                {
                    int wx = originX + x;
                    int wz = originZ + z;
                    int height = world.GetSurfaceHeight(wx, wz);
                    Heights[z * size + x] = height;

                    ushort ground = world.GetBlock(wx, height, wz);
                    ushort above = world.GetBlock(wx, height + 1, wz);

                    bool blocked = ground == BlockType.Air
                                   || ground == BlockType.Water
                                   || above != BlockType.Air;

                    Map.Blocked[z * size + x] = blocked;
                }
            }

            // Крутые склоны делаем непроходимыми: перепад больше одного блока.
            for (int z = 0; z < size; z++)
            {
                for (int x = 0; x < size; x++)
                {
                    int index = z * size + x;
                    if (Map.Blocked[index])
                        continue;

                    int height = Heights[index];
                    if (Steep(x - 1, z, height) || Steep(x + 1, z, height) ||
                        Steep(x, z - 1, height) || Steep(x, z + 1, height))
                        Map.Blocked[index] = true;
                }
            }
        }

        bool Steep(int x, int z, int height)
        {
            if (x < 0 || z < 0 || x >= Size || z >= Size)
                return true;

            return Mathf.Abs(Heights[z * Size + x] - height) > 2;
        }

        public Vector3 WorldPosition(int node)
        {
            int x = node % Size;
            int z = node / Size;
            return new Vector3(OriginX + x + 0.5f, Heights[node] + 1f, OriginZ + z + 0.5f);
        }
    }
}
