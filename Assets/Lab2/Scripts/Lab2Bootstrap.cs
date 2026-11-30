using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Lab2
{
    /// <summary>
    /// Точка входа прототипа: собирает сцену кодом, асинхронно грузит префабы,
    /// создаёт пулы и запускает игровой цикл. Второстепенный эффект попадания
    /// грузится лениво — при первом попадании.
    /// </summary>
    public sealed class Lab2Bootstrap : MonoBehaviour
    {
        public static Lab2Bootstrap Instance { get; private set; }

        public ObjectPool<Bullet> BulletPool { get; private set; }
        public ObjectPool<Target> TargetPool { get; private set; }
        public ObjectPool<HitEffect> EffectPool { get; private set; }

        readonly List<Bullet> _bullets = new List<Bullet>();
        readonly List<Target> _targets = new List<Target>();
        readonly ComputeCache _cache = new ComputeCache();

        Transform _poolRoot;
        Transform _player;
        bool _ready;
        bool _lazyEffectRequested;
        bool _captureMode;
        float _spawnTimer;
        const float SpawnInterval = 1.1f;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void DisableVoxelWorld()
        {
            // В сцене Lab2 воксельный мир не нужен: отключаем автозапуск VoxelBootstrap.
            Voxels.VoxelBootstrap.AutoStart = false;
        }

        void Awake()
        {
            Instance = this;
            _captureMode = System.Array.IndexOf(System.Environment.GetCommandLineArgs(), "-lab2capture") >= 0;

            Application.runInBackground = true;
            QualitySettings.vSyncCount = 0;

#if UNITY_EDITOR
            UnityEditor.EditorApplication.isPaused = false;
#endif

            BuildScene();
            StartCoroutine(LoadAndStart());

            if (_captureMode)
                StartCoroutine(AutoFireRoutine());
        }

        void BuildScene()
        {
            gameObject.AddComponent<GameManager>();

            _poolRoot = new GameObject("Pool").transform;

            var ground = GameObject.CreatePrimitive(PrimitiveType.Plane);
            ground.name = "Ground";
            ground.transform.localScale = new Vector3(4f, 1f, 4f);
            ground.GetComponent<Renderer>().sharedMaterial = CreateMaterial("Ground", new Color(0.10f, 0.12f, 0.16f));

            var player = GameObject.CreatePrimitive(PrimitiveType.Capsule);
            player.name = "Player";
            player.transform.position = new Vector3(0f, 0.8f, -8f);
            player.transform.localScale = new Vector3(0.8f, 0.8f, 0.8f);
            player.GetComponent<Renderer>().sharedMaterial = CreateMaterial("Player", new Color(0.20f, 0.80f, 0.45f));
            Object.Destroy(player.GetComponent<Collider>());
            player.AddComponent<PlayerControllerLab2>();
            _player = player.transform;

            var cameraObject = new GameObject("Main Camera");
            cameraObject.tag = "MainCamera";
            var camera = cameraObject.AddComponent<Camera>();
            camera.transform.position = new Vector3(0f, 15f, -20f);
            camera.transform.rotation = Quaternion.Euler(28f, 0f, 0f);
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = new Color(0.02f, 0.03f, 0.05f);
            AddHdrpComponent(cameraObject, "UnityEngine.Rendering.HighDefinition.HDAdditionalCameraData, Unity.RenderPipelines.HighDefinition.Runtime");

            var lightObject = new GameObject("Directional Light");
            var light = lightObject.AddComponent<Light>();
            light.type = LightType.Directional;
            light.intensity = 1.5f;
            light.transform.rotation = Quaternion.Euler(50f, -30f, 0f);
            AddHdrpComponent(lightObject, "UnityEngine.Rendering.HighDefinition.HDAdditionalLightData, Unity.RenderPipelines.HighDefinition.Runtime");

            Hud.Create();
        }

        static void AddHdrpComponent(GameObject target, string typeName)
        {
            System.Type type = System.Type.GetType(typeName);
            if (type != null && target.GetComponent(type) == null)
                target.AddComponent(type);
        }

        Material CreateMaterial(string name, Color color)
        {
            Shader shader = Shader.Find("HDRP/Lit");
            if (shader == null)
                shader = Shader.Find("Standard");

            var material = new Material(shader) { name = name };
            if (material.HasProperty("_BaseColor"))
                material.SetColor("_BaseColor", color);
            if (material.HasProperty("_Color"))
                material.SetColor("_Color", color);
            return material;
        }

        IEnumerator LoadAndStart()
        {
            AssetLoader loader = gameObject.AddComponent<AssetLoader>();

            GameObject bulletAsset = null;
            GameObject targetAsset = null;

            yield return loader.LoadAsync<GameObject>("Bullet", asset => bulletAsset = asset);
            yield return loader.LoadAsync<GameObject>("Target", asset => targetAsset = asset);

            Bullet bulletPrefab = bulletAsset != null ? bulletAsset.GetComponent<Bullet>() : null;
            Target targetPrefab = targetAsset != null ? targetAsset.GetComponent<Target>() : null;

            BulletPool = new ObjectPool<Bullet>(bulletPrefab, _poolRoot, 32);
            TargetPool = new ObjectPool<Target>(targetPrefab, _poolRoot, 16);

            Lab2Benchmark.Run(bulletPrefab, 2000);

            if (_captureMode)
                StartCoroutine(CaptureRoutine());

            _ready = true;
            SpawnTarget();
        }

        IEnumerator CaptureRoutine()
        {
            string dir = null;
            string[] args = System.Environment.GetCommandLineArgs();
            for (int i = 0; i < args.Length - 1; i++)
                if (args[i] == "-lab2out")
                    dir = args[i + 1];

            if (string.IsNullOrEmpty(dir))
                dir = System.IO.Path.Combine(System.IO.Directory.GetCurrentDirectory(), "Docs", "lab2", "captures");

            System.IO.Directory.CreateDirectory(dir);

            yield return new WaitForSeconds(4f);
            ScreenCapture.CaptureScreenshot(System.IO.Path.Combine(dir, "game_01.png"));
            yield return new WaitForSeconds(3f);
            ScreenCapture.CaptureScreenshot(System.IO.Path.Combine(dir, "game_02.png"));
            yield return new WaitForSeconds(2f);
            ScreenCapture.CaptureScreenshot(System.IO.Path.Combine(dir, "game_03.png"));
            UnityEngine.Debug.Log("[Lab2] скриншоты сохранены: " + dir);

            yield return new WaitForSeconds(1f);
            Application.Quit();
        }

        IEnumerator AutoFireRoutine()
        {
            yield return new WaitForSeconds(1.5f);

            while (true)
            {
                if (_player != null)
                    Fire(_player.position + Vector3.forward * 0.9f);
                yield return new WaitForSeconds(0.15f);
            }
        }

        void Update()
        {
            if (!_ready)
                return;

            if (GameManager.Instance.IsGameOver)
            {
                Keyboard keyboard = Keyboard.current;
                if (keyboard != null && keyboard.rKey.wasPressedThisFrame)
                    Restart();
                return;
            }

            _spawnTimer -= Time.deltaTime;
            if (_spawnTimer <= 0f)
            {
                _spawnTimer = SpawnInterval;
                SpawnTarget();
            }

            UpdateBullets();
        }

        void SpawnTarget()
        {
            float noise = _cache.Sample(Random.Range(0, ComputeCache.Size), Random.Range(0, ComputeCache.Size));
            float x = _captureMode ? Random.Range(-2.5f, 2.5f) : Mathf.Lerp(-9f, 9f, noise);

            Target target = TargetPool.Get(new Vector3(x, 1.2f, 22f), Quaternion.identity);
            _targets.Add(target);
            GameManager.Instance.RegisterTarget();
        }

        public void Fire(Vector3 position)
        {
            if (BulletPool == null)
                return;

            Bullet bullet = BulletPool.Get(position, Quaternion.identity);
            _bullets.Add(bullet);
        }

        public void ReleaseBullet(Bullet bullet)
        {
            if (_bullets.Remove(bullet))
                BulletPool.Release(bullet);
        }

        public void ReleaseEffect(HitEffect effect)
        {
            if (EffectPool != null)
                EffectPool.Release(effect);
        }

        public void OnTargetReachedBase(Target target)
        {
            if (!_targets.Remove(target))
                return;

            TargetPool.Release(target);
            GameManager.Instance.LoseLife();
        }

        void UpdateBullets()
        {
            for (int b = _bullets.Count - 1; b >= 0; b--)
            {
                Bullet bullet = _bullets[b];
                if (bullet == null || !bullet.IsAlive)
                {
                    _bullets.RemoveAt(b);
                    continue;
                }

                Vector3 bulletPosition = bullet.transform.position;

                for (int t = _targets.Count - 1; t >= 0; t--)
                {
                    Target target = _targets[t];
                    if (Vector3.Distance(bulletPosition, target.transform.position) > 1.3f)
                        continue;

                    _targets.RemoveAt(t);
                    TargetPool.Release(target);
                    _bullets.RemoveAt(b);
                    BulletPool.Release(bullet);
                    GameManager.Instance.AddScore(10);
                    SpawnHitEffect(target.transform.position);
                    break;
                }
            }
        }

        void SpawnHitEffect(Vector3 position)
        {
            if (EffectPool != null)
            {
                EffectPool.Get(position, Quaternion.identity);
                return;
            }

            if (_lazyEffectRequested)
                return;

            _lazyEffectRequested = true;
            AssetLoader.Instance.GetLazy<GameObject>("HitEffect", asset =>
            {
                HitEffect prefab = asset != null ? asset.GetComponent<HitEffect>() : null;
                if (prefab == null)
                {
                    _lazyEffectRequested = false;
                    return;
                }

                EffectPool = new ObjectPool<HitEffect>(prefab, _poolRoot, 8);
                EffectPool.Get(position, Quaternion.identity);
            });
        }

        void Restart()
        {
            for (int i = _bullets.Count - 1; i >= 0; i--)
                BulletPool.Release(_bullets[i]);
            for (int i = _targets.Count - 1; i >= 0; i--)
                TargetPool.Release(_targets[i]);

            _bullets.Clear();
            _targets.Clear();
            GameManager.Instance.Restart();
            _spawnTimer = 0f;
        }
    }
}
