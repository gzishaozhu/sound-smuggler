using System;
using System.IO;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
namespace SoundSmuggler.EnvironmentArt.Editor
{
 public static class ZH01StaticShadowBake
 {
  const string Root="Assets/Art/Environments/ZhouChapter01/";
  [Serializable]class SourceLobe{public string name;public float angle;public bool use_shadow=true;}
  [Serializable]class SourceLobes{public SourceLobe[] lights;}
  static Vector3 V(float[] v)=>new Vector3(v[0],v[1],v[2]);
  static Vector4 Row(Camera camera){float range=camera.farClipPlane-camera.nearClipPlane;var f=camera.transform.forward;return new Vector4(f.x/range,f.y/range,f.z/range,(-Vector3.Dot(f,camera.transform.position)-camera.nearClipPlane)/range);}
  static Texture2DArray Array(int width,int height,int slices,string name)=>new Texture2DArray(width,height,slices,TextureFormat.RFloat,false,true){name=name,wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Bilinear};
  static T SaveBinary<T>(T value,string path)where T:UnityEngine.Object
  {
   UnityEditorInternal.InternalEditorUtility.SaveToSerializedFileAndForget(new UnityEngine.Object[]{value},Path.GetFullPath(path),false);AssetDatabase.ImportAsset(path,ImportAssetOptions.ForceUpdate);var loaded=AssetDatabase.LoadAssetAtPath<T>(path);if(!loaded)throw new Exception("Baked texture serialization failed: "+path);UnityEngine.Object.DestroyImmediate(value);return loaded;
  }
  static void Area(ZH01StaticShadowData result,ZH01InstancedEnvironment environment,int id,Vector3 position,Quaternion rotation,float width,float height,bool disk,int resolution,float range)
  {
   var go=new GameObject("Actual source area visibility bake "+id);var camera=go.AddComponent<Camera>();camera.enabled=false;camera.renderingPath=RenderingPath.Forward;camera.fieldOfView=170;camera.aspect=1;camera.nearClipPlane=.1f;camera.farClipPlane=range;camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=Color.white;camera.cullingMask=~(1<<29);go.transform.rotation=rotation;var right=go.transform.right;var up=go.transform.up;
   try
   {
    for(int sample=0;sample<4;sample++)
    {
     float x=disk?Mathf.Cos(sample*Mathf.PI*.5f)*.70710678f:((sample&1)==0?-1:1)*.577350269f;float y=disk?Mathf.Sin(sample*Mathf.PI*.5f)*.70710678f:((sample&2)==0?-1:1)*.577350269f;
     go.transform.position=position+right*x*width*.5f+up*y*height*.5f;var pixels=ZH01SkyVisibilityBake.Capture(camera,environment,resolution,resolution);int slice=id*4+sample;result.areaDepth.SetPixelData(pixels,0,slice);result.areaVP[slice]=GL.GetGPUProjectionMatrix(camera.projectionMatrix,false)*camera.worldToCameraMatrix;result.areaRows[slice]=Row(camera);
    }
   }
   finally{UnityEngine.Object.DestroyImmediate(go);}
  }
  public static ZH01StaticShadowData Proof(ZH01InstancedEnvironment environment,Light source,int id)
  {
   var data=ScriptableObject.CreateInstance<ZH01StaticShadowData>();data.areaDepth=Array(256,256,132,"Independent actual geometry area shadow test");data.areaVP=new Matrix4x4[132];data.areaRows=new Vector4[132];Area(data,environment,id,source.transform.position,source.transform.rotation,.2f,.2f,false,256,source.range);data.areaDepth.Apply(false,false);data.complete=true;return data;
  }
  static void DisableRealtime(GameObject environment){foreach(var light in environment.GetComponentsInChildren<Light>())if(light.type==LightType.Spot||light.type==LightType.Directional)light.shadows=LightShadows.None;}
  static ZH01StaticShadowData UpgradeAreaCubes(GameObject environment,ZH01VisualReviewSetup.Parameters parameters,ZH01StaticShadowData result)
  {
   const int resolution=512;var report=new System.Text.StringBuilder("Actual full geometry area visibility:4emitter quadrature samples; six native90degree cube faces per sample; RFloat512x512; source use_shadow respected; packed casting lights only. Dynamic object shadows remain separate.\n");
   var flags=JsonUtility.FromJson<SourceLobes>(File.ReadAllText(Root+"SourceMetadata/source_light_lobes.json"));var casting=new System.Collections.Generic.List<ZH01VisualReviewSetup.SourceLight>();
   foreach(var source in parameters.lights){if(source.type!="AREA")continue;bool casts=true;if(flags!=null&&flags.lights!=null)foreach(var flag in flags.lights)if(flag.name==source.name){casts=flag.use_shadow;break;}if(casts)casting.Add(source);else report.AppendLine(source.name+" original use_shadow=false; unshadowed");}
   var cubes=new CubemapArray(resolution,Mathf.Max(4,casting.Count*4),TextureFormat.RFloat,false,true){name="ZH01_SourceAreaShadowCubes",filterMode=FilterMode.Point,wrapMode=TextureWrapMode.Clamp};var positions=new Vector4[132];var cubeIndices=new float[33];for(int i=0;i<33;i++)cubeIndices[i]=-1;var renderer=environment.GetComponent<ZH01InstancedEnvironment>();int slot=0;
   DisableRealtime(environment);
   try
   {
    foreach(var source in casting)
    {
     var measured=ZH01ExactLightLinks.Source(source.name);float width=measured.size,height=measured.shape=="RECTANGLE"?measured.size_y:measured.size;var rotation=Quaternion.LookRotation(V(source.forward),V(measured.up));
     ZH01AreaCubeShadowBake.Area(cubes,positions,renderer,measured.index,V(source.position),rotation,width,height,measured.shape=="DISK",resolution,Mathf.Max(width,height)*20,slot);cubeIndices[measured.index]=slot++;report.AppendLine(source.name+" id="+measured.index+" complete");Debug.Log("ZH01_ACTUAL_AREA_CUBES_BAKED "+measured.index+" "+source.name);
    }
    cubes.Apply(false,false);var loaded=SaveBinary(cubes,Root+"Generated/ZH01_SourceAreaShadowCubes.asset");cubes=null;result.areaCubeDepth=loaded;result.areaSamplePositions=positions;result.areaCubeLightIndices=cubeIndices;
    // Retain the old files on disk, release their runtime references after successful upgrade.
    result.areaDepth=null;result.areaVP=null;result.areaRows=null;result.complete=true;EditorUtility.SetDirty(result);AssetDatabase.SaveAssets();File.WriteAllText(Root+"Reports/ActualAreaCubeShadowBake.txt",report.ToString());return result;
   }
   finally{if(cubes)UnityEngine.Object.DestroyImmediate(cubes);}
  }
  static ZH01StaticShadowData UpgradeSunFar(GameObject environment,ZH01VisualReviewSetup.Parameters parameters,ZH01StaticShadowData result)
  {
   if(result.sunFarDepth&&result.sunFarVP!=null&&result.sunFarVP.Length==4&&result.sunFarRows!=null&&result.sunFarRows.Length==4)return result;
   var renderer=environment.GetComponent<ZH01InstancedEnvironment>();var bounds=renderer.data.worldBounds;bounds.Expand(4);var depth=Array(2048,2048,4,"Complete original environment distant sun visibility");var matrices=new Matrix4x4[4];var rows=new Vector4[4];var lobes=JsonUtility.FromJson<SourceLobes>(File.ReadAllText(Root+"SourceMetadata/source_light_lobes.json"));float angle=0;bool found=false;
   try
   {
    foreach(var source in parameters.lights)
    {
     if(source.type!="SUN")continue;found=true;foreach(var lobe in lobes.lights)if(lobe.name==source.name)angle=lobe.angle;var measured=ZH01ExactLightLinks.Source(source.name);var forward=V(source.forward).normalized;var right=V(measured.right).normalized;var up=V(measured.up).normalized;float distance=bounds.extents.magnitude+100;
     for(int sample=0;sample<4;sample++)
     {
      var direction=(forward+(right*Mathf.Cos(sample*Mathf.PI*.5f)+up*Mathf.Sin(sample*Mathf.PI*.5f))*Mathf.Tan(angle*.5f)*.70710678f).normalized;var go=new GameObject("Full environment far sun sample "+sample);var camera=go.AddComponent<Camera>();camera.enabled=false;camera.renderingPath=RenderingPath.Forward;camera.orthographic=true;camera.nearClipPlane=.1f;camera.farClipPlane=distance*2;camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=Color.white;camera.cullingMask=~(1<<29);go.transform.position=bounds.center-direction*distance;go.transform.rotation=Quaternion.LookRotation(direction,Mathf.Abs(Vector3.Dot(direction,Vector3.up))>.99f?Vector3.forward:Vector3.up);
      try{float x=0,y=0;for(int corner=0;corner<8;corner++){var point=bounds.center+Vector3.Scale(bounds.extents,new Vector3((corner&1)==0?-1:1,(corner&2)==0?-1:1,(corner&4)==0?-1:1));var local=go.transform.InverseTransformPoint(point);x=Mathf.Max(x,Mathf.Abs(local.x));y=Mathf.Max(y,Mathf.Abs(local.y));}camera.orthographicSize=y+2;camera.aspect=(x+2)/(y+2);var pixels=ZH01SkyVisibilityBake.Capture(camera,renderer,2048,2048);depth.SetPixelData(pixels,0,sample);matrices[sample]=GL.GetGPUProjectionMatrix(camera.projectionMatrix,false)*camera.worldToCameraMatrix;rows[sample]=Row(camera);Debug.Log("ZH01_FAR_SUN_BAKED "+sample+" full original bounds="+bounds);}
      finally{UnityEngine.Object.DestroyImmediate(go);}
     }
    }
    if(!found)throw new Exception("Far sun cache requires the original sun");depth.Apply(false,false);var loaded=SaveBinary(depth,Root+"Generated/ZH01_SourceFarSunShadowDepth.asset");depth=null;result.sunFarDepth=loaded;result.sunFarVP=matrices;result.sunFarRows=rows;EditorUtility.SetDirty(result);AssetDatabase.SaveAssets();File.WriteAllText(Root+"Reports/ActualFarSunShadowBake.txt","Full original render bounds="+bounds+"; four original angular sun samples2048x2048 RFloat. Near source shadow cache retained; far cache used only outside the near projection. Source angular diameter="+angle);return result;
   }
   finally{if(depth)UnityEngine.Object.DestroyImmediate(depth);}
  }
  static float RebuildNearSun(GameObject environment,ZH01VisualReviewSetup.Parameters parameters,ZH01StaticShadowData result)
  {
   var renderer=environment.GetComponent<ZH01InstancedEnvironment>();
   result.sunDepth=Array(2048,4096,4,"Full geometry source sun visibility four samples");result.sunVP=new Matrix4x4[4];result.sunRows=new Vector4[4];var roi=new Bounds(new Vector3(0,40,215),new Vector3(450,180,900));float angle=0;string lobesPath=Root+"SourceMetadata/source_light_lobes.json";var lobes=File.Exists(lobesPath)?JsonUtility.FromJson<SourceLobes>(File.ReadAllText(lobesPath)):null;
   foreach(var source in parameters.lights)
   {
    if(source.type!="SUN")continue;if(lobes!=null)foreach(var lobe in lobes.lights)if(lobe.name==source.name)angle=lobe.angle;var measured=ZH01ExactLightLinks.Source(source.name);var forward=V(source.forward).normalized;var right=V(measured.right).normalized;var up=V(measured.up).normalized;
    for(int sample=0;sample<4;sample++)
    {
     var direction=(forward+(right*Mathf.Cos(sample*Mathf.PI*.5f)+up*Mathf.Sin(sample*Mathf.PI*.5f))*Mathf.Tan(angle*.5f)*.70710678f).normalized;var go=new GameObject("Source sun visibility sample "+sample);var camera=go.AddComponent<Camera>();camera.enabled=false;camera.renderingPath=RenderingPath.Forward;camera.orthographic=true;camera.nearClipPlane=.1f;camera.farClipPlane=3000;camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=Color.white;camera.cullingMask=~(1<<29);go.transform.position=roi.center-direction*1500;go.transform.rotation=Quaternion.LookRotation(direction,Mathf.Abs(Vector3.Dot(direction,Vector3.up))>.99f?Vector3.forward:Vector3.up);
     try
     {
      float x=0,y=0;for(int corner=0;corner<8;corner++){var p=roi.center+Vector3.Scale(roi.extents,new Vector3((corner&1)==0?-1:1,(corner&2)==0?-1:1,(corner&4)==0?-1:1));var v=go.transform.InverseTransformPoint(p);x=Mathf.Max(x,Mathf.Abs(v.x));y=Mathf.Max(y,Mathf.Abs(v.y));}camera.orthographicSize=y+2;camera.aspect=(x+2)/(y+2);var pixels=ZH01SkyVisibilityBake.Capture(camera,renderer,2048,4096);result.sunDepth.SetPixelData(pixels,0,sample);result.sunVP[sample]=GL.GetGPUProjectionMatrix(camera.projectionMatrix,false)*camera.worldToCameraMatrix;result.sunRows[sample]=Row(camera);Debug.Log("ZH01_STATIC_SUN_VISIBILITY_BAKED "+sample);
     }
     finally{UnityEngine.Object.DestroyImmediate(go);}
    }
   }
   result.sunDepth.Apply(false,false);result.sunDepth=SaveBinary(result.sunDepth,Root+"Generated/ZH01_SourceSunShadowDepth.asset");   return angle;
  }
  static ZH01StaticShadowData RefreshForOriginalForest(GameObject environment,ZH01VisualReviewSetup.Parameters parameters,ZH01StaticShadowData result)
  {
   DisableRealtime(environment);result.complete=false;EditorUtility.SetDirty(result);RebuildNearSun(environment,parameters,result);result.sunFarDepth=null;result.sunFarVP=null;result.sunFarRows=null;
   result=UpgradeAreaCubes(environment,parameters,result);result=UpgradeSunFar(environment,parameters,result);result.geometryRevision=environment.GetComponent<ZH01InstancedEnvironment>().data.revision;EditorUtility.SetDirty(result);AssetDatabase.SaveAssets();return result;
  }
  public static ZH01StaticShadowData Bake(GameObject environment,ZH01VisualReviewSetup.Parameters parameters)
  {
   const string path=Root+"Generated/ZH01_ActualGeometryStaticShadows.asset";var result=AssetDatabase.LoadAssetAtPath<ZH01StaticShadowData>(path);var geometry=environment.GetComponent<ZH01InstancedEnvironment>().data.revision;if(result&&result.areaCubeDepth&&result.sunDepth&&geometry.Contains("+actual_gn_forest_v165")&&result.geometryRevision!=geometry)return RefreshForOriginalForest(environment,parameters,result);if(result&&result.complete&&result.areaCubeDepth&&result.areaCubeDepth.width>=512&&result.areaSamplePositions!=null&&result.areaSamplePositions.Length==132&&result.areaCubeLightIndices!=null&&result.areaCubeLightIndices.Length==33&&result.sunDepth){DisableRealtime(environment);return UpgradeSunFar(environment,parameters,result);}
   if(result&&result.complete&&result.areaDepth&&result.sunDepth)return UpgradeSunFar(environment,parameters,UpgradeAreaCubes(environment,parameters,result));
   if(!result){result=ScriptableObject.CreateInstance<ZH01StaticShadowData>();AssetDatabase.CreateAsset(result,path);}result.complete=false;result.areaDepth=Array(512,512,132,"Full geometry source area visibility four samples");result.areaVP=new Matrix4x4[132];result.areaRows=new Vector4[132];var renderer=environment.GetComponent<ZH01InstancedEnvironment>();var report=new System.Text.StringBuilder("Static full geometry visibility:4emitter samples,512x512 per source area sample; excludes transparent water; dynamic object shadows not represented.\n");
   DisableRealtime(environment);
   foreach(var source in parameters.lights)
   {
    if(source.type!="AREA")continue;var measured=ZH01ExactLightLinks.Source(source.name);float width=measured.size,height=measured.shape=="RECTANGLE"?measured.size_y:measured.size;var rotation=Quaternion.LookRotation(V(source.forward),V(measured.up));Area(result,renderer,measured.index,V(source.position),rotation,width,height,measured.shape=="DISK",512,Mathf.Max(width,height)*20);report.AppendLine(source.name+" id="+measured.index+" width="+width+" height="+height);Debug.Log("ZH01_STATIC_AREA_VISIBILITY_BAKED "+measured.index+" "+source.name);
   }
   result.areaDepth.Apply(false,false);result.areaDepth=SaveBinary(result.areaDepth,Root+"Generated/ZH01_SourceAreaShadowDepth.asset");
   float angle=RebuildNearSun(environment,parameters,result);result.complete=true;EditorUtility.SetDirty(result);AssetDatabase.SaveAssets();report.AppendLine("Actual source sun angular diameter radians="+angle);File.WriteAllText(Root+"Reports/StaticShadowBake.txt",report.ToString());return UpgradeSunFar(environment,parameters,UpgradeAreaCubes(environment,parameters,result));
  }
 }
}
