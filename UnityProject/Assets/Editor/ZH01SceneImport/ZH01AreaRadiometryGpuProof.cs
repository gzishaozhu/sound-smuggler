using System;
using System.IO;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
namespace SoundSmuggler.EnvironmentArt.Editor
{
    public static class ZH01AreaRadiometryGpuProof
    {
        public static void Verify()
        {
            var ambient=RenderSettings.ambientMode;var color=RenderSettings.ambientLight;float reflection=RenderSettings.reflectionIntensity;
            RenderSettings.ambientMode=AmbientMode.Flat;RenderSettings.ambientLight=Color.black;RenderSettings.reflectionIntensity=0;
            var report=new System.Text.StringBuilder();float maxError=0;
            try
            {
                float[] distances={1,3,10};float[] expected={4.40959797f,.981330196f,.099988874f};
                for(int sampleIndex=0;sampleIndex<6;sampleIndex++)
                {
                    int j=sampleIndex%3;bool oblique=sampleIndex>=3;
                    var primitive=GameObject.CreatePrimitive(PrimitiveType.Quad);var mesh=primitive.GetComponent<MeshFilter>().sharedMesh;UnityEngine.Object.DestroyImmediate(primitive);
                    var mat=new Material(Shader.Find("SoundSmuggler/ZH01/SourceSurface")){enableInstancing=true};mat.SetColor("_Color",Color.white);mat.SetFloat("_DielectricF0",0);mat.SetFloat("_Metallic",0);mat.SetFloat("_Roughness",.5f);
                    var root=new GameObject("Area radiometry GPU sample "+distances[j]);var env=root.AddComponent<ZH01InstancedEnvironment>();var data=ScriptableObject.CreateInstance<ZH01RenderData>();data.revision="source_light_linked_radiometry_proof";
                    var p=new Vector3(0,0,-10000+distances[j]);data.batches=new[]{new ZH01DrawBatch{mesh=mesh,material=mat,layer=9,submesh=0,matrices=new[]{Matrix4x4.TRS(p,Quaternion.identity,Vector3.one*30)},bounds=new Bounds(p,Vector3.one*30)}};env.data=data;
                    var cam=root.AddComponent<Camera>();cam.enabled=false;cam.transform.position=new Vector3(0,0,-10000);cam.fieldOfView=53.130102f;cam.aspect=1;cam.allowHDR=true;cam.renderingPath=RenderingPath.DeferredShading;cam.clearFlags=CameraClearFlags.SolidColor;cam.backgroundColor=Color.black;cam.nearClipPlane=.1f;cam.farClipPlane=20;cam.cullingMask=1<<9;
                    if(oblique)cam.projectionMatrix=cam.CalculateObliqueMatrix(new Vector4(.2f,.05f,-1,-.2f));
                    root.AddComponent<ZH01SourcePropertiesPass>().environment=env;
                    var lamp=new GameObject("Unit rectangle source power100 area4").AddComponent<Light>();lamp.type=LightType.Spot;lamp.transform.position=cam.transform.position;lamp.spotAngle=170;lamp.range=30;lamp.intensity=100/(Mathf.PI*Mathf.PI);lamp.cullingMask=~0;lamp.shadows=LightShadows.None;
                    var cookie=new Texture2D(1,1,TextureFormat.RGBA32,false,true);cookie.SetPixels32(new[]{new Color32(18,0,0,255)});cookie.Apply();cookie.wrapMode=TextureWrapMode.Clamp;lamp.cookie=cookie;
                    var positions=new Vector4[33];positions[18]=new Vector4(0,0,-10000,1);var forward=new Vector4[33];forward[18]=new Vector4(0,0,1,0);var right=new Vector4[33];right[18]=new Vector4(1,0,0,2);var up=new Vector4[33];up[18]=new Vector4(0,1,0,2);var masks=new float[33];masks[18]=1<<1;
                    Shader.SetGlobalFloat("_ZH01ExactLinkedLighting",1);Shader.SetGlobalFloatArray("_ZH01LightGroupMasks",masks);Shader.SetGlobalVectorArray("_ZH01AreaPositionRadius",positions);Shader.SetGlobalVectorArray("_ZH01AreaForward",forward);Shader.SetGlobalVectorArray("_ZH01AreaRightSize",right);Shader.SetGlobalVectorArray("_ZH01AreaUpSize",up);
                    string generated="Assets/Art/Environments/ZhouChapter01/Generated/";Shader.SetGlobalTexture("_ZH01LtcMatrix",AssetDatabase.LoadAssetAtPath<Texture2D>(generated+"ZH01_GgxLtcMatrix.asset"));Shader.SetGlobalTexture("_ZH01GgxIntegral",AssetDatabase.LoadAssetAtPath<Texture2D>(generated+"ZH01_GgxIntegral.asset"));
                    var rt=new RenderTexture(9,9,24,RenderTextureFormat.ARGBFloat,RenderTextureReadWrite.Linear);rt.Create();cam.targetTexture=rt;var prior=RenderTexture.active;Texture2D read=null;
                    try
                    {
                        env.SubmitDraws(cam);cam.Render();RenderTexture.active=rt;read=new Texture2D(9,9,TextureFormat.RGBAFloat,false,true);read.ReadPixels(new Rect(0,0,9,9),0,0);read.Apply();float sample=read.GetPixel(4,4).r,error=Mathf.Abs(sample/expected[j]-1);if(!oblique)maxError=Mathf.Max(maxError,error);report.AppendLine("oblique="+oblique+"; path="+cam.actualRenderingPath+" propertiesDraws="+root.GetComponent<ZH01SourcePropertiesPass>().LastDrawCount+"; distance="+distances[j]+" nativeGPU="+sample+" BlenderValidatedAnalytic="+expected[j]+" relativeError="+error);
                    }
                    finally{RenderTexture.active=prior;if(read)UnityEngine.Object.DestroyImmediate(read);UnityEngine.Object.DestroyImmediate(root);UnityEngine.Object.DestroyImmediate(lamp.gameObject);rt.Release();UnityEngine.Object.DestroyImmediate(rt);UnityEngine.Object.DestroyImmediate(cookie);UnityEngine.Object.DestroyImmediate(mat);UnityEngine.Object.DestroyImmediate(data);}
                }
                File.WriteAllText(@"E:\game\ZH01_Blender_Rebuild\UnityValidation\Calibration\v149\GPU_AreaRadiometry.txt",report.ToString());
                if(maxError>.025f)throw new Exception("Area radiometry mismatch: "+report);Debug.Log("ZH01_AREA_RADIOMETRY_GPU_PASS "+report);
            }
            finally{Shader.SetGlobalFloat("_ZH01ExactLinkedLighting",0);RenderSettings.ambientMode=ambient;RenderSettings.ambientLight=color;RenderSettings.reflectionIntensity=reflection;}
        }
    }
}

