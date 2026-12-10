using System;
using UnityEngine;
namespace SoundSmuggler.EnvironmentArt.Editor
{
 public static class ZH01LinearCubeCapture
 {
  public static readonly Vector3[] Directions={Vector3.right,Vector3.left,Vector3.up,Vector3.down,Vector3.forward,Vector3.back};
  public static readonly Vector3[] Ups={Vector3.down,Vector3.down,Vector3.forward,Vector3.back,Vector3.down,Vector3.down};
  public static Cubemap Capture(Camera camera,int resolution,Action<Camera> submit)
  {
   var prior=RenderTexture.active;var original=camera.targetTexture;var rotation=camera.transform.rotation;float fov=camera.fieldOfView,aspect=camera.aspect;var target=new RenderTexture(resolution,resolution,24,RenderTextureFormat.ARGBHalf,RenderTextureReadWrite.Linear);target.Create();var read=new Texture2D(resolution,resolution,TextureFormat.RGBAFloat,false,true);var cube=new Cubemap(resolution,TextureFormat.RGBAHalf,true){name="Original linear full-geometry reflection capture"};bool complete=false;
   try{camera.targetTexture=target;camera.fieldOfView=90;camera.aspect=1;for(int face=0;face<6;face++){camera.transform.rotation=Quaternion.LookRotation(Directions[face],Ups[face]);if(submit!=null)submit(camera);camera.Render();RenderTexture.active=target;read.ReadPixels(new Rect(0,0,resolution,resolution),0,0);read.Apply();var colors=read.GetPixels();for(int y=0;y<resolution;y++)for(int x=0;x<resolution/2;x++){int a=y*resolution+x,b=y*resolution+resolution-1-x;var value=colors[a];colors[a]=colors[b];colors[b]=value;}cube.SetPixels(colors,(CubemapFace)face);}cube.Apply(true,false);complete=true;return cube;}
   finally{camera.targetTexture=original;camera.transform.rotation=rotation;camera.fieldOfView=fov;camera.aspect=aspect;RenderTexture.active=prior;UnityEngine.Object.DestroyImmediate(read);target.Release();UnityEngine.Object.DestroyImmediate(target);if(!complete)UnityEngine.Object.DestroyImmediate(cube);}
  }
 }
}
