using UnityEngine;
using UnityEngine.Rendering.PostProcessing;
using SoundSmuggler.EnvironmentArt;

namespace SoundSmuggler
{
    public sealed class ZH01PerformanceMode : MonoBehaviour
    {
        ZH01ChapterSession session;
        ZH01InstancedEnvironment environment;
        ZH01PlanarWaterReflection reflection;
        PostProcessLayer post;
        PostProcessLayer.Antialiasing originalAntialiasing;
        bool originalCulling;
        bool originalOffscreenShadows;
        bool originalReflection;
        bool initialized;
        public bool Active { get; private set; }

        public void Initialize(ZH01ChapterSession chapter)
        {
            session = chapter;
            environment = session.environment.GetComponent<ZH01InstancedEnvironment>();
            reflection = session.playerCamera.GetComponent<ZH01PlanarWaterReflection>();
            post = session.playerCamera.GetComponent<PostProcessLayer>();
            if (environment)
            {
                originalCulling = environment.performanceCullingEnabled;
                originalOffscreenShadows = environment.renderOffscreenShadowCasters;
            }
            if (reflection) originalReflection = reflection.enabled;
            if (post) originalAntialiasing = post.antialiasingMode;
            initialized = true;
        }

        public void SetActive(bool lowQuality)
        {
            if (!initialized || Active == lowQuality) return;
            Active = lowQuality;
            if (environment)
            {
                environment.performanceCullingEnabled = lowQuality || originalCulling;
                environment.renderOffscreenShadowCasters = !lowQuality && originalOffscreenShadows;
            }
            if (reflection) reflection.enabled = !lowQuality && originalReflection;
            if (post)
            {
                post.antialiasingMode = lowQuality
                    ? PostProcessLayer.Antialiasing.FastApproximateAntialiasing
                    : originalAntialiasing;
                post.ResetHistory();
            }
        }

        void Update()
        {
            if (!initialized || ArchiveProfiles.IsTest || !session.IsReady || session.hud.Paused ||
                !Input.GetKeyDown(KeyCode.F8)) return;
            SetActive(!Active);
            session.hud.Notify(Active ? "当前为低画质，按 F8 恢复原画质" : "当前为原画质，按 F8 切换低画质", 6);
        }
    }
}
