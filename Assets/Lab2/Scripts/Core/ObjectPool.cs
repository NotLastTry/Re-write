using System.Collections.Generic;
using UnityEngine;

namespace Lab2
{
    /// <summary>Объект, который умеет сбрасывать своё состояние при выдаче из пула и возврате.</summary>
    public interface IPoolable
    {
        void OnSpawned();
        void OnDespawned();
    }

    /// <summary>
    /// Object Pool: объекты создаются один раз и переиспользуются.
    /// В горячем цикле (выстрелы, цели, эффекты) нет Instantiate/Destroy и мусора для GC.
    /// </summary>
    public sealed class ObjectPool<T> where T : Component
    {
        readonly T _prefab;
        readonly Transform _root;
        readonly Stack<T> _free = new Stack<T>();
        readonly List<T> _active = new List<T>();

        public int Created { get; private set; }
        public int ActiveCount => _active.Count;
        public int FreeCount => _free.Count;
        public IReadOnlyList<T> Active => _active;

        public ObjectPool(T prefab, Transform root, int prewarm = 0)
        {
            _prefab = prefab;
            _root = root;
            Prewarm(prewarm);
        }

        public void Prewarm(int count)
        {
            for (int i = 0; i < count; i++)
            {
                T item = Create();
                item.gameObject.SetActive(false);
                _free.Push(item);
            }
        }

        T Create()
        {
            T item = Object.Instantiate(_prefab, _root);
            Created++;
            return item;
        }

        public T Get(Vector3 position, Quaternion rotation)
        {
            T item = _free.Count > 0 ? _free.Pop() : Create();
            item.transform.SetPositionAndRotation(position, rotation);
            item.gameObject.SetActive(true);
            _active.Add(item);

            IPoolable poolable = item as IPoolable;
            if (poolable != null)
                poolable.OnSpawned();

            return item;
        }

        public void Release(T item)
        {
            if (item == null || !_active.Remove(item))
                return;

            IPoolable poolable = item as IPoolable;
            if (poolable != null)
                poolable.OnDespawned();

            item.gameObject.SetActive(false);
            _free.Push(item);
        }

        public void ReleaseAll()
        {
            for (int i = _active.Count - 1; i >= 0; i--)
                Release(_active[i]);
        }
    }
}
