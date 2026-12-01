using System.Collections.Generic;
using UnityEngine;

namespace Lab5
{
    /// <summary>
    /// Простой пул объектов: предварительный прогрев, выдача/возврат, автоматическое
    /// расширение при нехватке свободных экземпляров.
    /// </summary>
    public sealed class SimplePool
    {
        readonly GameObject _prefab;
        readonly Transform _root;
        readonly Stack<GameObject> _free = new Stack<GameObject>();

        public int Created { get; private set; }
        public int Active { get; private set; }

        public SimplePool(GameObject prefab, Transform root, int prewarm)
        {
            _prefab = prefab;
            _root = root;
            Prewarm(prewarm);
        }

        public void Prewarm(int count)
        {
            for (int i = 0; i < count; i++)
            {
                GameObject item = Object.Instantiate(_prefab, _root);
                item.SetActive(false);
                _free.Push(item);
                Created++;
            }
        }

        public GameObject Get(Vector3 position)
        {
            GameObject item = _free.Count > 0 ? _free.Pop() : Create();
            item.transform.position = position;
            item.SetActive(true);
            Active++;
            return item;
        }

        public void Release(GameObject item)
        {
            if (item == null)
                return;

            item.SetActive(false);
            _free.Push(item);
            Active--;
        }

        GameObject Create()
        {
            GameObject item = Object.Instantiate(_prefab, _root);
            Created++;
            return item;
        }
    }
}
