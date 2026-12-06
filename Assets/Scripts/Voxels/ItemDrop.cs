using UnityEngine;

namespace Voxels
{
    /// <summary>
    /// Физический дроп блока: кубик падает на землю, вращается и подбирается
    /// игроком при приближении. Вода дропов не создаёт.
    /// </summary>
    public sealed class ItemDrop : MonoBehaviour
    {
        const float PickupRadius = 2.2f;
        const float PickupDelay = 0.35f;

        ushort _block;
        float _readyAt;

        public static void Spawn(ushort block, Vector3 position)
        {
            if (block == BlockType.Air || block == BlockType.Water)
                return;

            var go = GameObject.CreatePrimitive(PrimitiveType.Cube);
            go.name = "Drop " + BlockType.GetName(block);
            go.transform.position = position;
            go.transform.localScale = Vector3.one * 0.28f;

            var renderer = go.GetComponent<MeshRenderer>();
            Material[] materials = VoxelMaterials.Get();

            if (materials != null && block < materials.Length && materials[block] != null)
                renderer.sharedMaterial = materials[block];

            var body = go.AddComponent<Rigidbody>();
            body.mass = 0.2f;
            body.linearDamping = 0.4f;
            body.angularDamping = 2f;
            body.constraints = RigidbodyConstraints.FreezeRotationX | RigidbodyConstraints.FreezeRotationZ;

            body.AddForce(
                new Vector3(Random.Range(-1.2f, 1.2f), 2.2f, Random.Range(-1.2f, 1.2f)),
                ForceMode.Impulse);

            var drop = go.AddComponent<ItemDrop>();
            drop._block = block;
            drop._readyAt = Time.time + PickupDelay;
        }

        void Update()
        {
            transform.Rotate(0f, 90f * Time.deltaTime, 0f, Space.World);

            if (Time.time < _readyAt)
                return;

            PlayerInventory inventory = PlayerInventory.Instance;

            if (inventory == null)
                return;

            Vector3 player = inventory.transform.position + Vector3.up * 0.8f;

            if ((player - transform.position).sqrMagnitude > PickupRadius * PickupRadius)
                return;

            inventory.Add(_block);
            Destroy(gameObject);
        }
    }
}
