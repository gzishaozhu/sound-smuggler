using UnityEngine;

namespace SoundSmuggler
{
    /// <summary>Loads the accepted Marble v03 panorama at runtime without serializing a skybox reference into the scene.</summary>
    public sealed class Modern09MarbleBackdrop : MonoBehaviour
    {
        Material runtimeMaterial;

        void Awake()
        {
            try
            {
                var texture = Resources.Load<Texture2D>("Modern09/Marble11_v03_pano");
                var shader = Shader.Find("Skybox/Panoramic");
                if (texture == null || shader == null) return;
                runtimeMaterial = new Material(shader) { name = "MOD09_Marble_v03_RuntimeSky" };
                runtimeMaterial.SetTexture("_MainTex", texture);
                runtimeMaterial.SetFloat("_Exposure", 0.8f);
                runtimeMaterial.SetFloat("_Rotation", 0f);
                RenderSettings.skybox = runtimeMaterial;
                DynamicGI.UpdateEnvironment();
                Debug.Log("MOD09_MARBLE_V03_BACKDROP_READY");
            }
            catch (System.Exception ex)
            {
                Debug.LogWarning("MOD09_MARBLE_V03_BACKDROP_SKIPPED " + ex.Message);
            }
        }

        void OnDestroy()
        {
            if (runtimeMaterial != null) Destroy(runtimeMaterial);
        }
    }
}
