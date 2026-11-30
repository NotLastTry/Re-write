using UnityEngine;

namespace Lab2
{
    /// <summary>Эффект попадания: грузится лениво при первом попадании и живёт в пуле.</summary>
    public sealed class HitEffect : MonoBehaviour, IPoolable
    {
        public float Duration = 0.35f;

        float _age;

        public void OnSpawned()
        {
            _age = 0f;
            transform.localScale = Vector3.one * 0.4f;
        }

        public void OnDespawned()
        {
        }

        void Update()
        {
            _age += Time.deltaTime;
            float progress = Mathf.Clamp01(_age / Duration);
            transform.localScale = Vector3.one * Mathf.Lerp(0.4f, 2.4f, progress);

            if (progress >= 1f)
                Lab2Bootstrap.Instance.ReleaseEffect(this);
        }
    }
}
