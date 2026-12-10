using System;
using System.IO;
using UnityEditor;
using UnityEditorInternal;
using UnityEngine;
namespace SoundSmuggler.EnvironmentArt.Editor
{
 public static class ZH01SourceSkyAssets
 {
  const string Root="Assets/Art/Environments/ZhouChapter01/";
  public static Texture2D Build()
  {
   const string asset=Root+"Generated/ZH01_SourceLinearEnvironment.asset";
   var existing=AssetDatabase.LoadAssetAtPath<Texture2D>(asset);if(existing&&existing.width==4096&&existing.height==2048&&existing.format==TextureFormat.RGBAHalf)return existing;
   byte[] pixels;int width,height;
   using(var reader=new BinaryReader(File.OpenRead(Root+"SourceMetadata/ColorManagement/source_hdr_linear.bytes")))
   {if(new string(reader.ReadChars(8))!="ZH01HDR1")throw new Exception("Original scene-linear HDR header mismatch");width=reader.ReadInt32();height=reader.ReadInt32();pixels=reader.ReadBytes(width*height*8);if(pixels.Length!=width*height*8)throw new Exception("Original HDR payload is incomplete");}
   var texture=new Texture2D(width,height,TextureFormat.RGBAHalf,true,true){name="ZH01_SourceLinearEnvironment",filterMode=FilterMode.Trilinear,wrapModeU=TextureWrapMode.Repeat,wrapModeV=TextureWrapMode.Clamp,anisoLevel=4};texture.SetPixelData(pixels,0);texture.Apply(true,false);
   Directory.CreateDirectory(Root+"Generated");InternalEditorUtility.SaveToSerializedFileAndForget(new UnityEngine.Object[]{texture},asset,false);AssetDatabase.ImportAsset(asset,ImportAssetOptions.ForceUpdate);UnityEngine.Object.DestroyImmediate(texture);existing=AssetDatabase.LoadAssetAtPath<Texture2D>(asset);if(!existing)throw new Exception("Original linear HDR asset failed to reload");Debug.Log("ZH01_ORIGINAL_LINEAR_HDR_READY "+existing.graphicsFormat+" "+existing.width+"x"+existing.height);return existing;
  }
 }
}
