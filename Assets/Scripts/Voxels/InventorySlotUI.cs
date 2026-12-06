using System;
using UnityEngine;
using UnityEngine.UI;

namespace Voxels
{
    /// <summary>Один слот хотбара или сетки инвентаря.</summary>
    public sealed class InventorySlotUI : MonoBehaviour
    {
        [SerializeField] Image _icon;
        [SerializeField] Text _count;
        [SerializeField] Outline _selection;
        [SerializeField] Button _button;

        public void Bind(ushort block, int count, bool selected, Action onClick)
        {
            if (_icon != null)
            {
                _icon.enabled = block != BlockType.Air;
                _icon.color = block == BlockType.Air
                    ? new Color(1f, 1f, 1f, 0.08f)
                    : BlockType.GetColor(block);
            }

            if (_count != null)
                _count.text = count > 0 ? count.ToString() : string.Empty;

            if (_selection != null)
                _selection.enabled = selected;

            if (_button != null)
            {
                _button.onClick.RemoveAllListeners();

                if (onClick != null)
                    _button.onClick.AddListener(() => onClick());
            }
        }
    }
}
