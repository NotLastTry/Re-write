using UnityEngine;
using UnityEngine.UI;

namespace Voxels
{
    /// <summary>
    /// Главное меню: Играть (открывает выбор мира), Настройки, Выход.
    /// UI находится в Assets/Resources/MainMenu.prefab.
    /// </summary>
    public sealed class MainMenu : MonoBehaviour
    {
        public static MainMenu Instance { get; private set; }

        [SerializeField] GameObject _root;
        [SerializeField] GameObject _settingsPanel;
        [SerializeField] Text _soundLabel;
        [SerializeField] Text _fullscreenLabel;

        const string VolumeKey = "voxels.volume";
        const string FullscreenKey = "voxels.fullscreen";

        void Awake()
        {
            Instance = this;
        }

        void Start()
        {
            float volume = PlayerPrefs.GetFloat(VolumeKey, 1f);
            AudioListener.volume = volume;

            bool fullscreen = PlayerPrefs.GetInt(FullscreenKey, Screen.fullScreen ? 1 : 0) == 1;
            Screen.fullScreen = fullscreen;

            RefreshLabels();
        }

        void OnDestroy()
        {
            if (Instance == this)
                Instance = null;
        }

        public void Show()
        {
            if (_root != null)
                _root.SetActive(true);

            if (_settingsPanel != null)
                _settingsPanel.SetActive(false);

            gameObject.SetActive(true);
        }

        public void Hide()
        {
            if (_root != null)
                _root.SetActive(false);
        }

        public void Play()
        {
            WorldMenu worldMenu = FindAnyObjectByType<WorldMenu>();

            if (worldMenu == null)
            {
                Debug.LogError("[Voxels] WorldMenu не найден в сцене.");
                return;
            }

            Hide();
            worldMenu.Show();
        }

        public void OpenSettings()
        {
            if (_settingsPanel != null)
                _settingsPanel.SetActive(true);

            RefreshLabels();
        }

        public void CloseSettings()
        {
            if (_settingsPanel != null)
                _settingsPanel.SetActive(false);
        }

        public void ToggleSound()
        {
            AudioListener.volume = AudioListener.volume > 0.01f ? 0f : 1f;
            PlayerPrefs.SetFloat(VolumeKey, AudioListener.volume);
            PlayerPrefs.Save();
            RefreshLabels();
        }

        public void ToggleFullscreen()
        {
            Screen.fullScreen = !Screen.fullScreen;
            PlayerPrefs.SetInt(FullscreenKey, Screen.fullScreen ? 1 : 0);
            PlayerPrefs.Save();
            RefreshLabels();
        }

        public void Quit()
        {
            Application.Quit();
        }

        void RefreshLabels()
        {
            if (_soundLabel != null)
                _soundLabel.text = AudioListener.volume > 0.01f ? "Звук: включён" : "Звук: выключен";

            if (_fullscreenLabel != null)
                _fullscreenLabel.text = Screen.fullScreen ? "Полный экран: да" : "Полный экран: нет";
        }
    }
}
