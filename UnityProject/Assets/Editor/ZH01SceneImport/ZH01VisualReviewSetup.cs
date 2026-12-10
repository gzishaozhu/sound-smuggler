using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

namespace SoundSmuggler.EnvironmentArt.Editor
{
    public static class ZH01VisualReviewSetup
    {
        public const string Root="Assets/Art/Environments/ZhouChapter01";
        [Serializable] public class SourceCamera { public string name; public float[] position,forward,up; public float lens,sensorWidth,aspect,verticalFov,shiftX,shiftY,clipEnd; }
        [Serializable] public class SourceLight { public string name,type,receiverCollection; public float[] position,forward,color; public float energy,size; }
        [Serializable] public class Parameters { public SourceCamera[] cameras; public SourceLight[] lights; public float[] skyRotation; public string skyFile; public float worldStrength,cameraSkyStrength; }
        public static Parameters Source;
        public static Camera[] ReviewCameras;
        public static Camera TopCamera;
        public static GameObject Environment;
        static Vector3 V(float[] v){return new Vector3(v[0],v[1],v[2]);}
        static Color C(float[] v){return new Color(v[0],v[1],v[2],1);}
        static Material MaterialAsset(string name,string shader)
        {
            string path=Root+"/Materials/"+name+".mat";var material=AssetDatabase.LoadAssetAtPath<Material>(path);
            if(!material){material=new Material(Shader.Find(shader));AssetDatabase.CreateAsset(material,path);}material.shader=Shader.Find(shader);return material;
        }
        static ShaderVariantCollection Variants()
        {
            string path=Root+"/Generated/ZH01_RuntimeShaderVariants.shadervariants";var variants=AssetDatabase.LoadAssetAtPath<ShaderVariantCollection>(path);
            if(!variants){variants=new ShaderVariantCollection();AssetDatabase.CreateAsset(variants,path);}variants.Clear();
            var renderData=AssetDatabase.LoadAssetAtPath<ZH01RenderData>(Root+"/Generated/ZH01_RenderData.asset");
            var shaders=renderData.batches.Select(b=>b.material.shader).Concat(new[]{Shader.Find("SoundSmuggler/ZH01/SourceSurface")}).Distinct();
            foreach(var shader in shaders)
            foreach(var pass in new[]{PassType.ForwardBase,PassType.Deferred,PassType.ShadowCaster,PassType.Normal})
            {try{variants.Add(new ShaderVariantCollection.ShaderVariant(shader,pass,"INSTANCING_ON"));}catch(ArgumentException e){Debug.LogWarning("ZH01 variant: "+e.Message);}}
            EditorUtility.SetDirty(variants);return variants;
        }
        static bool Floor(string n){return new[]{"wet stone","court limestone","ceremonial stair","ceremonial paving","axis","ramp","rain darkened","rain polished horizontal"}.Any(n.Contains);}
        static bool Roof(string n){return new[]{"charcoal","clay firing","clay eave","roof tile"}.Any(n.Contains);}
        static bool Landscape(string n){return new[]{"foliage","needle","pine bark","willow","terrain","mountain","canal water","ivy","earth","grass"}.Any(n.Contains);}

        public static void Prepare()
        {
            Directory.CreateDirectory(Root+"/Scenes");Directory.CreateDirectory(Root+"/Reports");
            Source=JsonUtility.FromJson<Parameters>(File.ReadAllText(Root+"/SourceMetadata/unity_scene_parameters.json"));
            var data=AssetDatabase.LoadAssetAtPath<ZH01RenderData>(Root+"/Generated/ZH01_RenderData.asset");
            if(!data)throw new Exception("Calibrated environment data missing.");
            ZH01CornerClearanceRepair.Apply();
            ZH01CornerClearanceRepair.ApplyExactSourceTriangles();
            bool exactLinks=ZH01ExactLightLinks.Available&&data.revision.Contains("source_light_linked");
            foreach(var material in data.batches.Select(b=>b.material).Distinct()){if(!ZH01MaterialRecipes.Apply(material,material.name))throw new Exception("Active scene material lacks a source recipe: "+material.name);EditorUtility.SetDirty(material);}
            var layers=exactLinks?Enumerable.Range(8,22).ToArray():Enumerable.Range(24,7).Where(i=>string.IsNullOrEmpty(LayerMask.LayerToName(i))).Take(5).ToArray();
            if(layers.Length<5)throw new Exception("Five unused chapter render-layer bits are required; global layer names were not changed.");
            int architecture=layers[0],roof=layers[1],floor=layers[2],landscape=layers[3],water=exactLinks?29:layers[4];
            Bounds floorBounds=new Bounds();bool floorFound=false;
            foreach(var batch in data.batches)
            {
                string n=batch.material.name.ToLowerInvariant();if(!exactLinks)batch.layer=n=="canal water"?water:Roof(n)?roof:Floor(n)?floor:Landscape(n)?landscape:architecture;
                if(Floor(n)&&batch.bounds.size.x<280&&batch.bounds.size.z<650&&Mathf.Abs(batch.bounds.center.x)<145&&batch.bounds.center.z>-110&&batch.bounds.center.z<515)
                {if(!floorFound){floorBounds=batch.bounds;floorFound=true;}else floorBounds.Encapsulate(batch.bounds);}
            }
            EditorUtility.SetDirty(data);
            var lut=ZH01BlenderColorAssets.BuildAndCheck();
            var effect=MaterialAsset("ZH01_ActualBlenderAgX","Hidden/ZH01/ActualBlenderAgX");
            var worldSky=MaterialAsset("ZH01_WorldSky","SoundSmuggler/ZH01/BlenderEnvironmentSky");var cameraSky=MaterialAsset("ZH01_CameraSky","SoundSmuggler/ZH01/BlenderEnvironmentSky");var reflectionSky=MaterialAsset("ZH01_ReflectionSky","SoundSmuggler/ZH01/BlenderEnvironmentSky");
            var rotation=Matrix4x4.identity;for(int r=0;r<3;r++)for(int c=0;c<3;c++)rotation[r,c]=Source.skyRotation[r*3+c];
            string skyPath=Root+"/Textures/"+Source.skyFile;var skyImporter=AssetImporter.GetAtPath(skyPath) as TextureImporter;
            if(skyImporter)
            {
                var settings=skyImporter.GetPlatformTextureSettings("Standalone");
                if(skyImporter.sRGBTexture||!settings.overridden||settings.format!=TextureImporterFormat.RGBAHalf)
                {skyImporter.sRGBTexture=false;skyImporter.maxTextureSize=4096;skyImporter.textureCompression=TextureImporterCompression.Uncompressed;settings.name="Standalone";settings.overridden=true;settings.maxTextureSize=4096;settings.format=TextureImporterFormat.RGBAHalf;skyImporter.SetPlatformTextureSettings(settings);skyImporter.SaveAndReimport();}
            }
            var skyTex=ZH01SourceSkyAssets.Build();
            foreach(var sky in new[]{worldSky,cameraSky,reflectionSky}){sky.SetTexture("_MainTex",skyTex);sky.SetFloat("_SourceHDRGammaEncoded",0);sky.SetFloat("_NativeSkyGammaOutput",sky==worldSky?1:0);for(int r=0;r<3;r++)sky.SetVector("_RotationRow"+r,rotation.GetRow(r));EditorUtility.SetDirty(sky);}
            worldSky.SetFloat("_Strength",Source.worldStrength);reflectionSky.SetFloat("_Strength",Source.worldStrength);cameraSky.SetFloat("_Strength",Source.cameraSkyStrength);
            var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
            string prefabPath=Root+"/Prefabs/ZH01_Environment.prefab";var prefab=AssetDatabase.LoadAssetAtPath<GameObject>(prefabPath);
            Environment=(GameObject)PrefabUtility.InstantiatePrefab(prefab);PrefabUtility.UnpackPrefabInstance(Environment,PrefabUnpackMode.Completely,InteractionMode.AutomatedAction);
            var visuals=Environment.GetComponent<ZH01EnvironmentVisuals>();if(!visuals)visuals=Environment.AddComponent<ZH01EnvironmentVisuals>();
            visuals.blenderTransferLut=lut;visuals.transferMaterial=effect;visuals.worldSky=worldSky;visuals.cameraSky=cameraSky;visuals.reflectionSky=reflectionSky;visuals.shaderVariants=Variants();
            visuals.atmosphere=ZH01AtmosphereAssets.Build();
            visuals.linkedLightData=exactLinks?ZH01LinkedLightAssets.Create():null;
            visuals.materialGraphData=ZH01SourceColorPrograms.CreateRuntimeData(data.batches.Select(b=>b.material).Distinct());
            Environment.GetComponent<ZH01InstancedEnvironment>().materialGraphData=visuals.materialGraphData;
            visuals.deferredLightingShader=Shader.Find("Hidden/ZH01/LinearDeferredLighting");visuals.waterLayer=water;
            visuals.deferredReflectionsShader=Shader.Find("Hidden/ZH01/LinearDeferredReflections");
            var waterBatches=data.batches.Where(b=>b.material.name=="canal water").ToArray();
            if(waterBatches.Length>0){visuals.waterBounds=waterBatches[0].bounds;foreach(var b in waterBatches)visuals.waterBounds.Encapsulate(b.bounds);visuals.waterHeight=waterBatches.OrderByDescending(b=>b.bounds.size.x*b.bounds.size.z).First().bounds.center.y;Debug.Log("ZH01_WATER_REFLECTION_PLANE actualY="+visuals.waterHeight+" bounds="+visuals.waterBounds);}
            var previousRig=Environment.transform.Find("ZH01_SourceLightingRig");if(previousRig)UnityEngine.Object.DestroyImmediate(previousRig.gameObject);
            var rig=new GameObject("ZH01_SourceLightingRig").transform;rig.SetParent(Environment.transform,false);
            int all=exactLinks?~0:(1<<architecture)|(1<<roof)|(1<<floor)|(1<<landscape)|(1<<water)|1;
            foreach(var source in Source.lights)
            {
                var go=new GameObject(source.name);go.transform.SetParent(rig,false);go.transform.position=V(source.position);var direction=V(source.forward);go.transform.rotation=Quaternion.LookRotation(direction,Mathf.Abs(Vector3.Dot(direction.normalized,Vector3.up))>.99f?Vector3.forward:Vector3.up);
                var light=go.AddComponent<Light>();light.color=C(source.color);light.cullingMask=all;
                if(source.type=="SUN")
                {light.type=LightType.Directional;light.intensity=source.energy/Mathf.PI;light.shadows=LightShadows.Soft;light.shadowResolution=LightShadowResolution.VeryHigh;light.shadowBias=.025f;light.shadowNormalBias=.15f;RenderSettings.sun=light;}
                else if(source.type=="POINT")
                {light.type=LightType.Point;light.intensity=source.energy/150;light.range=14;light.shadows=LightShadows.None;}
                else
                {
                    light.type=LightType.Spot;light.spotAngle=170;light.intensity=source.energy/(Mathf.Max(source.size,4)*Mathf.Max(source.size,4)*30);light.range=Mathf.Clamp(source.size*10,70,700);light.shadows=LightShadows.None;
                    if(exactLinks)
                    {
                        var measured=ZH01ExactLightLinks.Source(source.name);go.transform.rotation=Quaternion.LookRotation(direction,V(measured.up));
                        float width=measured.size,height=measured.shape=="RECTANGLE"?measured.size_y:measured.size;int id=measured.index;
                        light.intensity=source.energy/(Mathf.PI*Mathf.PI);light.range=Mathf.Max(width,height)*20;light.cookie=ZH01LinkedLightAssets.Cookie(id);
                        light.shadows=LightShadows.Soft;light.shadowResolution=LightShadowResolution.High;light.shadowBias=.015f;light.shadowNormalBias=.05f;light.shadowNearPlane=.1f;
                        var linked=visuals.linkedLightData;var position=go.transform.position;var forward=direction.normalized;var right=V(measured.right).normalized;var up=V(measured.up).normalized;
                        linked.areaPositionRadius[id]=new Vector4(position.x,position.y,position.z,Mathf.Sqrt(width*height/Mathf.PI));linked.areaForward[id]=new Vector4(forward.x,forward.y,forward.z,measured.shape=="DISK"?1:0);linked.areaRightSize[id]=new Vector4(right.x,right.y,right.z,width);linked.areaUpSize[id]=new Vector4(up.x,up.y,up.z,height);EditorUtility.SetDirty(linked);
                    }
                    else if(!string.IsNullOrEmpty(source.receiverCollection))
                    {string n=source.receiverCollection.ToLowerInvariant();bool ground=(n.Contains("rain")||n.Contains("reflection"))&&!n.Contains("porch")&&!n.Contains("gate");light.cullingMask=1<<(ground?floor:architecture);}
                }
            }
            var bindings=Environment.GetComponent<SoundSmuggler.ZH01EnvironmentBindings>();
            foreach(var t in new[]{bindings.spawn,bindings.extraction,bindings.mainSource,bindings.optionalRhythm,bindings.optionalAccompaniment,bindings.clueEntry,bindings.clueHome,bindings.workshopNote,bindings.instrument})
            {if(!floorFound){floorBounds=new Bounds(t.position,Vector3.one);floorFound=true;}else floorBounds.Encapsulate(t.position);}
            float aspect=.5f,halfHeight=Mathf.Max(floorBounds.size.z/2+16,floorBounds.size.x/(2*aspect)+16);
            bindings.mapBounds=new Bounds(new Vector3(floorBounds.center.x,15,floorBounds.center.z),new Vector3(halfHeight*2*aspect,60,halfHeight*2));bindings.coordinatesVerified=false;
            ZH01PostProcessingSetup.Apply(Environment);
            visuals.skyVisibility=ZH01SkyVisibilityBake.Bake(Environment);
            visuals.staticShadows=ZH01StaticShadowBake.Bake(Environment,Source);
            Environment.GetComponent<ZH01InstancedEnvironment>().renderOffscreenShadowCasters=!(visuals.staticShadows&&visuals.staticShadows.complete);
            PrefabUtility.SaveAsPrefabAsset(Environment,prefabPath);UnityEngine.Object.DestroyImmediate(Environment);Environment=(GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(prefabPath));
            RenderSettings.skybox=worldSky;RenderSettings.ambientMode=AmbientMode.Skybox;RenderSettings.ambientIntensity=1;RenderSettings.reflectionIntensity=1;RenderSettings.defaultReflectionMode=DefaultReflectionMode.Skybox;RenderSettings.defaultReflectionResolution=256;RenderSettings.fog=false;DynamicGI.UpdateEnvironment();
            EditorSceneManager.SaveScene(scene,Root+"/Scenes/ZH01_Environment.unity");
            visuals=Environment.GetComponent<ZH01EnvironmentVisuals>();var cameraRoot=new GameObject("ZH01_ReviewCameras").transform;ReviewCameras=new Camera[Source.cameras.Length];
            for(int i=0;i<Source.cameras.Length;i++)
            {
                var source=Source.cameras[i];var go=new GameObject(source.name);go.transform.SetParent(cameraRoot,false);go.transform.position=V(source.position);go.transform.rotation=Quaternion.LookRotation(V(source.forward),V(source.up));
                var cam=go.AddComponent<Camera>();cam.aspect=source.aspect;cam.fieldOfView=source.verticalFov;cam.nearClipPlane=.1f;cam.farClipPlane=source.clipEnd>0?source.clipEnd:10000;cam.clearFlags=CameraClearFlags.Skybox;visuals.ConfigureCamera(cam);cam.enabled=i==0;if(i==0)go.tag="MainCamera";ReviewCameras[i]=cam;
            }
            var top=new GameObject("ZH01 calibrated orthographic map");top.transform.SetParent(cameraRoot,false);TopCamera=top.AddComponent<Camera>();
            var map=Environment.GetComponent<SoundSmuggler.ZH01EnvironmentBindings>().mapBounds;top.transform.position=new Vector3(map.center.x,800,map.center.z);top.transform.rotation=Quaternion.Euler(90,0,0);
            TopCamera.orthographic=true;TopCamera.orthographicSize=map.size.z/2;TopCamera.aspect=aspect;TopCamera.nearClipPlane=.1f;TopCamera.farClipPlane=1500;TopCamera.enabled=false;TopCamera.clearFlags=CameraClearFlags.SolidColor;TopCamera.backgroundColor=new Color(.08f,.08f,.07f);visuals.ConfigureCamera(TopCamera);
            Environment.GetComponent<ZH01InstancedEnvironment>().cullingCamera=ReviewCameras[0];
            EditorSceneManager.SaveScene(scene,Root+"/Scenes/ZH01_Environment_Review.unity");AssetDatabase.SaveAssets();
            File.WriteAllText(Root+"/Reports/VisualSetup.txt","Source lighting33 with measured positions/directions; area lights currently approximated by spot helpers and material-class masks, not exact Cycles. Bounded fog/water reflections require calibration. Render layers="+string.Join(",",layers)+". Global Graphics/Quality/TagManager/ColorSpace files unchanged. Map footprint is calibrated floor geometry plus framing margin; controller coordinates remain unverified.");
            Debug.Log("ZH01_VISUAL_REVIEW_SETUP_COMPLETE");
        }
    }
}
