using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
public static class ArchiveBuild
{
    static string output="Builds/ArchiveV7";
    public static void BuildV15(){output="Builds/ArchiveV15";Build();}
    public static void BuildV18(){output="Builds/ArchiveV18";Build();}
    public static void BuildV19(){output="Builds/ArchiveV19";Build();}
    public static void Build()
    {
        string[] scenes={"Assets/Scenes/ArchiveMenu.unity","Assets/Scenes/ArchiveTutorial.unity","Assets/Scenes/SilentTenement.unity","Assets/Scenes/BroadcastSpine.unity","Assets/Scenes/UnheardMuseum.unity"};
        foreach(string path in scenes)if(!File.Exists(path)){var s=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);EditorSceneManager.SaveScene(s,path);}
        foreach(int n in new[]{1,2,3})if(!File.Exists("Assets/Resources/Chapters/CH"+n+"_geometry.bytes"))throw new Exception("Missing geometry "+n);
        AssetDatabase.Refresh();
        ArchivePropBuild.Prepare();
        ArchiveTripoBuild.Prepare();
        var actor=AssetImporter.GetAtPath("Assets/Resources/ArchiveActors/Listener.fbx") as ModelImporter;
        if(actor){actor.importAnimation=true;actor.animationType=ModelImporterAnimationType.Legacy;actor.animationWrapMode=WrapMode.Loop;actor.SaveAndReimport();}
        var player=AssetImporter.GetAtPath("Assets/Resources/ArchiveActors/Player.fbx") as ModelImporter;
        if(player){player.importAnimation=true;player.animationType=ModelImporterAnimationType.Legacy;player.animationWrapMode=WrapMode.Loop;player.SaveAndReimport();}
        foreach(string name in new[]{"Hound","Calibrator"}){var importer=AssetImporter.GetAtPath("Assets/Resources/ArchiveActors/"+name+".fbx") as ModelImporter;if(importer){importer.importAnimation=true;importer.animationType=ModelImporterAnimationType.Legacy;importer.animationWrapMode=WrapMode.Loop;importer.SaveAndReimport();}}
        foreach(string path in Directory.GetFiles("Assets/Resources/ArchiveUI","*.png"))
        {var importer=AssetImporter.GetAtPath(path) as TextureImporter;if(importer){importer.maxTextureSize=2048;importer.mipmapEnabled=false;importer.textureCompression=TextureImporterCompression.Compressed;importer.SaveAndReimport();}}
        EditorBuildSettings.scenes=Array.ConvertAll(scenes,p=>new EditorBuildSettingsScene(p,true));
        Directory.CreateDirectory(output);
        var report=BuildPipeline.BuildPlayer(scenes,output+"/SoundSmuggler.exe",BuildTarget.StandaloneWindows64,BuildOptions.None);
        Debug.Log("ARCHIVE_BUILD "+report.summary.result);
        if(report.summary.result!=UnityEditor.Build.Reporting.BuildResult.Succeeded)throw new Exception("Archive build failed");
    }
}
