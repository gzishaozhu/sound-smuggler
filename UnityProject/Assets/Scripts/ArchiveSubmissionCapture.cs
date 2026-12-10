using System;
using System.IO;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
namespace SoundSmuggler
{
    // Opt-in media capture only; never enabled in ordinary play.
    public sealed class ArchiveSubmissionCapture:MonoBehaviour
    {
        int frame; string folder; float next;
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Install(){if(Array.Exists(Environment.GetCommandLineArgs(),a=>a=="-submissioncapture")&&!FindObjectOfType<ArchiveSubmissionCapture>()){var go=new GameObject("Submission capture");DontDestroyOnLoad(go);go.AddComponent<ArchiveSubmissionCapture>();}}
        void Start(){folder=Path.Combine(Application.dataPath,"..","SubmissionFrames");Directory.CreateDirectory(folder);}
        void LateUpdate()
        {
            if(Time.realtimeSinceStartup<next||frame>=720)return;next=Time.realtimeSinceStartup+.125f;
            var camera=Camera.main;bool temporary=!camera;
            if(temporary){camera=new GameObject("Submission media camera").AddComponent<Camera>();camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=Color.black;}
            var overlays=new List<Canvas>();
            foreach(var c in FindObjectsOfType<Canvas>())if(c.enabled&&c.renderMode==RenderMode.ScreenSpaceOverlay){overlays.Add(c);c.renderMode=RenderMode.ScreenSpaceCamera;c.worldCamera=camera;c.planeDistance=.5f;}
            var old=camera.targetTexture;var active=RenderTexture.active;float aspect=camera.aspect;
            var rt=RenderTexture.GetTemporary(1920,1080,24);camera.targetTexture=rt;camera.aspect=16f/9;Canvas.ForceUpdateCanvases();camera.Render();RenderTexture.active=rt;
            var tex=new Texture2D(1920,1080,TextureFormat.RGB24,false);tex.ReadPixels(new Rect(0,0,1920,1080),0,0);tex.Apply();
            File.WriteAllBytes(Path.Combine(folder,(frame++).ToString("D5")+".jpg"),tex.EncodeToJPG(90));
            camera.targetTexture=old;camera.aspect=aspect;RenderTexture.active=active;
            foreach(var c in overlays){c.renderMode=RenderMode.ScreenSpaceOverlay;c.worldCamera=null;}
            Destroy(tex);RenderTexture.ReleaseTemporary(rt);if(temporary)Destroy(camera.gameObject);
        }
    }
}
