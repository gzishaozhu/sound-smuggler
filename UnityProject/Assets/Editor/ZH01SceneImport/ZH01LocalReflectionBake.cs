using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEditorInternal;
using UnityEngine;
using UnityEngine.Rendering;
namespace SoundSmuggler.EnvironmentArt.Editor
{
 public static class ZH01LocalReflectionBake
 {
  const string Root="Assets/Art/Environments/ZhouChapter01/";
  const string DirectoryPath=Root+"Generated/SceneReflections/";
  const int Version=172,Resolution=512;
  [Serializable]class Stamp{public int version;public string geometry;}
  static readonly string[] Names={"Forecourt","PrimaryCourt","RearGarden","Waterside"};
  static readonly Vector3[] Positions={new Vector3(0,6,-3),new Vector3(0,7,66),new Vector3(0,8,242),new Vector3(0,16,437)};
  static readonly Vector3[] Centers={new Vector3(0,16,10),new Vector3(0,17,70),new Vector3(0,20,252),new Vector3(0,25,430)};
  static readonly Vector3[] Sizes={new Vector3(150,36,140),new Vector3(170,38,165),new Vector3(200,46,210),new Vector3(200,56,190)};
  static string CubePath(int index)=>DirectoryPath+"ZH01_"+Names[index]+"_GGX.asset";
  static Cubemap Save(Cubemap value,string path)
  {
   InternalEditorUtility.SaveToSerializedFileAndForget(new UnityEngine.Object[]{value},Path.GetFullPath(path),false);AssetDatabase.ImportAsset(path,ImportAssetOptions.ForceUpdate);var loaded=AssetDatabase.LoadAssetAtPath<Cubemap>(path);if(!loaded)throw new Exception("Actual scene reflection cache failed to reload");UnityEngine.Object.DestroyImmediate(value);return loaded;
  }
  public static void Ensure(GameObject environment)
  {
   var renderer=environment.GetComponent<ZH01InstancedEnvironment>();var visuals=environment.GetComponent<ZH01EnvironmentVisuals>();Directory.CreateDirectory(DirectoryPath);string stampPath=DirectoryPath+"source_geometry_stamp.json";Stamp stamp=File.Exists(stampPath)?JsonUtility.FromJson<Stamp>(File.ReadAllText(stampPath)):null;var cubes=Enumerable.Range(0,Names.Length).Select(index=>AssetDatabase.LoadAssetAtPath<Cubemap>(CubePath(index))).ToArray();bool valid=stamp!=null&&stamp.version==Version&&stamp.geometry==renderer.data.revision&&cubes.All(cube=>cube&&cube.width==Resolution);
   var oldRoot=environment.transform.Find("ZH01_ActualSceneReflectionVolumes");if(oldRoot&&!valid)oldRoot.gameObject.SetActive(false);
   if(!valid)
   {
    var report=new System.Text.StringBuilder("Actual complete unchanged scene -> six manual Deferred HDR cameras per volume -> linear GGX convolution -> native host encoding. Original geometry retained. Static scene reflection approximation, not a Cycles ray tracer.\n");
    float planar=Shader.GetGlobalFloat("_ZH01PlanarReflectionEnabled"),clip=Shader.GetGlobalFloat("_ZH01WaterClipEnabled"),disabled=Shader.GetGlobalFloat("_ZH01DisableNativeEnvironmentSpec");GameObject cameraRoot=null;
    try
    {
     Shader.SetGlobalFloat("_ZH01PlanarReflectionEnabled",0);Shader.SetGlobalFloat("_ZH01WaterClipEnabled",0);Shader.SetGlobalFloat("_ZH01DisableNativeEnvironmentSpec",0);
     cameraRoot=new GameObject("Actual static scene HDR cube capture");var camera=cameraRoot.AddComponent<Camera>();camera.enabled=false;camera.allowHDR=true;camera.renderingPath=RenderingPath.DeferredShading;camera.clearFlags=CameraClearFlags.Skybox;camera.nearClipPlane=.15f;camera.farClipPlane=1600;int mask=0;for(int layer=8;layer<=29;layer++)mask|=1<<layer;camera.cullingMask=mask;cameraRoot.AddComponent<Skybox>().material=visuals.reflectionSky;cameraRoot.AddComponent<ZH01SourcePropertiesPass>().environment=renderer;
     for(int index=0;index<Names.Length;index++)
     {
      Cubemap linear=null,filtered=null;cameraRoot.transform.position=Positions[index];Debug.Log("ZH01_ACTUAL_SCENE_REFLECTION_BEGIN "+Names[index]);
      try{linear=ZH01LinearCubeCapture.Capture(camera,Resolution,cam=>renderer.SubmitDraws(cam));if(camera.actualRenderingPath!=RenderingPath.DeferredShading)throw new Exception("Actual scene cube capture fell back from Deferred");filtered=ZH01ReflectionGgxPrefilter.Create(linear,QualitySettings.activeColorSpace==ColorSpace.Gamma);filtered.name="ZH01 actual "+Names[index]+" GGX reflection";cubes[index]=Save(filtered,CubePath(index));filtered=null;report.AppendLine(Names[index]+" sourcePosition="+Positions[index]+" resolution="+Resolution+" mips="+cubes[index].mipmapCount+" actualPath="+camera.actualRenderingPath);Debug.Log("ZH01_ACTUAL_SCENE_REFLECTION_COMPLETE "+Names[index]);}
      finally{if(linear)UnityEngine.Object.DestroyImmediate(linear);if(filtered)UnityEngine.Object.DestroyImmediate(filtered);}
     }
     File.WriteAllText(stampPath,JsonUtility.ToJson(new Stamp{version=Version,geometry=renderer.data.revision},true));File.WriteAllText(Root+"Reports/ActualLocalSceneReflectionBake.txt",report.ToString());AssetDatabase.SaveAssets();
    }
    finally{Shader.SetGlobalFloat("_ZH01PlanarReflectionEnabled",planar);Shader.SetGlobalFloat("_ZH01WaterClipEnabled",clip);Shader.SetGlobalFloat("_ZH01DisableNativeEnvironmentSpec",disabled);if(cameraRoot)UnityEngine.Object.DestroyImmediate(cameraRoot);}
   }
   bool installed=oldRoot&&oldRoot.GetComponentsInChildren<ReflectionProbe>(true).Length==Names.Length&&oldRoot.gameObject.activeSelf;
   if(valid&&installed)return;
   if(oldRoot)UnityEngine.Object.DestroyImmediate(oldRoot.gameObject);var root=new GameObject("ZH01_ActualSceneReflectionVolumes");root.transform.SetParent(environment.transform,false);
   for(int index=0;index<Names.Length;index++)
   {
    var child=new GameObject("ZH01 "+Names[index]+" actual static reflection");child.transform.SetParent(root.transform,false);child.transform.position=Positions[index];var probe=child.AddComponent<ReflectionProbe>();probe.mode=ReflectionProbeMode.Custom;probe.customBakedTexture=cubes[index];probe.boxProjection=true;probe.size=Sizes[index];probe.center=Centers[index]-Positions[index];probe.blendDistance=6;probe.importance=20;probe.intensity=1;probe.resolution=Resolution;
   }
   var culling=renderer.cullingCamera;try{renderer.cullingCamera=null;if(PrefabUtility.IsPartOfPrefabInstance(environment))PrefabUtility.UnpackPrefabInstance(environment,PrefabUnpackMode.Completely,InteractionMode.AutomatedAction);PrefabUtility.SaveAsPrefabAsset(environment,Root+"Prefabs/ZH01_Environment.prefab");}
   finally{renderer.cullingCamera=culling;}
   EditorSceneManager.SaveScene(environment.scene,Root+"Scenes/ZH01_Environment_Review.unity");AssetDatabase.SaveAssets();Debug.Log("ZH01_ACTUAL_LOCAL_SCENE_REFLECTIONS_INSTALLED "+Names.Length);
  }
 }
}
