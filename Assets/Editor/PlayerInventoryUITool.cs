using UnityEditor;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem.UI;
using UnityEngine.UI;
using Voxels;

namespace Voxels.EditorTools
{
    /// <summary>
    /// Добавляет в Assets/Voxels/Player.prefab Canvas с хотбаром и окном инвентаря,
    /// создаёт слоты, назначает ссылки PlayerInventoryUI и сохраняет префаб.
    /// </summary>
    public static class PlayerInventoryUITool
    {
        const string PrefabPath = "Assets/Prefabs/Player.prefab";

        [MenuItem("Tools/Voxels/Add Inventory UI to Player Prefab")]
        public static void AddInventoryUI()
        {
            GameObject prefab = AssetDatabase.LoadAssetAtPath<GameObject>(PrefabPath);

            if (prefab == null)
            {
                Debug.LogError($"[Voxels] Не найден префаб: {PrefabPath}");
                return;
            }

            GameObject root = PrefabUtility.LoadPrefabContents(PrefabPath);

            try
            {
                Transform existing = root.transform.Find("Player UI");

                if (existing != null)
                    Object.DestroyImmediate(existing.gameObject);

                Font font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
                if (font == null)
                    font = Resources.GetBuiltinResource<Font>("Arial.ttf");

                var inventory = root.GetComponent<PlayerInventory>();

                if (inventory == null)
                    inventory = root.AddComponent<PlayerInventory>();

                var canvasObject = new GameObject("Player UI",
                    typeof(RectTransform), typeof(Canvas), typeof(CanvasScaler), typeof(GraphicRaycaster), typeof(PlayerInventoryUI));
                canvasObject.transform.SetParent(root.transform, false);

                var canvas = canvasObject.GetComponent<Canvas>();
                canvas.renderMode = RenderMode.ScreenSpaceOverlay;
                canvas.sortingOrder = 5;

                var scaler = canvasObject.GetComponent<CanvasScaler>();
                scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
                scaler.referenceResolution = new Vector2(1920f, 1080f);

                GameObject hotbar = BuildHotbar(canvasObject.transform, font, out InventorySlotUI[] hotbarSlots);
                GameObject inventoryPanel = BuildInventoryPanel(canvasObject.transform, font, out RectTransform grid, out GameObject slotTemplate, out Button closeButton);

                inventoryPanel.SetActive(false);

                var ui = canvasObject.GetComponent<PlayerInventoryUI>();
                var serialized = new SerializedObject(ui);
                serialized.FindProperty("_inventory").objectReferenceValue = inventory;

                SerializedProperty slotsProperty = serialized.FindProperty("_hotbarSlots");
                slotsProperty.arraySize = hotbarSlots.Length;

                for (int i = 0; i < hotbarSlots.Length; i++)
                    slotsProperty.GetArrayElementAtIndex(i).objectReferenceValue = hotbarSlots[i];

                serialized.FindProperty("_inventoryGrid").objectReferenceValue = grid;
                serialized.FindProperty("_slotPrefab").objectReferenceValue = slotTemplate;
                serialized.FindProperty("_inventoryPanel").objectReferenceValue = inventoryPanel;
                serialized.FindProperty("_closeButton").objectReferenceValue = closeButton;
                serialized.ApplyModifiedPropertiesWithoutUndo();

                PrefabUtility.SaveAsPrefabAsset(root, PrefabPath);
                EnsureEventSystem();

                Debug.Log("[Voxels] Хотбар и инвентарь добавлены в Player.prefab.");
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }

            AssetDatabase.SaveAssets();
        }

        static GameObject BuildHotbar(Transform parent, Font font, out InventorySlotUI[] slots)
        {
            var hotbar = new GameObject("Hotbar", typeof(RectTransform), typeof(HorizontalLayoutGroup));
            hotbar.transform.SetParent(parent, false);

            var rect = hotbar.GetComponent<RectTransform>();
            rect.anchorMin = new Vector2(0.5f, 0f);
            rect.anchorMax = new Vector2(0.5f, 0f);
            rect.pivot = new Vector2(0.5f, 0f);
            rect.anchoredPosition = new Vector2(0f, 24f);
            rect.sizeDelta = new Vector2(9 * 64f + 8 * 6f + 16f, 80f);

            var layout = hotbar.GetComponent<HorizontalLayoutGroup>();
            layout.padding = new RectOffset(8, 8, 8, 8);
            layout.spacing = 6f;
            layout.childControlWidth = true;
            layout.childControlHeight = true;
            layout.childForceExpandWidth = false;
            layout.childForceExpandHeight = false;
            layout.childAlignment = TextAnchor.MiddleCenter;

            slots = new InventorySlotUI[9];

            for (int i = 0; i < slots.Length; i++)
            {
                GameObject slotObject = CreateSlot(hotbar.transform, font, out InventorySlotUI slot);
                slotObject.name = $"Slot {i + 1}";
                slotObject.GetComponent<LayoutElement>().preferredWidth = 64f;
                slotObject.GetComponent<LayoutElement>().preferredHeight = 64f;
                slots[i] = slot;
            }

            return hotbar;
        }

        static GameObject BuildInventoryPanel(Transform parent, Font font,
            out RectTransform gridRect, out GameObject slotTemplate, out Button closeButton)
        {
            var panel = new GameObject("Inventory Panel", typeof(RectTransform));
            panel.transform.SetParent(parent, false);
            Stretch(panel.GetComponent<RectTransform>());

            var window = new GameObject("Window", typeof(RectTransform), typeof(Image));
            window.transform.SetParent(panel.transform, false);

            var windowRect = window.GetComponent<RectTransform>();
            windowRect.anchorMin = windowRect.anchorMax = new Vector2(0.5f, 0.5f);
            windowRect.pivot = new Vector2(0.5f, 0.5f);
            windowRect.sizeDelta = new Vector2(760f, 560f);

            Text title = CreateText(window.transform, "Инвентарь", font, 28, TextAnchor.MiddleLeft);
            var titleRect = title.GetComponent<RectTransform>();
            titleRect.anchorMin = new Vector2(0f, 1f);
            titleRect.anchorMax = new Vector2(1f, 1f);
            titleRect.pivot = new Vector2(0.5f, 1f);
            titleRect.offsetMin = new Vector2(24f, -64f);
            titleRect.offsetMax = new Vector2(-100f, -16f);

            var closeObject = new GameObject("Close", typeof(RectTransform), typeof(Image), typeof(Button));
            closeObject.transform.SetParent(window.transform, false);

            var closeRect = closeObject.GetComponent<RectTransform>();
            closeRect.anchorMin = new Vector2(1f, 1f);
            closeRect.anchorMax = new Vector2(1f, 1f);
            closeRect.pivot = new Vector2(1f, 1f);
            closeRect.anchoredPosition = new Vector2(-16f, -16f);
            closeRect.sizeDelta = new Vector2(40f, 40f);

            closeButton = closeObject.GetComponent<Button>();

            Text closeText = CreateText(closeObject.transform, "X", font, 22, TextAnchor.MiddleCenter);
            Stretch(closeText.GetComponent<RectTransform>());

            var gridObject = new GameObject("Grid", typeof(RectTransform), typeof(GridLayoutGroup));
            gridObject.transform.SetParent(window.transform, false);

            gridRect = gridObject.GetComponent<RectTransform>();
            gridRect.anchorMin = new Vector2(0f, 0f);
            gridRect.anchorMax = new Vector2(1f, 1f);
            gridRect.offsetMin = new Vector2(24f, 24f);
            gridRect.offsetMax = new Vector2(-24f, -80f);

            var grid = gridObject.GetComponent<GridLayoutGroup>();
            grid.cellSize = new Vector2(64f, 64f);
            grid.spacing = new Vector2(8f, 8f);
            grid.padding = new RectOffset(8, 8, 8, 8);
            grid.constraint = GridLayoutGroup.Constraint.FixedColumnCount;
            grid.constraintCount = 9;
            grid.childAlignment = TextAnchor.UpperLeft;

            slotTemplate = CreateSlot(gridObject.transform, font, out _);
            slotTemplate.name = "Slot Template";
            slotTemplate.SetActive(false);

            return panel;
        }

        static GameObject CreateSlot(Transform parent, Font font, out InventorySlotUI slotUI)
        {
            var slot = new GameObject("Slot", typeof(RectTransform), typeof(Image), typeof(Button), typeof(LayoutElement), typeof(InventorySlotUI));
            slot.transform.SetParent(parent, false);

            var background = slot.GetComponent<Image>();
            background.raycastTarget = true;

            var button = slot.GetComponent<Button>();
            button.targetGraphic = background;

            var selection = slot.AddComponent<Outline>();
            selection.enabled = false;
            selection.effectColor = Color.black;

            var icon = new GameObject("Icon", typeof(RectTransform), typeof(Image));
            icon.transform.SetParent(slot.transform, false);
            var iconRect = icon.GetComponent<RectTransform>();
            Stretch(iconRect, 8f, 8f);
            icon.GetComponent<Image>().raycastTarget = false;
            icon.GetComponent<Image>().enabled = false;

            Text count = CreateText(slot.transform, string.Empty, font, 16, TextAnchor.LowerRight);
            var countRect = count.GetComponent<RectTransform>();
            countRect.anchorMin = new Vector2(1f, 0f);
            countRect.anchorMax = new Vector2(1f, 0f);
            countRect.pivot = new Vector2(1f, 0f);
            countRect.anchoredPosition = new Vector2(-4f, 4f);
            countRect.sizeDelta = new Vector2(36f, 20f);
            count.raycastTarget = false;

            slotUI = slot.GetComponent<InventorySlotUI>();

            var serialized = new SerializedObject(slotUI);
            serialized.FindProperty("_icon").objectReferenceValue = icon.GetComponent<Image>();
            serialized.FindProperty("_count").objectReferenceValue = count;
            serialized.FindProperty("_selection").objectReferenceValue = selection;
            serialized.FindProperty("_button").objectReferenceValue = button;
            serialized.ApplyModifiedPropertiesWithoutUndo();

            return slot;
        }

        static Text CreateText(Transform parent, string value, Font font, int size, TextAnchor anchor)
        {
            var go = new GameObject("Text", typeof(RectTransform), typeof(Text));
            go.transform.SetParent(parent, false);

            var text = go.GetComponent<Text>();
            text.text = value;
            text.font = font;
            text.fontSize = size;
            text.alignment = anchor;
            text.raycastTarget = false;

            return text;
        }

        static void EnsureEventSystem()
        {
            EventSystem existing = Object.FindAnyObjectByType<EventSystem>();

            if (existing == null)
            {
                new GameObject("EventSystem", typeof(EventSystem), typeof(InputSystemUIInputModule));
                return;
            }

            if (existing.GetComponent<InputSystemUIInputModule>() == null)
                existing.gameObject.AddComponent<InputSystemUIInputModule>();
        }

        static void Stretch(RectTransform rect, float horizontal = 0f, float vertical = 0f)
        {
            rect.anchorMin = Vector2.zero;
            rect.anchorMax = Vector2.one;
            rect.offsetMin = new Vector2(horizontal, vertical);
            rect.offsetMax = new Vector2(-horizontal, -vertical);
        }
    }
}
