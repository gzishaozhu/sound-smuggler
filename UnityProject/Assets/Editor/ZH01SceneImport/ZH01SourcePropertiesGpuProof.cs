using System;
using System.IO;
using UnityEngine;
namespace SoundSmuggler.EnvironmentArt.Editor
{
    public static class ZH01SourcePropertiesGpuProof
    {
        static bool withPostProcessing;
        public static void VerifyWithPostProcessing(){withPostProcessing=true;try{Verify();}finally{withPostProcessing=false;}}
        public static void Verify()
        {
            var quad=GameObject.CreatePrimitive(PrimitiveType.Quad);
            var mesh=quad.GetComponent<MeshFilter>().sharedMesh;UnityEngine.Object.DestroyImmediate(quad);
            var material=new Material(Shader.Find("SoundSmuggler/ZH01/SourceSurface")){enableInstancing=true};
            material.SetColor("_Color",Color.black);material.SetFloat("_Metallic",1);material.SetFloat("_CoatWeight",.27f);material.SetFloat("_CoatRoughness",.11f);
            var root=new GameObject("Independent source properties GPU proof");var env=root.AddComponent<ZH01InstancedEnvironment>();
            var data=ScriptableObject.CreateInstance<ZH01RenderData>();data.revision="source_light_linked_gpu_proof";
            data.batches=new ZH01DrawBatch[2];
            for(int j=0;j<2;j++)
            {
                var p=new Vector3(j==0?-.5f:.5f,0,-9999);
                data.batches[j]=new ZH01DrawBatch{mesh=mesh,material=material,submesh=0,layer=j==0?9:28,matrices=new[]{Matrix4x4.TRS(p,Quaternion.identity,Vector3.one)},bounds=new Bounds(p,Vector3.one)};
            }
            env.data=data;
            var camera=root.AddComponent<Camera>();camera.enabled=false;camera.transform.position=new Vector3(0,0,-10000);camera.orthographic=false;camera.fieldOfView=53.130102f;camera.aspect=2;camera.nearClipPlane=.1f;camera.farClipPlane=2;
            camera.renderingPath=RenderingPath.DeferredShading;camera.allowHDR=true;camera.cullingMask=(1<<9)|(1<<28);camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=Color.black;
            if(withPostProcessing){var post=root.AddComponent<UnityEngine.Rendering.PostProcessing.PostProcessLayer>();post.Init(UnityEditor.AssetDatabase.LoadAssetAtPath<UnityEngine.Rendering.PostProcessing.PostProcessResources>("Packages/com.unity.postprocessing/PostProcessing/PostProcessResources.asset"));post.antialiasingMode=UnityEngine.Rendering.PostProcessing.PostProcessLayer.Antialiasing.None;post.finalBlitToCameraTarget=false;post.fog.enabled=false;}
            var properties=root.AddComponent<ZH01SourcePropertiesPass>();properties.environment=env;
            var rt=new RenderTexture(16,8,24,RenderTextureFormat.ARGBFloat,RenderTextureReadWrite.Linear);rt.Create();camera.targetTexture=rt;
            var prior=RenderTexture.active;Texture2D read=null;
            try
            {
                env.SubmitDraws(camera);camera.Render();
                if(!properties.PropertiesTexture)throw new Exception("Source properties command buffer did not execute");
                RenderTexture.active=properties.PropertiesTexture;read=new Texture2D(16,8,TextureFormat.RGBAFloat,false,true);read.ReadPixels(new Rect(0,0,16,8),0,0);read.Apply();
                var left=read.GetPixel(4,4);var right=read.GetPixel(12,4);
                string result="Actual GPU source receiver and coating properties: postProcessing="+withPostProcessing+" left="+left+" right="+right+" pass="+material.FindPass("SourceProperties")+" draws="+properties.LastDrawCount+" path="+camera.actualRenderingPath;
                if(left.a<.5f){material.SetFloat("_SourcePropertiesDepthTest",8);env.SubmitDraws(camera);camera.Render();RenderTexture.active=properties.PropertiesTexture;read.ReadPixels(new Rect(0,0,16,8),0,0);read.Apply();result+="; diagnostic depth-always="+read.GetPixel(4,4)+" / "+read.GetPixel(12,4);}
                File.WriteAllText(@"E:\game\ZH01_Blender_Rebuild\UnityValidation\Calibration\v147\GPU_SourcePropertiesCheck.txt",result);
                if(Mathf.Abs(left.r-1)>.01f||Mathf.Abs(right.r-20)>.01f||Mathf.Abs(left.g-.27f)>.003f||Mathf.Abs(right.b-.11f)>.003f)throw new Exception(result);
                Debug.Log("ZH01_SOURCE_PROPERTIES_GPU_PASS "+result);
                VerifyLinkFilter(camera,env,rt,read,properties);
            }
            finally
            {
                RenderTexture.active=prior;if(read)UnityEngine.Object.DestroyImmediate(read);UnityEngine.Object.DestroyImmediate(root);rt.Release();UnityEngine.Object.DestroyImmediate(rt);UnityEngine.Object.DestroyImmediate(material);UnityEngine.Object.DestroyImmediate(data);
            }
        }
        static void VerifyLinkFilter(Camera camera,ZH01InstancedEnvironment env,RenderTexture rt,Texture2D read,ZH01SourcePropertiesPass properties)
        {
            var lamp=new GameObject("Actual source receiver cookie proof").AddComponent<Light>();lamp.type=LightType.Spot;lamp.transform.position=camera.transform.position;lamp.range=5;lamp.spotAngle=170;lamp.intensity=1;lamp.cullingMask=~0;
            var cookie=new Texture2D(1,1,TextureFormat.RGBA32,false,true);cookie.SetPixels32(new[]{new Color32(18,0,0,255)});cookie.Apply();cookie.wrapMode=TextureWrapMode.Clamp;lamp.cookie=cookie;
            var masks=new float[33];masks[18]=1<<1;var positions=new Vector4[33];positions[18]=new Vector4(0,0,-10000,1);
            try
            {
                Shader.SetGlobalFloatArray("_ZH01LightGroupMasks",masks);Shader.SetGlobalVectorArray("_ZH01AreaPositionRadius",positions);Shader.SetGlobalFloat("_ZH01ExactLinkedLighting",1);Shader.SetGlobalFloat("_ZH01LinkFilterProof",1);
                env.SubmitDraws(camera);camera.Render();RenderTexture.active=rt;read.ReadPixels(new Rect(0,0,16,8),0,0);read.Apply();var left=read.GetPixel(4,4);var right=read.GetPixel(12,4);
                string result="Actual deferred source light cookie18: receiver group1="+left+" excluded group20="+right;
                File.WriteAllText(@"E:\game\ZH01_Blender_Rebuild\UnityValidation\Calibration\v147\GPU_LinkFilterCheck.txt",result);
                if(left.r<.9f||left.g<.9f||right.r>.02f)throw new Exception(result);Debug.Log("ZH01_SOURCE_LINK_FILTER_GPU_PASS "+result);
            }
            finally{Shader.SetGlobalFloat("_ZH01ExactLinkedLighting",0);Shader.SetGlobalFloat("_ZH01LinkFilterProof",0);UnityEngine.Object.DestroyImmediate(lamp.gameObject);UnityEngine.Object.DestroyImmediate(cookie);}
        }
    }
}
