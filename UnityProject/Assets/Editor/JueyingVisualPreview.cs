using System;
using System.IO;
using System.Linq;
using System.Reflection;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using SoundSmuggler.EnvironmentArt;

// Renders the production prefab and effect emitters without loading chapter geometry.
public static class JueyingVisualPreview
{
    const BindingFlags Private = BindingFlags.Instance | BindingFlags.NonPublic;
    static void Set(object target, string name, object value)
    {
        target.GetType().GetField(name, Private).SetValue(target, value);
    }

    public static void Render()
    {
        JueyingChapterValidation.ValidateAssets();
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        string folder = Path.Combine(Path.GetTempPath(), "JueyingVisualPreview");
        Directory.CreateDirectory(folder);
        var actor = UnityEngine.Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/JueyingGeneratedV02/JueyingV02.prefab"));
        var animator = actor.GetComponentInChildren<Animator>();
        animator.Rebind();
        var idle = animator.runtimeAnimatorController.animationClips.First(c => c.name == "idle");
        idle.SampleAnimation(actor, .2f);
        var renderers = actor.GetComponentsInChildren<SkinnedMeshRenderer>();
        var bounds = renderers[0].bounds;
        foreach (var renderer in renderers) bounds.Encapsulate(renderer.bounds);
        var camera = new GameObject("Character preview camera").AddComponent<Camera>();
        camera.clearFlags = CameraClearFlags.SolidColor;
        camera.allowHDR = true;
        camera.renderingPath = RenderingPath.Forward;
        camera.fieldOfView = 34;
        camera.nearClipPlane = .05f;
        camera.farClipPlane = 25;
        camera.transform.position = bounds.center + new Vector3(1.9f, .25f, 3.6f);
        camera.transform.LookAt(bounds.center);
        var key = new GameObject("Preview key").AddComponent<Light>();
        key.type = LightType.Directional;
        key.intensity = 1.1f;
        key.transform.rotation = Quaternion.Euler(30, -130, 0);
        RenderSettings.ambientLight = new Color(.25f,.25f,.25f);
        var grading = camera.gameObject.AddComponent<ZH01BlenderColorTransform>();
        grading.transferLut = AssetDatabase.LoadAssetAtPath<Texture3D>("Assets/Art/Environments/ZhouChapter01/Generated/ZH01_ActualBlenderAgX.asset");
        grading.transferMaterialTemplate = AssetDatabase.LoadAssetAtPath<Material>("Assets/Art/Environments/ZhouChapter01/Materials/ZH01_ActualBlenderAgX.mat");
        if (!grading.transferLut) throw new Exception("Chapter color transform LUT missing");
        Shader.SetGlobalFloat("_ZH01NativeReflectionGammaEncoded", 1);
        camera.backgroundColor = new Color(.48f,.46f,.42f);
        Capture(camera, Path.Combine(folder,"01_Armor_Bright.png"));
        camera.backgroundColor = new Color(.025f,.03f,.04f);
        Capture(camera, Path.Combine(folder,"02_Armor_Dark.png"));

        var armor = new Material(renderers[0].sharedMaterial);
        foreach (var renderer in renderers) renderer.sharedMaterial = armor;
        camera.backgroundColor = new Color(.48f,.46f,.42f);
        camera.transform.position = bounds.center + new Vector3(-1.9f,.25f,-3.6f);
        camera.transform.LookAt(bounds.center);
        armor.SetFloat("_MidtoneLift",0);
        Capture(camera,Path.Combine(folder,"05_Back_Before.png"));
        armor.SetFloat("_MidtoneLift",1);
        Capture(camera,Path.Combine(folder,"06_Back_Lifted.png"));
        camera.transform.position = bounds.center + new Vector3(1.9f,.25f,3.6f);
        camera.transform.LookAt(bounds.center);
        Capture(camera,Path.Combine(folder,"07_Front_Lifted.png"));
        camera.backgroundColor = new Color(.023f,.023f,.027f);
        camera.fieldOfView = 32;
        camera.transform.position = bounds.center + new Vector3(0,0,3.45f);
        camera.transform.LookAt(bounds.center);
        Capture(camera,Path.Combine(folder,"08_DesignMatch_Front.png"));
        camera.transform.position = bounds.center + new Vector3(0,0,-3.45f);
        camera.transform.LookAt(bounds.center);
        Capture(camera,Path.Combine(folder,"09_DesignMatch_Back.png"));
        camera.transform.position = bounds.center + new Vector3(1.9f,.25f,3.6f);
        camera.transform.LookAt(bounds.center);
        var effects = actor.AddComponent<ZH01JueyingActions>();
        effects.enabled = false;
        effects.actor = actor;
        Set(effects,"anim",animator);
        Set(effects,"cam",camera);
        Set(effects,"glow",new Material(Resources.Load<Shader>("ReviewGlow")));
        typeof(ZH01JueyingActions).GetMethod("LoadEffectArt",Private).Invoke(effects,null);
        var fist = animator.GetBoneTransform(HumanBodyBones.RightHand).position;
        typeof(ZH01JueyingActions).GetMethod("EmitStrikingDart",Private).Invoke(effects,new object[]{fist,actor.transform.forward});
        camera.backgroundColor = new Color(.48f,.46f,.42f);
        Capture(camera, Path.Combine(folder,"03_Strike_Bright.png"));
        camera.backgroundColor = new Color(.025f,.03f,.04f);
        Capture(camera, Path.Combine(folder,"04_Strike_Dark.png"));
        Shader.SetGlobalFloat("_ZH01NativeReflectionGammaEncoded", 0);
        Debug.Log("JUEYING_VISUAL_PREVIEW_OK " + folder);
    }

    static void Capture(Camera camera, string path)
    {
        var target = RenderTexture.GetTemporary(1200,1200,24,RenderTextureFormat.ARGBHalf);
        var image = new Texture2D(1200,1200,TextureFormat.RGB24,false);
        var previous = RenderTexture.active;
        try
        {
            camera.targetTexture = target;
            camera.Render();
            RenderTexture.active = target;
            image.ReadPixels(new Rect(0,0,1200,1200),0,0);
            image.Apply();
            File.WriteAllBytes(path,image.EncodeToPNG());
        }
        finally
        {
            camera.targetTexture = null;
            RenderTexture.active = previous;
            UnityEngine.Object.DestroyImmediate(image);
            RenderTexture.ReleaseTemporary(target);
        }
    }
}
