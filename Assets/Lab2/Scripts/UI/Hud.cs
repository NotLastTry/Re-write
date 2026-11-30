using UnityEngine;
using UnityEngine.UI;

namespace Lab2
{
    /// <summary>
    /// HUD подписывается на события GameManager (Observer), поэтому сама игра
    /// ничего не знает о UI и не ищет его по сцене.
    /// </summary>
    public sealed class Hud : MonoBehaviour
    {
        Text _score;
        Text _lives;
        Text _stats;

        public static Hud Create()
        {
            var canvasObject = new GameObject("HUD");
            var canvas = canvasObject.AddComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;

            var scaler = canvasObject.AddComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution = new Vector2(1600f, 900f);

            canvasObject.AddComponent<GraphicRaycaster>();

            var hud = canvasObject.AddComponent<Hud>();
            hud._score = CreateText(canvasObject.transform, 24f, 24f, 34);
            hud._lives = CreateText(canvasObject.transform, 24f, 68f, 28);
            hud._stats = CreateText(canvasObject.transform, 24f, 108f, 20);
            return hud;
        }

        static Text CreateText(Transform parent, float x, float y, int size)
        {
            var textObject = new GameObject("Text", typeof(RectTransform));
            textObject.transform.SetParent(parent, false);

            var rect = textObject.GetComponent<RectTransform>();
            rect.anchorMin = new Vector2(0f, 1f);
            rect.anchorMax = new Vector2(0f, 1f);
            rect.pivot = new Vector2(0f, 1f);
            rect.anchoredPosition = new Vector2(x, -y);
            rect.sizeDelta = new Vector2(900f, 40f);

            var text = textObject.AddComponent<Text>();
            text.font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
            text.fontSize = size;
            text.color = Color.white;
            text.alignment = TextAnchor.UpperLeft;
            text.horizontalOverflow = HorizontalWrapMode.Overflow;
            return text;
        }

        void Start()
        {
            GameManager game = GameManager.Instance;
            if (game == null)
                return;

            game.ScoreChanged += OnScore;
            game.LivesChanged += OnLives;
            game.GameOver += OnGameOver;

            OnScore(game.Score);
            OnLives(game.Lives);
        }

        void OnDestroy()
        {
            GameManager game = GameManager.Instance;
            if (game == null)
                return;

            game.ScoreChanged -= OnScore;
            game.LivesChanged -= OnLives;
            game.GameOver -= OnGameOver;
        }

        void OnScore(int score)
        {
            if (_score != null)
                _score.text = "Счёт: " + score;
        }

        void OnLives(int lives)
        {
            if (_lives != null)
                _lives.text = "Жизни: " + lives;
        }

        void OnGameOver()
        {
            if (_score != null)
                _score.text = "ИГРА ОКОНЧЕНА — нажмите R";
        }

        void Update()
        {
            Lab2Bootstrap bootstrap = Lab2Bootstrap.Instance;
            if (bootstrap == null || bootstrap.BulletPool == null || _stats == null)
                return;

            AssetLoader loader = AssetLoader.Instance;
            _stats.text = string.Format(
                "Пул пуль: {0} активных / {1} создано   Пул целей: {2} активных / {3} создано   Кэш ассетов: {4} попаданий / {5} загрузок",
                bootstrap.BulletPool.ActiveCount, bootstrap.BulletPool.Created,
                bootstrap.TargetPool.ActiveCount, bootstrap.TargetPool.Created,
                loader != null ? loader.CacheHits : 0,
                loader != null ? loader.Loads : 0);
        }
    }
}
