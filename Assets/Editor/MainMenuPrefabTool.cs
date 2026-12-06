using UnityEditor;
using UnityEditor.Events;
using UnityEngine;
using UnityEngine.UI;
using Voxels;

namespace Voxels.EditorTools
{
    /// <summary>
    /// Собирает Assets/Resources/MainMenu.prefab: Играть, Настройки, Выход.
    /// </summary>
    public static class MainMenuPrefabTool
    {
        const string PrefabPath = "Assets/Resources/MainMenu.prefab";

        [MenuItem("Tools/Voxels/Create Main Menu Prefab")]
        public static void CreatePrefab()
        {
            EnsureFolder("Assets", "Resources");

            Font font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
            if (font == null)
                font = Resources.GetBuiltinResource<Font>("Arial.ttf");

            var canvasObject = new GameObject("Main Menu",
                typeof(Canvas), typeof(CanvasScaler), typeof(GraphicRaycaster), typeof(MainMenu));

            var canvas = canvasObject.GetComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            canvas.sortingOrder = 50;

            var scaler = canvasObject.GetComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution = new Vector2(1920f, 1080f);

            var menuRoot = new GameObject("Menu Root", typeof(RectTransform), typeof(Image));
            menuRoot.transform.SetParent(canvasObject.transform, false);
            Stretch(menuRoot.GetComponent<RectTransform>());

            Text title = CreateText(menuRoot.transform, "VOXEL SURVIVAL", font, 48, TextAnchor.MiddleCenter);
            var titleRect = title.GetComponent<RectTransform>();
            titleRect.anchorMin = new Vector2(0f, 1f);
            titleRect.anchorMax = new Vector2(1f, 1f);
            titleRect.pivot = new Vector2(0.5f, 1f);
            titleRect.offsetMin = new Vector2(0f, -120f);
            titleRect.offsetMax = new Vector2(0f, -40f);

            var buttons = new GameObject("Buttons", typeof(RectTransform), typeof(VerticalLayoutGroup));
            buttons.transform.SetParent(menuRoot.transform, false);

            var buttonsRect = buttons.GetComponent<RectTransform>();
            buttonsRect.anchorMin = buttonsRect.anchorMax = new Vector2(0.5f, 0.5f);
            buttonsRect.pivot = new Vector2(0.5f, 0.5f);
            buttonsRect.sizeDelta = new Vector2(360f, 280f);

            var layout = buttons.GetComponent<VerticalLayoutGroup>();
            layout.spacing = 12f;
            layout.childControlWidth = true;
            layout.childControlHeight = true;
            layout.childForceExpandWidth = true;
            layout.childForceExpandHeight = false;

            Button play = CreateButton(buttons.transform, "Играть", font, 64f);
            Button settings = CreateButton(buttons.transform, "Настройки", font, 64f);
            Button quit = CreateButton(buttons.transform, "Выход", font, 64f);

            var settingsPanel = new GameObject("Settings", typeof(RectTransform), typeof(Image));
            settingsPanel.transform.SetParent(menuRoot.transform, false);
            Stretch(settingsPanel.GetComponent<RectTransform>());

            Text settingsTitle = CreateText(settingsPanel.transform, "Настройки", font, 40, TextAnchor.MiddleCenter);
            var settingsTitleRect = settingsTitle.GetComponent<RectTransform>();
            settingsTitleRect.anchorMin = new Vector2(0f, 1f);
            settingsTitleRect.anchorMax = new Vector2(1f, 1f);
            settingsTitleRect.pivot = new Vector2(0.5f, 1f);
            settingsTitleRect.offsetMin = new Vector2(0f, -120f);
            settingsTitleRect.offsetMax = new Vector2(0f, -40f);

            var settingsButtons = new GameObject("Buttons", typeof(RectTransform), typeof(VerticalLayoutGroup));
            settingsButtons.transform.SetParent(settingsPanel.transform, false);

            var settingsButtonsRect = settingsButtons.GetComponent<RectTransform>();
            settingsButtonsRect.anchorMin = settingsButtonsRect.anchorMax = new Vector2(0.5f, 0.5f);
            settingsButtonsRect.pivot = new Vector2(0.5f, 0.5f);
            settingsButtonsRect.sizeDelta = new Vector2(420f, 300f);

            var settingsLayout = settingsButtons.GetComponent<VerticalLayoutGroup>();
            settingsLayout.spacing = 12f;
            settingsLayout.childControlWidth = true;
            settingsLayout.childControlHeight = true;
            settingsLayout.childForceExpandWidth = true;
            settingsLayout.childForceExpandHeight = false;

            Button sound = CreateButton(settingsButtons.transform, "Звук: включён", font, 64f);
            Button fullscreen = CreateButton(settingsButtons.transform, "Полный экран: да", font, 64f);
            Button back = CreateButton(settingsButtons.transform, "Назад", font, 64f);

            Text soundLabel = sound.GetComponentInChildren<Text>();
            Text fullscreenLabel = fullscreen.GetComponentInChildren<Text>();

            var menu = canvasObject.GetComponent<MainMenu>();
            var serialized = new SerializedObject(menu);
            serialized.FindProperty("_root").objectReferenceValue = menuRoot;
            serialized.FindProperty("_settingsPanel").objectReferenceValue = settingsPanel;
            serialized.FindProperty("_soundLabel").objectReferenceValue = soundLabel;
            serialized.FindProperty("_fullscreenLabel").objectReferenceValue = fullscreenLabel;
            serialized.ApplyModifiedPropertiesWithoutUndo();

            UnityEventTools.AddPersistentListener(play.onClick, menu.Play);
            UnityEventTools.AddPersistentListener(settings.onClick, menu.OpenSettings);
            UnityEventTools.AddPersistentListener(quit.onClick, menu.Quit);
            UnityEventTools.AddPersistentListener(sound.onClick, menu.ToggleSound);
            UnityEventTools.AddPersistentListener(fullscreen.onClick, menu.ToggleFullscreen);
            UnityEventTools.AddPersistentListener(back.onClick, menu.CloseSettings);

            settingsPanel.SetActive(false);

            PrefabUtility.SaveAsPrefabAsset(canvasObject, PrefabPath);
            Object.DestroyImmediate(canvasObject);
            AssetDatabase.SaveAssets();

            Debug.Log($"[Voxels] Главное меню создано: {PrefabPath}");
        }

        static Button CreateButton(Transform parent, string label, Font font, float height)
        {
            var go = new GameObject("Button", typeof(RectTransform), typeof(Image), typeof(Button), typeof(LayoutElement));
            go.transform.SetParent(parent, false);
            go.GetComponent<LayoutElement>().preferredHeight = height;

            var button = go.GetComponent<Button>();

            Text text = CreateText(go.transform, label, font, 26, TextAnchor.MiddleCenter);
            Stretch(text.GetComponent<RectTransform>());

            return button;
        }

        static Text CreateText(Transform parent, string value, Font font, int size, TextAnchor anchor)
        {
            var go = new GameObject("Text", typeof(RectTransform), typeof(Text));
            go.transform.SetParent(parent, false);

            var text = go.GetComponent<Text>();
            text.text = value;
            text.font = font;
            text.fontSize = size;
            text.color = Color.black;
            text.alignment = anchor;

            return text;
        }

        static void EnsureFolder(string parent, string child)
        {
            if (!AssetDatabase.IsValidFolder(parent + "/" + child))
                AssetDatabase.CreateFolder(parent, child);
        }

        static void Stretch(RectTransform rect)
        {
            rect.anchorMin = Vector2.zero;
            rect.anchorMax = Vector2.one;
            rect.offsetMin = Vector2.zero;
            rect.offsetMax = Vector2.zero;
        }
    }
}
