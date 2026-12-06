using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Voxels
{
    /// <summary>
    /// Модель инвентаря и хотбара. Хотбар — 9 слотов, счётчики хранятся по типу блока.
    /// UI подписывается на Changed и перерисовывается.
    /// </summary>
    public sealed class PlayerInventory : MonoBehaviour
    {
        public const int HotbarSize = 9;

        public static PlayerInventory Instance { get; private set; }

        [SerializeField] bool _giveStarterItems = true;
        [SerializeField] int _starterStone = 16;
        [SerializeField] int _starterDirt = 16;
        [SerializeField] int _starterWood = 8;

        readonly Dictionary<ushort, int> _counts = new Dictionary<ushort, int>();
        readonly ushort[] _hotbar = new ushort[HotbarSize];

        int _selected;

        public event Action Changed;

        public IReadOnlyDictionary<ushort, int> Items => _counts;
        public int SelectedSlot => _selected;
        public ushort SelectedBlock => _hotbar[_selected];

        void Awake()
        {
            Instance = this;
        }

        void Start()
        {
            if (!_giveStarterItems)
                return;

            Add(BlockType.Stone, _starterStone);
            Add(BlockType.Dirt, _starterDirt);
            Add(BlockType.Wood, _starterWood);
        }

        void Update()
        {
            Keyboard keyboard = Keyboard.current;

            if (keyboard == null)
                return;

            for (int i = 0; i < HotbarSize; i++)
            {
                Key key = (Key)((int)Key.Digit1 + i);

                if (keyboard[key].wasPressedThisFrame)
                    SelectSlot(i);
            }
        }

        void OnDestroy()
        {
            if (Instance == this)
                Instance = null;
        }

        public int Count(ushort block)
            => _counts.TryGetValue(block, out int count) ? count : 0;

        public ushort HotbarBlock(int slot)
            => slot >= 0 && slot < HotbarSize ? _hotbar[slot] : BlockType.Air;

        public void SelectSlot(int slot)
        {
            _selected = Mathf.Clamp(slot, 0, HotbarSize - 1);
            Changed?.Invoke();
        }

        public void SetHotbarSlot(int slot, ushort block)
        {
            if (slot < 0 || slot >= HotbarSize)
                return;

            _hotbar[slot] = block;
            Changed?.Invoke();
        }

        public void Add(ushort block, int amount = 1)
        {
            if (block == BlockType.Air || amount <= 0)
                return;

            _counts.TryGetValue(block, out int count);
            _counts[block] = count + amount;

            if (!HotbarContains(block))
            {
                int empty = FindEmptyHotbarSlot();

                if (empty >= 0)
                    _hotbar[empty] = block;
            }

            Changed?.Invoke();
        }

        public bool Remove(ushort block, int amount = 1)
        {
            if (!_counts.TryGetValue(block, out int count) || count < amount)
                return false;

            count -= amount;

            if (count <= 0)
            {
                _counts.Remove(block);

                for (int i = 0; i < HotbarSize; i++)
                {
                    if (_hotbar[i] == block)
                        _hotbar[i] = BlockType.Air;
                }
            }
            else
            {
                _counts[block] = count;
            }

            Changed?.Invoke();
            return true;
        }

        bool HotbarContains(ushort block)
        {
            for (int i = 0; i < HotbarSize; i++)
            {
                if (_hotbar[i] == block)
                    return true;
            }

            return false;
        }

        int FindEmptyHotbarSlot()
        {
            for (int i = 0; i < HotbarSize; i++)
            {
                if (_hotbar[i] == BlockType.Air)
                    return i;
            }

            return -1;
        }
    }
}
