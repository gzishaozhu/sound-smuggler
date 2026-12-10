using System;
using System.IO;
using System.Reflection;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering.PostProcessing;
namespace SoundSmuggler.EnvironmentArt.Editor
{
 public static class ZH01LinearPostResources
 {
  public static PostProcessResources Build()
  {
   const string path="Assets/Art/Environments/ZhouChapter01/Generated/ZH01_LinearHdrPostResources.asset";
   var source=AssetDatabase.LoadAssetAtPath<PostProcessResources>("Packages/com.unity.postprocessing/PostProcessing/PostProcessResources.asset");if(!source)throw new Exception("Original post resources missing");
   var result=AssetDatabase.LoadAssetAtPath<PostProcessResources>(path);if(!result){Directory.CreateDirectory(Path.GetDirectoryName(path));result=ScriptableObject.CreateInstance<PostProcessResources>();AssetDatabase.CreateAsset(result,path);}EditorUtility.CopySerialized(source,result);
   var shaders=new PostProcessResources.Shaders();foreach(var field in typeof(PostProcessResources.Shaders).GetFields(BindingFlags.Instance|BindingFlags.Public))field.SetValue(shaders,field.GetValue(source.shaders));
   shaders.finalPass=Shader.Find("Hidden/ZH01/PostProcessing/FinalPassLinearHDR");shaders.uber=Shader.Find("Hidden/ZH01/PostProcessing/UberLinearHDR");
   if(!shaders.finalPass||!shaders.uber||ShaderUtil.ShaderHasError(shaders.finalPass)||ShaderUtil.ShaderHasError(shaders.uber))throw new Exception("Owned scene-linear post shaders are unavailable");result.shaders=shaders;result.name="ZH01_LinearHdrPostResources";EditorUtility.SetDirty(result);return result;
  }
 }
}
