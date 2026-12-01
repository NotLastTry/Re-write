using System.Collections.Generic;
using UnityEngine;

namespace Lab3
{
    /// <summary>Камера медленно облетает арену, чтобы LOD и occlusion работали в динамике.</summary>
    public sealed class Lab3CameraRig : MonoBehaviour
    {
        public Vector3 Center = new Vector3(0f, 3f, 0f);
        public float Radius = 26f;
        public float Height = 6f;
        public float Speed = 6f;

        float _angle;

        void Update()
        {
            _angle += Speed * Time.deltaTime;

            float rad = _angle * Mathf.Deg2Rad;
            transform.position = Center + new Vector3(Mathf.Sin(rad) * Radius, Height, Mathf.Cos(rad) * Radius);
            transform.LookAt(Center + Vector3.up * 1.5f);
        }
    }
}
