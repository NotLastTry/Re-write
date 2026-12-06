using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.HighDefinition;

namespace Voxels
{
    /// <summary>
    /// BSL-подобный визуальный стек для HDRP: солнце, туман, экспозиция,
    /// цветокоррекция, tonemapping, bloom, виньетка, хроматическая аберрация,
    /// зерно и вода. Все параметры настраиваются в инспекторе.
    ///
    /// Это не порт шейдеров BSL (он написан под Minecraft/OptiFine), а
    /// воспроизведение его ключевых эффектов средствами HDRP.
    /// </summary>
    [RequireComponent(typeof(Volume))]
    public sealed class BSLEnvironment : MonoBehaviour
    {
        [Header("Солнце")]
        [Tooltip("Направленный свет, который двигает солнце.")]
        [SerializeField] Light _sun;

        [SerializeField, Range(0f, 8f)] float _sunIntensity = 1.2f;
        [SerializeField] Color _sunColor = new Color(1f, 0.96f, 0.9f);

        [Header("Атмосфера")]
        [SerializeField] bool _fogEnabled = true;
        [SerializeField] Color _fogColor = new Color(0.55f, 0.65f, 0.78f);
        [SerializeField, Range(1f, 2000f)] float _fogDistance = 240f;
        [SerializeField] float _fogHeight = 0f;
        [SerializeField, Range(10f, 4000f)] float _fogMaxDistance = 1000f;

        [Header("Небо")]
        [SerializeField] bool _skyEnabled = true;
        [SerializeField] SkyType _skyType = SkyType.Gradient;
        [SerializeField] Color _skyTop = new Color(0.10f, 0.25f, 0.55f);
        [SerializeField] Color _skyMiddle = new Color(0.45f, 0.65f, 0.86f);
        [SerializeField] Color _skyBottom = new Color(0.75f, 0.78f, 0.80f);
        [SerializeField, Range(0f, 10f)] float _skyGradientDiffusion = 1f;
        [SerializeField] Color _skyGroundTint = new Color(0.12f, 0.10f, 0.09f);
        [SerializeField] Color _skyHorizonTint = Color.white;
        [SerializeField] Color _skyZenithTint = Color.white;

        [Header("Облака")]
        [SerializeField] bool _cloudsEnabled;
        [SerializeField, Range(100f, 5000f)] float _cloudsBottomAltitude = 1200f;
        [SerializeField, Range(100f, 5000f)] float _cloudsAltitudeRange = 2000f;
        [SerializeField, Range(0f, 1f)] float _cloudsDensity = 0.4f;
        [SerializeField, Range(0f, 1f)] float _cloudsShapeFactor = 0.9f;
        [SerializeField] Color _cloudsScatteringTint = Color.black;
        [SerializeField, Range(0f, 1f)] float _cloudsAmbientDimmer = 1f;
        [SerializeField] bool _cloudsShadows;

        [Header("SSAO")]
        [SerializeField] bool _ssaoEnabled = true;
        [SerializeField, Range(0f, 4f)] float _ssaoIntensity = 0.6f;
        [SerializeField, Range(0.25f, 5f)] float _ssaoRadius = 2f;
        [SerializeField, Range(0f, 1f)] float _ssaoDirectLighting = 0.2f;

        [Header("Volumetric Fog")]
        [SerializeField] bool _volumetricFogEnabled;
        [SerializeField] Color _volumetricFogAlbedo = Color.white;
        [SerializeField, Range(-1f, 1f)] float _volumetricFogAnisotropy = 0.4f;
        [SerializeField, Range(1f, 500f)] float _volumetricFogDistance = 64f;
        [SerializeField, Range(0f, 2f)] float _volumetricFogScattering = 0.5f;

        [Header("Экспозиция и цвет")]
        [SerializeField, Range(-10f, 10f)] float _exposure = 0f;
        [SerializeField, Range(-100f, 100f)] float _contrast = 8f;
        [SerializeField, Range(-100f, 100f)] float _saturation = 6f;
        [SerializeField, Range(-100f, 100f)] float _temperature = 3f;
        [SerializeField, Range(-100f, 100f)] float _tint = 0f;
        [SerializeField] Color _colorFilter = Color.white;

        [Header("Tonemapping")]
        [SerializeField] TonemappingMode _tonemapping = TonemappingMode.ACES;

        [Header("Эффекты")]
        [SerializeField, Range(0f, 1f)] float _bloom = 0.12f;
        [SerializeField, Range(0f, 8f)] float _bloomThreshold = 1.1f;
        [SerializeField, Range(0f, 1f)] float _bloomScatter = 0.7f;
        [SerializeField, Range(0f, 1f)] float _vignette = 0.12f;
        [SerializeField, Range(0.01f, 1f)] float _vignetteSmoothness = 0.4f;
        [SerializeField, Range(0f, 1f)] float _chromaticAberration = 0.04f;
        [SerializeField, Range(0f, 1f)] float _filmGrain = 0.05f;

        [Header("Вода")]
        [Tooltip("Материал воды (Assets/Voxels/Water.mat). Необязательно.")]
        [SerializeField] Material _waterMaterial;

        [SerializeField] Color _waterColor = new Color(0.08f, 0.26f, 0.48f);
        [SerializeField, Range(0f, 1f)] float _waterAlpha = 0.42f;
        [SerializeField, Range(0f, 1f)] float _waterSmoothness = 0.35f;
        [SerializeField] Texture _waterNormalMap;
        [SerializeField] bool _generateWaves = true;
        [SerializeField, Range(0f, 2f)] float _waterNormalScale = 0.6f;
        [Tooltip("Скорость прокрутки нормалей воды по X/Z.")]
        [SerializeField] Vector2 _waterFlow = new Vector2(0.01f, 0.018f);

        Volume _volume;
        VolumeProfile _profile;
        Fog _fog;
        Exposure _exposureOverride;
        ColorAdjustments _colorAdjustments;
        WhiteBalance _whiteBalance;
        Tonemapping _tonemappingOverride;
        Bloom _bloomOverride;
        Vignette _vignetteOverride;
        ChromaticAberration _chromaticAberrationOverride;
        FilmGrain _filmGrainOverride;
        VisualEnvironment _visualEnvironment;
        GradientSky _gradientSky;
        PhysicallyBasedSky _physicallyBasedSky;
        VolumetricClouds _clouds;
        ScreenSpaceAmbientOcclusion _ssao;

        void Awake()
        {
            BuildVolume();
            Apply();
        }

        void OnEnable()
        {
            if (_volume != null)
                Apply();
        }

        void OnValidate()
        {
            if (Application.isPlaying && _volume != null)
                Apply();
        }

        void Update()
        {
            if (_waterMaterial == null || _waterNormalMap == null)
                return;

            if (!_waterMaterial.HasProperty("_NormalMap"))
                return;

            Vector2 offset = _waterMaterial.GetTextureOffset("_NormalMap");
            offset += _waterFlow * Time.deltaTime;
            _waterMaterial.SetTextureOffset("_NormalMap", offset);
        }

        void BuildVolume()
        {
            _volume = GetComponent<Volume>();

            if (_volume == null)
                _volume = gameObject.AddComponent<Volume>();

            _volume.isGlobal = true;
            _volume.priority = 50f;
            _volume.weight = 1f;

            _profile = ScriptableObject.CreateInstance<VolumeProfile>();
            _profile.name = "BSL Environment Profile";
            _volume.sharedProfile = _profile;

            _fog = _profile.Add<Fog>(true);
            _exposureOverride = _profile.Add<Exposure>(true);
            _colorAdjustments = _profile.Add<ColorAdjustments>(true);
            _whiteBalance = _profile.Add<WhiteBalance>(true);
            _tonemappingOverride = _profile.Add<Tonemapping>(true);
            _bloomOverride = _profile.Add<Bloom>(true);
            _vignetteOverride = _profile.Add<Vignette>(true);
            _chromaticAberrationOverride = _profile.Add<ChromaticAberration>(true);
            _filmGrainOverride = _profile.Add<FilmGrain>(true);

            _visualEnvironment = _profile.Add<VisualEnvironment>(true);
        }

        void EnsureGradientSky()
        {
            if (_gradientSky == null)
                _gradientSky = _profile.Add<GradientSky>(true);
        }

        void EnsurePhysicallyBasedSky()
        {
            if (_physicallyBasedSky == null)
                _physicallyBasedSky = _profile.Add<PhysicallyBasedSky>(true);
        }

        void EnsureClouds()
        {
            if (_clouds == null)
                _clouds = _profile.Add<VolumetricClouds>(true);
        }

        void EnsureSsao()
        {
            if (_ssao == null)
                _ssao = _profile.Add<ScreenSpaceAmbientOcclusion>(true);
        }

        void Apply()
        {
            if (_profile == null)
                BuildVolume();

            if (_sun != null)
            {
                _sun.color = _sunColor;
                _sun.intensity = _sunIntensity;
            }

            _fog.enabled.Override(_fogEnabled);
            _fog.colorMode.Override(FogColorMode.ConstantColor);
            _fog.color.Override(_fogColor);
            _fog.meanFreePath.Override(_fogDistance);
            _fog.baseHeight.Override(_fogHeight - 500f);
            _fog.maximumHeight.Override(_fogHeight + 500f);
            _fog.maxFogDistance.Override(_fogMaxDistance);

            _exposureOverride.mode.Override(ExposureMode.Fixed);
            _exposureOverride.fixedExposure.Override(_exposure);
            _exposureOverride.compensation.Override(0f);

            _colorAdjustments.contrast.Override(_contrast);
            _colorAdjustments.saturation.Override(_saturation);
            _colorAdjustments.colorFilter.Override(_colorFilter);

            _whiteBalance.temperature.Override(_temperature);
            _whiteBalance.tint.Override(_tint);

            _tonemappingOverride.mode.Override(_tonemapping);

            _bloomOverride.intensity.Override(_bloom);
            _bloomOverride.threshold.Override(_bloomThreshold);
            _bloomOverride.scatter.Override(_bloomScatter);

            _vignetteOverride.intensity.Override(_vignette);
            _vignetteOverride.smoothness.Override(_vignetteSmoothness);
            _vignetteOverride.color.Override(Color.black);

            _chromaticAberrationOverride.intensity.Override(_chromaticAberration);
            _filmGrainOverride.intensity.Override(_filmGrain);

            _visualEnvironment.skyType.Override(_skyEnabled ? (int)_skyType : 0);

            if (_skyEnabled && _skyType == SkyType.Gradient)
            {
                EnsureGradientSky();
                _gradientSky.top.Override(_skyTop);
                _gradientSky.middle.Override(_skyMiddle);
                _gradientSky.bottom.Override(_skyBottom);
                _gradientSky.gradientDiffusion.Override(_skyGradientDiffusion);
            }
            else if (_skyEnabled && _skyType == SkyType.PhysicallyBased)
            {
                EnsurePhysicallyBasedSky();
                _physicallyBasedSky.groundTint.Override(_skyGroundTint);
                _physicallyBasedSky.horizonTint.Override(_skyHorizonTint);
                _physicallyBasedSky.zenithTint.Override(_skyZenithTint);
            }

            if (_cloudsEnabled)
            {
                EnsureClouds();
                _clouds.enable.Override(true);
                _clouds.bottomAltitude.Override(_cloudsBottomAltitude);
                _clouds.altitudeRange.Override(_cloudsAltitudeRange);
                _clouds.densityMultiplier.Override(_cloudsDensity);
                _clouds.shapeFactor.Override(_cloudsShapeFactor);
                _clouds.scatteringTint.Override(_cloudsScatteringTint);
                _clouds.ambientLightProbeDimmer.Override(_cloudsAmbientDimmer);
                _clouds.shadows.Override(_cloudsShadows);
            }
            else if (_clouds != null)
            {
                _clouds.enable.Override(false);
            }

            if (_ssaoEnabled)
            {
                EnsureSsao();
                _ssao.intensity.Override(_ssaoIntensity);
                _ssao.radius.Override(_ssaoRadius);
                _ssao.directLightingStrength.Override(_ssaoDirectLighting);
            }
            else if (_ssao != null)
            {
                _ssao.intensity.Override(0f);
            }

            _fog.enableVolumetricFog.Override(_volumetricFogEnabled);
            _fog.albedo.Override(_volumetricFogAlbedo);
            _fog.anisotropy.Override(_volumetricFogAnisotropy);
            _fog.depthExtent.Override(_volumetricFogDistance);
            _fog.multipleScatteringIntensity.Override(_volumetricFogScattering);

            ApplyWater();
        }

        void ApplyWater()
        {
            if (_waterMaterial == null)
                return;

            if (_waterNormalMap == null && _generateWaves)
                _waterNormalMap = CreateWaterNormalMap();

            if (_waterMaterial.HasProperty("_BaseColor"))
            {
                Color color = _waterColor;
                color.a = _waterAlpha;
                _waterMaterial.SetColor("_BaseColor", color);
            }

            if (_waterMaterial.HasProperty("_Smoothness"))
                _waterMaterial.SetFloat("_Smoothness", _waterSmoothness);

            if (_waterNormalMap != null && _waterMaterial.HasProperty("_NormalMap"))
            {
                _waterMaterial.SetTexture("_NormalMap", _waterNormalMap);

                if (_waterMaterial.HasProperty("_NormalScale"))
                    _waterMaterial.SetFloat("_NormalScale", _waterNormalScale);
            }
        }

        Texture2D CreateWaterNormalMap()
        {
            const int size = 256;
            var texture = new Texture2D(size, size, TextureFormat.RGBA32, true, true)
            {
                name = "BSL Water Normal",
                wrapMode = TextureWrapMode.Repeat,
                filterMode = FilterMode.Bilinear
            };

            var heights = new float[size * size];

            for (int y = 0; y < size; y++)
            {
                for (int x = 0; x < size; x++)
                {
                    float u = x * 0.045f;
                    float v = y * 0.045f;
                    heights[y * size + x] =
                        Mathf.PerlinNoise(u, v) * 0.6f +
                        Mathf.PerlinNoise(u * 2.3f + 17f, v * 2.3f + 31f) * 0.4f;
                }
            }

            var pixels = new Color32[size * size];
            const float strength = 2.5f;

            for (int y = 0; y < size; y++)
            {
                for (int x = 0; x < size; x++)
                {
                    float left = heights[y * size + ((x - 1 + size) % size)];
                    float right = heights[y * size + ((x + 1) % size)];
                    float down = heights[((y - 1 + size) % size) * size + x];
                    float up = heights[((y + 1) % size) * size + x];

                    var normal = new Vector3(
                        (left - right) * strength,
                        (down - up) * strength,
                        1f).normalized;

                    pixels[y * size + x] = new Color32(
                        (byte)((normal.x * 0.5f + 0.5f) * 255f),
                        (byte)((normal.y * 0.5f + 0.5f) * 255f),
                        (byte)((normal.z * 0.5f + 0.5f) * 255f),
                        255);
                }
            }

            texture.SetPixels32(pixels);
            texture.Apply();
            return texture;
        }

        void OnDestroy()
        {
            if (_profile != null)
                Destroy(_profile);
        }
    }
}
