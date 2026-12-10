using System;using System.IO;using System.Linq;using System.Text;using UnityEditor;using UnityEngine;
namespace SoundSmuggler.EnvironmentArt.Editor
{
 public static class ZH01PrototypeVisibilityAssets
 {
  const string Root="Assets/Art/Environments/ZhouChapter01/";
  public static void Install()
  {
   var mesh=AssetDatabase.LoadAssetAtPath<Mesh>(Root+"Generated/Meshes/ZH01_GNForest_1.asset");if(!mesh||mesh.vertexCount!=45600)throw new Exception("Exact original forest prototype missing");var positions=mesh.vertices;var colors=new Color[positions.Length];float mismatch=0,minimum=1,maximum=0;double sum=0;
   using(var reader=new BinaryReader(File.OpenRead(Root+"SourceMetadata/original_pine_leaf_visibility.bytes"))){if(Encoding.ASCII.GetString(reader.ReadBytes(8))!="ZH01AO01"||reader.ReadInt32()!=positions.Length)throw new Exception("Original source visibility dimensions disagree");for(int i=0;i<positions.Length;i++){var source=new Vector3(reader.ReadSingle(),reader.ReadSingle(),reader.ReadSingle());float visibility=reader.ReadSingle();if(float.IsNaN(visibility)||visibility<0||visibility>1.001f)throw new Exception("Invalid original baked visibility");mismatch=Mathf.Max(mismatch,(source-positions[i]).magnitude);colors[i]=new Color(1,1,1,Mathf.Clamp01(visibility));minimum=Mathf.Min(minimum,visibility);maximum=Mathf.Max(maximum,visibility);sum+=visibility;}if(reader.BaseStream.Position!=reader.BaseStream.Length)throw new Exception("Unconsumed original visibility payload");}
   if(mismatch>.00001f||sum/positions.Length>.9||maximum<.1f)throw new Exception("Visibility vertex correspondence/control check failed "+mismatch);mesh.colors=colors;EditorUtility.SetDirty(mesh);
   var sourceMaterial=AssetDatabase.LoadAssetAtPath<Material>(Root+"Materials/hero pine needles with natural light transmission.mat");string path=Root+"Materials/GN_ForestNeedlesVisibility.mat";var material=AssetDatabase.LoadAssetAtPath<Material>(path);if(!material){material=new Material(sourceMaterial);AssetDatabase.CreateAsset(material,path);}material.name=sourceMaterial.name;if(!ZH01MaterialRecipes.Apply(material,sourceMaterial.name))throw new Exception("Original leaf material unavailable");material.SetFloat("_SourcePrototypeAOEnabled",1);EditorUtility.SetDirty(material);
   var data=AssetDatabase.LoadAssetAtPath<ZH01RenderData>(Root+"Generated/ZH01_RenderData.asset");int instances=0,batches=0;foreach(var batch in data.batches)if(batch.mesh==mesh){batch.material=material;instances+=batch.matrices.Length;batches++;}if(instances!=10504||batches!=800)throw new Exception("Original forest visibility target mismatch "+instances+" / "+batches);EditorUtility.SetDirty(data);AssetDatabase.SaveAssets();
   File.WriteAllText(Root+"Reports/OriginalPrototypeVisibility.txt","Actual original Cycles spherical leaf-center visibility with original alpha occluders. Empty-scene control=1 everywhere. Four-metre prototype visibility approximation; excludes multi-bounce GI. Only10504 original GN needle instances/800 batches use this clone. Native near-tree materials unchanged. Position correspondence maximum="+mismatch+"; vertices="+positions.Length+" min="+minimum+" max="+maximum+" mean="+(sum/positions.Length)+". Vertex positions, indices, transforms, and base colors retained.");Debug.Log("ZH01_ORIGINAL_PROTOTYPE_VISIBILITY_INSTALLED "+instances+" vertices="+positions.Length);
  }
  public static void InstallAndCapture(){try{Install();ZH01NativeVisualCapture.Run();}catch(Exception e){Debug.LogException(e);EditorApplication.Exit(1);}}
 }
}
