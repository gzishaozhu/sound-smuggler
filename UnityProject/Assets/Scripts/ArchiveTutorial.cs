using UnityEngine;
using System;
using System.IO;
using System.Collections;
using System.Collections.Generic;
namespace SoundSmuggler
{
    // A separate safe input-training scene, not the legacy vertical slice.
    public sealed class ArchiveTutorial:MonoBehaviour
    {
        CharacterController player;
        Camera cameraView;
        AudioSource speaker;
        Material brass, wood, ivory;
        int step, band=1;
        int rhythm,intensity=2;
        public int SelectedBand=>band;
        public int SelectedRhythm=>rhythm;
        public int SelectedIntensity=>intensity;
        public void HudCommand(string action){Command(action=="interact",action=="select",action=="record",action=="rhythm",action=="strength");}
        public bool TryJump(){if(!player||ArchiveFrontEnd.Instance.Paused||!player.isGrounded||gravity>0)return false;gravity=5.8f;return true;}
        float pitch, gravity, distanceWalked;
        bool captured;
        bool testing;
        readonly Vector3 source=new Vector3(-2,1.1f,2), terminal=new Vector3(2,1.1f,2);
        public string Goal => new[]{"教学 01 / 走到录音桌","教学 02 / 捕获机械声","教学 03 / 选择第二轨","教学 04 / 回放声音","教学 05 / 调整节奏","教学 06 / 调整强度","教学 07 / 校准档案终端","教学完成"}[Mathf.Min(step,7)];
        public string Hint => new[]{"WASD 移动，鼠标观察；走到左侧亮灯的录音桌旁。","靠近左桌，按 E 捕获声音。","按 2 选择第二轨。","按 Q 回放：听辨断续的脉冲声音。","按 Z 把节奏切换为「脉冲」。","按 X 循环切换强度，选择「轻声」。","走到右桌，使用第二轨 / 脉冲 / 轻声，按 E 完成。","已掌握基础操作。"}[Mathf.Min(step,7)];
        void Start()
        {
            RenderSettings.fog=false;RenderSettings.ambientLight=new Color(.48f,.43f,.34f);
            ivory=Mat(new Color(.73f,.68f,.55f));wood=Mat(new Color(.22f,.14f,.085f));brass=Mat(new Color(.52f,.35f,.12f));
            Box("Workshop floor",new Vector3(0,-.15f,0),new Vector3(14,.3f,14),wood);
            Box("Rear acoustic wall",new Vector3(0,2.5f,6),new Vector3(14,5,.3f),ivory);
            Box("Left wall",new Vector3(-7,2.5f,0),new Vector3(.3f,5,14),ivory);
            Box("Right wall",new Vector3(7,2.5f,0),new Vector3(.3f,5,14),ivory);
            Box("Front wall",new Vector3(0,2.5f,-7),new Vector3(14,5,.3f),ivory);
            Box("Workshop ceiling",new Vector3(0,5.05f,0),new Vector3(14,.2f,14),ivory);
            Box("Acoustic wall lower trim",new Vector3(0,.22f,5.72f),new Vector3(14,.35f,.18f),wood);
            Box("Acoustic wall upper trim",new Vector3(0,4.72f,5.72f),new Vector3(14,.20f,.18f),wood);
            for(int i=0;i<20;i++)Box("Wall slat",new Vector3(-6.6f+i*.67f,2.5f,5.75f),new Vector3(.075f,4.7f,.12f),wood);
            foreach(Vector3 pos in new[]{source,terminal})
            {
                Box("Worktable",pos-new Vector3(0,.22f,0),new Vector3(2,.16f,1.25f),wood);
                foreach(float x in new[]{-.8f,.8f})foreach(float z in new[]{-.45f,.45f})Box("Table leg",pos+new Vector3(x,-.7f,z),new Vector3(.07f,.9f,.07f),brass);
                ArchiveProp.Place(pos==source?"Recorder":"Terminal",transform,new Vector3(pos.x,.97f,pos.z),Quaternion.identity,pos==source?.6f:.55f);
                var lamp=new GameObject("Desk light").AddComponent<Light>();lamp.type=LightType.Point;lamp.range=5;lamp.intensity=.7f;lamp.color=new Color(1,.87f,.67f);lamp.transform.position=pos+Vector3.up*1.5f;
            }
            var l=new GameObject("Workshop daylight").AddComponent<Light>();l.type=LightType.Directional;l.intensity=.9f;l.transform.rotation=Quaternion.Euler(50,-25,0);
            player=new GameObject("Tutorial player").AddComponent<CharacterController>();player.height=1.8f;player.radius=.3f;player.center=new Vector3(0,.9f,0);player.transform.position=new Vector3(0,.1f,-3);
            player.minMoveDistance=0;
            player.enabled=false;player.transform.position=new Vector3(0,.1f,-3);player.enabled=true;Physics.SyncTransforms();
            cameraView=new GameObject("Tutorial camera").AddComponent<Camera>();cameraView.tag="MainCamera";cameraView.transform.SetParent(player.transform,false);cameraView.transform.localPosition=Vector3.up*1.65f;cameraView.fieldOfView=70;
            cameraView.gameObject.AddComponent<AudioListener>();
            ArchiveProp.Place("Recorder",cameraView.transform,new Vector3(.23f,-.29f,.55f),Quaternion.Euler(8,-12,-5),.20f,true);
            cameraView.gameObject.AddComponent<ArchivePlayerView>();
            speaker=new GameObject("Practice sound").AddComponent<AudioSource>();speaker.transform.position=source;speaker.spatialBlend=.8f;speaker.volume=.3f;
            speaker.clip=new AcousticRecipe{band=2,rhythm=1,intensity=1}.Clip();
            gameObject.AddComponent<ArchiveWorkshop>();
            testing=Array.Exists(Environment.GetCommandLineArgs(),a=>a=="-archivetutorialtest");
            if(testing)StartCoroutine(Playtest());
        }
        Material Mat(Color c){var m=new Material(Resources.Load<Shader>("ChapterEnvironment"));m.color=c;return m;}
        void Box(string n,Vector3 p,Vector3 s,Material m){var g=GameObject.CreatePrimitive(PrimitiveType.Cube);g.name=n;g.transform.position=p;g.transform.localScale=s;g.GetComponent<Renderer>().sharedMaterial=m;g.transform.SetParent(transform);}
        void Update()
        {
            if(testing||!player||!ArchiveFrontEnd.Active||ArchiveFrontEnd.Instance.Paused)return;
            Vector2 look=ArchiveReferenceHud.PointerMode?ArchiveReferenceHud.LookInput:new Vector2(Input.GetAxis("Mouse X")*2,Input.GetAxis("Mouse Y")*2);ArchiveReferenceHud.LookInput=Vector2.zero;
            if(ArchiveFrontEnd.Active){var options=ArchiveFrontEnd.Instance.LiveOptions;look*=options.mouseSensitivity;if(options.invertY)look.y=-look.y;}
            player.transform.Rotate(0,look.x,0);pitch=Mathf.Clamp(pitch-look.y,-75,75);cameraView.transform.localRotation=Quaternion.Euler(pitch,0,0);
            var input=Vector2.ClampMagnitude(new Vector2(Input.GetAxisRaw("Horizontal"),Input.GetAxisRaw("Vertical"))+ArchiveReferenceHud.MoveInput,1);
            var move=player.transform.TransformDirection(new Vector3(input.x,0,input.y));if(Input.GetKeyDown(KeyCode.Space))TryJump();
            Move(move);
            Command(Input.GetKeyDown(KeyCode.E),Input.GetKeyDown(KeyCode.Alpha2),Input.GetKeyDown(KeyCode.Q),Input.GetKeyDown(KeyCode.Z),Input.GetKeyDown(KeyCode.X));
        }
        void Move(Vector3 direction)
        {
            if(ArchiveFrontEnd.Instance.Paused)return;
            gravity=player.isGrounded&&gravity<=0?-2:gravity-18*Time.deltaTime;var before=player.transform.position;var collision=player.Move((direction*3.6f+Vector3.up*gravity)*Time.deltaTime);if((collision&CollisionFlags.Above)!=0&&gravity>0)gravity=0;distanceWalked+=Vector3.Distance(before,player.transform.position);
        }
        void Command(bool interact=false,bool select=false,bool replay=false,bool cycleRhythm=false,bool cycleIntensity=false)
        {
            if(ArchiveFrontEnd.Instance.Paused)return;
            float near=Vector2.Distance(new Vector2(player.transform.position.x,player.transform.position.z),new Vector2(source.x,source.z));
            if(step==0&&distanceWalked>2&&near<2.2f)step=1;
            if(step==1&&near<2.2f&&interact){captured=true;step=2;speaker.Play();}
            if(select){band=2;if(step==2)step=3;}
            if(step==3&&captured&&replay){speaker.Play();step=4;}
            if(cycleRhythm)rhythm=(rhythm+1)%3;
            if(cycleIntensity)intensity=intensity%3+1;
            if(step==4&&rhythm==1)step=5;
            if(step==5&&intensity==1)step=6;
            if(step==6&&band==2&&rhythm==1&&intensity==1&&Vector3.Distance(player.transform.position,terminal)<2.5f&&interact)
            {step=7;ArchiveFrontEnd.Instance.Result("练习完成：移动、捕获、选轨、试听、节奏、强度与校准。\n可回到大厅，从第一章开始探索。",4);}
        }
        IEnumerator Walk(Vector3 target)
        {
            float elapsed=0;
            while(elapsed<12)
            {
                var delta=target-player.transform.position;delta.y=0;if(delta.magnitude<.2f)yield break;
                Move(delta.normalized*Mathf.Min(1,delta.magnitude/Mathf.Max(.001f,3.6f*Time.deltaTime)));Command();elapsed+=Time.deltaTime;yield return null;
            }
        }
        IEnumerator Playtest()
        {
            var report=new List<string>();bool ok=true;
            Action<bool,string> check=(pass,name)=>{report.Add((pass?"PASS ":"FAIL ")+name);ok&=pass;};
            for(int frame=0;frame<8;frame++)yield return null;
            check(GetComponent<ArchiveWorkshop>().Ready,"Blender workshop loaded and primitive visuals replaced");
            Command(interact:true,replay:true);check(step==0&&!captured,"Remote interaction cannot skip introduction");
            yield return Walk(new Vector3(-2,0,.4f));check(step==1,"Real controller traversal reaches recording desk");
            ArchiveFrontEnd.Instance.Pause(true);var before=player.transform.position;Move(Vector3.forward);Command(interact:true);
            check(player.transform.position==before&&step==1,"Pause blocks movement and interaction");ArchiveFrontEnd.Instance.Pause(false);
            Command(interact:true);check(step==2&&captured,"Capture sample");
            Command(replay:true);check(step==2,"Replay cannot skip track selection");
            Command(select:true);check(step==3,"Select second track");
            Command(replay:true);check(step==4&&speaker.isPlaying,"Sample playback");
            Command(cycleRhythm:true);check(step==5,"Pulse rhythm");
            Command(cycleIntensity:true);check(step==5&&intensity==3,"Wrong intensity rejected");
            Command(cycleIntensity:true);check(step==6&&intensity==1,"Soft intensity accepted");
            Command(interact:true);check(step==6,"Remote terminal rejected");
            yield return Walk(new Vector3(2,0,.4f));
            check(Vector3.Distance(player.transform.position,terminal)<2.5f,"Terminal reached position="+player.transform.position);
            Command(cycleRhythm:true);Command(interact:true);check(step==6,"Wrong terminal rhythm rejected");
            Command(cycleRhythm:true);Command(cycleRhythm:true);Command(interact:true);
            check(step==7&&ArchiveFrontEnd.Instance.Paused&&ArchiveFrontEnd.Instance.Page=="result","Tutorial completes into paused results step="+step+" page="+ArchiveFrontEnd.Instance.Page);
            report.Add("RESULT="+(ok?"PASS":"FAIL"));report.Add("CharacterController and shared command handlers; not OS keyboard automation.");
            string folder=Path.Combine(Application.dataPath,"..","ArchiveValidation");Directory.CreateDirectory(folder);File.WriteAllLines(Path.Combine(folder,"TutorialReport.txt"),report);
            Debug.Log("TUTORIAL_PLAYTEST "+(ok?"PASS":"FAIL"));yield return new WaitForSecondsRealtime(1);Application.Quit(ok?0:2);
        }
        void OnDestroy(){if(ivory)Destroy(ivory);if(wood)Destroy(wood);if(brass)Destroy(brass);if(speaker&&speaker.clip)Destroy(speaker.clip);}
    }
}
