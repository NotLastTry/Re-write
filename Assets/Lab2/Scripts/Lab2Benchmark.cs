using System.Diagnostics;
using UnityEngine;

namespace Lab2
{
    /// <summary>
    /// Небольшой замер «до/после» для отчёта: стоимость создания объектов через
    /// Instantiate/Destroy и через пул, а также выигрыш от кэша тяжёлого вычисления.
    /// </summary>
    public sealed class Lab2Benchmark : MonoBehaviour
    {
        public static string LastReport { get; private set; }

        public static void Run(Bullet prefab, int iterations)
        {
            if (prefab == null)
                return;

            var watch = Stopwatch.StartNew();
            for (int i = 0; i < iterations; i++)
            {
                Bullet instance = Object.Instantiate(prefab, Vector3.zero, Quaternion.identity);
                Object.DestroyImmediate(instance.gameObject);
            }
            watch.Stop();
            double instantiateMs = watch.Elapsed.TotalMilliseconds;

            var pool = new ObjectPool<Bullet>(prefab, null, iterations);
            watch.Restart();
            for (int i = 0; i < iterations; i++)
            {
                Bullet item = pool.Get(Vector3.zero, Quaternion.identity);
                pool.Release(item);
            }
            watch.Stop();
            double poolMs = watch.Elapsed.TotalMilliseconds;

            var cache = new ComputeCache();
            cache.Sample(0f, 0f);

            const int samples = 100000;
            watch.Restart();
            float sum = 0f;
            for (int i = 0; i < samples; i++)
                sum += cache.Sample(i % ComputeCache.Size, (i * 7) % ComputeCache.Size);
            watch.Stop();
            double cachedMs = watch.Elapsed.TotalMilliseconds;
            double uncachedMs = ComputeCache.MeasureUncached(samples);

            LastReport = string.Format(
                "Создание {0} объектов: Instantiate/Destroy {1:F1} мс, пул {2:F1} мс (в {3:F1} раза быстрее); " +
                "{4} сэмплов поля шума: кэш {5:F1} мс, без кэша {6:F1} мс (в {7:F1} раза быстрее)",
                iterations, instantiateMs, poolMs, instantiateMs / poolMs,
                samples, cachedMs, uncachedMs, uncachedMs / cachedMs);

            UnityEngine.Debug.Log("[Lab2Benchmark] " + LastReport);
        }
    }
}
