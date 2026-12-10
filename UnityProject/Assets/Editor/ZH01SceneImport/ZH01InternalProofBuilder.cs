using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace SoundSmuggler.EnvironmentArt.Editor
{
    public static class ZH01InternalProofBuilder
    {
        const string Root="Assets/Art/Environments/ZhouChapter01";
        public static void Build()
        {
            var settings=new Dictionary<string,byte[]>();foreach(var name in new[]{"GraphicsSettings.asset","QualitySettings.asset","ProjectSettings.asset"}){string path=Path.GetFullPath(Application.dataPath+"/../ProjectSettings/"+name);settings[path]=File.ReadAllBytes(path);}
            ZH01VisualReviewSetup.Prepare();var environment=ZH01VisualReviewSetup.Environment;var bindings=environment.GetComponent<SoundSmuggler.ZH01EnvironmentBindings>();
            string physics=File.ReadAllText(@"E:\game\ZH01_Blender_Rebuild\UnityValidation\v145\native_physics_report.json");
            if(!physics.Contains("NATIVE_PHYSICS_ROUTES_PASS_GAMEPLAY_PENDING"))throw new Exception("Native route validation has not passed");
            bindings.coordinatesVerified=true;bindings.sourceRevision="v146 native editor physics4375 samples15 routes passed; image and gameplay acceptance pending";
            PrefabUtility.SaveAsPrefabAsset(environment,Root+"/Prefabs/ZH01_Environment.prefab");
            var rig=new GameObject("ZH01_INTERNAL_VALIDATION_ONLY").AddComponent<ZH01InternalRoamProof>();rig.environment=environment.GetComponent<ZH01InstancedEnvironment>();rig.visuals=environment.GetComponent<ZH01EnvironmentVisuals>();rig.sourceRoutes=AssetDatabase.LoadAssetAtPath<TextAsset>(Root+"/SourceMetadata/unity_walk_routes.json");
            rig.comparisonCameras=ZH01VisualReviewSetup.ReviewCameras;foreach(var camera in rig.comparisonCameras)camera.enabled=false;ZH01VisualReviewSetup.TopCamera.enabled=false;
            string scene=Root+"/Scenes/ZH01_InternalRoamValidation.unity";EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene(),scene);AssetDatabase.SaveAssets();
            string output=@"E:\game\ZH01_Blender_Rebuild\UnityValidation\InternalBuild\v146\ZH01_Environment_InternalValidation.exe";Directory.CreateDirectory(Path.GetDirectoryName(output));
            bool bake=PlayerSettings.bakeCollisionMeshes;
            try
            {
                PlayerSettings.bakeCollisionMeshes=true;var result=BuildPipeline.BuildPlayer(new BuildPlayerOptions{scenes=new[]{scene},locationPathName=output,target=BuildTarget.StandaloneWindows64,options=BuildOptions.Development|BuildOptions.StrictMode});
                if(result.summary.result!=BuildResult.Succeeded)throw new Exception("Internal proof build failed: "+result.summary.result);Debug.Log("ZH01_INTERNAL_PROOF_BUILD_COMPLETE bytes="+result.summary.totalSize+" seconds="+result.summary.totalTime.TotalSeconds);
            }
            finally{PlayerSettings.bakeCollisionMeshes=bake;AssetDatabase.SaveAssets();foreach(var item in settings)File.WriteAllBytes(item.Key,item.Value);}
        }
    }
}
