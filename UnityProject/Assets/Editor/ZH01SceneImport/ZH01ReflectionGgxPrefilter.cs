using System;
using UnityEngine;
namespace SoundSmuggler.EnvironmentArt.Editor
{
 public static class ZH01ReflectionGgxPrefilter
 {
  public static Cubemap Create(Cubemap source,bool encodeGamma)
  {
   var shader=Shader.Find("Hidden/ZH01/ReflectionGgxPrefilter");if(!shader)throw new Exception("Scene reflection GGX filter missing");var material=new Material(shader);var result=new Cubemap(source.width,TextureFormat.RGBAHalf,true){name="ZH01 actual scene GGX reflection",filterMode=FilterMode.Trilinear,wrapMode=TextureWrapMode.Clamp};material.SetTexture("_SourceCube",source);material.SetFloat("_SourceResolution",source.width);material.SetFloat("_EncodeGamma",encodeGamma?1:0);var prior=RenderTexture.active;bool complete=false;
   try
   {
    for(int mip=0;mip<result.mipmapCount;mip++)
    {
     int size=Mathf.Max(1,source.width>>mip);float level=Mathf.Clamp01(mip/6f);float roughness=mip==0?0:(1.7f-Mathf.Sqrt(2.89f-2.8f*level))/1.4f;material.SetFloat("_Roughness",roughness);var target=new RenderTexture(size,size,0,RenderTextureFormat.ARGBHalf,RenderTextureReadWrite.Linear);target.Create();var read=new Texture2D(size,size,TextureFormat.RGBAFloat,false,true);
     try{for(int face=0;face<6;face++){var rotation=Quaternion.LookRotation(ZH01LinearCubeCapture.Directions[face],ZH01LinearCubeCapture.Ups[face]);var right=-(rotation*Vector3.right);var up=rotation*Vector3.up;material.SetVector("_FaceRight",new Vector4(right.x,right.y,right.z,0));material.SetVector("_FaceUp",new Vector4(up.x,up.y,up.z,0));var forward=ZH01LinearCubeCapture.Directions[face];material.SetVector("_FaceForward",new Vector4(forward.x,forward.y,forward.z,0));Graphics.Blit(Texture2D.blackTexture,target,material);RenderTexture.active=target;read.ReadPixels(new Rect(0,0,size,size),0,0);read.Apply();result.SetPixels(read.GetPixels(),(CubemapFace)face,mip);}}
     finally{UnityEngine.Object.DestroyImmediate(read);target.Release();UnityEngine.Object.DestroyImmediate(target);}
    }
    result.Apply(false,false);complete=true;return result;
   }
   finally{RenderTexture.active=prior;UnityEngine.Object.DestroyImmediate(material);if(!complete)UnityEngine.Object.DestroyImmediate(result);}
  }
 }
}
