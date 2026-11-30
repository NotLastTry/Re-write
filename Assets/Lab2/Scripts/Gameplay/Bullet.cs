using UnityEngine;

namespace Lab2
{
    /// <summary>Пулька: летит вперёд, по времени жизни возвращается в пул.</summary>
    public sealed class Bullet : MonoBehaviour, IPoolable
    {
        public float Speed = 34f;
        public float Lifetime = 1.6f;

        float _age;

        public bool IsAlive { get; private set; }

        public void OnSpawned()
        {
            _age = 0f;
            IsAlive = true;
        }

        public void OnDespawned()
        {
            IsAlive = false;
        }

        void Update()
        {
            if (!IsAlive)
                return;

            transform.position += Vector3.forward * (Speed * Time.deltaTime);
            _age += Time.deltaTime;

            if (_age >= Lifetime)
                Lab2Bootstrap.Instance.ReleaseBullet(this);
        }
    }
}
