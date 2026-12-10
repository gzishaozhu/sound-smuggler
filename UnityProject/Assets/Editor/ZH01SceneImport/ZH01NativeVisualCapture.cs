using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace SoundSmuggler.EnvironmentArt.Editor
{
    public static class ZH01NativeVisualCapture
    {
        const string Output=@"E:\game\ZH01_Blender_Rebuild\UnityValidation\Calibration\v172_sky_receiver_plane";
        [Serializable] class Patch { public float[] linear_rgb,blender_display_rgb; }
        [Serializable] class PatchSet { public Patch[] tests; }
        [Serializable] class CalibrationPoint { public string name;public float[] world,uv,pixelTopLeft; }
        [Serializable] class MapReport { public string status,image;public int width,height;public float[] center,size;public bool mapProjectionVerified,controllerVerified;public CalibrationPoint[] points; }
        static int settle=45,step;
        static float oldShadowDistance;static int oldCascades;
        static Camera eave;
        static byte[] originalGraphicsSettings;
        static string GraphicsPath=>Path.GetFullPath(Application.dataPath+"/../ProjectSettings/GraphicsSettings.asset");
        static void Restore()
        {
            if(ZH01VisualReviewSetup.Environment){var visuals=ZH01VisualReviewSetup.Environment.GetComponent<ZH01EnvironmentVisuals>();if(visuals)visuals.EndSceneLighting();}
            QualitySettings.shadowDistance=oldShadowDistance;QualitySettings.shadowCascades=oldCascades;EditorApplication.update-=Tick;AssetDatabase.SaveAssets();if(originalGraphicsSettings!=null)File.WriteAllBytes(GraphicsPath,originalGraphicsSettings);
        }
        public static void Run()
        {
            try
            {
                Directory.CreateDirectory(Output);originalGraphicsSettings=File.ReadAllBytes(GraphicsPath);oldShadowDistance=QualitySettings.shadowDistance;oldCascades=QualitySettings.shadowCascades;
                ZH01VisualReviewSetup.Prepare();QualitySettings.shadowDistance=450;QualitySettings.shadowCascades=4;
                ZH01VisualReviewSetup.Environment.GetComponent<ZH01EnvironmentVisuals>().BeginSceneLighting();
                ZH01LocalReflectionBake.Ensure(ZH01VisualReviewSetup.Environment);
                var go=new GameObject("Actual gate eave inspection");go.transform.position=new Vector3(10,11.2f,-45.5f);go.transform.rotation=Quaternion.LookRotation(new Vector3(4,15.4f,-38)-go.transform.position,Vector3.up);
                eave=go.AddComponent<Camera>();eave.enabled=false;eave.aspect=1600f/900;eave.fieldOfView=2*Mathf.Atan(36f/28/2/eave.aspect)*Mathf.Rad2Deg;eave.nearClipPlane=.1f;eave.farClipPlane=10000;
                ZH01VisualReviewSetup.Environment.GetComponent<ZH01EnvironmentVisuals>().ConfigureCamera(eave);
                Debug.Log("ZH01_NATIVE_GRAPHICS_READY device="+SystemInfo.graphicsDeviceName+"; API="+SystemInfo.graphicsDeviceType);
                CheckColorTransferOnGPU();CheckTextureSamplingOnGPU();CheckRawHdrCamera();CheckDeferredLightShader();ZH01SourcePropertiesGpuProof.Verify();if(ZH01VisualReviewSetup.Environment.GetComponent<ZH01EnvironmentVisuals>().linkedLightData)ZH01VisualReviewSetup.Environment.GetComponent<ZH01EnvironmentVisuals>().linkedLightData.Apply();EditorApplication.update+=Tick;
            }
            catch(Exception ex){Debug.LogException(ex);Restore();EditorApplication.Exit(1);}
        }
        public static void VerifyShadersOnly()
        {
            byte[] settings=File.ReadAllBytes(GraphicsPath);
            var prior=UnityEngine.Rendering.GraphicsSettings.GetCustomShader(UnityEngine.Rendering.BuiltinShaderType.DeferredShading);
            var mode=UnityEngine.Rendering.GraphicsSettings.GetShaderMode(UnityEngine.Rendering.BuiltinShaderType.DeferredShading);
            int exitCode=0;
            try
            {
                Directory.CreateDirectory(Output);
                UnityEngine.Rendering.GraphicsSettings.SetCustomShader(UnityEngine.Rendering.BuiltinShaderType.DeferredShading,Shader.Find("Hidden/ZH01/LinearDeferredLighting"));
                UnityEngine.Rendering.GraphicsSettings.SetShaderMode(UnityEngine.Rendering.BuiltinShaderType.DeferredShading,UnityEngine.Rendering.BuiltinShaderMode.UseCustom);
                CheckDeferredLightShader();ZH01SourcePropertiesGpuProof.Verify();ZH01SourcePropertiesGpuProof.VerifyWithPostProcessing();ZH01AreaRadiometryGpuProof.Verify();ZH01NoiseGpuProof.Verify();ZH01GraphGpuProof.Verify();ZH01ImageGraphGpuProof.Verify();ZH01AreaShadowGpuProof.VerifyCached();
            }
            catch(Exception ex){Debug.LogException(ex);exitCode=1;}
            finally
            {
                UnityEngine.Rendering.GraphicsSettings.SetCustomShader(UnityEngine.Rendering.BuiltinShaderType.DeferredShading,prior);
                UnityEngine.Rendering.GraphicsSettings.SetShaderMode(UnityEngine.Rendering.BuiltinShaderType.DeferredShading,mode);
                AssetDatabase.SaveAssets();File.WriteAllBytes(GraphicsPath,settings);
            }
            EditorApplication.Exit(exitCode);
        }
        static void CheckDeferredLightShader()
        {
            var quad=GameObject.CreatePrimitive(PrimitiveType.Quad);quad.layer=30;quad.transform.position=new Vector3(0,0,-9999);var mat=new Material(Shader.Find("Standard"));mat.color=Color.black;mat.SetFloat("_Metallic",1);quad.GetComponent<MeshRenderer>().sharedMaterial=mat;
            var lamp=new GameObject("Deferred shader sentinel light").AddComponent<Light>();lamp.type=LightType.Directional;lamp.cullingMask=1<<30;lamp.intensity=1;
            var go=new GameObject("Deferred light shader sentinel camera");go.transform.position=new Vector3(0,0,-10000);var cam=go.AddComponent<Camera>();cam.enabled=false;cam.allowHDR=true;cam.renderingPath=RenderingPath.DeferredShading;cam.cullingMask=1<<30;cam.clearFlags=CameraClearFlags.SolidColor;cam.backgroundColor=Color.black;cam.nearClipPlane=.1f;cam.farClipPlane=10;
            var rt=new RenderTexture(8,8,24,RenderTextureFormat.ARGBFloat,RenderTextureReadWrite.Linear);rt.Create();cam.targetTexture=rt;var prior=RenderTexture.active;Color sample;
            try{Shader.SetGlobalFloat("_ZH01DeferredProof",1);cam.Render();RenderTexture.active=rt;var read=new Texture2D(8,8,TextureFormat.RGBAFloat,false,true);read.ReadPixels(new Rect(0,0,8,8),0,0);read.Apply();sample=read.GetPixel(4,4);UnityEngine.Object.DestroyImmediate(read);}
            finally{Shader.SetGlobalFloat("_ZH01DeferredProof",0);RenderTexture.active=prior;rt.Release();UnityEngine.Object.DestroyImmediate(rt);UnityEngine.Object.DestroyImmediate(go);UnityEngine.Object.DestroyImmediate(lamp.gameObject);UnityEngine.Object.DestroyImmediate(quad);UnityEngine.Object.DestroyImmediate(mat);}
            File.WriteAllText(Output+"/GPU_DeferredShaderCheck.txt","Actual deferred camera red-sentinel output="+sample+". Custom linear deferred light shader must be active before camera rendering begins.");
            if(sample.r<.9f||sample.g>.12f||sample.b>.12f)throw new Exception("Scene linear deferred shader was not actually applied: "+sample);Debug.Log("ZH01_ACTUAL_DEFERRED_SHADER_SENTINEL_PASS "+sample);
        }
        static void CheckTextureSamplingOnGPU()
        {
            string root=ZH01VisualReviewSetup.Root,path=root+"/SourceMetadata/ColorManagement/SRGB128Probe.png";
            var encoded=new Texture2D(1,1,TextureFormat.RGBA32,false,true);encoded.SetPixels32(new[]{new Color32(128,128,128,255)});encoded.Apply();File.WriteAllBytes(path,encoded.EncodeToPNG());UnityEngine.Object.DestroyImmediate(encoded);AssetDatabase.ImportAsset(path);
            var importer=(TextureImporter)AssetImporter.GetAtPath(path);importer.sRGBTexture=true;importer.mipmapEnabled=false;importer.textureCompression=TextureImporterCompression.Uncompressed;importer.SaveAndReimport();
            var texture=AssetDatabase.LoadAssetAtPath<Texture2D>(path);var probe=new Material(Shader.Find("Hidden/ZH01/RawTextureProbe"));var target=new RenderTexture(1,1,0,RenderTextureFormat.ARGBFloat,RenderTextureReadWrite.Linear);target.Create();
            bool priorWrite=GL.sRGBWrite;var prior=RenderTexture.active;GL.sRGBWrite=false;Graphics.Blit(texture,target,probe);RenderTexture.active=target;
            var read=new Texture2D(1,1,TextureFormat.RGBAFloat,false,true);read.ReadPixels(new Rect(0,0,1,1),0,0);read.Apply();float sample=read.GetPixel(0,0).r;float srgb=128f/255,linear=Mathf.GammaToLinearSpace(srgb);float decode=Mathf.Abs(sample-srgb)<Mathf.Abs(sample-linear)?1:0;
            RenderTexture.active=prior;GL.sRGBWrite=priorWrite;target.Release();UnityEngine.Object.DestroyImmediate(target);UnityEngine.Object.DestroyImmediate(read);UnityEngine.Object.DestroyImmediate(probe);
            foreach(var mat in ZH01VisualReviewSetup.Environment.GetComponent<ZH01InstancedEnvironment>().data.batches.Select(b=>b.material).Distinct()){if(mat.HasProperty("_DecodeSourceSRGB")){mat.SetFloat("_DecodeSourceSRGB",decode);EditorUtility.SetDirty(mat);}}
            AssetDatabase.SaveAssets();File.WriteAllText(Output+"/GPU_TextureSamplingCheck.txt","Imported sRGB128 texture raw GPU sample="+sample+"; linear reference="+linear+"; manual source sRGB decode="+decode+"; resource format="+texture.graphicsFormat);Debug.Log("ZH01_RAW_TEXTURE_SAMPLING sample="+sample+" manualDecode="+decode);
        }
        static void CheckRawHdrCamera()
        {
            var quad=GameObject.CreatePrimitive(PrimitiveType.Quad);quad.layer=30;quad.transform.position=new Vector3(0,0,-9999);
            var input=new Texture2D(1,1,TextureFormat.RGBAFloat,false,true);input.SetPixel(0,0,new Color(.18f,.18f,.18f,1));input.Apply();
            var material=new Material(Shader.Find("Hidden/ZH01/RawTextureProbe"));material.mainTexture=input;quad.GetComponent<MeshRenderer>().sharedMaterial=material;
            var go=new GameObject("Independent raw HDR camera pipeline probe");go.transform.position=new Vector3(0,0,-10000);var camera=go.AddComponent<Camera>();camera.enabled=false;camera.allowHDR=true;camera.renderingPath=RenderingPath.DeferredShading;camera.cullingMask=1<<30;camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=Color.black;camera.nearClipPlane=.1f;camera.farClipPlane=10;
            var target=new RenderTexture(1,1,24,RenderTextureFormat.ARGBFloat,RenderTextureReadWrite.Linear);target.Create();camera.targetTexture=target;camera.Render();var prior=RenderTexture.active;RenderTexture.active=target;
            var read=new Texture2D(1,1,TextureFormat.RGBAFloat,false,true);read.ReadPixels(new Rect(0,0,1,1),0,0);read.Apply();float value=read.GetPixel(0,0).r;RenderTexture.active=prior;
            File.WriteAllText(Output+"/GPU_RawHdrCameraCheck.txt","Independent unlit scene-linear0.18 through an actual HDR camera before grading="+value+"; expected0.18. Does not test shaded lighting.");
            Debug.Log("ZH01_RAW_HDR_CAMERA sample="+value);
            target.Release();UnityEngine.Object.DestroyImmediate(target);UnityEngine.Object.DestroyImmediate(read);UnityEngine.Object.DestroyImmediate(quad);UnityEngine.Object.DestroyImmediate(go);UnityEngine.Object.DestroyImmediate(input);UnityEngine.Object.DestroyImmediate(material);
            if(Mathf.Abs(value-.18f)>.015f)throw new Exception("Unexpected HDR camera output encoding; lighting comparison paused: "+value);
        }
        static void CheckColorTransferOnGPU()
        {
            string root=ZH01VisualReviewSetup.Root;var patches=JsonUtility.FromJson<PatchSet>(File.ReadAllText(root+"/SourceMetadata/ColorManagement/AgX_transfer_metadata.json")).tests;
            var source=new Texture2D(patches.Length,1,TextureFormat.RGBAFloat,false,true);source.filterMode=FilterMode.Point;source.wrapMode=TextureWrapMode.Clamp;
            source.SetPixels(patches.Select(p=>new Color(p.linear_rgb[0],p.linear_rgb[1],p.linear_rgb[2],1)).ToArray());source.Apply();
            var target=new RenderTexture(patches.Length,1,0,RenderTextureFormat.ARGBFloat,RenderTextureReadWrite.Linear);target.Create();
            var effect=new Material(Shader.Find("Hidden/ZH01/ActualBlenderAgX"));effect.SetTexture("_TransferLut",AssetDatabase.LoadAssetAtPath<Texture3D>(root+"/Generated/ZH01_ActualBlenderAgX.asset"));effect.SetVector("_LutParameters",new Vector4(65,-12.47393f,12.526069f,0));
            bool priorWrite=GL.sRGBWrite;var prior=RenderTexture.active;GL.sRGBWrite=false;Graphics.Blit(source,target,effect);RenderTexture.active=target;
            var read=new Texture2D(patches.Length,1,TextureFormat.RGBAFloat,false,true);read.ReadPixels(new Rect(0,0,patches.Length,1),0,0);read.Apply();var colors=read.GetPixels();float max=0;
            for(int i=0;i<patches.Length;i++)max=Mathf.Max(max,Mathf.Abs(colors[i].r-patches[i].blender_display_rgb[0]),Mathf.Abs(colors[i].g-patches[i].blender_display_rgb[1]),Mathf.Abs(colors[i].b-patches[i].blender_display_rgb[2]));
            RenderTexture.active=prior;GL.sRGBWrite=priorWrite;target.Release();UnityEngine.Object.DestroyImmediate(target);UnityEngine.Object.DestroyImmediate(source);UnityEngine.Object.DestroyImmediate(read);UnityEngine.Object.DestroyImmediate(effect);
            File.WriteAllText(Output+"/GPU_ColorTransferCheck.txt","Actual Unity GPU output vs9independent Blender display patches: max channel error="+max+". This checks color transfer only, not scene lighting.");
            if(max>.035f)throw new Exception("Unity GPU color transfer differs from Blender patches: "+max);
            Debug.Log("ZH01_GPU_BLENDER_COLOR_TRANSFER_PASS maxError="+max);
        }
        static byte[] Capture(Camera cam,int width,int height,string name)
        {
            var target=new RenderTexture(width,height,24,RenderTextureFormat.ARGBHalf,RenderTextureReadWrite.Linear);target.antiAliasing=1;target.Create();
            var prior=RenderTexture.active;var priorTarget=cam.targetTexture;float aspect=cam.aspect;cam.aspect=(float)width/height;cam.targetTexture=target;
            var temporalLayer=cam.GetComponent<UnityEngine.Rendering.PostProcessing.PostProcessLayer>();if(temporalLayer)temporalLayer.ResetHistory();
            int samples=cam.GetComponent<UnityEngine.Rendering.PostProcessing.PostProcessLayer>()?16:1;
            var captureTimer=System.Diagnostics.Stopwatch.StartNew();
            for(int frame=0;frame<samples;frame++){ZH01VisualReviewSetup.Environment.GetComponent<ZH01InstancedEnvironment>().SubmitDraws(cam);cam.Render();}
            captureTimer.Stop();File.AppendAllText(Output+"/Capture_render_timings.txt",name+": frames="+samples+" renderLoopMs="+captureTimer.Elapsed.TotalMilliseconds+"; actualTargetDepth="+target.depthStencilFormat+"; includes reflection, shadows, AA; editor manual render timing, not measured game FPS.\n");
            RenderTexture.active=target;
            var read=new Texture2D(width,height,TextureFormat.RGBA32,false,true);read.ReadPixels(new Rect(0,0,width,height),0,0);read.Apply();byte[] png=read.EncodeToPNG();
            File.WriteAllBytes(Output+"/"+name+".png",png);CaptureSourceGroups(cam,name);RenderTexture.active=prior;cam.targetTexture=priorTarget;cam.aspect=aspect;target.Release();UnityEngine.Object.DestroyImmediate(target);UnityEngine.Object.DestroyImmediate(read);
            Debug.Log("ZH01_ACTUAL_UNITY_FRAME "+name+" "+width+"x"+height+" visibleBatches="+ZH01VisualReviewSetup.Environment.GetComponent<ZH01InstancedEnvironment>().visibleBatches);return png;
        }
        static void CaptureSourceGroups(Camera camera,string name)
        {
            var pass=camera.GetComponent<ZH01SourcePropertiesPass>();if(!pass||!pass.PropertiesTexture||camera.actualRenderingPath!=RenderingPath.DeferredShading)return;
            var rt=pass.PropertiesTexture;var prior=RenderTexture.active;var read=new Texture2D(rt.width,rt.height,TextureFormat.RGBAFloat,false,true);var counts=new int[21];int covered=0,invalid=0;
            try{RenderTexture.active=rt;read.ReadPixels(new Rect(0,0,rt.width,rt.height),0,0);read.Apply();foreach(var pixel in read.GetPixels()){if(pixel.a<.5f)continue;covered++;int group=Mathf.RoundToInt(pixel.r);if(group<0||group>20)invalid++;else counts[group]++;}File.WriteAllText(Output+"/"+name+"_actual_source_groups.txt","Actual camera="+camera.name+"; renderingPath="+camera.actualRenderingPath+"; sourcePropertiesDraws="+pass.LastDrawCount+"; covered="+covered+"; invalid="+invalid+"; groups0..20="+string.Join(",",counts));if(name.Contains("overview")&&(covered<100||counts.Count(v=>v>0)<3||invalid>0))throw new Exception("Whole-scene source lighting groups did not survive the actual camera/post-processing path.");}
            finally{RenderTexture.active=prior;UnityEngine.Object.DestroyImmediate(read);}
        }
        static void CaptureMap()
        {
            const int width=1280,height=2560;var cam=ZH01VisualReviewSetup.TopCamera;var png=Capture(cam,width,height,"Unity_v145_orthographic_map");
            var bindings=ZH01VisualReviewSetup.Environment.GetComponent<SoundSmuggler.ZH01EnvironmentBindings>();var points=new List<CalibrationPoint>();
            foreach(var t in new[]{bindings.spawn,bindings.extraction,bindings.mainSource,bindings.optionalRhythm,bindings.optionalAccompaniment,bindings.clueEntry,bindings.clueHome,bindings.workshopNote,bindings.instrument})
            {
                var uv=cam.WorldToViewportPoint(t.position);var mapUV=bindings.WorldToMap(t.position);
                if(Vector2.Distance(new Vector2(uv.x,uv.y),mapUV)>.0001f)throw new Exception("Actual orthographic projection differs from map bounds: "+t.name);
                points.Add(new CalibrationPoint{name=t.name,world=new[]{t.position.x,t.position.y,t.position.z},uv=new[]{uv.x,uv.y},pixelTopLeft=new[]{uv.x*width,(1-uv.y)*height}});
            }
            var report=new MapReport{status="Actual Unity editor orthographic render and calibrated projection. Environment controller/physics acceptance still pending.",image=Output+"/Unity_v145_orthographic_map.png",width=width,height=height,center=new[]{bindings.mapBounds.center.x,bindings.mapBounds.center.y,bindings.mapBounds.center.z},size=new[]{bindings.mapBounds.size.x,bindings.mapBounds.size.y,bindings.mapBounds.size.z},mapProjectionVerified=true,controllerVerified=false,points=points.ToArray()};
            File.WriteAllText(Output+"/map_calibration.json",JsonUtility.ToJson(report,true));
            string mapFolder=ZH01VisualReviewSetup.Root+"/Maps";Directory.CreateDirectory(mapFolder);string asset=mapFolder+"/ZH01_Orthographic.png";File.WriteAllBytes(asset,png);AssetDatabase.ImportAsset(asset);
            var importer=AssetImporter.GetAtPath(asset) as TextureImporter;if(importer){importer.wrapMode=TextureWrapMode.Clamp;importer.mipmapEnabled=false;importer.maxTextureSize=4096;importer.npotScale=TextureImporterNPOTScale.None;importer.SaveAndReimport();}
        }
        static void Tick()
        {
            if(EditorApplication.isCompiling||EditorApplication.isUpdating)return;if(settle-->0)return;
            try
            {
                switch(step++)
                {
                    case 0:Capture(ZH01VisualReviewSetup.ReviewCameras[0],2560,1096,"Unity_v145_overview");break;
                    case 1:Capture(ZH01VisualReviewSetup.ReviewCameras[1],2560,1096,"Unity_v145_primary_hall");break;
                    case 2:Capture(ZH01VisualReviewSetup.ReviewCameras[2],2560,1096,"Unity_v145_waterside");CaptureReflectionDiagnostics(ZH01VisualReviewSetup.ReviewCameras[2]);break;
                    case 3:Capture(eave,1600,900,"Unity_v145_gate_eave");break;
                    case 4:CaptureFogIsolation();break; // Map geometry unchanged.
                    case 5:CaptureWaterIsolation();break;
                    case 6:CaptureCullingProof();break;
                    case 7:ZH01MaterialAovCapture.CaptureEave(eave);break;
                    case 8:CaptureMainLightingIsolation();break;
                    case 9:CaptureEaveLightingIsolation();break;
                    case 10:CaptureEaveIndividualAreas();break;
                    default:File.WriteAllText(Output+"/CaptureStatus.txt","ACTUAL_UNITY_EDITOR_RENDER_COMPLETE. Full geometry, native camera projections, GPU color patch test and orthographic UV calibration recorded. Whole-scene material/lighting likeness and gameplay are not yet accepted.");Restore();Debug.Log("ZH01_ACTUAL_UNITY_CAPTURE_COMPLETE");EditorApplication.Exit(0);break;
                }
                settle=10;
            }
            catch(Exception ex){Debug.LogException(ex);Restore();EditorApplication.Exit(1);}
        }
        static void CaptureReflectionDiagnostics(Camera camera)
        {
            var reflection=camera.GetComponent<ZH01PlanarWaterReflection>();if(!reflection||!reflection.ReflectionTexture)return;
            var source=reflection.ReflectionTexture;var prior=RenderTexture.active;RenderTexture.active=source;
            var raw=new Texture2D(source.width,source.height,TextureFormat.RGBAFloat,false,true);raw.ReadPixels(new Rect(0,0,source.width,source.height),0,0);raw.Apply();
            var luminance=raw.GetPixels().Select(c=>.2126f*c.r+.7152f*c.g+.0722f*c.b).ToArray();int nonfinite=luminance.Count(v=>float.IsNaN(v)||float.IsInfinity(v));var finite=luminance.Where(v=>!float.IsNaN(v)&&!float.IsInfinity(v)).OrderBy(v=>v).ToArray();
            File.WriteAllText(Output+"/WaterReflection_HDR_stats.txt","Actual reflection path="+reflection.ActualReflectionPath+"; unmodified reflection HDR: invalid="+nonfinite+" min="+finite.FirstOrDefault()+" median="+finite[finite.Length/2]+" p95="+finite[(int)(finite.Length*.95)]+" max="+finite.LastOrDefault());
            File.WriteAllBytes(Output+"/WaterReflection_actual_linear.exr",raw.EncodeToEXR(Texture2D.EXRFlags.OutputAsFloat));UnityEngine.Object.DestroyImmediate(raw);
            var rt=new RenderTexture(source.width,source.height,0,RenderTextureFormat.ARGB32,RenderTextureReadWrite.Linear);rt.Create();var effect=new Material(Shader.Find("Hidden/ZH01/ActualBlenderAgX"));var visuals=ZH01VisualReviewSetup.Environment.GetComponent<ZH01EnvironmentVisuals>();effect.SetTexture("_TransferLut",visuals.blenderTransferLut);effect.SetVector("_LutParameters",new Vector4(65,-12.47393f,12.526069f,0));effect.SetFloat("_AtmosphereEnabled",0);
            Graphics.Blit(source,rt,effect);RenderTexture.active=rt;var read=new Texture2D(rt.width,rt.height,TextureFormat.RGBA32,false,true);read.ReadPixels(new Rect(0,0,rt.width,rt.height),0,0);read.Apply();File.WriteAllBytes(Output+"/WaterReflection_actual_display.png",read.EncodeToPNG());RenderTexture.active=prior;
            UnityEngine.Object.DestroyImmediate(read);UnityEngine.Object.DestroyImmediate(effect);rt.Release();UnityEngine.Object.DestroyImmediate(rt);
        }
        static void CaptureEaveIndividualAreas()
        {
            var lights=ZH01VisualReviewSetup.Environment.GetComponentsInChildren<Light>();var states=lights.Select(light=>light.enabled).ToArray();float prior=Shader.GetGlobalFloat("_ZH01DisableNativeEnvironmentSpec");
            try{Shader.SetGlobalFloat("_ZH01DisableNativeEnvironmentSpec",1);foreach(var light in lights)light.enabled=false;int index=0;foreach(var light in lights){if(light.type!=LightType.Spot)continue;light.enabled=true;Capture(eave,800,450,"Diagnostic_eave_area_"+(index++).ToString("D2")+"_"+light.name);light.enabled=false;}}
            finally{Shader.SetGlobalFloat("_ZH01DisableNativeEnvironmentSpec",prior);for(int i=0;i<lights.Length;i++)lights[i].enabled=states[i];}
        }
        static void CaptureEaveLightingIsolation()
        {
            var lights=ZH01VisualReviewSetup.Environment.GetComponentsInChildren<Light>();var states=lights.Select(light=>light.enabled).ToArray();float prior=Shader.GetGlobalFloat("_ZH01DisableNativeEnvironmentSpec");
            try
            {
                Shader.SetGlobalFloat("_ZH01DisableNativeEnvironmentSpec",1);Capture(eave,1600,900,"Diagnostic_eave_without_environment_specular");Shader.SetGlobalFloat("_ZH01DisableNativeEnvironmentSpec",prior);
                foreach(var light in lights)if(light.type==LightType.Directional)light.enabled=false;Capture(eave,1600,900,"Diagnostic_eave_without_sun");for(int i=0;i<lights.Length;i++)lights[i].enabled=states[i];
                foreach(var light in lights)if(light.type==LightType.Spot)light.enabled=false;Capture(eave,1600,900,"Diagnostic_eave_without_area_lights");
            }
            finally{Shader.SetGlobalFloat("_ZH01DisableNativeEnvironmentSpec",prior);for(int i=0;i<lights.Length;i++)lights[i].enabled=states[i];}
        }
        static void CaptureMainLightingIsolation()
        {
            var camera=ZH01VisualReviewSetup.ReviewCameras[1];var suns=ZH01VisualReviewSetup.Environment.GetComponentsInChildren<Light>().Where(light=>light.type==LightType.Directional).ToArray();var enabled=suns.Select(light=>light.enabled).ToArray();float prior=Shader.GetGlobalFloat("_ZH01DisableNativeEnvironmentSpec");
            try
            {
                Shader.SetGlobalFloat("_ZH01DisableNativeEnvironmentSpec",1);Capture(camera,1600,685,"Diagnostic_main_without_environment_specular");Shader.SetGlobalFloat("_ZH01DisableNativeEnvironmentSpec",0);
                foreach(var sun in suns)sun.enabled=false;Capture(camera,1600,685,"Diagnostic_main_without_sun");Shader.SetGlobalFloat("_ZH01DisableNativeEnvironmentSpec",1);Capture(camera,1600,685,"Diagnostic_main_without_sun_or_environment_specular");
            }
            finally{Shader.SetGlobalFloat("_ZH01DisableNativeEnvironmentSpec",prior);for(int i=0;i<suns.Length;i++)suns[i].enabled=enabled[i];}
        }
        static void CaptureCullingProof()
        {
            var renderer=ZH01VisualReviewSetup.Environment.GetComponent<ZH01InstancedEnvironment>();bool original=renderer.renderOffscreenShadowCasters;bool passed=false;Texture2D all=null,visible=null;
            try
            {
                renderer.renderOffscreenShadowCasters=true;var a=Capture(eave,1600,900,"Proof_all_offscreen_shadow_submissions");int allCount=renderer.data.batches.Count(batch=>batch.mesh&&batch.material&&batch.matrices!=null&&batch.matrices.Length>0);
                renderer.renderOffscreenShadowCasters=false;var b=Capture(eave,1600,900,"Proof_only_visible_submissions");var mainPlanes=GeometryUtility.CalculateFrustumPlanes(eave);int visibleCount=renderer.data.batches.Count(batch=>batch.mesh&&batch.material&&batch.matrices!=null&&batch.matrices.Length>0&&GeometryUtility.TestPlanesAABB(mainPlanes,batch.bounds));
                all=new Texture2D(2,2,TextureFormat.RGBA32,false,true);visible=new Texture2D(2,2,TextureFormat.RGBA32,false,true);all.LoadImage(a);visible.LoadImage(b);var pixels=all.GetPixels32();var candidate=visible.GetPixels32();long total=0;int max=0;
                for(int i=0;i<pixels.Length;i++){int r=Math.Abs(pixels[i].r-candidate[i].r),g=Math.Abs(pixels[i].g-candidate[i].g),blue=Math.Abs(pixels[i].b-candidate[i].b);total+=r+g+blue;max=Math.Max(max,Math.Max(r,Math.Max(g,blue)));}
                double mean=(double)total/(pixels.Length*3);passed=mean<=.25&&max<=4;File.WriteAllText(Output+"/Actual_culling_image_and_submission_proof.txt","Same actual camera, fresh TAA histories, complete unchanged geometry and static lighting cache. All submitted="+allCount+"; only visible="+visibleCount+"; RGB byte difference mean="+mean+" max="+max+"; pass="+passed+". Render timings are separate and are not standalone game FPS.");if(!passed)throw new Exception("Offscreen shadow-submission optimization changed the actual image; restored full submissions.");
            }
            finally{renderer.renderOffscreenShadowCasters=passed?original:true;if(!passed)PrefabUtility.SaveAsPrefabAsset(ZH01VisualReviewSetup.Environment,ZH01VisualReviewSetup.Root+"/Prefabs/ZH01_Environment.prefab");if(all)UnityEngine.Object.DestroyImmediate(all);if(visible)UnityEngine.Object.DestroyImmediate(visible);}
        }
        static void CaptureFogIsolation()
        {
            var camera=eave;var display=camera.GetComponent<ZH01BlenderColorTransform>();var atmosphere=display.atmosphere;var reflection=camera.GetComponent<ZH01PlanarWaterReflection>();bool reflected=reflection.enabled;int mask=camera.cullingMask;
            try
            {
                display.atmosphere=null;Capture(camera,1600,900,"Diagnostic_eave_without_fog");
                var overview=ZH01VisualReviewSetup.ReviewCameras[0];var overviewDisplay=overview.GetComponent<ZH01BlenderColorTransform>();var original=overviewDisplay.atmosphere;
                try{overviewDisplay.atmosphere=null;Capture(overview,2560,1096,"Diagnostic_overview_without_fog");}finally{overviewDisplay.atmosphere=original;}
                camera.cullingMask=0;reflection.enabled=false;Shader.SetGlobalFloat("_ZH01PlanarReflectionEnabled",0);
                Capture(camera,1600,900,"Diagnostic_original_sky_without_fog");display.atmosphere=atmosphere;Capture(camera,1600,900,"Diagnostic_original_sky_with_fog");
            }
            finally{camera.cullingMask=mask;display.atmosphere=atmosphere;reflection.enabled=reflected;}
        }
        static void CaptureWaterIsolation()
        {
            var camera=ZH01VisualReviewSetup.ReviewCameras[2];var reflection=camera.GetComponent<ZH01PlanarWaterReflection>();reflection.enabled=false;Shader.SetGlobalFloat("_ZH01PlanarReflectionEnabled",0);
            var areas=ZH01VisualReviewSetup.Environment.GetComponentsInChildren<Light>().Where(l=>l.type==LightType.Spot&&l.enabled).ToArray();
            try
            {
                Capture(camera,1600,685,"Diagnostic_water_without_planar");
                foreach(var area in areas)area.enabled=false;
                Capture(camera,1600,685,"Diagnostic_water_without_planar_or_area");
            }
            finally{foreach(var area in areas)area.enabled=true;reflection.enabled=true;}
        }
    }
}

