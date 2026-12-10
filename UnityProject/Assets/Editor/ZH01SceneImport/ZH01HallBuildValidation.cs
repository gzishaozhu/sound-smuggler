using System;
using System.Linq;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace SoundSmuggler.EnvironmentArt.Editor
{
    public sealed class ZH01HallBuildValidation : IProcessSceneWithReport
    {
        const string Chapter = "Assets/Scenes/ZhouChapter01.unity";
        const string Art = "Assets/Art/Environments/ZhouChapter01/";
        const string ReviewedMaterials = Art + "Generated/HallInteriorConstants/";
        const string BakedMaterials = Art + "SourceModels/HallInteriors/HallRemainingBake/";

        public int callbackOrder => 0;

        public void OnProcessScene(Scene scene, BuildReport report)
        {
            if (report == null || scene.path != Chapter) return;
            var transforms = scene.GetRootGameObjects()
                .SelectMany(root => root.GetComponentsInChildren<Transform>(true)).ToArray();

            ValidateHall(transforms, "Central", 213);
            ValidateHall(transforms, "Waterside", 146);
        }

        static void ValidateHall(Transform[] transforms, string hall, int reviewedCount)
        {
            string name = "ZH01 " + hall + " Hall Interior";
            var rooms = transforms.Where(transform => transform.name == name).ToArray();
            if (rooms.Length != 1 || !rooms[0].gameObject.activeInHierarchy)
                throw new BuildFailedException("Expected one active reviewed room: " + name);

            var renderers = rooms[0].GetComponentsInChildren<MeshRenderer>(true);
            int reviewed = 0;
            foreach (var renderer in renderers)
            {
                var materials = renderer.sharedMaterials;
                if (renderer.enabled && renderer.gameObject.activeInHierarchy &&
                    materials.Any(material => !material || !material.shader))
                    throw new BuildFailedException($"{name}: missing material or shader on {renderer.name}");
                bool hasReviewedMaterial = false;
                foreach (var material in materials.Where(item => item))
                {
                    string path = AssetDatabase.GetAssetPath(material);
                    bool isReviewedBanner = path.StartsWith(Art + "SourceModels/HallInteriors/CentralBannerIrradiance/", StringComparison.Ordinal);
                    hasReviewedMaterial |= path.StartsWith(ReviewedMaterials, StringComparison.Ordinal) || isReviewedBanner;
                    if (isReviewedBanner && (!material.HasProperty("_HallIrradianceTex") ||
                        !material.GetTexture("_HallIrradianceTex") || !material.GetTexture("_MainTex")))
                        throw new BuildFailedException($"{name}: missing approved banner atlas on {renderer.name}");
                    if (path.StartsWith(BakedMaterials, StringComparison.Ordinal) &&
                        (!material.HasProperty("_MainTex") ||
                         string.IsNullOrEmpty(AssetDatabase.GetAssetPath(material.GetTexture("_MainTex")))))
                        throw new BuildFailedException($"{name}: missing baked color texture on {renderer.name}");
                }
                if (hasReviewedMaterial) reviewed++;
            }

            // A legacy FBX import retains the meshes but falls back to white materials on these surfaces.
            if (reviewed < reviewedCount)
                throw new BuildFailedException($"{name}: only {reviewed} renderers use reviewed materials (expected at least {reviewedCount}).");
            Debug.Log($"ZH01_HALL_BUILD_ASSETS hall={hall} reviewed={reviewed} renderers={renderers.Length}");
        }
    }
}



