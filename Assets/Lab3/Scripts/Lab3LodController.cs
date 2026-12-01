using System.Collections.Generic;
using UnityEngine;
using Voxels;

namespace Lab3
{
    /// <summary>
    /// Переключает LOD чанков воксельного мира по расстоянию до камеры.
    /// Дальние чанки получают упрощённый меш (stride 2 или 4) и теряют коллайдер.
    /// </summary>
    public sealed class Lab3LodController : MonoBehaviour
    {
        public static bool Enabled = true;
        public static int LodDistance = 1;
        public static int FarDistance = 3;

        VoxelEngine _engine;
        Transform _target;
        float _nextUpdate;

        void Awake()
        {
            _engine = FindAnyObjectByType<VoxelEngine>();
            _target = Camera.main != null ? Camera.main.transform : null;

            if (_engine != null && _engine.CurrentWorld == null)
                Invoke(nameof(Retry), 1f);
        }

        void Retry()
        {
            if (_engine == null)
                _engine = FindAnyObjectByType<VoxelEngine>();
        }

        void Update()
        {
            if (Time.unscaledTime < _nextUpdate)
                return;

            _nextUpdate = Time.unscaledTime + 0.25f;

            if (_engine == null)
                _engine = FindAnyObjectByType<VoxelEngine>();
            if (_engine == null || _engine.CurrentWorld == null)
                return;

            Vector3 target = _target != null ? _target.position : transform.position;
            World world = _engine.CurrentWorld;

            foreach (KeyValuePair<ChunkId, Chunk> pair in world.Chunks)
            {
                Chunk chunk = pair.Value;
                if (chunk == null)
                    continue;

                Vector3 position = chunk.transform.position;
                float dx = position.x + VoxelConstants.ChunkSize * 0.5f - target.x;
                float dz = position.z + VoxelConstants.ChunkSize * 0.5f - target.z;
                float distance = Mathf.Sqrt(dx * dx + dz * dz) / VoxelConstants.ChunkSize;

                int stride = 1;
                if (Enabled)
                {
                    if (distance > LodDistance)
                        stride = 2;
                    if (distance > FarDistance)
                        stride = 4;
                }

                chunk.ApplyLod(world, stride);
            }
        }
    }
}
