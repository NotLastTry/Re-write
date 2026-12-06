using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using Voxels;

namespace Voxels.EditorTools
{
    /// <summary>
    /// Создаёт по материалу на каждый блок в Assets/Materials/Blocks,
    /// сохраняет процедурную текстуру в PNG и назначает материал в BlockDefinition.
    /// </summary>
    public static class BlockMaterialTemplateTool
    {
        const string MaterialFolder = "Assets/Materials/Blocks";
        const string TextureFolder = "Assets/Materials/Blocks/Textures";

        [MenuItem("Tools/Voxels/Create Block Material Templates")]
        public static void CreateTemplates()
        {
            EnsureFolder("Assets", "Materials");
            EnsureFolder("Assets/Materials", "Blocks");
            EnsureFolder(MaterialFolder, "Textures");

            Dictionary<ushort, BlockDefinition> definitions = LoadDefinitions();

            Shader voxelShader = Shader.Find("Shader Graphs/VoxelBlock");
            if (voxelShader == null)
                voxelShader = Shader.Find("Voxel/Block");

            Shader litShader = Shader.Find("HDRP/Lit");
            if (litShader == null)
                litShader = Shader.Find("Universal Render Pipeline/Lit");
            if (litShader == null)
                litShader = Shader.Find("Standard");

            Material baseMaterial = AssetDatabase.LoadAssetAtPath<Material>($"{MaterialFolder}/Base_Material.mat");
            int created = 0;

            for (int i = 0; i < BlockType.Count; i++)
            {
                var block = (ushort)i;

                if (block == BlockType.Air)
                    continue;

                if (!definitions.TryGetValue(block, out BlockDefinition definition))
                    continue;

                string name = BlockType.GetName(block);
                string texturePath = $"{TextureFolder}/Block_{i:00}_{name}.png";
                string materialPath = $"{MaterialFolder}/Block_{i:00}_{name}.mat";

                Texture2D texture = AssetDatabase.LoadAssetAtPath<Texture2D>(texturePath);

                if (texture == null)
                {
                    Texture2D generated = VoxelTextureFactory.Get(block);

                    if (generated != null)
                    {
                        File.WriteAllBytes(texturePath, generated.EncodeToPNG());
                        AssetDatabase.ImportAsset(texturePath);

                        var importer = AssetImporter.GetAtPath(texturePath) as TextureImporter;

                        if (importer != null)
                        {
                            importer.wrapMode = TextureWrapMode.Repeat;
                            importer.filterMode = FilterMode.Bilinear;
                            importer.mipmapEnabled = true;
                            importer.SaveAndReimport();
                        }

                        texture = AssetDatabase.LoadAssetAtPath<Texture2D>(texturePath);
                    }
                }

                Material material = AssetDatabase.LoadAssetAtPath<Material>(materialPath);
                bool createdNew = material == null;

                if (createdNew)
                {
                    if (baseMaterial != null)
                    {
                        material = new Material(baseMaterial);
                    }
                    else
                    {
                        bool isWater = definition.IsWater;
                        Shader shader = isWater && litShader != null
                            ? litShader
                            : (voxelShader != null ? voxelShader : litShader);

                        if (shader == null)
                        {
                            Debug.LogError("[Voxels] Не найден шейдер для материала блока.");
                            return;
                        }

                        material = new Material(shader);
                    }

                    material.name = "Block " + name;
                }
                else if (baseMaterial != null)
                {
                    // Пересобираем существующий материал по базовому шаблону.
                    material.shader = baseMaterial.shader;
                    material.CopyPropertiesFromMaterial(baseMaterial);
                }

                if (texture != null && material.HasProperty("_BaseColorMap"))
                    material.SetTexture("_BaseColorMap", texture);

                if (material.HasProperty("_BaseColor"))
                {
                    Color color = definition.Color;

                    if (definition.IsWater)
                        color.a = 0.35f;

                    material.SetColor("_BaseColor", color);
                }

                if (material.HasProperty("_Smoothness"))
                    material.SetFloat("_Smoothness", definition.Smoothness);
                if (material.HasProperty("_Metallic"))
                    material.SetFloat("_Metallic", definition.Metallic);

                if (definition.IsWater || definition.IsTransparent)
                    ConfigureTransparent(material);

                if (createdNew)
                    AssetDatabase.CreateAsset(material, materialPath);
                else
                    EditorUtility.SetDirty(material);

                created++;

                var serialized = new SerializedObject(definition);
                SerializedProperty property = serialized.FindProperty("MaterialTemplate");

                if (property != null)
                {
                    property.objectReferenceValue = material;
                    serialized.ApplyModifiedPropertiesWithoutUndo();
                }
            }

            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();

            Debug.Log($"[Voxels] Материалы блоков созданы: {created}. Папка: {MaterialFolder}");
        }

        static Dictionary<ushort, BlockDefinition> LoadDefinitions()
        {
            var result = new Dictionary<ushort, BlockDefinition>();

            foreach (string guid in AssetDatabase.FindAssets("t:BlockDefinition", new[] { "Assets/Resources/Blocks" }))
            {
                string path = AssetDatabase.GUIDToAssetPath(guid);
                var definition = AssetDatabase.LoadAssetAtPath<BlockDefinition>(path);

                if (definition != null)
                    result[definition.Id] = definition;
            }

            return result;
        }

        static void ConfigureTransparent(Material material)
        {
            material.SetFloat("_SurfaceType", 1f);
            material.SetFloat("_BlendMode", 0f);
            material.SetFloat("_EnableFogOnTransparent", 0f);
            material.SetFloat("_TransparentSortPriority", 0f);
            material.SetInt("_TransparentCullMode", 0);

            if (material.HasProperty("_AlphaCutoffEnable"))
                material.SetFloat("_AlphaCutoffEnable", 0f);
            if (material.HasProperty("_TransparentZWrite"))
                material.SetFloat("_TransparentZWrite", 0f);
            if (material.HasProperty("_ZTestTransparent"))
                material.SetInt("_ZTestTransparent", 4);

            if (material.HasProperty("_EnableBlendModePreserveSpecularLighting"))
                material.SetFloat("_EnableBlendModePreserveSpecularLighting", 0f);

            material.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
            material.EnableKeyword("_BLENDMODE_ALPHA");
            material.DisableKeyword("_ENABLE_FOG_ON_TRANSPARENT");
            material.renderQueue = (int)RenderQueue.Transparent;
        }

        static void EnsureFolder(string parent, string child)
        {
            if (!AssetDatabase.IsValidFolder(parent + "/" + child))
                AssetDatabase.CreateFolder(parent, child);
        }
    }
}
