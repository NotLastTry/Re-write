using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

namespace Voxels
{
    /// <summary>
    /// UI инвентаря и хотбара. Все элементы — объекты Player.prefab,
    /// сюда передаются ссылки; код только обновляет слоты.
    /// </summary>
    public sealed class PlayerInventoryUI : MonoBehaviour
    {
        public static bool IsOpen { get; private set; }

        [SerializeField] PlayerInventory _inventory;
        [SerializeField] InventorySlotUI[] _hotbarSlots;
        [SerializeField] RectTransform _inventoryGrid;
        [SerializeField] GameObject _slotPrefab;
        [SerializeField] GameObject _inventoryPanel;
        [SerializeField] Button _closeButton;
        [SerializeField] int _inventorySlotCount = 27;

        readonly List<InventorySlotUI> _inventorySlots = new List<InventorySlotUI>();
        bool _built;

        void Awake()
        {
            if (_inventory == null)
                _inventory = GetComponentInParent<PlayerInventory>();

            if (_inventory != null)
                _inventory.Changed += Refresh;
        }

        void Start()
        {
            BuildInventorySlots();

            if (_inventoryPanel != null)
                _inventoryPanel.SetActive(false);

            if (_closeButton != null)
                _closeButton.onClick.AddListener(Close);

            Refresh();
        }

        void OnDestroy()
        {
            if (_inventory != null)
                _inventory.Changed -= Refresh;
        }

        void Update()
        {
            Keyboard keyboard = Keyboard.current;

            if (keyboard == null)
                return;

            if (keyboard.tabKey.wasPressedThisFrame)
                Toggle();

            if (IsOpen && keyboard.escapeKey.wasPressedThisFrame)
                Close();
        }

        void Toggle()
        {
            if (IsOpen)
                Close();
            else
                Open();
        }

        void Open()
        {
            IsOpen = true;

            if (_inventoryPanel != null)
                _inventoryPanel.SetActive(true);

            Cursor.lockState = CursorLockMode.None;
            Cursor.visible = true;

            Refresh();
        }

        void Close()
        {
            IsOpen = false;

            if (_inventoryPanel != null)
                _inventoryPanel.SetActive(false);

            Cursor.lockState = CursorLockMode.Locked;
            Cursor.visible = false;
        }

        void BuildInventorySlots()
        {
            if (_built || _inventoryGrid == null || _slotPrefab == null)
                return;

            _built = true;

            for (int i = 0; i < _inventorySlotCount; i++)
            {
                GameObject slotObject = Instantiate(_slotPrefab, _inventoryGrid);
                slotObject.SetActive(true);

                InventorySlotUI slot = slotObject.GetComponent<InventorySlotUI>();

                if (slot != null)
                    _inventorySlots.Add(slot);
            }
        }

        void Refresh()
        {
            if (_inventory == null)
                return;

            RefreshHotbar();

            if (IsOpen)
                RefreshInventory();
        }

        void RefreshHotbar()
        {
            if (_hotbarSlots == null)
                return;

            for (int i = 0; i < _hotbarSlots.Length; i++)
            {
                InventorySlotUI slot = _hotbarSlots[i];

                if (slot == null)
                    continue;

                ushort block = _inventory.HotbarBlock(i);
                int count = _inventory.Count(block);

                int index = i;
                slot.Bind(block, count, index == _inventory.SelectedSlot,
                    () => _inventory.SelectSlot(index));
            }
        }

        void RefreshInventory()
        {
            BuildInventorySlots();

            var blocks = new List<ushort>(_inventory.Items.Keys);
            blocks.Sort((a, b) => string.CompareOrdinal(BlockType.GetName(a), BlockType.GetName(b)));

            for (int i = 0; i < _inventorySlots.Count; i++)
            {
                InventorySlotUI slot = _inventorySlots[i];

                if (i < blocks.Count)
                {
                    ushort block = blocks[i];
                    int count = _inventory.Count(block);

                    slot.Bind(block, count, false, () => SelectBlock(block));
                }
                else
                {
                    slot.Bind(BlockType.Air, 0, false, null);
                }
            }
        }

        void SelectBlock(ushort block)
        {
            if (_inventory == null || block == BlockType.Air)
                return;

            _inventory.SetHotbarSlot(_inventory.SelectedSlot, block);
            _inventory.SelectSlot(_inventory.SelectedSlot);
            Close();
        }
    }
}
