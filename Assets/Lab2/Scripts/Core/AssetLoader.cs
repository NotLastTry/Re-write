using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Lab2
{
    /// <summary>
    /// Асинхронная загрузка (Resources.LoadAsync) + кэш загруженных ассетов.
    /// Кэш убирает повторные обращения к диску, а lazy-загрузка позволяет
    /// грузить второстепенный ассет только при первом реальном использовании.
    /// </summary>
    public sealed class AssetLoader : MonoBehaviour
    {
        public static AssetLoader Instance { get; private set; }

        readonly Dictionary<string, UnityEngine.Object> _cache = new Dictionary<string, UnityEngine.Object>();

        public int Loads { get; private set; }
        public int CacheHits { get; private set; }
        public bool IsBusy { get; private set; }
        public float Progress { get; private set; }
        public float LastLoadMs { get; private set; }

        void Awake()
        {
            Instance = this;
        }

        /// <summary>Асинхронная загрузка: кадр не блокируется, прогресс доступен в Progress.</summary>
        public IEnumerator LoadAsync<T>(string path, Action<T> onLoaded) where T : UnityEngine.Object
        {
            if (_cache.TryGetValue(path, out UnityEngine.Object cached))
            {
                CacheHits++;
                onLoaded?.Invoke(cached as T);
                yield break;
            }

            IsBusy = true;
            Progress = 0f;

            var watch = System.Diagnostics.Stopwatch.StartNew();
            ResourceRequest request = Resources.LoadAsync<T>(path);
            while (!request.isDone)
            {
                Progress = request.progress;
                yield return null;
            }
            watch.Stop();
            LastLoadMs = (float)watch.Elapsed.TotalMilliseconds;

            T asset = request.asset as T;
            _cache[path] = asset;
            Loads++;
            IsBusy = false;
            Progress = 1f;

            onLoaded?.Invoke(asset);
        }

        /// <summary>Синхронная загрузка с кэшем — для случаев, когда ассет точно нужен сразу.</summary>
        public T Get<T>(string path) where T : UnityEngine.Object
        {
            if (_cache.TryGetValue(path, out UnityEngine.Object cached))
            {
                CacheHits++;
                return cached as T;
            }

            T asset = Resources.Load<T>(path);
            if (asset != null)
            {
                _cache[path] = asset;
                Loads++;
            }

            return asset;
        }

        /// <summary>Ленивая загрузка: первый вызов запускает корутину, повторные берут из кэша.</summary>
        public void GetLazy<T>(string path, Action<T> onLoaded) where T : UnityEngine.Object
        {
            if (_cache.TryGetValue(path, out UnityEngine.Object cached))
            {
                CacheHits++;
                onLoaded?.Invoke(cached as T);
                return;
            }

            StartCoroutine(LoadAsync(path, onLoaded));
        }
    }
}
