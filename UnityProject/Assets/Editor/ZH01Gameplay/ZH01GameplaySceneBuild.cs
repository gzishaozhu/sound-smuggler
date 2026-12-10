using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEditor.Build.Reporting;
using UnityEngine;
using UnityEngine.AI;

namespace SoundSmuggler.EditorTools
{
    public static class ZH01GameplaySceneBuild
    {
        const string ScenePath="Assets/Scenes/ZhouChapter01.unity";
        const string EnvironmentPath="Assets/Art/Environments/ZhouChapter01/Prefabs/ZH01_Environment.prefab";
        static GameObject Required(string path)
        {var a=AssetDatabase.LoadAssetAtPath<GameObject>(path);if(!a)throw new Exception("Missing required asset: "+path);return a;}
        public static void CheckOnly(){ZH01GameplayChecks.Run();ZH01ActorContractChecks.Run();Debug.Log("ZH01_LOGIC_COMPILE_CHECK_COMPLETE");}
        public static void RebuildNavigationAndCheck(){Create();ZH01NavigationChecks.Diagnose();}
        public static void BuildInternal()
        {
            ZH01HudV03Assets.Configure();
            ZH01GameplayChecks.Run();
            ZH01ActorContractChecks.Run();
            if(!File.Exists(ScenePath))throw new Exception("Create the measured gameplay scene/navigation first");
            EditorSceneManager.OpenScene(ScenePath,OpenSceneMode.Single);
            var installer=UnityEngine.Object.FindObjectOfType<ZH01ChapterInstaller>();if(!installer)throw new Exception("Chapter installer missing");
            installer.firstPersonPrefab=Required("Assets/ActorSkills/GeneratedSpecific_v02/PCF02_FirstPersonRecorder_Tech.prefab");
            installer.gateGuardPrefab=Required("Assets/ActorSkills/GeneratedSpecific_v02/E01_NPC01_PoleThrust_Tech.prefab");
            EditorUtility.SetDirty(installer);EditorSceneManager.SaveScene(installer.gameObject.scene);AssetDatabase.SaveAssets();
            string output="D:/SoundSmuggler_Validation/Builds/ZH01_Internal_20261101";Directory.CreateDirectory(output);
            PlayerSettings.defaultScreenWidth=1600;PlayerSettings.defaultScreenHeight=900;PlayerSettings.fullScreenMode=FullScreenMode.Windowed;PlayerSettings.runInBackground=true;
            PlayerSettings.enableFrameTimingStats=true;
            var result=BuildPipeline.BuildPlayer(new[]{"Assets/Scenes/ArchiveMenu.unity",ScenePath},output+"/ZH01_Internal.exe",BuildTarget.StandaloneWindows64,BuildOptions.Development);
            if(result.summary.result!=BuildResult.Succeeded)throw new Exception("Internal initialization build failed: "+result.summary.result);
            Debug.Log("ZH01_INTERNAL_BUILD_OK "+output);
            // Validation copy only: avoid reopening the entire environment twice on the next batch launch.
            EditorSceneManager.OpenScene("Assets/Scenes/ArchiveMenu.unity",OpenSceneMode.Single);
        }
        [MenuItem("Sound Smuggler/ZH01/Build integrated chapter scene")]
        public static void Create()
        {
            var source=Required(EnvironmentPath);
            var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
            var environment=(GameObject)PrefabUtility.InstantiatePrefab(source);
            var bindings=environment.GetComponent<ZH01EnvironmentBindings>();if(!bindings)throw new Exception("Environment bindings missing");
            foreach(var c in environment.GetComponentsInChildren<Camera>(true))c.enabled=false;
            Physics.SyncTransforms();
            var sources=new List<NavMeshBuildSource>();
            NavMeshBuilder.CollectSources(environment.transform,~0,NavMeshCollectGeometry.PhysicsColliders,0,new List<NavMeshBuildMarkup>(),sources);
            if(sources.Count==0)throw new Exception("No imported collision geometry available for navigation");
            Debug.Log("ZH01_NAV_BAKE_BEGIN sources="+sources.Count+" bounds="+bindings.mapBounds);
            var settings=NavMesh.GetSettingsByID(0);settings.agentRadius=.3f;settings.agentHeight=1.8f;settings.agentClimb=.3f;settings.agentSlope=46;
            // 18cm cells admitted a diagonal cut onto a ~39cm two-step side edge.
            // Keep the real 30cm climb limit; increase bake precision rather than inflating the motor's step.
            settings.overrideVoxelSize=true;settings.voxelSize=.1f;settings.overrideTileSize=true;settings.tileSize=256;
            var navigation=NavMeshBuilder.BuildNavMeshData(settings,sources,bindings.mapBounds,Vector3.zero,Quaternion.identity);
            if(!navigation)throw new Exception("Navigation bake failed");
            Debug.Log("ZH01_NAV_BAKE_COMPLETE");
            Directory.CreateDirectory("Assets/Navigation/ZH01");const string navPath="Assets/Navigation/ZH01/ZH01_MainNavigation.asset";
            var existing=AssetDatabase.LoadAssetAtPath<NavMeshData>(navPath);
            if(existing){EditorUtility.CopySerialized(navigation,existing);UnityEngine.Object.DestroyImmediate(navigation);navigation=existing;EditorUtility.SetDirty(existing);}else AssetDatabase.CreateAsset(navigation,navPath);
            var root=new GameObject("ZH01 chapter controller");var installer=root.AddComponent<ZH01ChapterInstaller>();installer.environment=bindings;installer.navigation=navigation;
            installer.playerPrefab=Required("Assets/Actors/Generated/PCF02/PCF02.prefab");
            installer.gateGuardPrefab=Required("Assets/Actors/Generated/E01_NPC01/E01_NPC01.prefab");
            var pole=AssetDatabase.LoadAssetAtPath<GameObject>("Assets/ActorSkills/GeneratedSpecific_v02/E01_NPC01_PoleThrust_Tech.prefab");if(pole)installer.gateGuardPrefab=pole;
            installer.hearingGuardPrefab=Required("Assets/Actors/Generated/E01_NPC02/E01_NPC02.prefab");
            installer.archivistPrefab=Required("Assets/Actors/Generated/E01_NPC03/E01_NPC03.prefab");
            installer.firstPersonPrefab=AssetDatabase.LoadAssetAtPath<GameObject>("Assets/ActorSkills/GeneratedSpecific_v02/PCF02_FirstPersonRecorder_Tech.prefab");
            installer.hudPrefab=Required("Assets/Prefabs/UI/ZH01HudV02.prefab").GetComponent<ZH01Hud>();
            installer.orthographicMap=AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/Environments/ZhouChapter01/Maps/ZH01_Orthographic.png");
            if(!installer.hudPrefab)throw new Exception("Approved HUD prefab script reference missing");
            Directory.CreateDirectory("Assets/Scenes");EditorSceneManager.SaveScene(scene,ScenePath);AssetDatabase.SaveAssets();
            var enabled=EditorBuildSettings.scenes.ToList();if(!enabled.Any(s=>s.path==ScenePath))enabled.Add(new EditorBuildSettingsScene(ScenePath,true));EditorBuildSettings.scenes=enabled.ToArray();
            Debug.Log("ZH01_INTEGRATED_SCENE_CREATED sources="+sources.Count+" navigation="+navPath);
        }
    }
}
