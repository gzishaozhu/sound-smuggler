using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
public static class ChapterBuild
{
    [MenuItem("Sound Smuggler/Build Integrated Chapters V6")]
    public static void Build()
    {
        string[] scenes={"Assets/Scenes/VerticalSlice.unity","Assets/Scenes/BroadcastSpine.unity","Assets/Scenes/UnheardMuseum.unity"};
        foreach(int n in new[]{2,3}) if(!File.Exists("Assets/Resources/Chapters/CH"+n+"_geometry.bytes")) throw new Exception("Missing chapter geometry "+n);
        for(int i=1;i<3;i++)if(!File.Exists(scenes[i])){var s=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);EditorSceneManager.SaveScene(s,scenes[i]);}
        EditorBuildSettings.scenes=Array.ConvertAll(scenes,p=>new EditorBuildSettingsScene(p,true));AssetDatabase.Refresh();
        Directory.CreateDirectory("Builds/ChaptersV6");
        var report=BuildPipeline.BuildPlayer(scenes,"Builds/ChaptersV6/SoundSmuggler.exe",BuildTarget.StandaloneWindows64,BuildOptions.Development);
        Debug.Log("CHAPTER_BUILD_RESULT "+report.summary.result);
        if(report.summary.result!=UnityEditor.Build.Reporting.BuildResult.Succeeded)throw new Exception("Chapter build failed");
    }
}
