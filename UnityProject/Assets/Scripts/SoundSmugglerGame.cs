using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.UI;

namespace SoundSmuggler
{
    public enum GuardMode { Patrol, Investigate, Alert }
    public enum SoundPattern { Loop, Pulse, Command }

    public sealed class SoundToken
    {
        public string id;
        public string displayName;
        public Color color;
        public float radius;
        public float duration;
        public AudioClip clip;
        public string identity;
        public string pattern;
        public int intensity;

        public SoundToken Clone()
        {
            return (SoundToken)MemberwiseClone();
        }

        public float IntensityMultiplier => intensity == 1 ? .55f : intensity == 2 ? 1f : 1.55f;
    }

    public struct NoiseEvent
    {
        public Vector3 position;
        public float radius;
        public string id;
        public NoiseEvent(Vector3 position, float radius, string id)
        {
            this.position = position;
            this.radius = radius;
            this.id = id;
        }
    }

    public static class NoiseBus
    {
        public static event Action<NoiseEvent> Heard;
        public static void Emit(Vector3 position, float radius, string id)
        {
            Heard?.Invoke(new NoiseEvent(position, radius, id));
            PulseFx.Spawn(position, radius, id == "song" ? GamePalette.Magenta : GamePalette.Cyan);
        }
    }

    public static class GamePalette
    {
        public static readonly Color Ink = new Color(0.025f, 0.035f, 0.045f);
        public static readonly Color Wall = new Color(0.12f, 0.14f, 0.16f);
        public static readonly Color Floor = new Color(0.055f, 0.065f, 0.075f);
        public static readonly Color Cyan = new Color(0.05f, 0.9f, 0.95f);
        public static readonly Color Orange = new Color(1f, 0.43f, 0.12f);
        public static readonly Color Red = new Color(1f, 0.11f, 0.16f);
        public static readonly Color Magenta = new Color(1f, 0.08f, 0.62f);
        public static readonly Color Violet = new Color(.45f, .2f, 1f);
        public static readonly Color Ivory = new Color(0.88f, 0.9f, 0.86f);
    }

    public sealed class SoundSmugglerBootstrap : MonoBehaviour
    {
        public static SoundSmugglerBootstrap Instance { get; private set; }
        public PlayerController player;
        public GuardController guard;
        public bool songCollected;
        public bool alarmSilenced;
        public bool acousticRoutingEnabled;
        public int archiveNodesSolved;
        public bool archiveVaultUnlocked;
        public bool completed;
        public bool started;
        public bool paused;
        public bool failed;
        public string failMessage = "";
        public string objective = "找到并抽取青色机械声";
        public int soundsCaptured;
        public int soundsReleased;
        public int soundEdits;
        public float deckHeat;
        public int releaseChain;
        float lastReleaseTime = -20f;
        public float securityHeat;
        public float peakSecurity;
        public int overloads;
        public int cipherRejects;
        public Vector3 lastKnownIntruderPosition;
        public int SecurityLevel => securityHeat >= .72f ? 3 : securityHeat >= .38f ? 2 : securityHeat >= .08f ? 1 : 0;
        public float Security01 => Mathf.Clamp01(securityHeat);
        public float runStartedAt;
        public float completionTime;
        public string transmission = "";
        public float transmissionUntil;
        public bool subtitlesEnabled = true;
        public bool cameraMotionEnabled = true;
        public float masterVolume = .82f;
        public Vector3 checkpointPosition = new Vector3(0, 1f, -3.5f);
        public string checkpointName = "走私入口";
        public int recoveries;
        Material wallMat, floorMat, cyanMat, orangeMat, magentaMat, redMat, ivoryMat;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void EnsureGame()
        {
            UnityEngine.SceneManagement.SceneManager.sceneLoaded -= OnChapterSceneLoaded;
            UnityEngine.SceneManagement.SceneManager.sceneLoaded += OnChapterSceneLoaded;
            string scene = UnityEngine.SceneManagement.SceneManager.GetActiveScene().name;
            // These scenes own their initialization. Never inject legacy geometry,
            // lighting or a second player into the native ZH01 environment/tests.
            // Keep an explicit allowlist so existing legacy entry points still work.
            if (scene == "ZH01_InternalRoamValidation" ||
                scene == "ZH01_Environment" ||
                scene == "ZH01_Environment_Review" ||
                scene == "ZH01_Environment_PhysicsReview" ||
                scene == "ZhouChapter01") return;
            var args = Environment.GetCommandLineArgs();
            if (scene == "ArchiveMenu") { ArchiveFrontEnd.Ensure(); return; }
            if (scene == "ArchiveTutorial") { ArchiveFrontEnd.Ensure(); if (!FindObjectOfType<ArchiveTutorial>()) new GameObject("Safe tutorial").AddComponent<ArchiveTutorial>(); return; }
            // BroadcastSpineFinale is the MOD-09 migration copy: retain chapter-2 mechanics while its catalog identity is MOD-09.
            int chapter = scene == "SilentTenement" ? 1 : scene == "BroadcastSpine" || scene == "BroadcastSpineFinale" ? 2 : scene == "UnheardMuseum" ? 3 : 0;
            if (scene == "BroadcastSpineFinale") ModernFinaleGraybox.Ensure();
            if (!startupArgsConsumed && scene == "VerticalSlice" && Array.Exists(args, a => a == "-chapter2")) chapter = 2;
            if (!startupArgsConsumed && scene == "VerticalSlice" && Array.Exists(args, a => a == "-chapter3")) chapter = 3;
            startupArgsConsumed = true;
            if (chapter != 0) { if (FindObjectOfType<ChapterExpedition>() == null) ChapterExpedition.Launch(chapter); return; }
            if (FindObjectOfType<SoundSmugglerBootstrap>() == null)
                new GameObject("SoundSmugglerBootstrap").AddComponent<SoundSmugglerBootstrap>();
            if (Array.Exists(args, a => a == "-chaptertransitiontest") && FindObjectOfType<ChapterTransitionTest>() == null)
                new GameObject("Chapter transition test").AddComponent<ChapterTransitionTest>();
        }
        static bool startupArgsConsumed;
        static void OnChapterSceneLoaded(UnityEngine.SceneManagement.Scene scene, UnityEngine.SceneManagement.LoadSceneMode mode) { EnsureGame(); }

        void Awake()
        {
            if (Instance != null && Instance != this) { Destroy(gameObject); return; }
            Instance = this;
            Build();
        }

        Material Mat(Color color, float emission = 0f)
        {
            var shader = Shader.Find("SoundSmuggler/Lit");
            var mat = new Material(shader);
            mat.color = color;
            if (emission > 0f)
            {
                mat.SetColor("_EmissionColor", color * emission);
            }
            return mat;
        }

        GameObject Box(string name, Vector3 pos, Vector3 scale, Material mat, Transform parent = null)
        {
            var go = GameObject.CreatePrimitive(PrimitiveType.Cube);
            go.name = name;
            go.transform.SetParent(parent);
            go.transform.position = pos;
            go.transform.localScale = scale;
            go.GetComponent<Renderer>().material = mat;
            return go;
        }

        void Build()
        {
            Time.timeScale = 1f;
            Application.targetFrameRate = 120;
            RenderSettings.ambientLight = new Color(0.18f, 0.2f, 0.24f);
            RenderSettings.fog = true;
            RenderSettings.fogColor = new Color(0.025f, 0.04f, 0.055f);
            RenderSettings.fogMode = FogMode.Exponential;
            RenderSettings.fogDensity = 0.018f;

            wallMat = Mat(GamePalette.Wall);
            floorMat = Mat(GamePalette.Floor);
            cyanMat = Mat(GamePalette.Cyan, 1.8f);
            orangeMat = Mat(GamePalette.Orange, 1.1f);
            magentaMat = Mat(GamePalette.Magenta, 2.2f);
            redMat = Mat(GamePalette.Red, 1.8f);
            ivoryMat = Mat(GamePalette.Ivory);

            var sun = new GameObject("Key Light").AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.intensity = 0.7f;
            sun.color = new Color(0.58f, 0.72f, 0.9f);
            sun.transform.rotation = Quaternion.Euler(42f, -28f, 0f);

            BuildArchitecture();
            BuildAtmosphere();
            BuildVisualPass();
            BuildSecurityNetworkVisuals();
            BuildLockdownSystem();
            BuildMaintenanceLayer();
            BuildPlayer();
            BuildSoundTerminal();
            BuildUtilitySounds();
            BuildGuard();
            BuildSilenceWarden();
            BuildTuner();
            BuildAlarmTerminal();
            BuildArchiveCipher();
            BuildSong();
            BuildExit();
            BuildCheckpoints();
            gameObject.AddComponent<GameHud>();
            gameObject.AddComponent<CanvasHud>();
            gameObject.AddComponent<SecurityAudioDirector>();
            player.enabled = false;
            subtitlesEnabled = PlayerPrefs.GetInt("ss_subtitles", 1) == 1;
            cameraMotionEnabled = PlayerPrefs.GetInt("ss_camera_motion", 1) == 1;
            masterVolume = PlayerPrefs.GetFloat("ss_master_volume", .82f);
            if (Array.Exists(Environment.GetCommandLineArgs(), arg => arg == "-smoketest"))
            {
                started = true;
                player.enabled = true;
                gameObject.AddComponent<SmokeTestRunner>();
            }
            else if (Array.Exists(Environment.GetCommandLineArgs(), arg => arg == "-capturegallery"))
            {
                gameObject.AddComponent<GalleryCaptureRunner>();
            }
        }

        void Update()
        {
            if (!started && Input.GetKeyDown(KeyCode.F2)) { UnityEngine.SceneManagement.SceneManager.LoadScene("BroadcastSpine"); return; }
            if (!started && Input.GetKeyDown(KeyCode.F3)) { UnityEngine.SceneManagement.SceneManager.LoadScene("UnheardMuseum"); return; }
            deckHeat = Mathf.MoveTowards(deckHeat, 0f, Time.deltaTime * .075f);
            float securityDecay = SecurityLevel >= 3 ? .018f : .035f;
            securityHeat = Mathf.MoveTowards(securityHeat, 0f, Time.deltaTime * securityDecay);
            if (releaseChain > 0 && Time.time - lastReleaseTime > 4f) releaseChain = 0;
            if (started && !paused && !failed && !completed && deckHeat >= 1f)
            {
                overloads++;
                deckHeat = .64f;
                releaseChain = 0;
                NoiseBus.Emit(player.transform.position, 10f, "deck_overload");
                PulseFx.Spawn(player.transform.position, 7f, GamePalette.Red);
                Broadcast("DECK OVERLOAD / 声纹机过载：监听系统已定位当前位置", 3.2f);
                ProceduralAudio.PlayOneShot(player.transform.position, ProceduralAudio.CreateAlarm("Deck Overload", .7f), .55f);
            }
            if (started && Input.GetKeyDown(KeyCode.R))
            {
                Restart();
                return;
            }
            if (!started && Input.anyKeyDown)
            {
                started = true;
                runStartedAt = Time.time;
                player.enabled = true;
                Cursor.lockState = CursorLockMode.Locked;
                Cursor.visible = false;
                Broadcast("走私频道已接通：这里禁止留下任何声音。", 4f);
            }
            if (started && !failed && !completed && Input.GetKeyDown(KeyCode.Escape))
                SetPaused(!paused);
            AudioListener.volume = masterVolume;
        }

        public void SetPaused(bool value)
        {
            paused = value;
            Time.timeScale = paused ? 0f : 1f;
            player.enabled = !paused && started && !failed && !completed;
            Cursor.lockState = paused ? CursorLockMode.None : CursorLockMode.Locked;
            Cursor.visible = paused;
        }

        void BuildArchitecture()
        {
            var root = new GameObject("Architecture").transform;
            Box("Floor", new Vector3(0, -0.25f, 8), new Vector3(22, .5f, 28), floorMat, root);
            Box("WestWall", new Vector3(-11, 2.5f, 8), new Vector3(.5f, 5.5f, 28), wallMat, root);
            Box("EastWall", new Vector3(11, 2.5f, 8), new Vector3(.5f, 5.5f, 28), wallMat, root);
            Box("NorthWall", new Vector3(0, 2.5f, 22), new Vector3(22, 5.5f, .5f), wallMat, root);
            Box("SouthWall", new Vector3(0, 2.5f, -6), new Vector3(22, 5.5f, .5f), wallMat, root);

            Box("EntryPartitionL", new Vector3(-6.5f, 2f, 1), new Vector3(8.5f, 4f, .4f), wallMat, root);
            Box("EntryPartitionR", new Vector3(6.5f, 2f, 1), new Vector3(8.5f, 4f, .4f), wallMat, root);
            var listeningGate = Box("Listening Gate", new Vector3(0, 1.75f, 1), new Vector3(4.5f, 3.5f, .32f), wallMat, root);
            listeningGate.AddComponent<SoundGate>();
            for (int i = -1; i <= 1; i++)
            {
                var gateStrip = Box("Gate Status Strip", new Vector3(i * 1.2f, 1.75f, .79f), new Vector3(.045f, 2.8f, .05f), redMat, root);
                gateStrip.transform.SetParent(listeningGate.transform, true);
                Destroy(gateStrip.GetComponent<Collider>());
            }
            Box("ArchiveWallL", new Vector3(-6f, 2f, 12), new Vector3(7f, 4f, .4f), wallMat, root);
            Box("ArchiveWallR-A", new Vector3(3.35f, 2f, 12), new Vector3(1.7f, 4f, .4f), wallMat, root);
            Box("ArchiveWallR-B", new Vector3(8.45f, 2f, 12), new Vector3(2.1f, 4f, .4f), wallMat, root);
            var voiceGate = Box("VOICE PRINT GATE", new Vector3(5.85f, 1.75f, 12), new Vector3(3.25f, 3.5f, .32f), wallMat, root);
            voiceGate.AddComponent<VoicePrintGate>();
            for (int i = -1; i <= 1; i++)
            {
                var strip = Box("Voice Gate Strip", new Vector3(5.85f + i * .82f, 1.75f, 11.79f),
                    new Vector3(.035f, 2.7f, .045f), orangeMat, root);
                strip.transform.SetParent(voiceGate.transform, true);
                Destroy(strip.GetComponent<Collider>());
            }
            AddLabel("声纹通道 / VOICE ACCESS", new Vector3(5.85f, 3.75f, 11.78f), GamePalette.Orange);
            Box("SideDivider", new Vector3(-3.8f, 2f, 7), new Vector3(.4f, 4f, 8), wallMat, root);

            for (int i = 0; i < 5; i++)
            {
                float ribZ = 3.2f + i * 4.15f;
                Box("Ceiling Rib " + i, new Vector3(0, 4.25f, ribZ), new Vector3(20.5f, .22f, .34f), wallMat, root);
            }

            for (int i = 0; i < 4; i++)
            {
                float shelfZ = 14.1f + i * 1.65f;
                var shelf = Box("Archive Shelf " + i, new Vector3(-7.25f, 1.25f, shelfZ), new Vector3(2.8f, 2.5f, .42f), wallMat, root);
                var shelfLight = Box("Archive Index Light " + i, new Vector3(-5.82f, 1.45f, shelfZ), new Vector3(.06f, 1.65f, .18f), magentaMat, root);
                shelfLight.transform.SetParent(shelf.transform, true);
                Destroy(shelfLight.GetComponent<Collider>());
            }

            for (int i = 0; i < 3; i++)
            {
                var listener = GameObject.CreatePrimitive(PrimitiveType.Sphere);
                listener.name = "Ceiling Listener " + i;
                listener.transform.position = new Vector3(-5f + i * 5f, 3.75f, 6.4f);
                listener.transform.localScale = new Vector3(.72f, .3f, .72f);
                listener.GetComponent<Renderer>().material = orangeMat;
                listener.transform.SetParent(root);
            }

            for (int i = -4; i <= 4; i += 2)
            {
                var strip = Box("FloorSignal", new Vector3(i, .02f, 4.2f), new Vector3(.05f, .02f, 4.5f), cyanMat, root);
                Destroy(strip.GetComponent<Collider>());
            }

            var lampPositions = new[] {
                new Vector3(0,4.3f,-2), new Vector3(-7,4.3f,5), new Vector3(4,4.3f,8),
                new Vector3(-6,4.3f,16), new Vector3(6,4.3f,17)
            };
            foreach (var p in lampPositions)
            {
                var l = new GameObject("Cold Lamp").AddComponent<Light>();
                l.type = LightType.Point; l.range = 10; l.intensity = 2.2f; l.color = GamePalette.Cyan;
                l.transform.position = p;
            }

            var decoy = Box("DECOY RECEIVER", new Vector3(-7.3f, .6f, 8.3f), new Vector3(1.4f, 1.2f, 1.4f), orangeMat);
            decoy.AddComponent<DecoyMarker>();
            AddLabel("诱饵扬声器", new Vector3(-7.3f, 1.7f, 8.3f), GamePalette.Orange);
            AddLabel("档案室 / ARCHIVE", new Vector3(4.8f, 3f, 12.15f), GamePalette.Magenta);
        }

        void BuildAtmosphere()
        {
            var root = new GameObject("Environmental Storytelling").transform;

            for (int i = 0; i < 11; i++)
            {
                float z = -3.5f + i * 2.25f;
                var conduit = Box("Listening Conduit " + i, new Vector3(8.85f, 3.72f, z),
                    new Vector3(.18f, .18f, 1.92f), i % 4 == 0 ? orangeMat : wallMat, root);
                Destroy(conduit.GetComponent<Collider>());
                if (i % 4 == 0) conduit.AddComponent<SignalOscillator>();
            }

            for (int i = 0; i < 9; i++)
            {
                float z = -.8f + i * 2.35f;
                float x = i < 4 ? Mathf.Lerp(-4.8f, -1.2f, i / 3f) : Mathf.Lerp(-1.2f, 4.7f, (i - 4) / 4f);
                var marker = Box("Contraband Route " + i, new Vector3(x, .018f, z),
                    new Vector3(.72f, .025f, .055f), i < 4 ? cyanMat : magentaMat, root);
                marker.transform.rotation = Quaternion.Euler(0, i < 4 ? -18f : 18f, 0);
                Destroy(marker.GetComponent<Collider>());
            }

            for (int i = 0; i < 5; i++)
            {
                float x = -7.8f + i * 3.9f;
                var pillar = Box("Memory Monolith " + i, new Vector3(x, 1.65f, 19.2f),
                    new Vector3(1.15f, 3.3f, .7f), wallMat, root);
                var slit = Box("Memory Slit " + i, new Vector3(x, 1.72f, 18.82f),
                    new Vector3(.08f, 2.15f, .05f), i == 3 ? magentaMat : cyanMat, root);
                slit.transform.SetParent(pillar.transform, true);
                Destroy(slit.GetComponent<Collider>());
                slit.AddComponent<SignalOscillator>();
            }

            AddLabel("NO UNLICENSED SOUND / 未授权声音禁止存在",
                new Vector3(0, 3.48f, -5.72f), GamePalette.Orange);
            AddLabel("MEMORY IS CONTRABAND / 记忆即违禁品",
                new Vector3(0, 3.45f, 21.12f), GamePalette.Magenta);

            var duct = Box("RESONANCE DUCT", new Vector3(-2.2f, .35f, 8.7f), new Vector3(4.8f, .45f, 1.05f), orangeMat, root);
            var ductSurface = duct.AddComponent<AcousticSurface>();
            ductSurface.surfaceName = "METAL DUCT";
            ductSurface.propagationMultiplier = 2.15f;
            AddLabel("共振管道 ×2.1 / RESONANCE", new Vector3(-2.2f, 1.2f, 8.7f), GamePalette.Orange);

            var absorber = Box("ABSORPTION PAD", new Vector3(5.8f, .08f, 10.3f), new Vector3(3.4f, .12f, 2.1f), ivoryMat, root);
            var absorberSurface = absorber.AddComponent<AcousticSurface>();
            absorberSurface.surfaceName = "ABSORBER";
            absorberSurface.propagationMultiplier = .45f;
            AddLabel("吸音区 ×0.45 / ABSORBER", new Vector3(5.8f, .35f, 10.3f), GamePalette.Ivory);

            var resonator = Box("RESONANT FLOOR", new Vector3(4.9f, .045f, 16.2f), new Vector3(3.6f, .08f, 2.2f), magentaMat, root);
            var resonatorSurface = resonator.AddComponent<AcousticSurface>();
            resonatorSurface.surfaceName = "RESONANT FLOOR";
            resonatorSurface.propagationMultiplier = 1.55f;
        }

        void BuildVisualPass()
        {
            var root = new GameObject("Stage 12 Visual Pass").transform;
            var darkMetal = Mat(new Color(.035f, .05f, .06f));
            var blueMetal = Mat(new Color(.045f, .085f, .105f));

            // Repeated architectural portals establish scale and separate the three gameplay districts.
            float[] portalZ = { -1.2f, 3.1f, 7.4f, 11.6f, 15.2f, 19.6f };
            for (int i = 0; i < portalZ.Length; i++)
            {
                float z = portalZ[i];
                Box("Portal Left " + i, new Vector3(-9.35f, 2.15f, z), new Vector3(.42f, 4.3f, .62f), darkMetal, root);
                Box("Portal Right " + i, new Vector3(9.35f, 2.15f, z), new Vector3(.42f, 4.3f, .62f), darkMetal, root);
                Box("Portal Crown " + i, new Vector3(0, 4.05f, z), new Vector3(19.1f, .48f, .62f), darkMetal, root);
                var lumen = Box("Portal Lumen " + i, new Vector3(0, 3.78f, z - .33f), new Vector3(5.4f, .055f, .06f),
                    i < 2 ? cyanMat : i < 4 ? orangeMat : magentaMat, root);
                Destroy(lumen.GetComponent<Collider>());
            }

            // Break up broad blank walls with recessed acoustic panels and physical cabling.
            for (int side = -1; side <= 1; side += 2)
            for (int i = 0; i < 8; i++)
            {
                float z = -3.8f + i * 3.45f;
                Box("Acoustic Wall Panel", new Vector3(side * 10.68f, 1.65f, z), new Vector3(.18f, 2.35f, 2.35f),
                    i % 3 == 0 ? blueMetal : darkMetal, root);
                var pin = Box("Panel Status Pin", new Vector3(side * 10.56f, 2.35f, z - .72f), new Vector3(.05f, .12f, .38f),
                    i < 4 ? cyanMat : magentaMat, root);
                Destroy(pin.GetComponent<Collider>());
            }

            // Low practical lights produce readable pools instead of uniformly glowing geometry.
            var lights = new[] {
                new Vector3(-6.5f,2.8f,-2.4f), new Vector3(6.2f,2.8f,3.8f),
                new Vector3(-5.5f,2.8f,8.4f), new Vector3(5.8f,2.8f,13.4f),
                new Vector3(-4.2f,2.8f,18.4f)
            };
            for (int i = 0; i < lights.Length; i++)
            {
                var fixture = Box("Wall Practical " + i, lights[i], new Vector3(.72f, .18f, .22f), darkMetal, root);
                Destroy(fixture.GetComponent<Collider>());
                var light = new GameObject("Practical Light " + i).AddComponent<Light>();
                light.type = LightType.Point;
                light.range = 5.6f;
                light.intensity = 1.25f;
                light.color = i < 2 ? new Color(.2f, .65f, .8f) : i < 4 ? new Color(.95f, .32f, .12f) : new Color(.8f, .12f, .55f);
                light.transform.position = lights[i] + Vector3.down * .18f;
                light.transform.SetParent(root);
            }

            // District landmarks make navigation possible without floating labels.
            var intake = Box("Intake Landmark", new Vector3(-9.9f, 1.2f, -2.2f), new Vector3(.28f, 2.4f, 3.4f), blueMetal, root);
            var archive = Box("Archive Landmark", new Vector3(9.9f, 1.45f, 15.8f), new Vector3(.28f, 2.9f, 4.2f), darkMetal, root);
            Destroy(intake.GetComponent<Collider>());
            Destroy(archive.GetComponent<Collider>());
        }

        void BuildSecurityNetworkVisuals()
        {
            var root = new GameObject("Security Network Visuals").transform;
            var positions = new[] {
                new Vector3(-8.8f,3.35f,-.8f), new Vector3(8.8f,3.35f,5.2f),
                new Vector3(-8.8f,3.35f,11.1f), new Vector3(8.8f,3.35f,17.2f)
            };
            foreach (var position in positions)
            {
                var body = Box("Network Siren", position, new Vector3(.44f, .22f, .28f), wallMat, root);
                Destroy(body.GetComponent<Collider>());
                var lens = Box("Network Siren Lens", position + new Vector3(0, 0, -.16f), new Vector3(.24f, .1f, .04f), cyanMat, root);
                Destroy(lens.GetComponent<Collider>());
                var signal = lens.AddComponent<SecuritySignalLight>();
                signal.target = lens.GetComponent<Renderer>();
            }
        }

        void BuildLockdownSystem()
        {
            var root = new GameObject("Lockdown System").transform;
            var positions = new[] { new Vector3(-5.5f, 1.75f, 11.78f), new Vector3(0, 1.75f, 19.85f) };
            for (int i = 0; i < positions.Length; i++)
            {
                var barrier = Box("Lockdown Shutter " + i, positions[i], new Vector3(i == 0 ? 3.3f : 4.2f, 3.45f, .18f), wallMat, root);
                barrier.AddComponent<LockdownBarrier>();
                for (int band = -1; band <= 1; band++)
                {
                    var strip = Box("Lockdown Warning Band", positions[i] + new Vector3(0, band * .72f, -.11f),
                        new Vector3(i == 0 ? 2.5f : 3.3f, .055f, .035f), redMat, root);
                    strip.transform.SetParent(barrier.transform, true);
                    Destroy(strip.GetComponent<Collider>());
                }
            }
        }

        void BuildMaintenanceLayer()
        {
            var root = new GameObject("Maintenance Layer").transform;
            Box("Maintenance Floor", new Vector3(0, -3.05f, 9.5f), new Vector3(18f, .4f, 15f), floorMat, root);
            Box("Maintenance West", new Vector3(-9f, -1.2f, 9.5f), new Vector3(.35f, 4f, 15f), wallMat, root);
            Box("Maintenance East", new Vector3(9f, -1.2f, 9.5f), new Vector3(.35f, 4f, 15f), wallMat, root);
            Box("Maintenance North", new Vector3(0, -1.2f, 17f), new Vector3(18f, 4f, .35f), wallMat, root);
            Box("Maintenance South", new Vector3(0, -1.2f, 2f), new Vector3(18f, 4f, .35f), wallMat, root);

            var downRamp = Box("Ramp Down", new Vector3(-7f, -1.45f, 3.7f), new Vector3(3f, .25f, 6.2f), floorMat, root);
            downRamp.transform.rotation = Quaternion.Euler(-24f, 0, 0);
            var upRamp = Box("Ramp Up", new Vector3(7f, -1.45f, 15.3f), new Vector3(3f, .25f, 6.2f), floorMat, root);
            upRamp.transform.rotation = Quaternion.Euler(24f, 0, 0);

            for (int i = 0; i < 5; i++)
            {
                float z = 4.2f + i * 2.4f;
                var pipe = Box("Maintenance Resonance Pipe " + i, new Vector3(-2.8f + (i % 2) * 5.6f, -1.05f, z),
                    new Vector3(.5f, .5f, 1.8f), orangeMat, root);
                var surface = pipe.AddComponent<AcousticSurface>();
                surface.surfaceName = "MAINTENANCE PIPE";
                surface.propagationMultiplier = 2.4f;
            }

            var control = Box("ACOUSTIC CONTROL NODE", new Vector3(0, -1.55f, 13.6f), new Vector3(2.4f, 2.5f, 1.5f), wallMat, root);
            var face = Box("Control Node Face", new Vector3(0, -1.35f, 12.82f), new Vector3(1.55f, 1.25f, .12f), cyanMat, root);
            face.transform.SetParent(control.transform, true);
            control.AddComponent<AcousticControlNode>();
            AddLabel("声场控制节点 / ACOUSTIC ROUTER", new Vector3(0, .05f, 13.6f), GamePalette.Cyan);

            for (int i = -2; i <= 2; i++)
            {
                var lamp = new GameObject("Maintenance Lamp " + i).AddComponent<Light>();
                lamp.type = LightType.Point;
                lamp.range = 7f;
                lamp.intensity = 1.45f;
                lamp.color = i == 0 ? GamePalette.Orange : GamePalette.Cyan;
                lamp.transform.position = new Vector3(i * 3.1f, -.2f, 9f + Mathf.Abs(i) * 1.1f);
            }
        }

        void BuildPlayer()
        {
            var go = new GameObject("Player");
            go.transform.position = new Vector3(0, 1f, -3.5f);
            var cc = go.AddComponent<CharacterController>();
            cc.height = 1.75f; cc.radius = .33f; cc.center = new Vector3(0, .87f, 0);
            player = go.AddComponent<PlayerController>();

            var camGo = new GameObject("PlayerCamera");
            camGo.tag = "MainCamera";
            camGo.transform.SetParent(go.transform);
            camGo.transform.localPosition = new Vector3(0, 1.56f, 0);
            var cam = camGo.AddComponent<Camera>();
            cam.fieldOfView = 72f;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = GamePalette.Ink;
            camGo.AddComponent<AudioListener>();
            player.view = cam;
            var deck = camGo.AddComponent<FirstPersonSoundDeck>();
            deck.player = player;
        }

        void BuildSoundTerminal()
        {
            var baseGo = Box("HUM TERMINAL", new Vector3(-6.8f, 1f, -1.8f), new Vector3(1.8f, 2f, 1.2f), wallMat);
            var face = Box("SoundCore", new Vector3(-6.8f, 1.2f, -1.15f), new Vector3(1.2f, 1.1f, .12f), cyanMat);
            face.transform.SetParent(baseGo.transform);
            var source = baseGo.AddComponent<CapturableSoundSource>();
            source.displayName = "机械嗡鸣";
            source.soundId = "machine_hum";
            source.color = GamePalette.Cyan;
            source.radius = 12f;
            source.coreRenderer = face.GetComponent<Renderer>();
            var beacon = baseGo.AddComponent<ObjectiveBeacon>();
            beacon.stage = "machine";
            beacon.color = GamePalette.Cyan;
            AddLabel("监听终端 / HUM SOURCE", new Vector3(-6.8f, 2.4f, -1.7f), GamePalette.Cyan);
        }

        void BuildUtilitySounds()
        {
            var voiceBase = Box("VOICE ARCHIVE", new Vector3(8.1f, 1f, 5.1f), new Vector3(1.45f, 2f, 1.1f), wallMat);
            var voiceCore = Box("VoiceCore", new Vector3(8.1f, 1.25f, 4.5f), new Vector3(.9f, .72f, .1f), orangeMat);
            voiceCore.transform.SetParent(voiceBase.transform, true);
            var voice = voiceBase.AddComponent<CapturableSoundSource>();
            voice.displayName = "巡逻口令";
            voice.soundId = "guard_call";
            voice.color = GamePalette.Orange;
            voice.radius = 15f;
            voice.coreRenderer = voiceCore.GetComponent<Renderer>();
            AddLabel("巡逻口令 / VOICE PRINT", new Vector3(8.1f, 2.35f, 5.1f), GamePalette.Orange);

            var noiseBase = Box("NOISE GENERATOR", new Vector3(-7.4f, 1f, 11f), new Vector3(1.3f, 1.8f, 1.1f), wallMat);
            var noiseCore = Box("NoiseCore", new Vector3(-7.4f, 1.2f, 10.4f), new Vector3(.82f, .62f, .1f), ivoryMat);
            noiseCore.transform.SetParent(noiseBase.transform, true);
            var noise = noiseBase.AddComponent<CapturableSoundSource>();
            noise.displayName = "白噪声";
            noise.soundId = "white_noise";
            noise.color = GamePalette.Ivory;
            noise.radius = 5.5f;
            noise.coreRenderer = noiseCore.GetComponent<Renderer>();
            AddLabel("掩蔽噪声 / WHITE NOISE", new Vector3(-7.4f, 2.2f, 11f), GamePalette.Ivory);
        }

        void BuildGuard()
        {
            var go = GameObject.CreatePrimitive(PrimitiveType.Capsule);
            go.name = "Listener Guard";
            go.transform.position = new Vector3(3.2f, 1f, 8.2f);
            go.GetComponent<Renderer>().material = ivoryMat;
            go.GetComponent<Renderer>().material.color = new Color(.08f, .11f, .13f);
            go.AddComponent<ProceduralEnemyRig>().archetype = EnemyArchetype.Listener;
            guard = go.AddComponent<GuardController>();
            guard.patrolA = new Vector3(2.8f, 1f, 6.3f);
            guard.patrolB = new Vector3(6.8f, 1f, 9.5f);

            var eye = Box("ListenerHead", new Vector3(3.2f, 1.8f, 8.2f), new Vector3(.55f, .22f, .55f), redMat);
            eye.transform.SetParent(go.transform);
            eye.transform.localPosition = new Vector3(0, .8f, 0);
            Destroy(eye.GetComponent<Collider>());
            guard.statusRenderer = eye.GetComponent<Renderer>();
            go.AddComponent<GuardVisionFx>();
        }

        void BuildSilenceWarden()
        {
            var go = GameObject.CreatePrimitive(PrimitiveType.Capsule);
            go.name = "Silence Warden";
            go.transform.position = new Vector3(-6.2f, 1f, 17.4f);
            go.transform.localScale = new Vector3(.82f, 1.2f, .82f);
            go.GetComponent<Renderer>().material = Mat(GamePalette.Violet, 1.3f);
            go.GetComponent<Renderer>().material.color = new Color(.09f, .055f, .16f);
            go.AddComponent<ProceduralEnemyRig>().archetype = EnemyArchetype.Warden;
            var warden = go.AddComponent<SilenceWarden>();
            warden.patrolA = new Vector3(-7.3f, 1f, 15f);
            warden.patrolB = new Vector3(-2.8f, 1f, 19.2f);
            AddLabel("静默猎犬 / SILENCE WARDEN", new Vector3(-6.2f, 2.7f, 17.4f), GamePalette.Violet);
        }

        void BuildTuner()
        {
            var go = GameObject.CreatePrimitive(PrimitiveType.Capsule);
            go.name = "Tuner Inspector";
            go.transform.position = new Vector3(7.4f, 1f, 15.7f);
            go.transform.localScale = new Vector3(.9f, 1.08f, .9f);
            go.GetComponent<Renderer>().material = orangeMat;
            go.GetComponent<Renderer>().material.color = new Color(.14f, .075f, .035f);
            go.AddComponent<ProceduralEnemyRig>().archetype = EnemyArchetype.Tuner;
            var tuner = go.AddComponent<TunerInspector>();
            tuner.patrolA = new Vector3(7.4f, 1f, 13.4f);
            tuner.patrolB = new Vector3(3.8f, 1f, 17.4f);
            AddLabel("校音员 / TUNER", new Vector3(7.4f, 2.55f, 15.7f), GamePalette.Orange);
        }

        void BuildAlarmTerminal()
        {
            var baseGo = Box("ARCHIVE ALARM", new Vector3(7.4f, 1f, 14.2f), new Vector3(1.2f, 2f, 1.2f), wallMat);
            var face = Box("AlarmCore", new Vector3(7.4f, 1.25f, 13.55f), new Vector3(.72f, .72f, .12f), redMat);
            face.transform.SetParent(baseGo.transform);
            var source = baseGo.AddComponent<CapturableSoundSource>();
            source.displayName = "档案警报";
            source.soundId = "archive_alarm";
            source.color = GamePalette.Red;
            source.radius = 10f;
            source.pulseInterval = 2.2f;
            source.coreRenderer = face.GetComponent<Renderer>();
            var beacon = baseGo.AddComponent<ObjectiveBeacon>();
            beacon.stage = "alarm";
            beacon.color = GamePalette.Red;
            AddLabel("警报监听器 / ALARM", new Vector3(7.4f, 2.35f, 14.2f), GamePalette.Red);
        }

        void BuildSong()
        {
            var go = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            go.name = "Song Fragment";
            go.transform.position = new Vector3(5.8f, 1f, 17f);
            go.transform.localScale = Vector3.one * .72f;
            go.GetComponent<Renderer>().material = magentaMat;
            go.AddComponent<SongFragment>();
            var beacon = go.AddComponent<ObjectiveBeacon>();
            beacon.stage = "song";
            beacon.color = GamePalette.Magenta;
            AddLabel("被没收的旋律 / SONG 01", new Vector3(5.8f, 2.2f, 17f), GamePalette.Magenta);
        }

        void BuildArchiveCipher()
        {
            var root = new GameObject("Archive Cipher").transform;
            var specs = new[] {
                new object[] { "IDENTITY NODE", new Vector3(3.4f, 1.05f, 15.1f), "guard_call", "COMMAND", 1, GamePalette.Orange },
                new object[] { "RHYTHM NODE", new Vector3(5.8f, 1.05f, 14.5f), "machine_hum", "PULSE", 2, GamePalette.Cyan },
                new object[] { "MASK NODE", new Vector3(8.1f, 1.05f, 15.1f), "white_noise", "LOOP", 1, GamePalette.Ivory }
            };
            foreach (var spec in specs)
            {
                string label = (string)spec[0];
                Vector3 position = (Vector3)spec[1];
                Color color = (Color)spec[5];
                Material nodeMaterial = color == GamePalette.Orange ? orangeMat :
                    color == GamePalette.Cyan ? cyanMat : ivoryMat;
                var body = Box(label, position, new Vector3(1.2f, 2.1f, 1.15f), wallMat, root);
                var core = Box(label + " CORE", position + new Vector3(0, .15f, -.61f), new Vector3(.68f, .85f, .1f), nodeMaterial, root);
                core.transform.SetParent(body.transform, true);
                var node = body.AddComponent<ArchiveCipherNode>();
                node.requiredId = (string)spec[2];
                node.requiredPattern = (string)spec[3];
                node.requiredIntensity = (int)spec[4];
                node.core = core.GetComponent<Renderer>();
                node.nodeColor = color;
                string clue = node.requiredId == "guard_call" ? "借来的权限 · 克制命令 · 低声" :
                    node.requiredId == "machine_hum" ? "工业脉搏 · 中等振幅" : "持续掩蔽 · 最低功率";
                AddLabel(label + "\n" + clue, position + Vector3.up * 1.55f, color);
            }
        }

        void BuildExit()
        {
            var frame = Box("ExitFrame", new Vector3(0, 2f, 21.5f), new Vector3(4.2f, 4f, .35f), wallMat);
            var door = Box("ExitDoor", new Vector3(0, 1.6f, 21.25f), new Vector3(2.4f, 3.2f, .25f), redMat);
            door.AddComponent<ExitDoor>();
            var beacon = door.AddComponent<ObjectiveBeacon>();
            beacon.stage = "exit";
            beacon.color = GamePalette.Cyan;
            AddLabel("撤离通道 / EXIT", new Vector3(0, 4.2f, 21.15f), GamePalette.Red);
        }

        void BuildCheckpoints()
        {
            CreateCheckpoint("监听大厅", new Vector3(0, .2f, 3.1f));
            CreateCheckpoint("地下维护层", new Vector3(-6.8f, -2.7f, 7.1f));
            CreateCheckpoint("禁声档案库", new Vector3(1.4f, .2f, 13.2f));
        }

        void CreateCheckpoint(string label, Vector3 position)
        {
            var go = new GameObject("Checkpoint " + label);
            go.transform.position = position;
            var trigger = go.AddComponent<BoxCollider>();
            trigger.isTrigger = true;
            trigger.size = new Vector3(4f, 3.5f, 2.2f);
            var checkpoint = go.AddComponent<ActionCheckpoint>();
            checkpoint.label = label;
        }

        void AddLabel(string text, Vector3 position, Color color)
        {
            var go = new GameObject(text);
            go.transform.position = position;
            var tm = go.AddComponent<TextMesh>();
            tm.text = text;
            tm.fontSize = 44;
            tm.characterSize = .034f;
            tm.anchor = TextAnchor.MiddleCenter;
            tm.alignment = TextAlignment.Center;
            tm.color = color;
            go.AddComponent<Billboard>();
        }

        public void SetObjective(string value) { objective = value; }

        public void Broadcast(string value, float seconds = 3f)
        {
            transmission = value;
            transmissionUntil = Time.unscaledTime + seconds;
        }

        public bool HasTransmission => !string.IsNullOrEmpty(transmission) && Time.unscaledTime < transmissionUntil;

        public void ReportSecurity(Vector3 position, float severity, string source)
        {
            int before = SecurityLevel;
            lastKnownIntruderPosition = position;
            securityHeat = Mathf.Clamp01(securityHeat + severity);
            peakSecurity = Mathf.Max(peakSecurity, securityHeat);
            int after = SecurityLevel;
            if (after > before)
            {
                string state = after == 1 ? "调查" : after == 2 ? "搜索" : "封锁";
                Broadcast("SECURITY LEVEL " + after + " / 监听网络进入" + state + "状态", 3.2f);
                ProceduralAudio.PlayOneShot(position, ProceduralAudio.CreateSweep("Security Escalation", 190f, 520f + after * 90f, .28f), .35f);
            }
        }

        public bool TryPurgeSecurity()
        {
            if (securityHeat < .08f) return false;
            securityHeat = Mathf.Max(0f, securityHeat - .34f);
            deckHeat = Mathf.Clamp01(deckHeat + .22f);
            Broadcast("NETWORK PURGE / 已注入伪监听记录，警戒下降但设备升温", 3.2f);
            ProceduralAudio.PlayOneShot(player.transform.position, ProceduralAudio.CreateSweep("Network Purge", 720f, 150f, .42f), .5f);
            return true;
        }

        public void OnSoundCaptured(string soundId)
        {
            soundsCaptured++;
            if (soundId == "machine_hum")
            {
                objective = "机械声已装入声匣，监听门正在解除";
                Broadcast("声纹伪造成功。监听门正在把“寂静”误认作许可。");
            }
            else if (soundId == "archive_alarm")
            {
                alarmSilenced = true;
                objective = "警报已静默，取得洋红色旋律碎片";
                Broadcast("档案警报已装入声匣。被没收的旋律重新可见。");
            }
        }

        public float OnSoundReleased(string soundId)
        {
            soundsReleased++;
            releaseChain = Time.time - lastReleaseTime <= 3.2f ? Mathf.Min(releaseChain + 1, 3) : 1;
            lastReleaseTime = Time.time;
            deckHeat = Mathf.Clamp01(deckHeat + .19f + releaseChain * .075f);
            float boost = 1f + (releaseChain - 1) * .28f;
            Broadcast(soundId == "machine_hum"
                ? "伪造声源已投放。守卫将相信耳朵，而不是眼睛。"
                : "警报被转移，但它仍会暴露附近的一切。");
            if (releaseChain > 1)
                Broadcast("ECHO CHAIN x" + releaseChain + " / 传播范围 +" + Mathf.RoundToInt((boost - 1f) * 100f) + "% · 设备热量上升", 2.6f);
            return boost;
        }

        public void OnSoundEdited(SoundToken token)
        {
            soundEdits++;
            deckHeat = Mathf.Clamp01(deckHeat + .055f);
            Broadcast("声轨已重写：" + token.pattern + " / 强度 I" + token.intensity, 2.2f);
            ProceduralAudio.PlayOneShot(player.transform.position,
                ProceduralAudio.CreateSweep("Deck Edit", 260f, 680f, .16f), .32f);
        }

        public void CollectSong()
        {
            if (!archiveVaultUnlocked)
            {
                objective = "同步三座档案声纹节点，解除旋律封存";
                Broadcast("旋律仍被三重声纹锁定。", 2.5f);
                return;
            }
            songCollected = true;
            objective = "旋律已取得，前往北侧撤离门";
            Broadcast("违禁记忆已回收。不要让这段旋律再次被沉默。", 4f);
            ProceduralAudio.PlayOneShot(player.transform.position, ProceduralAudio.CreateChord("Song", new[] { 220f, 277.18f, 329.63f }, 1.5f), .75f);
            PulseFx.Spawn(player.transform.position, 8f, GamePalette.Magenta);
        }

        public void OnArchiveNodeSolved()
        {
            archiveNodesSolved++;
            objective = "档案节点同步 " + archiveNodesSolved + " / 3";
            Broadcast("档案声纹同步：" + archiveNodesSolved + " / 3", 2.2f);
            if (archiveNodesSolved >= 3)
            {
                archiveVaultUnlocked = true;
                objective = "三重声纹锁已解除，取得被没收的旋律";
                Broadcast("三重封存解除。违禁旋律现在可以被带走。", 4f);
                ProceduralAudio.PlayOneShot(player.transform.position,
                    ProceduralAudio.CreateChord("Vault Unlock", new[] { 146.83f, 220f, 293.66f }, 1.8f), .8f);
            }
        }

        public void OnCipherRejected(Vector3 position)
        {
            cipherRejects++;
            ReportSecurity(position, .18f, "cipher_reject");
        }

        public string MissionGrade
        {
            get
            {
                int score = 100 - recoveries * 18 - overloads * 10 - cipherRejects * 6 - Mathf.RoundToInt(peakSecurity * 22f);
                if (completionTime > 420f) score -= 8;
                return score >= 90 ? "S / GHOST" : score >= 75 ? "A / SMUGGLER" : score >= 58 ? "B / RUNNER" : "C / EXPOSED";
            }
        }

        public void Complete()
        {
            completed = true;
            completionTime = Mathf.Max(0f, Time.time - runStartedAt);
            objective = "垂直切片完成";
            Cursor.lockState = CursorLockMode.None;
            Cursor.visible = true;
            player.enabled = false;
            Broadcast("走私频道关闭。城市第一次听见了失踪的歌。", 10f);
            ProceduralAudio.PlayOneShot(player.transform.position,
                ProceduralAudio.CreateChord("Escape", new[] { 164.81f, 220f, 277.18f, 329.63f }, 2.8f), .9f);
            PulseFx.Spawn(player.transform.position, 14f, GamePalette.Cyan);
        }

        public void Fail(string reason)
        {
            if (failed || completed) return;
            failed = true;
            failMessage = reason;
            player.enabled = false;
            StartCoroutine(RestartAfterFailure());
        }

        IEnumerator RestartAfterFailure()
        {
            yield return new WaitForSecondsRealtime(1.8f);
            RestoreCheckpoint();
        }

        public void SetCheckpoint(string label, Vector3 position)
        {
            checkpointName = label;
            checkpointPosition = position;
            Broadcast("行动记录已写入：" + label, 2.5f);
        }

        public void RestoreCheckpoint()
        {
            recoveries++;
            securityHeat = 0f;
            deckHeat = 0f;
            releaseChain = 0;
            failed = false;
            failMessage = "";
            player.transform.position = checkpointPosition;
            player.transform.rotation = Quaternion.identity;
            player.enabled = true;
            guard.ResetToPatrol();
            foreach (var tuner in FindObjectsOfType<TunerInspector>()) tuner.ResetToPatrol();
            foreach (var warden in FindObjectsOfType<SilenceWarden>()) warden.ResetToPatrol();
            foreach (var zone in FindObjectsOfType<SilenceZone>()) Destroy(zone.gameObject);
            Cursor.lockState = CursorLockMode.Locked;
            Cursor.visible = false;
            Broadcast("从检查点恢复：" + checkpointName, 2.8f);
        }

        public void SaveSettings()
        {
            PlayerPrefs.SetInt("ss_subtitles", subtitlesEnabled ? 1 : 0);
            PlayerPrefs.SetInt("ss_camera_motion", cameraMotionEnabled ? 1 : 0);
            PlayerPrefs.SetFloat("ss_master_volume", masterVolume);
            PlayerPrefs.Save();
        }

        public void Restart() { UnityEngine.SceneManagement.SceneManager.LoadScene(UnityEngine.SceneManagement.SceneManager.GetActiveScene().buildIndex); }
    }

    public sealed class PlayerController : MonoBehaviour
    {
        public Camera view;
        public SoundToken[] slots = new SoundToken[3];
        public int selectedSlot;
        public SoundToken held
        {
            get { return slots[selectedSlot]; }
            set { slots[selectedSlot] = value; }
        }
        public int StoredCount
        {
            get
            {
                int count = 0;
                foreach (var token in slots) if (token != null) count++;
                return count;
            }
        }
        CharacterController cc;
        float pitch;
        float verticalVelocity;
        float footstepClock;
        float bobClock;
        Vector3 cameraRest;
        float captureProgress;
        CapturableSoundSource captureTarget;
        string prompt = "";

        void Start()
        {
            cc = GetComponent<CharacterController>();
            cameraRest = view.transform.localPosition;
            Cursor.lockState = CursorLockMode.Locked;
            Cursor.visible = false;
        }

        void Update()
        {
            if (Input.GetKeyDown(KeyCode.R)) { SoundSmugglerBootstrap.Instance.Restart(); return; }
            if (Input.GetKeyDown(KeyCode.Q)) selectedSlot = (selectedSlot + 1) % slots.Length;
            if (Input.GetKeyDown(KeyCode.Alpha1)) selectedSlot = 0;
            if (Input.GetKeyDown(KeyCode.Alpha2)) selectedSlot = 1;
            if (Input.GetKeyDown(KeyCode.Alpha3)) selectedSlot = 2;
            if (Input.GetKeyDown(KeyCode.Z)) CyclePattern();
            if (Input.GetKeyDown(KeyCode.X)) CycleIntensity();
            if (Input.GetKeyDown(KeyCode.C)) SpliceTrack();
            Look();
            Move();
            Interact();
        }

        void CyclePattern()
        {
            if (held == null) return;
            held.pattern = held.pattern == "LOOP" ? "PULSE" : held.pattern == "PULSE" ? "COMMAND" : "LOOP";
            SoundSmugglerBootstrap.Instance.OnSoundEdited(held);
        }

        void CycleIntensity()
        {
            if (held == null) return;
            held.intensity = held.intensity % 3 + 1;
            SoundSmugglerBootstrap.Instance.OnSoundEdited(held);
        }

        void SpliceTrack()
        {
            if (held == null) return;
            int donorIndex = -1;
            for (int step = 1; step < slots.Length; step++)
            {
                int candidate = (selectedSlot + step) % slots.Length;
                if (slots[candidate] != null) { donorIndex = candidate; break; }
            }
            if (donorIndex < 0)
            {
                SoundSmugglerBootstrap.Instance.Broadcast("SPLICE FAILED / 至少需要两条声轨才能拼接", 2.2f);
                return;
            }
            var donor = slots[donorIndex];
            string oldPattern = held.pattern;
            int oldIntensity = held.intensity;
            held.pattern = donor.pattern;
            held.intensity = donor.intensity;
            SoundSmugglerBootstrap.Instance.deckHeat = Mathf.Clamp01(SoundSmugglerBootstrap.Instance.deckHeat + .14f);
            SoundSmugglerBootstrap.Instance.soundEdits++;
            SoundSmugglerBootstrap.Instance.Broadcast("SPLICE / 「" + held.displayName + "」身份 + 「" + donor.displayName + "」节奏与强度", 3f);
            ProceduralAudio.PlayOneShot(transform.position, ProceduralAudio.CreateSweep("Track Splice", 180f, 920f, .32f), .48f);
            if (oldPattern == held.pattern && oldIntensity == held.intensity)
                SoundSmugglerBootstrap.Instance.Broadcast("SPLICE / 两条声轨参数相同，拼接未改变结果", 2.2f);
        }

        void Look()
        {
            float mx = Input.GetAxis("Mouse X") * 2.2f;
            float my = Input.GetAxis("Mouse Y") * 2.2f;
            transform.Rotate(0, mx, 0);
            pitch = Mathf.Clamp(pitch - my, -80f, 80f);
            view.transform.localRotation = Quaternion.Euler(pitch, 0, 0);
        }

        void Move()
        {
            float speed = Input.GetKey(KeyCode.LeftShift) ? 5.8f : 3.8f;
            Vector3 input = new Vector3(Input.GetAxisRaw("Horizontal"), 0, Input.GetAxisRaw("Vertical")).normalized;
            Vector3 move = transform.TransformDirection(input) * speed;
            if (cc.isGrounded) verticalVelocity = -1f; else verticalVelocity += Physics.gravity.y * Time.deltaTime;
            move.y = verticalVelocity;
            cc.Move(move * Time.deltaTime);

            bool moving = input.sqrMagnitude > .1f && cc.isGrounded;
            if (moving) bobClock += Time.deltaTime * (speed > 5f ? 11f : 8f);
            else bobClock = Mathf.MoveTowards(bobClock, 0f, Time.deltaTime * 4f);
            bool motion = SoundSmugglerBootstrap.Instance == null || SoundSmugglerBootstrap.Instance.cameraMotionEnabled;
            float bob = moving && motion ? Mathf.Sin(bobClock) * (speed > 5f ? .045f : .025f) : 0f;
            view.transform.localPosition = Vector3.Lerp(view.transform.localPosition,
                cameraRest + Vector3.up * bob, Time.deltaTime * 12f);
            view.fieldOfView = Mathf.Lerp(view.fieldOfView, motion && speed > 5f && moving ? 77f : 72f, Time.deltaTime * 7f);

            if (input.sqrMagnitude > .1f && cc.isGrounded)
            {
                footstepClock -= Time.deltaTime;
                if (footstepClock <= 0)
                {
                    float radius = speed > 5f ? 5.5f : 2.8f;
                    if (MaskingField.IsMasked(transform.position)) radius *= .22f;
                    NoiseBus.Emit(transform.position, radius, "footstep");
                    ProceduralAudio.PlayOneShot(transform.position, ProceduralAudio.CreateTap("Step", .08f), .1f);
                    footstepClock = speed > 5f ? .28f : .48f;
                }
            }
        }

        void Interact()
        {
            prompt = held == null ? "瞄准声源 · 按住 E 捕获" : "E 投放「" + held.displayName + "」 · Z 节奏 · X 强度 · C 拼接";
            RaycastHit hit;
            bool hasHit = Physics.Raycast(view.transform.position, view.transform.forward, out hit, 4.5f);
            if (hasHit)
            {
                var source = hit.collider.GetComponentInParent<CapturableSoundSource>();
                if (held == null && source != null && source.activeSound)
                {
                    if (captureTarget != source) { captureTarget = source; captureProgress = 0f; }
                    if (Input.GetKey(KeyCode.E))
                    {
                        captureProgress += Time.deltaTime;
                        prompt = "正在抽取「" + source.displayName + "」 " + Mathf.RoundToInt(Mathf.Clamp01(captureProgress / .85f) * 100f) + "%";
                        if (captureProgress >= .85f)
                        {
                            held = source.Capture();
                            captureProgress = 0f;
                            captureTarget = null;
                        }
                    }
                    else
                    {
                        captureProgress = Mathf.MoveTowards(captureProgress, 0f, Time.deltaTime * 2f);
                        prompt = "按住 E  抽取「" + source.displayName + "」";
                    }
                    return;
                }
            }
            captureTarget = null;
            captureProgress = 0f;

            if (held != null && Input.GetKeyDown(KeyCode.E))
            {
                Vector3 pos = hasHit ? hit.point + hit.normal * .08f : view.transform.position + view.transform.forward * 4f;
                StartCoroutine(Release(pos, held));
                held = null;
            }
        }

        IEnumerator Release(Vector3 pos, SoundToken token)
        {
            float chainBoost = SoundSmugglerBootstrap.Instance.OnSoundReleased(token.id);
            float propagation = 1f;
            var nearby = Physics.OverlapSphere(pos, .35f);
            foreach (var collider in nearby)
            {
                var surface = collider.GetComponentInParent<AcousticSurface>();
                if (surface != null) { propagation = surface.propagationMultiplier; break; }
            }
            if (SoundSmugglerBootstrap.Instance.acousticRoutingEnabled && propagation > 1f) propagation *= 1.45f;
            float releaseRadius = token.radius * token.IntensityMultiplier * propagation * chainBoost;
            var audio = new GameObject("Released " + token.displayName);
            audio.transform.position = pos;
            var src = audio.AddComponent<AudioSource>();
            src.clip = token.clip; src.spatialBlend = 1; src.minDistance = 1; src.maxDistance = releaseRadius; src.loop = token.pattern != "PULSE";
            if (token.id == "white_noise")
            {
                var field = audio.AddComponent<MaskingField>();
                field.radius = releaseRadius;
            }
            src.Play();
            NoiseBus.Emit(pos, releaseRadius, token.id);
            NoiseBus.Emit(pos, releaseRadius, "signature:" + token.id + ":" + token.pattern + ":" + token.intensity);
            if (token.id == "machine_hum")
                SoundSmugglerBootstrap.Instance.SetObjective("守卫正在调查，进入右侧档案室");
            if (token.pattern == "PULSE")
            {
                for (int i = 0; i < 3; i++)
                {
                    NoiseBus.Emit(pos, releaseRadius, token.id);
                    yield return new WaitForSeconds(.72f);
                }
            }
            else yield return new WaitForSeconds(token.duration);
            src.Stop();
            Destroy(audio);
        }

        public string Prompt => prompt;
        public float CaptureProgress => Mathf.Clamp01(captureProgress / .85f);
        public bool IsMoving => new Vector2(Input.GetAxisRaw("Horizontal"), Input.GetAxisRaw("Vertical")).sqrMagnitude > .1f;
    }

    public sealed class CapturableSoundSource : MonoBehaviour
    {
        public string soundId;
        public string displayName;
        public Color color;
        public float radius;
        public Renderer coreRenderer;
        public bool activeSound = true;
        public float pulseInterval;
        AudioSource source;
        Color original;
        float pulseClock;

        void Start()
        {
            source = gameObject.AddComponent<AudioSource>();
            bool alarm = soundId == "archive_alarm";
            if (alarm) source.clip = ProceduralAudio.CreateAlarm("Archive Alarm", 1.2f);
            else if (soundId == "guard_call") source.clip = ProceduralAudio.CreateVoicePrint("Guard Call", 1.8f);
            else if (soundId == "white_noise") source.clip = ProceduralAudio.CreateNoise("White Noise", 1.6f);
            else source.clip = ProceduralAudio.CreateHum("Machine Hum", 92f, 2f);
            source.loop = true; source.spatialBlend = 1f; source.minDistance = 1f; source.maxDistance = radius; source.volume = .42f;
            source.Play();
            original = coreRenderer.material.color;
            pulseClock = .3f;
        }

        void Update()
        {
            if (!activeSound || pulseInterval <= 0f) return;
            pulseClock -= Time.deltaTime;
            if (pulseClock <= 0f)
            {
                NoiseBus.Emit(transform.position, radius, soundId);
                pulseClock = pulseInterval;
            }
        }

        public SoundToken Capture()
        {
            activeSound = false;
            source.Stop();
            coreRenderer.material.color = Color.Lerp(original, GamePalette.Wall, .88f);
            SoundSmugglerBootstrap.Instance.OnSoundCaptured(soundId);
            PulseFx.Spawn(transform.position, 3f, color);
            SilenceZone.Spawn(transform.position, soundId, 9f);
            ProceduralAudio.PlayOneShot(transform.position, ProceduralAudio.CreateSweep("Capture", 580f, 120f, .55f), .55f);
            return new SoundToken {
                id = soundId, displayName = displayName, color = color, radius = radius,
                duration = 6f,
                identity = soundId == "guard_call" ? "VOICE" : soundId == "white_noise" ? "MASK" : soundId == "archive_alarm" ? "ALARM" : "MACHINE",
                pattern = soundId == "archive_alarm" ? "PULSE" : soundId == "guard_call" ? "COMMAND" : "LOOP",
                intensity = radius >= 12f ? 3 : radius >= 8f ? 2 : 1,
                clip = soundId == "archive_alarm" ? ProceduralAudio.CreateAlarm("Released Alarm", 1.2f) :
                    soundId == "guard_call" ? ProceduralAudio.CreateVoicePrint("Released Voice", 1.8f) :
                    soundId == "white_noise" ? ProceduralAudio.CreateNoise("Released Noise", 1.6f) :
                    ProceduralAudio.CreateHum("Released Hum", 92f, 2f)
            };
        }
    }

    public sealed class AcousticSurface : MonoBehaviour
    {
        public string surfaceName = "NEUTRAL";
        public float propagationMultiplier = 1f;
    }

    public sealed class AcousticControlNode : MonoBehaviour
    {
        Renderer face;
        float cooldown;

        void Start()
        {
            var child = transform.Find("Control Node Face");
            if (child != null) face = child.GetComponent<Renderer>();
        }

        void Update()
        {
            var game = SoundSmugglerBootstrap.Instance;
            if (game == null || game.player == null) return;
            cooldown -= Time.deltaTime;
            if (face != null) face.material.color = game.acousticRoutingEnabled ? GamePalette.Magenta : GamePalette.Cyan;
            if (Vector3.Distance(transform.position, game.player.transform.position) < 2.1f && Input.GetKeyDown(KeyCode.E) && cooldown <= 0f)
            {
                if (game.SecurityLevel >= 1) game.TryPurgeSecurity();
                else
                {
                    game.acousticRoutingEnabled = !game.acousticRoutingEnabled;
                    game.Broadcast(game.acousticRoutingEnabled
                        ? "维护层路由已接管：所有共振管道额外放大。"
                        : "维护层路由已关闭。", 3f);
                }
                cooldown = .5f;
            }
        }
    }

    public sealed class ActionCheckpoint : MonoBehaviour
    {
        public string label;
        bool activated;
        void OnTriggerEnter(Collider other)
        {
            if (activated || other.GetComponent<PlayerController>() == null) return;
            activated = true;
            SoundSmugglerBootstrap.Instance.SetCheckpoint(label, transform.position + Vector3.up * .8f);
            PulseFx.Spawn(transform.position, 3f, GamePalette.Cyan);
        }
    }

    public sealed class MaskingField : MonoBehaviour
    {
        public float radius = 5f;
        static readonly List<MaskingField> active = new List<MaskingField>();
        void OnEnable() { active.Add(this); }
        void OnDisable() { active.Remove(this); }
        public static bool IsMasked(Vector3 point)
        {
            foreach (var field in active)
                if (field != null && Vector3.Distance(point, field.transform.position) <= field.radius) return true;
            return false;
        }
    }

    public sealed class SilenceZone : MonoBehaviour
    {
        float life;
        float age;
        float pulse;
        string stolenId;

        public static void Spawn(Vector3 position, string id, float duration)
        {
            var go = new GameObject("Abnormal Silence " + id);
            go.transform.position = position;
            var zone = go.AddComponent<SilenceZone>();
            zone.life = duration;
            zone.stolenId = id;
            PulseFx.Spawn(position, 4.5f, GamePalette.Violet);
        }

        void Update()
        {
            age += Time.deltaTime;
            pulse -= Time.deltaTime;
            if (age > 1.25f && pulse <= 0f)
            {
                NoiseBus.Emit(transform.position, 7f, "silence_anomaly");
                pulse = 2.4f;
            }
            if (age >= life) Destroy(gameObject);
        }
    }

    public sealed class SilenceWarden : MonoBehaviour
    {
        public Vector3 patrolA, patrolB;
        Vector3 target;
        bool hunting;
        float searchTime;

        void OnEnable() { NoiseBus.Heard += OnNoise; }
        void OnDisable() { NoiseBus.Heard -= OnNoise; }
        void Start() { target = patrolA; }

        void OnNoise(NoiseEvent noise)
        {
            if (noise.id != "silence_anomaly") return;
            hunting = true;
            target = noise.position;
            searchTime = 5f;
            SoundSmugglerBootstrap.Instance.ReportSecurity(noise.position, .12f, "silence");
        }

        void Update()
        {
            var game = SoundSmugglerBootstrap.Instance;
            if (game == null || game.completed || game.failed) return;
            Vector3 playerDelta = game.player.transform.position - transform.position;
            playerDelta.y = 0;
            if (playerDelta.magnitude < 1.65f)
            {
                game.Fail("静默猎犬追踪到了被抽空的声场");
                return;
            }
            Vector3 delta = target - transform.position;
            delta.y = 0;
            float networkBoost = game.SecurityLevel >= 3 ? .75f : game.SecurityLevel >= 2 ? .35f : 0f;
            float speed = (hunting ? 3.15f : 1.35f) + networkBoost;
            if (delta.magnitude > .18f)
            {
                transform.position += delta.normalized * speed * Time.deltaTime;
                transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(delta), Time.deltaTime * 7f);
            }
            else if (hunting)
            {
                searchTime -= Time.deltaTime;
                if (searchTime <= 0f) { hunting = false; target = patrolA; }
            }
            else target = Vector3.Distance(transform.position, patrolA) < .5f ? patrolB : patrolA;
            var renderer = GetComponent<Renderer>();
            renderer.material.color = hunting ? Color.Lerp(GamePalette.Violet, GamePalette.Red, .35f) : GamePalette.Violet;
        }

        public void ResetToPatrol()
        {
            hunting = false;
            searchTime = 0f;
            transform.position = patrolA;
            target = patrolB;
        }
    }

    public sealed class TunerInspector : MonoBehaviour
    {
        public Vector3 patrolA, patrolB;
        Vector3 target;
        Vector3 anomaly;
        float inspectTime;
        bool inspecting;
        bool hostile;

        void OnEnable() { NoiseBus.Heard += OnNoise; }
        void OnDisable() { NoiseBus.Heard -= OnNoise; }
        void Start() { target = patrolA; }

        void OnNoise(NoiseEvent noise)
        {
            if (!noise.id.StartsWith("signature:")) return;
            string[] parts = noise.id.Split(':');
            if (parts.Length < 4) return;
            string identity = parts[1];
            string pattern = parts[2];
            int intensity;
            if (!int.TryParse(parts[3], out intensity)) intensity = 2;

            // Archive voice-print protocol only accepts a restrained command cadence.
            bool valid = identity == "guard_call" && pattern == "COMMAND" && intensity == 1;
            if (!valid)
            {
                anomaly = noise.position;
                target = anomaly;
                inspecting = true;
                hostile = false;
                inspectTime = 4f;
                SoundSmugglerBootstrap.Instance.ReportSecurity(noise.position, .16f, "signature");
            }
        }

        void Update()
        {
            var game = SoundSmugglerBootstrap.Instance;
            if (game == null || game.failed || game.completed) return;
            Vector3 toPlayer = game.player.transform.position - transform.position;
            toPlayer.y = 0;
            if ((inspecting || hostile) && toPlayer.magnitude < 5.5f && HasLineOfSight(game.player.transform.position))
            {
                hostile = true;
                target = game.player.transform.position;
            }
            if (hostile && toPlayer.magnitude < 1.7f)
            {
                game.Fail("校音员识别出伪造声纹并锁定了走私设备");
                return;
            }

            Vector3 delta = target - transform.position;
            delta.y = 0;
            if (game.SecurityLevel >= 2 && !inspecting && !hostile)
            {
                inspecting = true;
                target = game.lastKnownIntruderPosition;
                inspectTime = 3.2f;
            }
            float networkBoost = game.SecurityLevel >= 3 ? .65f : game.SecurityLevel >= 2 ? .28f : 0f;
            float speed = (hostile ? 3.45f : inspecting ? 2.25f : 1.25f) + networkBoost;
            if (delta.magnitude > .16f)
            {
                transform.position += delta.normalized * speed * Time.deltaTime;
                transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(delta), Time.deltaTime * 7f);
            }
            else if (inspecting)
            {
                inspectTime -= Time.deltaTime;
                if (inspectTime <= 0f) { inspecting = false; target = patrolA; }
            }
            else if (!hostile) target = Vector3.Distance(transform.position, patrolA) < .5f ? patrolB : patrolA;

            var renderer = GetComponent<Renderer>();
            renderer.material.color = hostile ? GamePalette.Red : inspecting ? GamePalette.Orange : Color.Lerp(GamePalette.Orange, GamePalette.Ivory, .35f);
        }

        bool HasLineOfSight(Vector3 point)
        {
            RaycastHit hit;
            Vector3 origin = transform.position + Vector3.up * .7f;
            Vector3 direction = (point + Vector3.up * .6f - origin).normalized;
            if (Physics.Raycast(origin, direction, out hit, 7f))
                return hit.collider.GetComponentInParent<PlayerController>() != null;
            return false;
        }

        public void ResetToPatrol()
        {
            inspecting = false;
            hostile = false;
            inspectTime = 0f;
            transform.position = patrolA;
            target = patrolB;
        }
    }

    public sealed class GuardController : MonoBehaviour
    {
        public Vector3 patrolA, patrolB;
        public Renderer statusRenderer;
        public GuardMode mode;
        Vector3 target;
        float wait;
        float alertTime;
        public float Alert01 => Mathf.Clamp01(alertTime / 1.35f);

        void OnEnable() { NoiseBus.Heard += OnNoise; }
        void OnDisable() { NoiseBus.Heard -= OnNoise; }
        void Start() { target = patrolA; }

        void OnNoise(NoiseEvent noise)
        {
            if (noise.id.StartsWith("signature:")) return;
            float distance = Vector3.Distance(transform.position, noise.position);
            float audibleRadius = noise.radius;
            RaycastHit acousticHit;
            Vector3 ear = transform.position + Vector3.up * .65f;
            Vector3 toNoise = noise.position + Vector3.up * .2f - ear;
            if (Physics.Raycast(ear, toNoise.normalized, out acousticHit, toNoise.magnitude) &&
                Vector3.Distance(acousticHit.point, noise.position) > .45f)
            {
                var surface = acousticHit.collider.GetComponentInParent<AcousticSurface>();
                audibleRadius *= surface == null ? .42f : Mathf.Clamp(surface.propagationMultiplier, .25f, 1.5f);
            }
            if (distance <= audibleRadius && noise.id != "footstep")
            {
                mode = GuardMode.Investigate;
                target = noise.position;
                wait = 4f;
                SoundSmugglerBootstrap.Instance.ReportSecurity(noise.position,
                    noise.id == "deck_overload" || noise.id == "cipher_reject" ? .3f : .09f, noise.id);
            }
            else if (distance <= audibleRadius && noise.id == "footstep")
            {
                mode = GuardMode.Investigate;
                target = noise.position;
                wait = 1.5f;
                if (distance < noise.radius * .55f)
                    SoundSmugglerBootstrap.Instance.ReportSecurity(noise.position, .035f, "footstep");
            }
        }

        void Update()
        {
            var game = SoundSmugglerBootstrap.Instance;
            if (game == null || game.completed) return;
            Vector3 playerPos = game.player.transform.position;
            Vector3 flat = playerPos - transform.position; flat.y = 0;
            bool close = flat.magnitude < 2.1f;
            bool seen = flat.magnitude < 8f && Vector3.Angle(transform.forward, flat) < 42f && HasLineOfSight(playerPos);
            if (close || seen)
            {
                mode = GuardMode.Alert;
                target = playerPos;
                alertTime += Time.deltaTime;
                if (alertTime < Time.deltaTime * 1.5f) game.ReportSecurity(playerPos, .28f, "visual");
                if (alertTime > 1.35f) game.Fail("监听守卫锁定了你的脚步与位置");
            }
            else alertTime = Mathf.Max(0, alertTime - Time.deltaTime * 2f);

            if (game.SecurityLevel >= 2 && mode == GuardMode.Patrol)
            {
                mode = GuardMode.Investigate;
                target = game.lastKnownIntruderPosition;
                wait = game.SecurityLevel >= 3 ? 5f : 3f;
            }
            float networkBoost = game.SecurityLevel >= 3 ? .8f : game.SecurityLevel >= 2 ? .35f : 0f;
            float speed = (mode == GuardMode.Alert ? 3.8f : mode == GuardMode.Investigate ? 2.5f : 1.6f) + networkBoost;
            Vector3 delta = target - transform.position; delta.y = 0;
            if (delta.magnitude > .15f)
            {
                transform.position += delta.normalized * speed * Time.deltaTime;
                transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(delta), Time.deltaTime * 8f);
            }
            else if (mode == GuardMode.Investigate)
            {
                wait -= Time.deltaTime;
                if (wait <= 0) { mode = GuardMode.Patrol; target = patrolA; }
            }
            else if (mode == GuardMode.Patrol)
            {
                target = Vector3.Distance(transform.position, patrolA) < .5f ? patrolB : patrolA;
            }

            statusRenderer.material.color = mode == GuardMode.Alert ? GamePalette.Red :
                mode == GuardMode.Investigate ? GamePalette.Orange : GamePalette.Ivory;
        }

        bool HasLineOfSight(Vector3 player)
        {
            RaycastHit hit;
            Vector3 origin = transform.position + Vector3.up * .7f;
            Vector3 dir = (player + Vector3.up * .6f - origin).normalized;
            if (Physics.Raycast(origin, dir, out hit, 9f))
                return hit.collider.GetComponentInParent<PlayerController>() != null;
            return false;
        }

        public void ResetToPatrol()
        {
            mode = GuardMode.Patrol;
            alertTime = 0f;
            wait = 0f;
            transform.position = patrolA;
            target = patrolB;
        }
    }

    public sealed class SongFragment : MonoBehaviour
    {
        float y;
        void Start() { y = transform.position.y; }
        void Update()
        {
            transform.Rotate(0, 70f * Time.deltaTime, 0);
            var p = transform.position; p.y = y + Mathf.Sin(Time.time * 2f) * .18f; transform.position = p;
        }
        void OnTriggerEnter(Collider other) { }
        void OnCollisionEnter(Collision collision) { }
        void OnMouseDown() { }
        void FixedUpdate()
        {
            var game = SoundSmugglerBootstrap.Instance;
            if (game != null && Vector3.Distance(transform.position, game.player.transform.position) < 1.4f)
            {
                if (!game.alarmSilenced)
                {
                    game.SetObjective("警报监听器仍在工作，先抽取红色警报声");
                    return;
                }
                game.CollectSong();
                Destroy(gameObject);
            }
        }
    }

    public sealed class ArchiveCipherNode : MonoBehaviour
    {
        public string requiredId;
        public string requiredPattern;
        public int requiredIntensity;
        public Renderer core;
        public Color nodeColor;
        public bool solved;
        float rejectFlash;

        void OnEnable() { NoiseBus.Heard += OnNoise; }
        void OnDisable() { NoiseBus.Heard -= OnNoise; }

        void OnNoise(NoiseEvent noise)
        {
            if (solved || !noise.id.StartsWith("signature:") || Vector3.Distance(noise.position, transform.position) > 4f) return;
            string[] parts = noise.id.Split(':');
            int intensity;
            if (parts.Length < 4 || !int.TryParse(parts[3], out intensity)) return;
            if (parts[1] == requiredId && parts[2] == requiredPattern && intensity == requiredIntensity)
            {
                solved = true;
                core.material.color = GamePalette.Magenta;
                PulseFx.Spawn(transform.position, 4f, GamePalette.Magenta);
                SoundSmugglerBootstrap.Instance.OnArchiveNodeSolved();
            }
            else
            {
                rejectFlash = .45f;
                NoiseBus.Emit(transform.position, 7f, "cipher_reject");
                SoundSmugglerBootstrap.Instance.OnCipherRejected(transform.position);
                SoundSmugglerBootstrap.Instance.Broadcast("声纹节点拒绝：身份、节奏或强度不匹配。", 2.2f);
            }
        }

        void Update()
        {
            if (solved) return;
            rejectFlash -= Time.deltaTime;
            core.material.color = rejectFlash > 0f ? GamePalette.Red : nodeColor;
        }
    }

    public sealed class ExitDoor : MonoBehaviour
    {
        void Update()
        {
            var game = SoundSmugglerBootstrap.Instance;
            if (game == null) return;
            var r = GetComponent<Renderer>();
            r.material.color = game.songCollected ? GamePalette.Cyan : GamePalette.Red;
            if (game.songCollected && Vector3.Distance(transform.position, game.player.transform.position) < 1.8f)
                game.Complete();
        }
    }

    public sealed class LockdownBarrier : MonoBehaviour
    {
        Vector3 openPosition;
        Vector3 closedPosition;
        Renderer targetRenderer;
        public int threshold = 3;

        void Start()
        {
            closedPosition = transform.position;
            openPosition = closedPosition + Vector3.up * 3.6f;
            transform.position = openPosition;
            targetRenderer = GetComponent<Renderer>();
        }

        void Update()
        {
            var game = SoundSmugglerBootstrap.Instance;
            if (game == null) return;
            bool closed = game.SecurityLevel >= threshold && !game.archiveVaultUnlocked;
            transform.position = Vector3.Lerp(transform.position, closed ? closedPosition : openPosition, Time.deltaTime * 4.5f);
            if (targetRenderer != null)
            {
                Color color = closed ? GamePalette.Red : new Color(.06f, .14f, .16f);
                targetRenderer.material.color = color;
                targetRenderer.material.SetColor("_EmissionColor", color * (closed ? 1.8f : .2f));
            }
        }
    }

    public sealed class DecoyMarker : MonoBehaviour
    {
        float baseY;
        void Start() { baseY = transform.position.y; }
        void Update()
        {
            var p = transform.position; p.y = baseY + Mathf.Sin(Time.time * 3f) * .04f; transform.position = p;
        }
    }

    public sealed class SoundGate : MonoBehaviour
    {
        Vector3 closed;
        bool opened;
        void Start() { closed = transform.position; }
        void Update()
        {
            if (!opened)
            {
                var sources = FindObjectsOfType<CapturableSoundSource>();
                foreach (var source in sources)
                    if (source.soundId == "machine_hum" && !source.activeSound) opened = true;
            }
            Vector3 target = opened ? closed + Vector3.down * 3.7f : closed;
            transform.position = Vector3.Lerp(transform.position, target, Time.deltaTime * 3.5f);
        }
    }

    public sealed class VoicePrintGate : MonoBehaviour
    {
        Vector3 closed;
        float openUntil;
        Renderer targetRenderer;
        public bool IsOpen => Time.time < openUntil;

        void OnEnable() { NoiseBus.Heard += OnNoise; }
        void OnDisable() { NoiseBus.Heard -= OnNoise; }
        void Start()
        {
            closed = transform.position;
            targetRenderer = GetComponent<Renderer>();
        }

        void OnNoise(NoiseEvent noise)
        {
            if (Vector3.Distance(noise.position, transform.position) > 5.5f ||
                noise.id != "signature:guard_call:COMMAND:1") return;
            openUntil = Time.time + 8f;
            SoundSmugglerBootstrap.Instance.Broadcast("低强度指令声纹已接受。通行窗口：8秒。", 3.5f);
        }

        void Update()
        {
            Vector3 target = IsOpen ? closed + Vector3.down * 3.7f : closed;
            transform.position = Vector3.Lerp(transform.position, target, Time.deltaTime * 4f);
            if (targetRenderer != null)
                targetRenderer.material.color = GamePalette.Wall;
        }
    }

    public sealed class ObjectiveBeacon : MonoBehaviour
    {
        public string stage;
        public Color color;
        GameObject ring;
        Renderer ringRenderer;
        float phase;

        void Start()
        {
            ring = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            ring.name = "Objective Beacon " + stage;
            Destroy(ring.GetComponent<Collider>());
            ring.transform.localScale = new Vector3(.8f, .018f, .8f);
            ringRenderer = ring.GetComponent<Renderer>();
            var mat = new Material(Shader.Find("SoundSmuggler/Pulse"));
            mat.color = color;
            mat.SetColor("_EmissionColor", color * 2.4f);
            ringRenderer.material = mat;
            phase = UnityEngine.Random.Range(0f, 6f);
        }

        void Update()
        {
            if (ring == null) return;
            var game = SoundSmugglerBootstrap.Instance;
            bool visible = false;
            if (game != null)
            {
                if (stage == "machine")
                {
                    var source = GetComponent<CapturableSoundSource>();
                    visible = source != null && source.activeSound;
                }
                else if (stage == "alarm")
                {
                    bool gateSolved = false;
                    foreach (var source in FindObjectsOfType<CapturableSoundSource>())
                        if (source.soundId == "machine_hum" && !source.activeSound) gateSolved = true;
                    visible = gateSolved && game.player != null && game.player.held == null && !game.alarmSilenced;
                }
                else if (stage == "song") visible = game.alarmSilenced && !game.songCollected;
                else if (stage == "exit") visible = game.songCollected && !game.completed;
            }
            ringRenderer.enabled = visible;
            if (!visible) return;
            float pulse = 1f + Mathf.Sin(Time.time * 3.2f + phase) * .18f;
            ring.transform.position = transform.position + Vector3.up * (2.15f + Mathf.Sin(Time.time * 2f + phase) * .12f);
            ring.transform.localScale = new Vector3(.8f * pulse, .018f, .8f * pulse);
            ring.transform.Rotate(0, 25f * Time.deltaTime, 0);
        }

        void OnDestroy() { if (ring != null) Destroy(ring); }
    }

    public sealed class GuardVisionFx : MonoBehaviour
    {
        GameObject cone;
        Material material;
        GuardController guard;

        void Start()
        {
            guard = GetComponent<GuardController>();
            cone = new GameObject("Listener Field");
            var filter = cone.AddComponent<MeshFilter>();
            var renderer = cone.AddComponent<MeshRenderer>();
            const int segments = 20;
            var vertices = new Vector3[segments + 2];
            var triangles = new int[segments * 3];
            vertices[0] = Vector3.zero;
            for (int i = 0; i <= segments; i++)
            {
                float angle = Mathf.Lerp(-42f, 42f, i / (float)segments) * Mathf.Deg2Rad;
                vertices[i + 1] = new Vector3(Mathf.Sin(angle) * 7.5f, 0, Mathf.Cos(angle) * 7.5f);
                if (i < segments)
                {
                    int t = i * 3;
                    triangles[t] = 0;
                    triangles[t + 1] = i + 1;
                    triangles[t + 2] = i + 2;
                }
            }
            var mesh = new Mesh { name = "Guard Listening Field" };
            mesh.vertices = vertices;
            mesh.triangles = triangles;
            mesh.RecalculateBounds();
            filter.mesh = mesh;
            material = new Material(Shader.Find("SoundSmuggler/Pulse"));
            renderer.material = material;
        }

        void LateUpdate()
        {
            if (cone == null || guard == null) return;
            cone.transform.position = transform.position + Vector3.up * .035f;
            cone.transform.rotation = transform.rotation;
            Color c = guard.mode == GuardMode.Alert ? GamePalette.Red :
                guard.mode == GuardMode.Investigate ? GamePalette.Orange : new Color(.75f, .82f, .78f);
            float alpha = guard.mode == GuardMode.Alert ? .22f : .085f;
            material.color = new Color(c.r, c.g, c.b, alpha);
            material.SetColor("_EmissionColor", c * (guard.mode == GuardMode.Alert ? 1.4f : .45f));
        }

        void OnDestroy() { if (cone != null) Destroy(cone); }
    }

    public sealed class SignalOscillator : MonoBehaviour
    {
        Renderer target;
        Color baseColor;
        float phase;

        void Start()
        {
            target = GetComponent<Renderer>();
            baseColor = target.material.color;
            phase = UnityEngine.Random.Range(0f, 6f);
        }

        void Update()
        {
            float pulse = .68f + (Mathf.Sin(Time.time * 2.4f + phase) * .5f + .5f) * .55f;
            target.material.color = Color.Lerp(baseColor * .55f, baseColor, pulse);
            target.material.SetColor("_EmissionColor", baseColor * pulse * 2f);
        }
    }

    public sealed class SecuritySignalLight : MonoBehaviour
    {
        public Renderer target;
        void Update()
        {
            var game = SoundSmugglerBootstrap.Instance;
            if (game == null || target == null) return;
            Color color = game.SecurityLevel == 0 ? GamePalette.Cyan :
                game.SecurityLevel == 1 ? GamePalette.Ivory : game.SecurityLevel == 2 ? GamePalette.Orange : GamePalette.Red;
            float pulse = game.SecurityLevel >= 3 ? (.45f + Mathf.PingPong(Time.time * 3.5f, .9f)) :
                game.SecurityLevel == 2 ? (.7f + Mathf.Sin(Time.time * 5f) * .25f) : .75f;
            target.material.color = color * pulse;
            target.material.SetColor("_EmissionColor", color * (1.2f + game.SecurityLevel * .85f) * pulse);
        }
    }

    public sealed class SecurityAudioDirector : MonoBehaviour
    {
        AudioSource source;
        int lastLevel = -1;

        void Start()
        {
            source = gameObject.AddComponent<AudioSource>();
            source.loop = true;
            source.spatialBlend = 0f;
            source.volume = 0f;
        }

        void Update()
        {
            var game = SoundSmugglerBootstrap.Instance;
            if (game == null || !game.started || game.paused || game.completed || game.failed)
            {
                source.volume = Mathf.MoveTowards(source.volume, 0f, Time.unscaledDeltaTime * .8f);
                return;
            }
            int level = game.SecurityLevel;
            if (level != lastLevel)
            {
                lastLevel = level;
                if (source.isPlaying) source.Stop();
                source.clip = level == 0 ? ProceduralAudio.CreateHum("Stealth Bed", 43f, 3f) :
                    level == 1 ? ProceduralAudio.CreateHum("Investigation Bed", 57f, 2.4f) :
                    level == 2 ? ProceduralAudio.CreatePulseBed("Search Bed", 78f, 1.6f) :
                    ProceduralAudio.CreatePulseBed("Lockdown Bed", 112f, .8f);
                source.Play();
            }
            float target = level == 0 ? .035f : level == 1 ? .07f : level == 2 ? .12f : .18f;
            source.pitch = level >= 3 ? 1.08f : 1f;
            source.volume = Mathf.MoveTowards(source.volume, target * game.masterVolume, Time.deltaTime * .25f);
        }
    }

    public sealed class Billboard : MonoBehaviour
    {
        void LateUpdate()
        {
            if (Camera.main != null)
            {
                var renderer = GetComponent<Renderer>();
                float distance = Vector3.Distance(transform.position, Camera.main.transform.position);
                if (renderer != null) renderer.enabled = distance < 5.8f;
                if (distance >= 5.8f) return;
                transform.LookAt(Camera.main.transform);
                transform.Rotate(0, 180f, 0);
            }
        }
    }

    public enum EnemyArchetype { Listener, Warden, Tuner }

    public sealed class ProceduralEnemyRig : MonoBehaviour
    {
        public EnemyArchetype archetype;

        void Start()
        {
            Color accent = archetype == EnemyArchetype.Listener ? GamePalette.Red :
                archetype == EnemyArchetype.Warden ? GamePalette.Violet : GamePalette.Orange;
            Part(PrimitiveType.Cube, "Armoured Torso", new Vector3(0, .05f, 0), new Vector3(.78f, .82f, .52f), new Color(.055f, .075f, .085f));
            Part(PrimitiveType.Sphere, "Sensor Head", new Vector3(0, .78f, 0), new Vector3(.54f, .42f, .5f), new Color(.07f, .09f, .1f));
            Part(PrimitiveType.Cube, "Optic Bar", new Vector3(0, .8f, .27f), new Vector3(.42f, .09f, .08f), accent, true);
            Part(PrimitiveType.Cube, "Left Leg", new Vector3(-.22f, -.72f, 0), new Vector3(.2f, .62f, .26f), new Color(.045f, .06f, .07f));
            Part(PrimitiveType.Cube, "Right Leg", new Vector3(.22f, -.72f, 0), new Vector3(.2f, .62f, .26f), new Color(.045f, .06f, .07f));

            if (archetype == EnemyArchetype.Listener)
            {
                Part(PrimitiveType.Sphere, "Left Acoustic Dish", new Vector3(-.38f, .78f, 0), new Vector3(.24f, .38f, .38f), GamePalette.Ivory);
                Part(PrimitiveType.Sphere, "Right Acoustic Dish", new Vector3(.38f, .78f, 0), new Vector3(.24f, .38f, .38f), GamePalette.Ivory);
                Part(PrimitiveType.Cube, "Recorder Pack", new Vector3(0, .05f, -.34f), new Vector3(.58f, .55f, .22f), new Color(.1f, .13f, .14f));
            }
            else if (archetype == EnemyArchetype.Warden)
            {
                for (int i = 0; i < 4; i++)
                {
                    float side = i % 2 == 0 ? -1f : 1f;
                    float front = i < 2 ? .18f : -.18f;
                    Part(PrimitiveType.Cube, "Silence Talon", new Vector3(side * .43f, -.62f, front), new Vector3(.14f, .75f, .14f), accent, true, new Vector3(0, 0, side * 18f));
                }
                Part(PrimitiveType.Sphere, "Null Core", new Vector3(0, .05f, .34f), new Vector3(.32f, .32f, .16f), accent, true);
            }
            else
            {
                Part(PrimitiveType.Cube, "Left Tuning Fork", new Vector3(-.24f, 1.15f, 0), new Vector3(.09f, .65f, .09f), accent, true);
                Part(PrimitiveType.Cube, "Right Tuning Fork", new Vector3(.24f, 1.15f, 0), new Vector3(.09f, .65f, .09f), accent, true);
                Part(PrimitiveType.Cube, "Spectrum Pack", new Vector3(0, .08f, -.37f), new Vector3(.68f, .72f, .24f), new Color(.12f, .07f, .04f));
            }
        }

        void Part(PrimitiveType type, string partName, Vector3 pos, Vector3 scale, Color color, bool glow = false, Vector3 rotation = default(Vector3))
        {
            var part = GameObject.CreatePrimitive(type);
            part.name = partName;
            part.transform.SetParent(transform, false);
            part.transform.localPosition = pos;
            part.transform.localEulerAngles = rotation;
            part.transform.localScale = scale;
            Destroy(part.GetComponent<Collider>());
            var mat = new Material(Shader.Find("SoundSmuggler/Lit"));
            mat.color = color;
            if (glow) mat.SetColor("_EmissionColor", color * 2.4f);
            part.GetComponent<Renderer>().material = mat;
        }
    }

    public sealed class FirstPersonSoundDeck : MonoBehaviour
    {
        public PlayerController player;
        readonly Renderer[] slotLights = new Renderer[3];
        Transform rig;
        float lastCapture;

        void Start()
        {
            rig = new GameObject("Contraband Sound Deck").transform;
            rig.SetParent(transform, false);
            rig.localPosition = new Vector3(.48f, -.43f, .78f);
            rig.localEulerAngles = new Vector3(8f, -13f, -4f);
            Make(PrimitiveType.Cube, "Deck Body", Vector3.zero, new Vector3(.62f, .24f, .34f), new Color(.025f, .04f, .05f));
            Make(PrimitiveType.Cube, "Grip", new Vector3(.24f, -.19f, -.02f), new Vector3(.14f, .32f, .15f), new Color(.04f, .055f, .06f));
            Make(PrimitiveType.Cylinder, "Emitter", new Vector3(-.34f, .015f, .02f), new Vector3(.11f, .08f, .11f), GamePalette.Cyan, true, new Vector3(0, 0, 90));
            for (int i = 0; i < 3; i++)
                slotLights[i] = Make(PrimitiveType.Cube, "Deck Track " + (i + 1), new Vector3(-.17f + i * .17f, .128f, .01f), new Vector3(.12f, .025f, .18f), new Color(.12f, .16f, .17f), true);
            Make(PrimitiveType.Cylinder, "Reel A", new Vector3(-.13f, .14f, -.1f), new Vector3(.07f, .015f, .07f), GamePalette.Ivory, false);
            Make(PrimitiveType.Cylinder, "Reel B", new Vector3(.16f, .14f, -.1f), new Vector3(.07f, .015f, .07f), GamePalette.Ivory, false);
        }

        void Update()
        {
            if (player == null || rig == null) return;
            float move = Mathf.Clamp01(new Vector2(Input.GetAxisRaw("Horizontal"), Input.GetAxisRaw("Vertical")).magnitude);
            Vector3 rest = new Vector3(.48f, -.43f, .78f);
            rest += new Vector3(Mathf.Sin(Time.time * 7f) * .006f, Mathf.Abs(Mathf.Sin(Time.time * 7f)) * .008f, 0) * move;
            if (player.CaptureProgress > lastCapture + .01f) rest += Vector3.up * .025f;
            rig.localPosition = Vector3.Lerp(rig.localPosition, rest, Time.deltaTime * 12f);
            lastCapture = player.CaptureProgress;
            for (int i = 0; i < slotLights.Length; i++)
            {
                Color c = player.slots[i] == null ? new Color(.09f, .13f, .14f) : player.slots[i].color;
                float pulse = player.selectedSlot == i ? .75f + Mathf.Sin(Time.time * 5f) * .25f : .42f;
                slotLights[i].material.color = c * pulse;
                slotLights[i].material.SetColor("_EmissionColor", c * (player.selectedSlot == i ? 2.5f : .55f));
            }
        }

        Renderer Make(PrimitiveType type, string partName, Vector3 pos, Vector3 scale, Color color, bool glow = false, Vector3 rotation = default(Vector3))
        {
            var part = GameObject.CreatePrimitive(type);
            part.name = partName;
            part.transform.SetParent(rig, false);
            part.transform.localPosition = pos;
            part.transform.localEulerAngles = rotation;
            part.transform.localScale = scale;
            Destroy(part.GetComponent<Collider>());
            var mat = new Material(Shader.Find("SoundSmuggler/Lit"));
            mat.color = color;
            if (glow) mat.SetColor("_EmissionColor", color * 1.8f);
            var renderer = part.GetComponent<Renderer>();
            renderer.material = mat;
            renderer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            return renderer;
        }
    }

    public sealed class PulseFx : MonoBehaviour
    {
        float targetRadius, age, life = 1.2f;
        Material mat;
        public static void Spawn(Vector3 position, float radius, Color color)
        {
            var go = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            go.name = "Sound Wave";
            Destroy(go.GetComponent<Collider>());
            go.transform.position = position + Vector3.up * .04f;
            go.transform.localScale = new Vector3(.15f, .012f, .15f);
            var fx = go.AddComponent<PulseFx>();
            fx.targetRadius = Mathf.Min(radius, 14f);
            fx.mat = new Material(Shader.Find("SoundSmuggler/Pulse"));
            fx.mat.color = color;
            fx.mat.SetColor("_EmissionColor", color * 2f);
            go.GetComponent<Renderer>().material = fx.mat;
        }
        void Update()
        {
            age += Time.deltaTime;
            float t = age / life;
            float s = Mathf.Lerp(.15f, targetRadius, 1f - Mathf.Pow(1f - t, 3f));
            transform.localScale = new Vector3(s, .012f, s);
            mat.color = new Color(mat.color.r, mat.color.g, mat.color.b, 1f - t);
            if (age >= life) Destroy(gameObject);
        }
    }

    public sealed class GameHud : MonoBehaviour
    {
        GUIStyle title, body, small, center, complete;
        Font uiFont;
        Texture2D panel, titleVeil, titleBackground, cyan, magenta, red, orange, violet, ivory, inactive;
        void EnsureStyles()
        {
            if (title != null) return;
            panel = Tex(new Color(0.015f, .025f, .035f, .88f));
            titleVeil = Tex(new Color(0.008f, .012f, .018f, .52f));
            titleBackground = Resources.Load<Texture2D>("Art/TitleBackground_AI_v1");
            uiFont = Resources.Load<Font>("Fonts/NotoSansSC-Regular");
            cyan = Tex(GamePalette.Cyan);
            magenta = Tex(GamePalette.Magenta);
            red = Tex(GamePalette.Red);
            orange = Tex(GamePalette.Orange);
            violet = Tex(GamePalette.Violet);
            ivory = Tex(GamePalette.Ivory);
            inactive = Tex(new Color(.16f, .2f, .22f));
            title = Style(22, FontStyle.Bold, GamePalette.Ivory);
            body = Style(16, FontStyle.Normal, GamePalette.Ivory);
            small = Style(13, FontStyle.Normal, new Color(.65f, .72f, .75f));
            center = Style(16, FontStyle.Bold, GamePalette.Ivory); center.alignment = TextAnchor.MiddleCenter;
            complete = Style(34, FontStyle.Bold, GamePalette.Ivory); complete.alignment = TextAnchor.MiddleCenter;
        }
        Texture2D Tex(Color c) { var t = new Texture2D(1,1); t.SetPixel(0,0,c); t.Apply(); return t; }
        GUIStyle Style(int size, FontStyle weight, Color color)
        {
            var s = new GUIStyle(GUI.skin.label);
            if (uiFont != null && uiFont.dynamic) s.font = uiFont;
            s.fontSize = size; s.fontStyle = weight; s.normal.textColor = color; return s;
        }
        void OnGUI()
        {
            EnsureStyles();
            var game = SoundSmugglerBootstrap.Instance;
            if (game == null || game.player == null) return;

            if (!game.started)
            {
                if (titleBackground != null)
                    GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), titleBackground, ScaleMode.ScaleAndCrop);
                GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), titleVeil);
                GUI.Label(new Rect(70, Screen.height / 2 - 150, Screen.width - 140, 52), "THE SOUND SMUGGLER", complete);
                GUI.Label(new Rect(72, Screen.height / 2 - 94, Screen.width - 144, 32), "声音走私者 / 失声档案", center);
                GUI.DrawTexture(new Rect(Screen.width / 2 - 120, Screen.height / 2 - 48, 240, 3), magenta);
                GUI.Label(new Rect(0, Screen.height / 2 - 20, Screen.width, 28), "偷走声音，也会留下危险的静默。", center);
                GUI.Label(new Rect(0, Screen.height / 2 + 38, Screen.width, 28), "任意键：原版切片    F2：广播脊柱    F3：未闻音乐博物馆", center);
                GUI.Label(new Rect(0, Screen.height - 64, Screen.width, 22), "WASD 移动  ·  鼠标观察  ·  按住 E 捕获  ·  E 释放  ·  Esc 暂停", small);
                return;
            }

            // Gameplay HUD is now owned by CanvasHud. Keep IMGUI only for title/failure/completion
            // while the migration is in progress.
            if (!game.paused && !game.failed && !game.completed) return;

            GUI.DrawTexture(new Rect(24, 22, 430, 104), panel);
            GUI.Label(new Rect(42, 34, 390, 28), "THE SOUND SMUGGLER / 声音走私者", title);
            GUI.Label(new Rect(42, 68, 390, 24), game.objective, body);
            GUI.Label(new Rect(42, 96, 390, 20), "E 捕获/投放 · 1/2/3切轨 · Z节奏 · X强度 · Shift疾跑", small);

            float deckLeft = 28f;
            float deckTop = Screen.height - 154f;
            GUI.Label(new Rect(deckLeft, deckTop - 25, 420, 22), "CONTRABAND DECK / 三轨声匣", small);
            for (int i = 0; i < game.player.slots.Length; i++)
            {
                var token = game.player.slots[i];
                float x = deckLeft + i * 146f;
                GUI.DrawTexture(new Rect(x, deckTop, 136, 82), panel);
                Texture2D stripe = token == null ? inactive : token.id == "archive_alarm" ? red :
                    token.id == "guard_call" ? orange : token.id == "white_noise" ? ivory : cyan;
                GUI.DrawTexture(new Rect(x, deckTop, 136, game.player.selectedSlot == i ? 5 : 2), stripe);
                GUI.Label(new Rect(x + 10, deckTop + 10, 116, 20), "0" + (i + 1) + (game.player.selectedSlot == i ? "  SELECTED" : ""), small);
                GUI.Label(new Rect(x + 10, deckTop + 31, 116, 22), token == null ? "— EMPTY —" : token.displayName, body);
                if (token != null)
                    GUI.Label(new Rect(x + 10, deckTop + 57, 116, 18), token.identity + " / " + token.pattern + " / I" + token.intensity, small);
            }

            GUI.Label(new Rect(Screen.width / 2 - 90, Screen.height / 2 - 18, 180, 36), "+", center);
            GUI.DrawTexture(new Rect(Screen.width / 2 - 170, Screen.height - 92, 340, 50), panel);
            GUI.Label(new Rect(Screen.width / 2 - 160, Screen.height - 84, 320, 34), game.player.Prompt, center);

            if (game.player.CaptureProgress > 0f)
            {
                GUI.DrawTexture(new Rect(Screen.width / 2 - 150, Screen.height - 38, 300, 6), panel);
                GUI.DrawTexture(new Rect(Screen.width / 2 - 150, Screen.height - 38, 300 * game.player.CaptureProgress, 6), cyan);
            }

            if (game.guard != null && game.guard.Alert01 > 0f)
            {
                GUI.DrawTexture(new Rect(Screen.width / 2 - 150, 28, 300, 12), panel);
                GUI.DrawTexture(new Rect(Screen.width / 2 - 150, 28, 300 * game.guard.Alert01, 12), red);
                GUI.Label(new Rect(Screen.width / 2 - 150, 44, 300, 22), "监听锁定 " + Mathf.RoundToInt(game.guard.Alert01 * 100f) + "%", center);
            }

            if (game.HasTransmission && !game.paused && !game.failed && !game.completed)
            {
                float width = Mathf.Min(680f, Screen.width - 80f);
                float left = (Screen.width - width) * .5f;
                GUI.DrawTexture(new Rect(left, 76, width, 54), panel);
                GUI.DrawTexture(new Rect(left, 76, 5, 54), magenta);
                GUI.Label(new Rect(left + 22, 82, width - 34, 18), "CONTRABAND CHANNEL / 走私频道", small);
                GUI.Label(new Rect(left + 22, 102, width - 34, 24), game.transmission, body);
            }

            if (game.paused)
            {
                GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), panel);
                GUI.Label(new Rect(0, Screen.height / 2 - 72, Screen.width, 50), "监听暂停", complete);
                GUI.Label(new Rect(0, Screen.height / 2 - 12, Screen.width, 28), "按 Esc 返回静默区", center);
                GUI.Label(new Rect(0, Screen.height / 2 + 30, Screen.width, 24), "R 重新开始当前关卡", center);
            }

            if (game.failed)
            {
                GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), panel);
                GUI.Label(new Rect(0, Screen.height / 2 - 76, Screen.width, 50), "声音暴露", complete);
                GUI.Label(new Rect(0, Screen.height / 2 - 14, Screen.width, 30), game.failMessage, center);
                GUI.Label(new Rect(0, Screen.height / 2 + 30, Screen.width, 22), "正在重置监听记录…", small);
            }

            if (game.completed)
            {
                GUI.DrawTexture(new Rect(0,0,Screen.width,Screen.height), panel);
                GUI.Label(new Rect(0, Screen.height/2 - 92, Screen.width, 50), "旋律已离开静默区", complete);
                GUI.Label(new Rect(0, Screen.height/2 - 35, Screen.width, 32), "VERTICAL SLICE COMPLETE", center);
                GUI.Label(new Rect(0, Screen.height/2 - 2, Screen.width, 38), "MISSION GRADE  " + game.MissionGrade, complete);
                string record = "用时 " + FormatTime(game.completionTime) +
                    "   ·   捕获 " + game.soundsCaptured +
                    "   ·   投放 " + game.soundsReleased +
                    "   ·   过载 " + game.overloads +
                    "   ·   节点拒绝 " + game.cipherRejects;
                GUI.Label(new Rect(0, Screen.height/2 + 42, Screen.width, 28), record, center);
                GUI.Label(new Rect(0, Screen.height/2 + 80, Screen.width, 28), "城市第一次听见了失踪的歌。", body);
                GUI.Label(new Rect(0, Screen.height/2 + 120, Screen.width, 28), "按 R 重新开始", center);
                if (Event.current.type == EventType.KeyDown && Event.current.keyCode == KeyCode.R) game.Restart();
            }
        }

        static string FormatTime(float seconds)
        {
            int total = Mathf.RoundToInt(seconds);
            return (total / 60).ToString("00") + ":" + (total % 60).ToString("00");
        }
    }

    public sealed class CanvasHud : MonoBehaviour
    {
        Canvas canvas;
        Text objectiveText;
        Text channelText;
        Text settingsText;
        Image objectivePanel;
        Image channelPanel;
        readonly Image[] slotPanels = new Image[3];
        Image alertFill;
        Image captureFill;
        Image heatFill;
        Image dangerVeil;
        Image promptPanel;
        Text promptText;
        Text reticleText;
        Text heatLabel;
        Text securityText;
        Image securityFill;
        Text tutorialText;
        Image tutorialPanel;
        readonly Text[] slotTexts = new Text[3];
        Font font;
        Sprite spectrogramSprite;

        void Start()
        {
            font = Resources.GetBuiltinResource<Font>("Arial.ttf");
            var spectrogram = Resources.Load<Texture2D>("UI/SpectrogramGlass_AI_v1");
            if (spectrogram != null)
                spectrogramSprite = Sprite.Create(spectrogram, new Rect(0, 0, spectrogram.width, spectrogram.height), new Vector2(.5f, .5f), 100f);
            var canvasGo = new GameObject("Canvas HUD v1");
            canvas = canvasGo.AddComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            canvas.sortingOrder = 20;
            var scaler = canvasGo.AddComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution = new Vector2(1920, 1080);
            scaler.matchWidthOrHeight = .5f;
            canvasGo.AddComponent<GraphicRaycaster>();

            objectivePanel = MakeImage(canvasGo.transform, "Objective Panel", new Color(.008f, .015f, .022f, .78f));
            ApplyTexture(objectivePanel, .58f);
            SetRect(objectivePanel.rectTransform, new Vector2(0, 1), new Vector2(24, -20), new Vector2(600, 82), new Vector2(0, 1));
            var objectiveLine = MakeImage(objectivePanel.transform, "Objective Line", GamePalette.Cyan);
            SetRect(objectiveLine.rectTransform, new Vector2(0, .5f), new Vector2(0, 0), new Vector2(4, 82), new Vector2(0, .5f));
            objectiveText = MakeText(canvasGo.transform, "Objective", new Vector2(42, -32), new Vector2(560, 60), 21, TextAnchor.UpperLeft);
            objectiveText.rectTransform.anchorMin = objectiveText.rectTransform.anchorMax = new Vector2(0, 1);
            objectiveText.rectTransform.pivot = new Vector2(0, 1);

            channelPanel = MakeImage(canvasGo.transform, "Channel Panel", new Color(.008f, .015f, .022f, .78f));
            ApplyTexture(channelPanel, .48f);
            SetRect(channelPanel.rectTransform, new Vector2(.5f, 1), new Vector2(0, -105), new Vector2(880, 48), new Vector2(.5f, 1));
            var channelLine = MakeImage(channelPanel.transform, "Channel Line", GamePalette.Magenta);
            SetRect(channelLine.rectTransform, new Vector2(0, .5f), Vector2.zero, new Vector2(5, 48), new Vector2(0, .5f));
            channelText = MakeText(canvasGo.transform, "Channel", new Vector2(0, -105), new Vector2(840, 48), 18, TextAnchor.MiddleCenter);
            channelText.rectTransform.anchorMin = channelText.rectTransform.anchorMax = new Vector2(.5f, 1);
            channelText.rectTransform.pivot = new Vector2(.5f, 1);

            for (int i = 0; i < 3; i++)
            {
                slotPanels[i] = MakeImage(canvasGo.transform, "Track Panel " + (i + 1), new Color(.008f, .015f, .022f, .82f));
                ApplyTexture(slotPanels[i], .52f);
                SetRect(slotPanels[i].rectTransform, new Vector2(0, 0), new Vector2(24 + i * 184, 26), new Vector2(174, 72), new Vector2(0, 0));
                slotTexts[i] = MakeText(canvasGo.transform, "Track " + (i + 1), new Vector2(36 + i * 184, 30), new Vector2(154, 64), 16, TextAnchor.MiddleLeft);
                slotTexts[i].rectTransform.anchorMin = slotTexts[i].rectTransform.anchorMax = new Vector2(0, 0);
                slotTexts[i].rectTransform.pivot = new Vector2(0, 0);
            }

            var alertBack = MakeImage(canvasGo.transform, "Alert Back", new Color(.02f, .025f, .03f, .85f));
            SetRect(alertBack.rectTransform, new Vector2(.5f, 1), new Vector2(0, -36), new Vector2(360, 12), new Vector2(.5f, 1));
            alertFill = MakeImage(alertBack.transform, "Alert Fill", GamePalette.Red);
            alertFill.type = Image.Type.Filled;
            alertFill.fillMethod = Image.FillMethod.Horizontal;
            alertFill.fillOrigin = 0;
            SetRect(alertFill.rectTransform, new Vector2(.5f, .5f), Vector2.zero, new Vector2(360, 12), new Vector2(.5f, .5f));

            dangerVeil = MakeImage(canvasGo.transform, "Danger Veil", new Color(GamePalette.Red.r, GamePalette.Red.g, GamePalette.Red.b, 0));
            dangerVeil.raycastTarget = false;
            dangerVeil.rectTransform.anchorMin = Vector2.zero;
            dangerVeil.rectTransform.anchorMax = Vector2.one;
            dangerVeil.rectTransform.offsetMin = Vector2.zero;
            dangerVeil.rectTransform.offsetMax = Vector2.zero;
            dangerVeil.transform.SetAsFirstSibling();

            reticleText = MakeText(canvasGo.transform, "Acoustic Reticle", Vector2.zero, new Vector2(46, 46), 24, TextAnchor.MiddleCenter);
            reticleText.rectTransform.anchorMin = reticleText.rectTransform.anchorMax = new Vector2(.5f, .5f);
            reticleText.rectTransform.pivot = new Vector2(.5f, .5f);
            reticleText.text = "+";
            reticleText.color = new Color(.65f, .92f, .94f, .8f);

            promptPanel = MakeImage(canvasGo.transform, "Context Prompt Panel", new Color(.008f, .015f, .022f, .84f));
            ApplyTexture(promptPanel, .55f);
            SetRect(promptPanel.rectTransform, new Vector2(.5f, 0), new Vector2(0, 54), new Vector2(600, 56), new Vector2(.5f, 0));
            promptText = MakeText(canvasGo.transform, "Context Prompt", new Vector2(0, 54), new Vector2(570, 56), 19, TextAnchor.MiddleCenter);
            promptText.rectTransform.anchorMin = promptText.rectTransform.anchorMax = new Vector2(.5f, 0);
            promptText.rectTransform.pivot = new Vector2(.5f, 0);
            captureFill = MakeImage(canvasGo.transform, "Capture Progress", GamePalette.Cyan);
            captureFill.type = Image.Type.Filled;
            captureFill.fillMethod = Image.FillMethod.Horizontal;
            captureFill.fillOrigin = 0;
            SetRect(captureFill.rectTransform, new Vector2(.5f, 0), new Vector2(0, 48), new Vector2(600, 5), new Vector2(.5f, 0));

            var heatBack = MakeImage(canvasGo.transform, "Deck Heat Back", new Color(.02f, .025f, .03f, .85f));
            SetRect(heatBack.rectTransform, new Vector2(1, 0), new Vector2(-28, 34), new Vector2(270, 10), new Vector2(1, 0));
            heatFill = MakeImage(heatBack.transform, "Deck Heat Fill", GamePalette.Orange);
            heatFill.type = Image.Type.Filled;
            heatFill.fillMethod = Image.FillMethod.Horizontal;
            heatFill.fillOrigin = 0;
            SetRect(heatFill.rectTransform, new Vector2(.5f, .5f), Vector2.zero, new Vector2(270, 10), new Vector2(.5f, .5f));
            heatLabel = MakeText(canvasGo.transform, "Deck Heat Label", new Vector2(-28, 50), new Vector2(270, 24), 14, TextAnchor.MiddleRight);
            heatLabel.rectTransform.anchorMin = heatLabel.rectTransform.anchorMax = new Vector2(1, 0);
            heatLabel.rectTransform.pivot = new Vector2(1, 0);
            heatLabel.text = "DECK HEAT / 设备热量";

            var securityBack = MakeImage(canvasGo.transform, "Security Network Back", new Color(.008f, .015f, .022f, .84f));
            SetRect(securityBack.rectTransform, new Vector2(1, 1), new Vector2(-28, -26), new Vector2(330, 58), new Vector2(1, 1));
            securityText = MakeText(canvasGo.transform, "Security Network Label", new Vector2(-44, -30), new Vector2(300, 28), 16, TextAnchor.MiddleRight);
            securityText.rectTransform.anchorMin = securityText.rectTransform.anchorMax = new Vector2(1, 1);
            securityText.rectTransform.pivot = new Vector2(1, 1);
            securityFill = MakeImage(canvasGo.transform, "Security Network Fill", GamePalette.Orange);
            securityFill.type = Image.Type.Filled;
            securityFill.fillMethod = Image.FillMethod.Horizontal;
            securityFill.fillOrigin = 1;
            SetRect(securityFill.rectTransform, new Vector2(1, 1), new Vector2(-44, -61), new Vector2(300, 7), new Vector2(1, 1));

            tutorialPanel = MakeImage(canvasGo.transform, "Adaptive Tutorial Back", new Color(.008f, .015f, .022f, .72f));
            ApplyTexture(tutorialPanel, .42f);
            SetRect(tutorialPanel.rectTransform, new Vector2(0, 1), new Vector2(24, -120), new Vector2(470, 42), new Vector2(0, 1));
            tutorialText = MakeText(canvasGo.transform, "Adaptive Tutorial", new Vector2(40, -125), new Vector2(438, 34), 15, TextAnchor.MiddleLeft);
            tutorialText.rectTransform.anchorMin = tutorialText.rectTransform.anchorMax = new Vector2(0, 1);
            tutorialText.rectTransform.pivot = new Vector2(0, 1);

            settingsText = MakeText(canvasGo.transform, "Settings", Vector2.zero, new Vector2(760, 260), 23, TextAnchor.MiddleCenter);
            settingsText.rectTransform.anchorMin = settingsText.rectTransform.anchorMax = new Vector2(.5f, .5f);
            settingsText.rectTransform.pivot = new Vector2(.5f, .5f);
        }

        void Update()
        {
            var game = SoundSmugglerBootstrap.Instance;
            if (game == null || game.player == null) return;
            bool active = game.started && !game.failed && !game.completed;
            bool playing = active && !game.paused;
            objectiveText.gameObject.SetActive(active && !game.paused);
            objectivePanel.gameObject.SetActive(active && !game.paused);
            objectiveText.text = "CURRENT OBJECTIVE\n" + game.objective;
            channelText.gameObject.SetActive(active && !game.paused && game.HasTransmission && game.subtitlesEnabled);
            channelPanel.gameObject.SetActive(channelText.gameObject.activeSelf);
            channelText.text = "CONTRABAND CHANNEL  /  走私频道  ·  " + game.transmission;

            for (int i = 0; i < 3; i++)
            {
                slotTexts[i].gameObject.SetActive(active && !game.paused);
                slotPanels[i].gameObject.SetActive(active && !game.paused);
                var token = game.player.slots[i];
                string select = game.player.selectedSlot == i ? "● " : "○ ";
                slotTexts[i].text = select + "0" + (i + 1) + "  " + (token == null ? "EMPTY" : token.displayName + "\n   " + token.pattern + " / I" + token.intensity);
                slotTexts[i].color = token == null ? new Color(.5f, .56f, .58f) : token.color;
                slotPanels[i].color = game.player.selectedSlot == i ? new Color(.25f, .72f, .76f, .68f) : new Color(.18f, .34f, .38f, .46f);
            }

            float alert = game.guard == null ? 0f : game.guard.Alert01;
            alertFill.transform.parent.gameObject.SetActive(active && !game.paused && alert > .01f);
            alertFill.fillAmount = alert;
            promptText.gameObject.SetActive(playing);
            promptPanel.gameObject.SetActive(playing);
            promptText.text = game.player.Prompt;
            reticleText.gameObject.SetActive(playing);
            captureFill.gameObject.SetActive(playing && game.player.CaptureProgress > .001f);
            captureFill.fillAmount = game.player.CaptureProgress;
            heatFill.transform.parent.gameObject.SetActive(playing);
            heatLabel.gameObject.SetActive(playing);
            heatFill.fillAmount = game.deckHeat;
            heatFill.color = Color.Lerp(GamePalette.Cyan, GamePalette.Red, game.deckHeat);
            securityText.gameObject.SetActive(playing);
            securityFill.gameObject.SetActive(playing);
            string securityState = game.SecurityLevel == 0 ? "STEALTH" : game.SecurityLevel == 1 ? "INVESTIGATE" : game.SecurityLevel == 2 ? "SEARCH" : "LOCKDOWN";
            securityText.text = "LISTENING NETWORK  L" + game.SecurityLevel + " / " + securityState;
            securityText.color = game.SecurityLevel >= 3 ? GamePalette.Red : game.SecurityLevel == 2 ? GamePalette.Orange : GamePalette.Ivory;
            securityFill.fillAmount = game.Security01;
            securityFill.color = Color.Lerp(GamePalette.Cyan, GamePalette.Red, game.Security01);
            bool tutorialVisible = playing && Time.time - game.runStartedAt < 150f && !game.songCollected;
            tutorialPanel.gameObject.SetActive(tutorialVisible);
            tutorialText.gameObject.SetActive(tutorialVisible);
            if (tutorialVisible)
            {
                if (game.soundsCaptured == 0) tutorialText.text = "FIELD NOTE  靠近青色声源，按住 E 抽取声音";
                else if (game.soundsReleased == 0) tutorialText.text = "FIELD NOTE  用 1/2/3 选择声轨，E 将声音投到准星位置";
                else if (game.soundEdits == 0) tutorialText.text = "FIELD NOTE  Z 改节奏，X 改强度；C 可把下一条声轨参数拼入当前身份";
                else if (game.SecurityLevel >= 2) tutorialText.text = "FIELD NOTE  前往地下声学路由器，可用设备热量换取警戒清除";
                else if (!game.archiveVaultUnlocked) tutorialText.text = "FIELD NOTE  阅读节点隐喻，组合身份、节奏与强度";
                else tutorialText.text = "FIELD NOTE  封存已解除，取得旋律并从北侧撤离";
            }
            float danger = alert * (.035f + Mathf.Sin(Time.time * 8f) * .012f);
            dangerVeil.gameObject.SetActive(playing && alert > .01f);
            dangerVeil.color = new Color(GamePalette.Red.r, GamePalette.Red.g, GamePalette.Red.b, danger);

            settingsText.gameObject.SetActive(game.paused);
            if (game.paused)
            {
                if (Input.GetKeyDown(KeyCode.F1)) game.subtitlesEnabled = !game.subtitlesEnabled;
                if (Input.GetKeyDown(KeyCode.F2)) game.cameraMotionEnabled = !game.cameraMotionEnabled;
                if (Input.GetKeyDown(KeyCode.Minus)) game.masterVolume = Mathf.Clamp01(game.masterVolume - .1f);
                if (Input.GetKeyDown(KeyCode.Equals)) game.masterVolume = Mathf.Clamp01(game.masterVolume + .1f);
                if (Input.GetKeyDown(KeyCode.F1) || Input.GetKeyDown(KeyCode.F2) ||
                    Input.GetKeyDown(KeyCode.Minus) || Input.GetKeyDown(KeyCode.Equals)) game.SaveSettings();
                settingsText.text = "MONITORING PAUSED / 监听暂停\n\n" +
                    "F1  字幕：" + (game.subtitlesEnabled ? "开启" : "关闭") + "\n" +
                    "F2  镜头动态：" + (game.cameraMotionEnabled ? "开启" : "关闭") + "\n" +
                    "- / +  主音量：" + Mathf.RoundToInt(game.masterVolume * 100f) + "%\n\n" +
                    "最近检查点：" + game.checkpointName + "\n" +
                    "恢复次数：" + game.recoveries + "\n\n" +
                    "ESC 返回   ·   R 重置关卡";
            }
        }

        Text MakeText(Transform parent, string name, Vector2 position, Vector2 size, int fontSize, TextAnchor anchor)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            var text = go.AddComponent<Text>();
            text.font = font;
            text.fontSize = fontSize;
            text.alignment = anchor;
            text.color = GamePalette.Ivory;
            text.horizontalOverflow = HorizontalWrapMode.Wrap;
            text.verticalOverflow = VerticalWrapMode.Overflow;
            SetRect(text.rectTransform, new Vector2(0, 1), position, size, new Vector2(0, 1));
            return text;
        }

        Image MakeImage(Transform parent, string name, Color color)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            var image = go.AddComponent<Image>();
            image.color = color;
            return image;
        }

        void ApplyTexture(Image image, float alpha)
        {
            if (image == null || spectrogramSprite == null) return;
            image.sprite = spectrogramSprite;
            image.type = Image.Type.Simple;
            image.preserveAspect = false;
            image.color = new Color(.32f, .52f, .58f, alpha);
        }

        static void SetRect(RectTransform rect, Vector2 anchor, Vector2 position, Vector2 size, Vector2 pivot)
        {
            rect.anchorMin = rect.anchorMax = anchor;
            rect.pivot = pivot;
            rect.anchoredPosition = position;
            rect.sizeDelta = size;
        }
    }

    public sealed class SmokeTestRunner : MonoBehaviour
    {
        IEnumerator Start()
        {
            yield return new WaitForSeconds(.2f);
            var game = SoundSmugglerBootstrap.Instance;
            var sources = FindObjectsOfType<CapturableSoundSource>();
            CapturableSoundSource machine = null;
            CapturableSoundSource alarm = null;
            foreach (var source in sources)
            {
                if (source.soundId == "machine_hum") machine = source;
                if (source.soundId == "archive_alarm") alarm = source;
            }
            Require(machine != null, "machine source missing");
            Require(alarm != null, "alarm source missing");
            Require(sources.Length >= 4, "expanded sound source set incomplete");
            Require(FindObjectOfType<SilenceWarden>() != null, "silence warden missing");
            Require(FindObjectsOfType<AcousticSurface>().Length >= 3, "acoustic material set incomplete");
            Require(FindObjectOfType<AcousticControlNode>() != null, "maintenance control node missing");
            Require(GameObject.Find("Maintenance Layer") != null, "maintenance layer missing");
            Require(FindObjectOfType<CanvasHud>() != null, "canvas HUD missing");
            Require(FindObjectsOfType<ActionCheckpoint>().Length == 3, "checkpoint set incomplete");
            Vector3 testCheckpoint = new Vector3(1f, 1f, 2f);
            game.SetCheckpoint("自动测试点", testCheckpoint);
            game.failed = true;
            game.player.enabled = false;
            game.RestoreCheckpoint();
            Require(!game.failed && game.player.enabled && Vector3.Distance(game.player.transform.position, testCheckpoint) < .1f,
                "checkpoint recovery failed");
            Require(game.recoveries == 1, "recovery statistics failed");
            // PlayerPrefs can be unavailable in headless CI runners; gameplay persistence
            // is exercised in normal builds and should not prevent the structural smoke test.
            try { game.SaveSettings(); }
            catch (PlayerPrefsException) { Debug.LogWarning("SMOKE_TEST: PlayerPrefs unavailable in headless mode"); }
            Require(game.player.slots.Length == 3, "three-track deck missing");
            Require(FindObjectOfType<FirstPersonSoundDeck>() != null, "first-person sound deck missing");
            Require(FindObjectsOfType<SecuritySignalLight>().Length == 4, "security network visual feedback incomplete");
            Require(FindObjectsOfType<LockdownBarrier>().Length == 2, "lockdown barrier set incomplete");
            Require(FindObjectOfType<SecurityAudioDirector>() != null, "adaptive security audio missing");
            Require(FindObjectOfType<TunerInspector>() != null, "tuner inspector missing");
            var voiceGate = FindObjectOfType<VoicePrintGate>();
            Require(voiceGate != null, "voice-print alternate route missing");
            NoiseBus.Emit(voiceGate.transform.position, 12f, "signature:guard_call:COMMAND:1");
            yield return new WaitForSeconds(.1f);
            Require(voiceGate.IsOpen, "voice-print alternate route did not open");
            Require(FindObjectOfType<GuardVisionFx>() != null, "guard listening field missing");
            Require(FindObjectsOfType<ObjectiveBeacon>().Length == 4, "objective beacon set incomplete");
            Require(FindObjectsOfType<SignalOscillator>().Length >= 5, "dynamic environment signals missing");
            machine.Capture();
            Require(FindObjectOfType<SilenceZone>() != null, "capture did not create abnormal silence");
            yield return new WaitForSeconds(1.4f);
            var gate = FindObjectOfType<SoundGate>();
            Require(gate != null && gate.transform.position.y < .6f, "listening gate did not open");
            alarm.Capture();
            Require(game.alarmSilenced, "alarm capture did not update progression");
            Require(game.soundsCaptured == 2, "capture statistics did not update");
            var cipherNodes = FindObjectsOfType<ArchiveCipherNode>();
            Require(cipherNodes.Length == 3, "archive cipher node set incomplete");
            foreach (var node in cipherNodes)
            {
                NoiseBus.Emit(node.transform.position, 8f,
                    "signature:" + node.requiredId + ":" + node.requiredPattern + ":" + node.requiredIntensity);
                yield return new WaitForSeconds(.06f);
            }
            Require(game.archiveVaultUnlocked && game.archiveNodesSolved == 3, "archive cipher progression failed");
            game.CollectSong();
            Require(game.songCollected, "song progression failed");
            game.Complete();
            Require(game.completed, "exit completion failed");
            Require(game.completionTime >= 0f, "completion statistics invalid");
            Debug.Log("SOUND_SMUGGLER_SMOKE_TEST_PASS");
            yield return new WaitForSeconds(.1f);
            Application.Quit(0);
        }

        static void Require(bool condition, string message)
        {
            if (!condition)
            {
                Debug.LogError("SOUND_SMUGGLER_SMOKE_TEST_FAIL: " + message);
                Application.Quit(2);
                throw new Exception(message);
            }
        }
    }

    public sealed class GalleryCaptureRunner : MonoBehaviour
    {
        IEnumerator Start()
        {
            var args = Environment.GetCommandLineArgs();
            string output = Application.persistentDataPath;
            for (int i = 0; i < args.Length - 1; i++)
                if (args[i] == "-gallerydir") output = args[i + 1];
            Directory.CreateDirectory(output);

            yield return new WaitForSecondsRealtime(1.2f);
            ScreenCapture.CaptureScreenshot(Path.Combine(output, "01_title.png"));
            yield return new WaitForSecondsRealtime(1f);

            var game = SoundSmugglerBootstrap.Instance;
            game.started = true;
            game.player.enabled = false;
            game.player.transform.position = new Vector3(0, 1f, -3.5f);
            game.player.transform.rotation = Quaternion.Euler(0, -28f, 0);
            game.player.view.transform.localRotation = Quaternion.Euler(-4f, 0, 0);
            yield return null;
            ScreenCapture.CaptureScreenshot(Path.Combine(output, "02_entry.png"));
            yield return new WaitForSecondsRealtime(1f);

            game.player.transform.position = new Vector3(1.2f, 1f, 8.3f);
            game.player.transform.rotation = Quaternion.Euler(0, 12f, 0);
            game.player.view.transform.localRotation = Quaternion.Euler(-2f, 0, 0);
            yield return null;
            ScreenCapture.CaptureScreenshot(Path.Combine(output, "03_routes.png"));
            yield return new WaitForSecondsRealtime(1f);

            game.player.transform.position = new Vector3(1.8f, 1f, 16.2f);
            game.player.transform.rotation = Quaternion.Euler(0, 35f, 0);
            game.player.view.transform.localRotation = Quaternion.Euler(-3f, 0, 0);
            yield return null;
            ScreenCapture.CaptureScreenshot(Path.Combine(output, "04_archive.png"));
            yield return new WaitForSecondsRealtime(1.4f);
            Debug.Log("SOUND_SMUGGLER_GALLERY_CAPTURE_PASS: " + output);
            Application.Quit(0);
        }
    }

    public static class ProceduralAudio
    {
        const int Rate = 44100;
        public static AudioClip CreateHum(string name, float frequency, float seconds)
        {
            int count = Mathf.RoundToInt(Rate * seconds);
            var data = new float[count];
            for (int i = 0; i < count; i++)
            {
                float t = i / (float)Rate;
                data[i] = (Mathf.Sin(t * frequency * Mathf.PI * 2f) * .45f +
                           Mathf.Sin(t * frequency * 2.01f * Mathf.PI * 2f) * .13f +
                           Mathf.Sin(t * 7f) * .04f) * .6f;
            }
            return Clip(name, data);
        }
        public static AudioClip CreateTap(string name, float seconds)
        {
            int count = Mathf.RoundToInt(Rate * seconds); var data = new float[count];
            for (int i=0;i<count;i++) { float t=i/(float)count; data[i]=(UnityEngine.Random.value*2f-1f)*Mathf.Pow(1f-t,5f)*.5f; }
            return Clip(name,data);
        }
        public static AudioClip CreateSweep(string name, float from, float to, float seconds)
        {
            int count=Mathf.RoundToInt(Rate*seconds); var data=new float[count]; float phase=0;
            for(int i=0;i<count;i++){float t=i/(float)count; float f=Mathf.Lerp(from,to,t); phase+=f/Rate*Mathf.PI*2; data[i]=Mathf.Sin(phase)*Mathf.Sin(t*Mathf.PI)*.6f;}
            return Clip(name,data);
        }
        public static AudioClip CreatePulseBed(string name, float frequency, float seconds)
        {
            int count = Mathf.RoundToInt(Rate * seconds);
            var data = new float[count];
            for (int i = 0; i < count; i++)
            {
                float t = i / (float)Rate;
                float pulse = Mathf.Pow(Mathf.Max(0f, Mathf.Sin(t * Mathf.PI * 2f * (seconds < 1f ? 2.5f : 1.25f))), 5f);
                float carrier = Mathf.Sin(t * frequency * Mathf.PI * 2f) * .22f + Mathf.Sin(t * frequency * 2.01f * Mathf.PI * 2f) * .08f;
                data[i] = carrier * (.3f + pulse * .7f);
            }
            return Clip(name, data);
        }
        public static AudioClip CreateAlarm(string name, float seconds)
        {
            int count = Mathf.RoundToInt(Rate * seconds);
            var data = new float[count];
            for (int i = 0; i < count; i++)
            {
                float t = i / (float)Rate;
                float gate = (t % .4f) < .23f ? 1f : 0f;
                data[i] = Mathf.Sin(t * 720f * Mathf.PI * 2f) * gate * .32f;
            }
            return Clip(name, data);
        }
        public static AudioClip CreateNoise(string name, float seconds)
        {
            int count = Mathf.RoundToInt(Rate * seconds);
            var data = new float[count];
            float smooth = 0f;
            for (int i = 0; i < count; i++)
            {
                smooth = Mathf.Lerp(smooth, UnityEngine.Random.value * 2f - 1f, .18f);
                data[i] = smooth * .28f;
            }
            return Clip(name, data);
        }
        public static AudioClip CreateVoicePrint(string name, float seconds)
        {
            int count = Mathf.RoundToInt(Rate * seconds);
            var data = new float[count];
            for (int i = 0; i < count; i++)
            {
                float t = i / (float)Rate;
                int syllable = Mathf.FloorToInt(t / .28f);
                float local = (t % .28f) / .28f;
                float gate = Mathf.Sin(local * Mathf.PI);
                float fundamental = 105f + (syllable % 3) * 17f;
                data[i] = (Mathf.Sin(t * fundamental * Mathf.PI * 2f) * .24f +
                    Mathf.Sin(t * fundamental * 2.1f * Mathf.PI * 2f) * .09f) * gate;
            }
            return Clip(name, data);
        }
        public static AudioClip CreateChord(string name, float[] frequencies, float seconds)
        {
            int count=Mathf.RoundToInt(Rate*seconds); var data=new float[count];
            for(int i=0;i<count;i++){float t=i/(float)Rate; float env=Mathf.Exp(-t*1.4f); foreach(float f in frequencies)data[i]+=Mathf.Sin(t*f*Mathf.PI*2f)*env*.16f;}
            return Clip(name,data);
        }
        static AudioClip Clip(string name,float[] data){var clip=AudioClip.Create(name,data.Length,1,Rate,false);clip.SetData(data,0);return clip;}
        public static void PlayOneShot(Vector3 pos,AudioClip clip,float volume)
        {
            var go=new GameObject("OneShot "+clip.name);go.transform.position=pos;var src=go.AddComponent<AudioSource>();
            src.clip=clip;src.volume=volume;src.spatialBlend=.75f;src.minDistance=1;src.maxDistance=14;src.Play();
            UnityEngine.Object.Destroy(go,clip.length+.1f);
        }
    }
}
