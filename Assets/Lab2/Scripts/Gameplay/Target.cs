using UnityEngine;

namespace Lab2
{
    /// <summary>Цель: едет к игроку, при выходе за границу отнимает жизнь.</summary>
    public sealed class Target : MonoBehaviour, IPoolable
    {
        public float Speed = 3.2f;

        public void OnSpawned()
        {
        }

        public void OnDespawned()
        {
        }

        void Update()
        {
            transform.position += Vector3.back * (Speed * Time.deltaTime);
            transform.Rotate(0f, 40f * Time.deltaTime, 0f, Space.World);

            if (transform.position.z < -14f)
                Lab2Bootstrap.Instance.OnTargetReachedBase(this);
        }
    }
}
