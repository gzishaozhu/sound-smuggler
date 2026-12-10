using System;
using System.Linq;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using SoundSmuggler;

public static class JueyingChapterValidation
{
    public static void Validate()
    {
        const string scenePath="Assets/Scenes/ZhouChapter01.unity";
        EditorSceneManager.OpenScene(scenePath);
        var installer=UnityEngine.Object.FindObjectOfType<ZH01ChapterInstaller>();
        if(!installer)throw new Exception("Chapter installer missing");
        var prefab=AssetDatabase.LoadAssetAtPath<GameObject>("Assets/JueyingGeneratedV02/JueyingV02.prefab");
        if(installer.playerPrefab != prefab)throw new Exception("Chapter player does not use the approved prefab");
        ValidateAssets();
    }

    public static void ValidateAssets()
    {
        var prefab=AssetDatabase.LoadAssetAtPath<GameObject>("Assets/JueyingGeneratedV02/JueyingV02.prefab");
        if(!prefab)throw new Exception("Approved player prefab missing");
        var animator=prefab.GetComponentInChildren<Animator>(true);
        if(!animator||!animator.avatar||!animator.avatar.isHuman||!animator.avatar.isValid||!animator.runtimeAnimatorController)throw new Exception("Player avatar invalid");
        foreach(var name in new[]{"idle","walk","run","jump","run_upstairs","swim","box_01","box_02","box_03","front_kick_01","front_kick_02","fire"})
            if(!animator.runtimeAnimatorController.animationClips.Any(c=>c.name==name))throw new Exception("Missing action "+name);

        var material=AssetDatabase.LoadAssetAtPath<Material>("Assets/JueyingGeneratedV02/Jueying.mat");
        if(!material || !material.mainTexture || material.shader.name!="Jueying/ChapterArmor")
            throw new Exception("Chapter armor material or base texture missing");
        if(!prefab.GetComponentsInChildren<SkinnedMeshRenderer>(true).Any(r=>r.sharedMaterials.Contains(material)))
            throw new Exception("Chapter armor material is unassigned");
        var shaders=new[]{material.shader,Resources.Load<Shader>("ReviewGlow"),Resources.Load<Shader>("JueyingArtSprite"),Resources.Load<Shader>("JueyingMovementEcho")};
        foreach(var shader in shaders)
            if(!shader || !shader.isSupported || ShaderUtil.ShaderHasError(shader))
                throw new Exception("Shader missing, unsupported or failed compilation: "+shader);
        
        foreach(var resource in new[]{"Jueying_CoolingFlourish41","JueyingMovementEcho","Jueying_ShoulderCrown35","Jueying_AegisFace30"})
            if(!AssetDatabase.FindAssets(resource,new[]{"Assets/Resources"}).Any())throw new Exception("Missing effect "+resource);
        Debug.Log("JUEYING_EDITOR_VALIDATION_OK");
    }

    public static void Play()
    {
        EditorSceneManager.OpenScene("Assets/Scenes/ArchiveMenu.unity");
        EditorApplication.EnterPlaymode();
    }
}

