using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering.PostProcessing;
namespace SoundSmuggler.EnvironmentArt.Editor
{
    public static class ZH01PostProcessingSetup
    {
        public static void Apply(GameObject environment)
        {
            const string path="Assets/Art/Environments/ZhouChapter01/Generated/ZH01_SourceAmbientOcclusion.asset";
            var profile=AssetDatabase.LoadAssetAtPath<PostProcessProfile>(path);
            if(!profile){profile=ScriptableObject.CreateInstance<PostProcessProfile>();AssetDatabase.CreateAsset(profile,path);}
            if(!profile.TryGetSettings<AmbientOcclusion>(out var ao)){ao=profile.AddSettings<AmbientOcclusion>();AssetDatabase.AddObjectToAsset(ao,profile);}
            ao.enabled.Override(true);ao.mode.Override(AmbientOcclusionMode.MultiScaleVolumetricObscurance);ao.intensity.Override(.9f);ao.ambientOnly.Override(true);
            EditorUtility.SetDirty(ao);EditorUtility.SetDirty(profile);
            var visuals=environment.GetComponent<ZH01EnvironmentVisuals>();visuals.occlusionProfile=profile;
            visuals.postProcessResources=ZH01LinearPostResources.Build();
            var t=environment.transform.Find("ZH01 ambient occlusion volume");if(!t){t=new GameObject("ZH01 ambient occlusion volume").transform;t.SetParent(environment.transform,false);}t.gameObject.layer=31;
            var volume=t.GetComponent<PostProcessVolume>();if(!volume)volume=t.gameObject.AddComponent<PostProcessVolume>();volume.isGlobal=true;volume.priority=100;volume.weight=1;volume.sharedProfile=profile;
        }
    }
}
