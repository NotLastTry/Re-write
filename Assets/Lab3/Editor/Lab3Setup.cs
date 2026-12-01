using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Lab3.EditorTools
{
    /// <summary>
    /// Готовит сцену ЛР №3: меши трёх уровней детализации, префаб колонны с LOD Group,
    /// статическую и динамическую группы колонн, источники света, камеру.
    /// Запекает освещение и occlusion culling, затем собирает плеер.
    /// </summary>
    public static class Lab3Setup
    {
        const string Root = "Assets/Lab3";
        const string ScenePath = Root + "/Lab3.unity";
        const string PillarPath = Root + "/Resources/Pillar.prefab";

        [MenuItem("Tools/Lab3/Собрать сцену и плеер")]
        public static void BuildAll()
        {
            CreateAssets();
            CreateScene();
            BuildPlayer();
        }

        static void CreateAssets()
        {
            Directory.CreateDirectory(Root + "/Resources/Meshes");
            AssetDatabase.Refresh();

            Mesh lod0 = CreatePillar("Pillar_L0", 64, 24);
            Mesh lod1 = CreatePillar("Pillar_L1", 16, 8);
            Mesh lod2 = CreatePillar("Pillar_L2", 6, 3);

            Material pillar = CreateMaterial("PillarMat", new Color(0.72f, 0.70f, 0.64f));
            CreateMaterial("GroundMat", new Color(0.20f, 0.21f, 0.24f));
            CreateMaterial("WallMat", new Color(0.35f, 0.30f, 0.26f));

            var root = new GameObject("Pillar");
            var group = root.AddComponent<LODGroup>();
            var renderers = new Renderer[3];
            Mesh[] meshes = { lod0, lod1, lod2 };

            for (int level = 0; level < 3; level++)
            {
                var child = new GameObject("LOD" + level);
                child.transform.SetParent(root.transform, false);
                var filter = child.AddComponent<MeshFilter>();
                filter.sharedMesh = meshes[level];
                var renderer = child.AddComponent<MeshRenderer>();
                renderer.sharedMaterial = pillar;
                renderer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.On;
                renderers[level] = renderer;
            }

            group.SetLODs(new[]
            {
                new LOD(0.55f, new[] { renderers[0] }),
                new LOD(0.22f, new[] { renderers[1] }),
                new LOD(0.05f, new[] { renderers[2] })
            });
            group.RecalculateBounds();

            PrefabUtility.SaveAsPrefabAsset(root, PillarPath);
            UnityEngine.Object.DestroyImmediate(root);
            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();
        }

        static Mesh CreatePillar(string name, int segments, int rings)
        {
            string path = Root + "/Resources/Meshes/" + name + ".asset";
            var existing = AssetDatabase.LoadAssetAtPath<Mesh>(path);
            if (existing != null)
                return existing;

            const float radius = 0.7f;
            const float height = 7f;
            var vertices = new System.Collections.Generic.List<Vector3>();
            var triangles = new System.Collections.Generic.List<int>();

            for (int y = 0; y <= rings; y++)
            {
                float t = (float)y / rings;
                float r = Mathf.Lerp(radius, radius * 0.65f, t);
                for (int s = 0; s <= segments; s++)
                {
                    float angle = (float)s / segments * Mathf.PI * 2f;
                    vertices.Add(new Vector3(Mathf.Cos(angle) * r, t * height, Mathf.Sin(angle) * r));
                }
            }

            for (int y = 0; y < rings; y++)
            {
                for (int s = 0; s < segments; s++)
                {
                    int i0 = y * (segments + 1) + s;
                    int i1 = i0 + 1;
                    int i2 = i0 + segments + 1;
                    int i3 = i2 + 1;
                    triangles.Add(i0); triangles.Add(i2); triangles.Add(i1);
                    triangles.Add(i1); triangles.Add(i2); triangles.Add(i3);
                }
            }

            var mesh = new Mesh { name = name };
            mesh.SetVertices(vertices);
            mesh.SetTriangles(triangles, 0);
            mesh.RecalculateNormals();
            mesh.RecalculateBounds();
            AssetDatabase.CreateAsset(mesh, path);
            return mesh;
        }

        static Material CreateMaterial(string name, Color color)
        {
            string path = Root + "/Resources/" + name + ".mat";
            var existing = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (existing != null)
                return existing;

            Shader shader = Shader.Find("HDRP/Lit");
            if (shader == null)
                shader = Shader.Find("Standard");

            var material = new Material(shader) { name = name, enableInstancing = true };
            if (material.HasProperty("_BaseColor"))
                material.SetColor("_BaseColor", color);
            if (material.HasProperty("_Color"))
                material.SetColor("_Color", color);
            if (material.HasProperty("_Smoothness"))
                material.SetFloat("_Smoothness", 0.25f);

            AssetDatabase.CreateAsset(material, path);
            return material;
        }

        static void CreateScene()
        {
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            Material groundMat = AssetDatabase.LoadAssetAtPath<Material>(Root + "/Resources/GroundMat.mat");
            Material wallMat = AssetDatabase.LoadAssetAtPath<Material>(Root + "/Resources/WallMat.mat");
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(PillarPath);

            var ground = GameObject.CreatePrimitive(PrimitiveType.Plane);
            ground.name = "Ground";
            ground.transform.localScale = new Vector3(10f, 1f, 10f);
            ground.GetComponent<Renderer>().sharedMaterial = groundMat;
            MarkStatic(ground);

            var wall = GameObject.CreatePrimitive(PrimitiveType.Cube);
            wall.name = "Wall";
            wall.transform.position = new Vector3(0f, 5f, 12f);
            wall.transform.localScale = new Vector3(34f, 10f, 1.5f);
            wall.GetComponent<Renderer>().sharedMaterial = wallMat;
            MarkStatic(wall);

            var staticRoot = new GameObject("StaticPillars").transform;
            var dynamicRoot = new GameObject("DynamicPillars").transform;

            // Передняя площадка: левая половина статическая (нужна для occlusion),
            // правая — динамическая (на ней виден эффект GPU instancing).
            for (int x = -6; x <= 6; x++)
            {
                for (int z = -6; z <= 2; z++)
                {
                    float px = x * 4f + 2f;
                    float pz = z * 4f + 2f;
                    if (pz > 8f)
                        continue;

                    var instance = (GameObject)PrefabUtility.InstantiatePrefab(prefab);
                    instance.name = "Pillar_" + x + "_" + z;
                    instance.transform.position = new Vector3(px, 0f, pz);
                    instance.transform.rotation = Quaternion.Euler(0f, (x * 37 + z * 73) % 360, 0f);
                    instance.transform.localScale = Vector3.one * (0.9f + ((x + z + 13) % 5) * 0.08f);

                    bool isStatic = x < 0;
                    instance.transform.SetParent(isStatic ? staticRoot : dynamicRoot, true);
                    if (isStatic)
                        MarkStatic(instance);
                }
            }

            // Задняя группа за стеной: при включённом occlusion culling она отсекается.
            for (int x = -3; x <= 3; x++)
            {
                for (int z = 0; z < 4; z++)
                {
                    var instance = (GameObject)PrefabUtility.InstantiatePrefab(prefab);
                    instance.name = "Pillar_Rear_" + x + "_" + z;
                    instance.transform.position = new Vector3(x * 4f, 0f, 16f + z * 4f);
                    instance.transform.localScale = Vector3.one;
                    instance.transform.SetParent(staticRoot, true);
                    MarkStatic(instance);
                }
            }

            var realtimeRoot = new GameObject("RealtimeLights");
            var bakedRoot = new GameObject("BakedLights");

            CreateDirectional(realtimeRoot.transform, LightmapBakeType.Realtime, "Sun_Realtime", 1.2f);
            CreateDirectional(bakedRoot.transform, LightmapBakeType.Baked, "Sun_Baked", 1.2f);

            int index = 0;
            foreach (Vector3 position in new[]
            {
                new Vector3(-14f, 8f, -6f), new Vector3(14f, 8f, -6f),
                new Vector3(-14f, 8f, 6f), new Vector3(14f, 8f, 6f)
            })
            {
                CreatePoint(realtimeRoot.transform, position, LightmapBakeType.Realtime, "Point_Realtime_" + index, 5f, 30f);
                CreatePoint(bakedRoot.transform, position, LightmapBakeType.Baked, "Point_Baked_" + index, 5f, 30f);
                index++;
            }

            bakedRoot.SetActive(true);
            realtimeRoot.SetActive(false);

            var cameraObject = new GameObject("Main Camera");
            cameraObject.tag = "MainCamera";
            var camera = cameraObject.AddComponent<Camera>();
            camera.transform.position = new Vector3(0f, 8f, -30f);
            camera.transform.rotation = Quaternion.Euler(7f, 0f, 0f);
            camera.fieldOfView = 55f;
            camera.farClipPlane = 400f;
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = new Color(0.03f, 0.04f, 0.06f);

            var bootstrap = new GameObject("Lab3Bootstrap");
            bootstrap.AddComponent<Lab3Bootstrap>();

            EditorSceneManager.SaveScene(scene, ScenePath);

            // Запекаем свет и occlusion culling. Realtime-набор при запекании выключен.
            try
            {
                Lightmapping.Bake();
                Debug.Log("[Lab3] запечено lightmap-карт: " + LightmapSettings.lightmaps.Length);
            }
            catch (Exception error)
            {
                Debug.LogError("[Lab3] запекание света не удалось: " + error.Message);
            }

            try
            {
                StaticOcclusionCulling.Compute();
                Debug.Log("[Lab3] occlusion culling запечён");
            }
            catch (Exception error)
            {
                Debug.LogError("[Lab3] запекание occlusion не удалось: " + error.Message);
            }

            realtimeRoot.SetActive(true);
            bakedRoot.SetActive(false);
            EditorSceneManager.SaveScene(scene, ScenePath);
            AssetDatabase.SaveAssets();
        }

        static void CreateDirectional(Transform parent, LightmapBakeType bakeType, string name, float intensity)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            go.transform.rotation = Quaternion.Euler(50f, -30f, 0f);
            var light = go.AddComponent<Light>();
            light.type = LightType.Directional;
            light.intensity = intensity;
            light.shadows = LightShadows.Soft;
            light.lightmapBakeType = bakeType;
        }

        static void CreatePoint(Transform parent, Vector3 position, LightmapBakeType bakeType, string name, float intensity, float range)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            go.transform.position = position;
            var light = go.AddComponent<Light>();
            light.type = LightType.Point;
            light.intensity = intensity;
            light.range = range;
            light.shadows = LightShadows.Soft;
            light.lightmapBakeType = bakeType;
        }

        static void MarkStatic(GameObject target)
        {
            GameObjectUtility.SetStaticEditorFlags(target,
                StaticEditorFlags.BatchingStatic | StaticEditorFlags.OccluderStatic |
                StaticEditorFlags.OccludeeStatic | StaticEditorFlags.ContributeGI);
        }

        [MenuItem("Tools/Lab3/Собрать плеер")]
        public static void BuildPlayer()
        {
            Directory.CreateDirectory("Builds/Lab3");
            var options = new BuildPlayerOptions
            {
                scenes = new[] { ScenePath },
                locationPathName = Path.GetFullPath("Builds/Lab3/Lab3.exe"),
                target = BuildTarget.StandaloneWindows64,
                options = BuildOptions.Development
            };

            var report = BuildPipeline.BuildPlayer(options);
            Debug.Log("[Lab3] build: " + report.summary.result);
        }
    }
}
