using UnityEngine;

namespace Voxels
{
    /// <summary>Описание одного блока: цвет, блеск, прозрачность, твёрдость.</summary>
    public sealed class BlockDefinition : ScriptableObject
    {
        public ushort Id;
        public string DisplayName = "Block";
        public Color Color = Color.magenta;
        public float Smoothness = 0.1f;
        public float Metallic;

        [Tooltip("Шаблон материала блока. Если задан, текстура и параметры берутся из него.")]
        public Material MaterialTemplate;
        public bool IsSolid = true;
        public bool IsTransparent;
        public bool IsWater;
        public bool IsPlaceable = true;
        public float Hardness = 1f;
    }
}
