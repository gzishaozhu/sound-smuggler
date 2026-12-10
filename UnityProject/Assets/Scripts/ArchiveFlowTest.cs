using System;
using System.IO;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.SceneManagement;
namespace SoundSmuggler
{
    public sealed class ArchiveFlowTest:MonoBehaviour
    {
        readonly List<string> report=new List<string>();
        string folder;
        bool failed;
        void Awake(){Application.logMessageReceived+=Log;}
        void OnDestroy(){Application.logMessageReceived-=Log;}
        void Log(string condition,string stack,LogType type){if(type==LogType.Exception||type==LogType.Error)Check(false,"Runtime error: "+condition);}
        void Check(bool ok,string message){report.Add((ok?"PASS ":"FAIL ")+message);if(!ok)failed=true;}
        void Click(string name)
        {
            foreach(var b in FindObjectsOfType<Button>())if(b.name==name&&b.interactable){b.onClick.Invoke();return;}
            Check(false,"Button not found: "+name);
        }
        IEnumerator Capture(string name)
        {
            yield return null;
            // Hidden windows may have a black swapchain. Render the real scene and UI explicitly.
            Camera camera=Camera.main;bool temporary=camera==null;
            if(temporary){camera=new GameObject("Validation render camera").AddComponent<Camera>();camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=Color.black;}
            var overlays=new List<Canvas>();
            foreach(var canvas in FindObjectsOfType<Canvas>())if(canvas.enabled&&canvas.renderMode==RenderMode.ScreenSpaceOverlay)
            {overlays.Add(canvas);canvas.renderMode=RenderMode.ScreenSpaceCamera;canvas.worldCamera=camera;canvas.planeDistance=.5f;}
            var previous=camera.targetTexture;var active=RenderTexture.active;float aspect=camera.aspect;
            bool submission=Array.Exists(Environment.GetCommandLineArgs(),a=>a=="-submissioncapture");
            int width=submission?1920:Screen.width,height=submission?1080:Screen.height;
            var target=new RenderTexture(width,height,24);target.Create();camera.targetTexture=target;camera.aspect=(float)width/height;
            Canvas.ForceUpdateCanvases();camera.Render();RenderTexture.active=target;
            var pixels=new Texture2D(width,height,TextureFormat.RGB24,false);pixels.ReadPixels(new Rect(0,0,width,height),0,0);pixels.Apply();
            File.WriteAllBytes(Path.Combine(folder,name+".png"),pixels.EncodeToPNG());
            int visible=0;var colors=pixels.GetPixels32();for(int i=0;i<colors.Length;i+=97)if(colors[i].r+colors[i].g+colors[i].b>25)visible++;
            Check(visible>colors.Length/97/20,"nonblank rendered screenshot "+name);
            camera.targetTexture=previous;camera.aspect=aspect;RenderTexture.active=active;
            foreach(var canvas in overlays){canvas.renderMode=RenderMode.ScreenSpaceOverlay;canvas.worldCamera=null;}
            target.Release();Destroy(target);Destroy(pixels);if(temporary)Destroy(camera.gameObject);
            Canvas.ForceUpdateCanvases();yield return null;
        }
        IEnumerator Start()
        {
            folder=Path.Combine(Application.dataPath,"..","ArchiveValidation");Directory.CreateDirectory(folder);
            yield return null;
            var ui=ArchiveFrontEnd.Instance;
            Check(SceneManager.GetActiveScene().name=="ArchiveMenu","default scene is ArchiveMenu");
            Check(!FindObjectOfType<SoundSmugglerBootstrap>(),"no legacy graybox bootstrap");
            Check(ui.Page=="profile","profile first");
            yield return Capture("01_profile");
            Click("访客试玩");yield return null;Check(ui.Page=="lobby","guest to lobby");yield return Capture("02_lobby");
            Click("章节选择");yield return null;Check(ui.Page=="chapters","chapter select");yield return Capture("03_chapters");
            Click("选择时代 现代");yield return null;Click("查看章节");yield return null;Check(ui.Page=="worldchapters","modern world chapter page");
            for(int n=1;n<=3;n++)
            {
                var book=GameObject.Find("查看章节 "+(n-1));var results=new List<UnityEngine.EventSystems.RaycastResult>();
                var pointer=new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current);
                pointer.position=RectTransformUtility.WorldToScreenPoint(null,book.GetComponent<RectTransform>().TransformPoint(book.GetComponent<RectTransform>().rect.center));
                UnityEngine.EventSystems.EventSystem.current.RaycastAll(pointer,results);
                Check(results.Count>0&&results[0].gameObject.GetComponentInParent<Button>()==book.GetComponent<Button>(),"Book centre receives chapter click "+n);
            }
            Click("返回时代");yield return null;Click("返回大厅");yield return null;Click("设置");yield return null;Check(ui.Page=="settings","settings");yield return Capture("04_settings");
            Click("保存并返回");yield return null;Click("退出游戏");yield return null;Check(ui.Page=="quit","quit confirmation");yield return Capture("05_quit");Click("取消");yield return null;
            Click("教学试玩");yield return new WaitForSecondsRealtime(3);
            Check(FindObjectOfType<ArchiveTutorial>()!=null,"separate tutorial loaded");
            Check(GameObject.Find("Tutorial player")&&Camera.main,"tutorial initialized camera and controller");
            Check(ui.Page=="hud","tutorial HUD");
            yield return Capture("06_tutorial");
            Click("Esc  暂停");yield return null;Check(ui.Paused&&Time.timeScale==0,"pause freezes world");yield return Capture("07_pause");
            Click("继续游戏");yield return null;Check(!ui.Paused&&Time.timeScale==1,"resume");
            Click("Esc  暂停");yield return null;Click("保存并返回大厅");yield return new WaitForSecondsRealtime(1);
            foreach(var scene in new[]{"SilentTenement","BroadcastSpine","UnheardMuseum"})
            {
                ui.Show("worlds");yield return null;Click("选择时代 现代");yield return null;Click("查看章节");yield return null;
                Click("查看章节 "+(scene=="SilentTenement"?0:scene=="BroadcastSpine"?1:2));yield return null;Click("进入章节");yield return new WaitForSecondsRealtime(5);
                var ch=FindObjectOfType<ChapterExpedition>();
                Check(ch!=null&&GameObject.Find("ChapterPlayer")!=null,scene+" geometry and player loaded");
                if(!ch||!GameObject.Find("ChapterPlayer")){File.WriteAllLines(Path.Combine(folder,"FlowReport.txt"),report);Application.Quit(2);yield break;}
                Check(FindObjectsOfType<ArchiveProp>().Length==(scene=="SilentTenement"?4:1),scene+" authored props instantiated");
                Vector3 expected=scene=="SilentTenement"?new Vector3(-14,0,0):scene=="BroadcastSpine"?new Vector3(-22,0,-18):new Vector3(0,0,-16);
                Vector3 position=GameObject.Find("ChapterPlayer").transform.position;
                Check(Vector2.Distance(new Vector2(position.x,position.z),new Vector2(expected.x,expected.z))<.6f,scene+" stable spawn "+position);
                Check(!FindObjectOfType<SoundSmugglerBootstrap>(),scene+" no legacy bootstrap");
                var old=GameObject.Find("Chapter Canvas");Check(old&&!old.GetComponent<Canvas>().enabled,"only unified HUD");
                yield return Capture(scene);
                Check(ch.Survival&&ch.Survival.HasEnemy,"Regulator present "+scene);
                Check(ch.SupportingActors&&ch.SupportingActors.Ready,"Blender hound and calibrator loaded "+scene);
                var playerView=Camera.main.GetComponent<ArchivePlayerView>();Check(playerView&&playerView.HasModel,"Blender player model instantiated "+scene);
                if(playerView){Check(playerView.HasPbrModel,"Tripo textured model selected "+scene);foreach(string clip in new[]{"Idle","Walk","Jump","Interact","Pulse","Hurt","Cloak"})Check(playerView.HasClip(clip),"Player clip "+clip+" "+scene);}
                if(playerView){playerView.Toggle();yield return null;Check(playerView.ThirdPerson,"Third person enabled "+scene);yield return Capture(scene+"_thirdperson");playerView.Toggle();yield return null;Check(!playerView.ThirdPerson,"First person restored "+scene);}
                Check(FindObjectOfType<ArchiveReferenceHud>()!=null,"Reference HUD installed "+scene);
                Check(!GameObject.Find("Movement")&&!GameObject.Find("Actions"),"Desktop HUD has no touch joystick or action cluster "+scene);
                Check(!ArchiveReferenceHud.PointerMode&&Cursor.lockState==CursorLockMode.Locked,"Desktop mouse look is default "+scene);
                ArchiveReferenceHud.SetPointerMode(true);Check(Cursor.visible&&Cursor.lockState==CursorLockMode.None,"Desktop pointer can be released "+scene);ArchiveReferenceHud.SetPointerMode(false);
                Click("M 地图");yield return null;Check(ui.Page=="map"&&ui.Paused,"Map pauses and opens "+scene);yield return Capture(scene+"_map");Click("返回游戏");yield return null;
                Click("I 背包");yield return null;Check(ui.Page=="inventory"&&ui.Paused,"Inventory pauses and opens "+scene);yield return Capture(scene+"_inventory");Click("返回游戏");yield return null;
                if(scene=="SilentTenement")
                {
                    var camera=Camera.main;Vector3 savedPosition=camera.transform.position;Quaternion savedRotation=camera.transform.rotation;
                    int savedMask=camera.cullingMask;var actor=GameObject.Find("巡听者监管者");var actorParts=actor.GetComponentsInChildren<Transform>();var oldLayers=new int[actorParts.Length];for(int i=0;i<actorParts.Length;i++){oldLayers[i]=actorParts[i].gameObject.layer;actorParts[i].gameObject.layer=30;}camera.cullingMask=1<<30;
                    var held=camera.GetComponentInChildren<ArchiveProp>();if(held)held.gameObject.SetActive(false);
                    camera.transform.position=ch.Survival.EnemyPosition+new Vector3(-2.1f,1.6f,-3.2f);camera.transform.LookAt(ch.Survival.EnemyPosition+Vector3.up);
                    yield return Capture("Listener_in_engine");camera.cullingMask=savedMask;for(int i=0;i<actorParts.Length;i++)actorParts[i].gameObject.layer=oldLayers[i];camera.transform.position=savedPosition;camera.transform.rotation=savedRotation;if(held)held.gameObject.SetActive(true);
                }
                Click("Esc  暂停");yield return null;Click("保存并返回大厅");yield return new WaitForSecondsRealtime(1);
            }
            foreach(var size in new[]{new Vector2Int(1280,720),new Vector2Int(1600,1000),new Vector2Int(1920,1080)})
            {
                Screen.SetResolution(size.x,size.y,false);yield return new WaitForSecondsRealtime(1);
                yield return Capture("layout_"+size.x+"x"+size.y);
                var corners=new Vector3[4];
                foreach(var b in FindObjectsOfType<Button>())
                {
                    b.GetComponent<RectTransform>().GetWorldCorners(corners);
                    Check(corners[0].x>=-1&&corners[0].y>=-1&&corners[2].x<=Screen.width+1&&corners[2].y<=Screen.height+1,"button within viewport "+b.name+" "+Screen.width+"x"+Screen.height);
                }
            }
            report.Add("LIMIT: invokes real Button callbacks, not OS mouse clicks. Does not validate all gameplay branches or tutorial completion inputs.");
            report.Add("RESULT="+(failed?"FAIL":"PASS"));File.WriteAllLines(Path.Combine(folder,"FlowReport.txt"),report);
            Debug.Log("ARCHIVE_FLOW "+(failed?"FAIL":"PASS"));Application.Quit(failed?2:0);
        }
    }
}
