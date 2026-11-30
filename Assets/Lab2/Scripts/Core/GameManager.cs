using System;
using UnityEngine;

namespace Lab2
{
    /// <summary>
    /// Singleton: единая точка состояния игры (счёт, жизни, конец игры).
    /// Одновременно это источник событий — подписчики (HUD, спавнер) не ищут друг друга.
    /// </summary>
    public sealed class GameManager : MonoBehaviour
    {
        public static GameManager Instance { get; private set; }

        public event Action<int> ScoreChanged;
        public event Action<int> LivesChanged;
        public event Action GameOver;
        public event Action Restarted;

        public int Score { get; private set; }
        public int Lives { get; private set; }
        public bool IsGameOver { get; private set; }
        public int TargetsSpawned { get; private set; }

        const int StartLives = 3;

        void Awake()
        {
            if (Instance != null && Instance != this)
            {
                Destroy(gameObject);
                return;
            }

            Instance = this;
            Lives = StartLives;
        }

        public void AddScore(int amount)
        {
            if (IsGameOver)
                return;

            Score += amount;
            ScoreChanged?.Invoke(Score);
        }

        public void LoseLife()
        {
            if (IsGameOver)
                return;

            Lives--;
            LivesChanged?.Invoke(Lives);

            if (Lives <= 0)
            {
                IsGameOver = true;
                GameOver?.Invoke();
            }
        }

        public void RegisterTarget()
        {
            TargetsSpawned++;
        }

        public void Restart()
        {
            Score = 0;
            Lives = StartLives;
            IsGameOver = false;
            ScoreChanged?.Invoke(Score);
            LivesChanged?.Invoke(Lives);
            Restarted?.Invoke();
        }
    }
}
