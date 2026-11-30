using UnityEngine;
using UnityEngine.InputSystem;

namespace Lab2
{
    /// <summary>Игрок: движение по арене и стрельба через пул пуль.</summary>
    public sealed class PlayerControllerLab2 : MonoBehaviour
    {
        public float Speed = 9f;
        public float FireCooldown = 0.12f;

        static readonly Vector3 Min = new Vector3(-10f, 0.8f, -11f);
        static readonly Vector3 Max = new Vector3(10f, 0.8f, -3f);

        float _nextShot;

        void Update()
        {
            Keyboard keyboard = Keyboard.current;
            if (keyboard == null)
                return;

            Vector3 move = Vector3.zero;
            if (keyboard.aKey.isPressed) move.x -= 1f;
            if (keyboard.dKey.isPressed) move.x += 1f;
            if (keyboard.sKey.isPressed) move.z -= 1f;
            if (keyboard.wKey.isPressed) move.z += 1f;

            Vector3 position = transform.position + move.normalized * (Speed * Time.deltaTime);
            position.x = Mathf.Clamp(position.x, Min.x, Max.x);
            position.z = Mathf.Clamp(position.z, Min.z, Max.z);
            position.y = Min.y;
            transform.position = position;

            Mouse mouse = Mouse.current;
            bool shoot = keyboard.spaceKey.isPressed || (mouse != null && mouse.leftButton.isPressed);

            if (shoot && Time.time >= _nextShot)
            {
                _nextShot = Time.time + FireCooldown;
                Lab2Bootstrap.Instance.Fire(transform.position + Vector3.forward * 0.9f);
            }
        }
    }
}
