using System.Diagnostics;
using UnityEngine;

namespace Lab2
{
    /// <summary>
    /// Кэш результатов тяжёлых вычислений: поле шума с четырьмя октавами
    /// считается один раз, а затем только сэмплируется.
    /// Без кэша те же вычисления выполнялись бы в каждом кадре.
    /// </summary>
    public sealed class ComputeCache
    {
        public const int Size = 128;

        readonly float[] _field = new float[Size * Size];
        bool _built;

        public int Builds { get; private set; }
        public int Samples { get; private set; }

        /// <summary>Сколько заняла сборка поля (один раз).</summary>
        public double BuildMs { get; private set; }

        /// <summary>Сколько заняли бы те же вычисления без кэша (для сравнения).</summary>
        public double UncachedMs { get; private set; }

        public float Sample(float x, float z)
        {
            Samples++;
            if (!_built)
                Build();

            int ix = Mathf.Abs(Mathf.FloorToInt(x)) % Size;
            int iz = Mathf.Abs(Mathf.FloorToInt(z)) % Size;
            return _field[iz * Size + ix];
        }

        void Build()
        {
            var watch = Stopwatch.StartNew();

            for (int z = 0; z < Size; z++)
            {
                for (int x = 0; x < Size; x++)
                {
                    float value = 0f;
                    float amplitude = 1f;
                    float frequency = 1f;

                    for (int octave = 0; octave < 4; octave++)
                    {
                        value += Mathf.PerlinNoise(x * 0.05f * frequency, z * 0.05f * frequency) * amplitude;
                        amplitude *= 0.5f;
                        frequency *= 2f;
                    }

                    _field[z * Size + x] = value;
                }
            }

            watch.Stop();
            BuildMs = watch.Elapsed.TotalMilliseconds;
            UncachedMs = MeasureUncached(Size * Size);
            _built = true;
            Builds++;
        }

        /// <summary>Эталон без кэша: пересчёт поля «в лоб» для сравнения стоимости.</summary>
        public static double MeasureUncached(int count)
        {
            var watch = Stopwatch.StartNew();
            float sum = 0f;

            for (int i = 0; i < count; i++)
            {
                float value = 0f;
                float amplitude = 1f;
                float frequency = 1f;

                for (int octave = 0; octave < 4; octave++)
                {
                    value += Mathf.PerlinNoise(i * 0.05f * frequency, (i % Size) * 0.05f * frequency) * amplitude;
                    amplitude *= 0.5f;
                    frequency *= 2f;
                }

                sum += value;
            }

            watch.Stop();
            return watch.Elapsed.TotalMilliseconds;
        }
    }
}
