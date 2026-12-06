using UnityEngine;
using UnityEngine.InputSystem;

namespace Voxels
{
    /// <summary>
    /// Копание и установка блоков. ЛКМ — сломать (выпадает предмет),
    /// ПКМ — поставить выбранный блок из хотбара, расходуя инвентарь.
    /// </summary>
    public sealed class BlockInteraction : MonoBehaviour
    {
        [SerializeField] float _reach = 8f;

        VoxelEngine _engine;

        void Start()
        {
            _engine = Object.FindAnyObjectByType<VoxelEngine>();
        }

        void Update()
        {
            if (_engine == null || _engine.CurrentWorld == null)
                return;

            if (PlayerInventoryUI.IsOpen)
                return;

            Mouse mouse = Mouse.current;

            if (mouse == null || Cursor.lockState != CursorLockMode.Locked)
                return;

            bool breakBlock = mouse.leftButton.wasPressedThisFrame;
            bool placeBlock = mouse.rightButton.wasPressedThisFrame;

            if (!breakBlock && !placeBlock)
                return;

            if (!Physics.Raycast(transform.position, transform.forward, out RaycastHit hit, _reach))
                return;

            if (breakBlock)
            {
                Vector3 inside = hit.point - hit.normal * 0.01f;
                int blockX = Mathf.FloorToInt(inside.x);
                int blockY = Mathf.FloorToInt(inside.y);
                int blockZ = Mathf.FloorToInt(inside.z);

                ushort broken = _engine.CurrentWorld.GetBlock(blockX, blockY, blockZ);

                if (broken == BlockType.Air)
                    return;

                _engine.CurrentWorld.SetBlock(blockX, blockY, blockZ, BlockType.Air);

                if (broken != BlockType.Water)
                    ItemDrop.Spawn(broken, new Vector3(blockX + 0.5f, blockY + 0.5f, blockZ + 0.5f));

                return;
            }

            PlayerInventory inventory = PlayerInventory.Instance;

            if (inventory == null)
                return;

            ushort block = inventory.SelectedBlock;

            if (block == BlockType.Air || inventory.Count(block) <= 0)
                return;

            Vector3 outside = hit.point + hit.normal * 0.5f;
            int placeX = Mathf.FloorToInt(outside.x);
            int placeY = Mathf.FloorToInt(outside.y);
            int placeZ = Mathf.FloorToInt(outside.z);

            if (_engine.CurrentWorld.GetBlock(placeX, placeY, placeZ) != BlockType.Air)
                return;

            _engine.CurrentWorld.SetBlock(placeX, placeY, placeZ, block);
            inventory.Remove(block, 1);
        }
    }
}
