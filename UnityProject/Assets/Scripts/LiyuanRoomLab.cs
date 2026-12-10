using System;
using System.Linq;
using System.Collections;
using System.IO;
using UnityEngine;
using UnityEngine.UI;
namespace SoundSmuggler {
 public sealed partial class LiyuanRoomLab:MonoBehaviour {
  GameObject model;CharacterController player;Camera eye;Text status,help;
  [Serializable] class PlanItem { public string id,name; public float x,y,w,d,z; }
  [Serializable] class Plan { public PlanItem[] buildings,ramps; public PlanItem pool,bridge,stairs; }
  GameObject mapPanel;RectTransform mapDot;Plan plan;
  AudioSource soundSource,replay;AudioClip practiceClip;
  readonly System.Collections.Generic.HashSet<string> examined=new System.Collections.Generic.HashSet<string>();
  Vector3 origin,east,north;float pitch,fall,record,flashUntil;int phase;bool clue,note,location,done,paused,checking;string flash="";
  [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
  static void Boot(){if(Environment.GetCommandLineArgs().Contains("-liyuanlab")&&!FindObjectOfType<LiyuanRoomLab>())new GameObject("礼院开发验证").AddComponent<LiyuanRoomLab>();}
  System.Collections.Generic.Dictionary<string,Transform> markerCache;
  Transform Marker(string id){if(markerCache==null){markerCache=new System.Collections.Generic.Dictionary<string,Transform>();foreach(var t in model.GetComponentsInChildren<Transform>())if(t.name.StartsWith("MARKER_"))markerCache[t.name.Substring(7)]=t;}return markerCache[id];}
  Vector3 W(float x,float y,float z=0){return origin+east*x+north*y+Vector3.up*z;}
  IEnumerator Start(){
   yield return null;
   if(ArchiveFrontEnd.Instance)ArchiveFrontEnd.Instance.gameObject.SetActive(false);
   expanded=ExpandedRequested||Environment.GetCommandLineArgs().Contains("-liyuanexpanded");
   model=Instantiate(Resources.Load<GameObject>(expanded?"LiyuanPlayable/Liyuan":"LiyuanLab/Liyuan"));model.name=expanded?"礼院探索版 V10":"礼院施工模型 非完成美术";
   model.transform.localScale*=10/Vector3.Distance(Marker("MAP_ORIGIN").position,Marker("MAP_EAST").position);
   origin=Marker("MAP_ORIGIN").position;east=(Marker("MAP_EAST").position-origin)/10;north=(Marker("MAP_NORTH").position-origin)/10;
   foreach(var mf in model.GetComponentsInChildren<MeshFilter>()){
    if(mf.name.Contains("VEG")||mf.name.Contains("_roof")||mf.name.Contains("_ridge")||mf.name.StartsWith("POOL__")||(expanded&&NonSolid(mf.name)))continue;
    mf.gameObject.AddComponent<MeshCollider>().sharedMesh=mf.sharedMesh;
   }
   RenderSettings.ambientLight=new Color(.55f,.57f,.50f);RenderSettings.fog=false;
   if(expanded)foreach(var oldLight in FindObjectsOfType<Light>())oldLight.enabled=false;
   var sun=new GameObject("Morning sun").AddComponent<Light>();sun.type=LightType.Directional;sun.intensity=1.3f;sun.transform.rotation=Quaternion.Euler(45,-35,0);sun.shadows=LightShadows.Soft;
   player=new GameObject("Lab player").AddComponent<CharacterController>();player.gameObject.layer=2;player.height=1.8f;player.radius=.3f;player.center=Vector3.up*.9f;player.stepOffset=.3f;
   player.enabled=false;player.transform.position=W(0,-49,.1f);player.enabled=true;player.transform.rotation=Quaternion.LookRotation(north);
   eye=new GameObject("Lab camera").AddComponent<Camera>();eye.transform.SetParent(player.transform,false);eye.transform.localPosition=Vector3.up*1.65f;eye.nearClipPlane=.08f;eye.farClipPlane=220;eye.tag="MainCamera";eye.gameObject.AddComponent<AudioListener>();
   ArchiveProp.Place("Recorder",eye.transform,new Vector3(.23f,-.27f,.55f),Quaternion.Euler(8,-12,-5),.2f,true);
   if(expanded)eye.gameObject.AddComponent<ArchivePlayerView>().PreferBlender=true;
   var canvas=new GameObject("Lab status",typeof(Canvas),typeof(CanvasScaler));canvas.GetComponent<Canvas>().renderMode=RenderMode.ScreenSpaceOverlay;var scaler=canvas.GetComponent<CanvasScaler>();scaler.uiScaleMode=CanvasScaler.ScaleMode.ScaleWithScreenSize;scaler.referenceResolution=new Vector2(1600,900);canvas.transform.SetParent(transform);
   status=Label(canvas.transform,new Vector2(35,-28),new Vector2(1250,125),24);
   help=Label(canvas.transform,new Vector2(35,-770),new Vector2(1480,115),20);
   plan=JsonUtility.FromJson<Plan>(Resources.Load<TextAsset>(expanded?"LiyuanPlayable/Layout":"LiyuanLab/Layout").text);BuildMap(canvas.transform);
   practiceClip=MakePracticeClip();soundSource=Marker("RECORDING").gameObject.AddComponent<AudioSource>();soundSource.clip=practiceClip;soundSource.spatialBlend=1;soundSource.minDistance=1;soundSource.maxDistance=9;soundSource.rolloffMode=AudioRolloffMode.Linear;soundSource.loop=true;soundSource.volume=.55f;
   replay=eye.gameObject.AddComponent<AudioSource>();replay.clip=practiceClip;replay.volume=.55f;
   if(expanded){SetupHud(canvas.transform);SetupExpanded();SetupChapterOne(canvas.transform);}
   Cursor.lockState=CursorLockMode.Locked;Cursor.visible=false;
   if(Environment.GetCommandLineArgs().Contains("-liyuancheck"))StartCoroutine(CheckRooms());
  }
  Text Label(Transform p,Vector2 position,Vector2 size,int fs){var go=new GameObject("Text",typeof(RectTransform));go.transform.SetParent(p,false);var rt=go.GetComponent<RectTransform>();rt.anchorMin=rt.anchorMax=rt.pivot=new Vector2(0,1);rt.anchoredPosition=position;rt.sizeDelta=size;var t=go.AddComponent<Text>();t.font=Font.CreateDynamicFontFromOSFont("Microsoft YaHei",fs);t.fontSize=fs;t.color=new Color(.95f,.92f,.80f);var shadow=go.AddComponent<Shadow>();shadow.effectColor=Color.black;t.raycastTarget=false;return t;}
  RectTransform MapRect(Transform parent,string name,float x,float y,float w,float h,Color color){var rt=new GameObject(name,typeof(RectTransform),typeof(Image)).GetComponent<RectTransform>();rt.SetParent(parent,false);rt.anchorMin=rt.anchorMax=rt.pivot=new Vector2(0,1);rt.anchoredPosition=new Vector2(x,-y);rt.sizeDelta=new Vector2(w,h);rt.GetComponent<Image>().color=color;rt.GetComponent<Image>().raycastTarget=false;return rt;}
  void BuildMap(Transform canvas){
   if(expanded){BuildExpandedMap(canvas);return;}
   var root=MapRect(canvas,"施工同源地图",360,60,880,780,new Color(.13f,.20f,.16f,.97f));mapPanel=root.gameObject;
   Label(root,new Vector2(24,-18),new Vector2(820,54),26).text="礼院平面图 · 上北下南 · M 关闭";
   MapRect(root,"区域",42,88,504,624,new Color(.77f,.73f,.62f));
   Action<PlanItem,Color> draw=(a,c)=>{MapRect(root,a.id,42+(a.x+42-a.w/2)*6,88+(52-a.y-a.d/2)*6,a.w*6,a.d*6,c);};
   draw(plan.pool,new Color(.20f,.48f,.46f));draw(plan.bridge,new Color(.85f,.82f,.71f));
   foreach(var a in plan.buildings){draw(a,new Color(.51f,.38f,.26f));var label=Label(root,new Vector2(42+(a.x+42-a.w/2)*6+3,-(88+(52-a.y)*6-12)),new Vector2(a.w*6-6,40),12);label.text=a.name;
    foreach(float sign in new[]{-1f,1f})MapRect(root,"门洞",42+(a.x+42-1.7f)*6,88+(52-a.y-sign*a.d/2)*6-2,3.4f*6,4,new Color(.85f,.82f,.71f));}
   draw(plan.stairs,new Color(.77f,.58f,.24f));foreach(var a in plan.ramps)draw(a,new Color(.77f,.58f,.24f));
   Label(root,new Vector2(584,-100),new Vector2(260,400),20).text="白点：你的位置\n青色：水池，不可行走\n浅色：桥与庭院\n棕色：可探索房间\n墙边缺口：门洞\n金色：楼梯/坡道\n\n源数据：layout.json\n未知音频不提前标注";
   mapDot=MapRect(root,"玩家",0,0,8,8,Color.white);mapPanel.SetActive(false);
  }
  bool Near(string id,float radius=2.6f){return Vector3.Distance(player.transform.position,Marker(id).position)<radius;}
  AudioClip MakePracticeClip(){int rate=24000;float[] frequencies={261.63f,293.66f,329.63f,392,329.63f,293.66f,261.63f,392,440,392,329.63f,293.66f};int per=(int)(rate*.48f);var data=new float[per*frequencies.Length];for(int n=0;n<frequencies.Length;n++)for(int i=0;i<per;i++){float t=(float)i/rate;float envelope=Mathf.Min(1,t/.015f)*Mathf.Exp(-t*5)*Mathf.Min(1,(.48f-t)/.035f);data[n*per+i]=.24f*envelope*(Mathf.Sin(2*Mathf.PI*frequencies[n]*t)+.22f*Mathf.Sin(4*Mathf.PI*frequencies[n]*t));}var clip=AudioClip.Create("原创测试旋律_非历史原曲",data.Length,1,rate,false);clip.SetData(data,0);return clip;}
  void OnDestroy(){if(practiceClip)Destroy(practiceClip);}
  bool CanInspect(string id){var point=Marker(id).position+Vector3.up*.3f;if(!Near(id))return false;var delta=point-eye.transform.position;return !Physics.Raycast(eye.transform.position,delta.normalized,delta.magnitude-.2f);}
  void Say(string s){flash=s;flashUntil=Time.unscaledTime+6;}
  void Update(){
   if(!player||checking)return;
   if(expanded)UpdateGuard();
   if(expanded&&collectionPanel&&Input.GetKeyDown(KeyCode.B))ToggleCollection();
   if(expanded&&((collectionPanel&&collectionPanel.activeSelf)||(exitPanel&&exitPanel.activeSelf))){if(Input.GetKeyDown(KeyCode.Escape)){if(collectionPanel.activeSelf)ToggleCollection();else{exitPanel.SetActive(false);SetPause(false);}}return;}
   if(location&&!soundSource.isPlaying&&!done&&!paused)soundSource.Play();
   if(!paused&&phase==2&&Input.GetKeyDown(KeyCode.Q))replay.Play();
   if(Input.GetKeyDown(KeyCode.M))SetMap(!mapPanel.activeSelf);
   if(mapPanel.activeSelf){var delta=player.transform.position-origin;mapDot.anchoredPosition=expanded?ExpandedMapPosition(delta):new Vector2(42+(Vector3.Dot(delta,east)+42)*6-4,-(88+(52-Vector3.Dot(delta,north))*6-4));if(Input.GetKeyDown(KeyCode.Escape))SetMap(false);return;}
   if(Input.GetKeyDown(KeyCode.Escape))SetPause(!paused);
   if(expanded&&Input.GetKeyDown(KeyCode.H))controlCard.SetActive(!controlCard.activeSelf);
   if(expanded&&!paused&&Input.GetKeyDown(KeyCode.Tab)){freeMouse=!freeMouse;Cursor.lockState=freeMouse?CursorLockMode.None:CursorLockMode.Locked;Cursor.visible=freeMouse;}
   if(paused||freeMouse){record=0;soundSource.Pause();return;}
   player.transform.Rotate(0,Input.GetAxis("Mouse X")*2,0);pitch=Mathf.Clamp(pitch-Input.GetAxis("Mouse Y")*2,-75,75);eye.transform.localRotation=Quaternion.Euler(pitch,0,0);
   var movement=(player.transform.right*Input.GetAxisRaw("Horizontal")+player.transform.forward*Input.GetAxisRaw("Vertical"));movement=Vector3.ClampMagnitude(movement,1)*(Input.GetKey(KeyCode.LeftShift)?5.3f:3.5f);
   if(player.isGrounded){fall=-2;if(Input.GetKeyDown(KeyCode.Space))fall=5;}else fall-=18*Time.deltaTime;
   player.Move((movement+Vector3.up*fall)*Time.deltaTime);
   if(player.transform.position.y<origin.y-5){player.enabled=false;player.transform.position=W(0,-49,.2f);player.enabled=true;Say("返回入口：施工地形仍在检验。");}
   string goal=!clue?"进入南门，查看迁移便笺":!location?"东居舍或制器作坊：找出声库线索":phase<2?"前往北声库，录下主旋律":"带着录音返回南门撤离";
   if(expanded&&location&&!sealOpened)goal="前往北声库，打开封存盖板";
   status.text=(expanded?"":"开发验证 · 美术未验收 / 无敌人版本\n")+(done?"主音频已带回":goal);
   string prompt="";
   if(CanInspect("CLUE_ENTRY")){prompt="E 查看迁移便笺";if(Input.GetKeyDown(KeyCode.E)){clue=true;Say("便笺：住户或工匠知道音频被移到了哪里。");}}
   else if(CanInspect("CLUE_HOME")){prompt="E 查看住户笔记";if(Input.GetKeyDown(KeyCode.E)){location=true;Say("住户笔记：沿东廊前行，音频保存在北声库。");}}
   else if(CanInspect("WORKSHOP_NOTE")){prompt="E 检查修缮记录";if(Input.GetKeyDown(KeyCode.E)){note=true;Say("找出缺了一根弦的琴，底板夹着移交记录。");}}
   else if(CanInspect("INSTRUMENT_QIN")){prompt="E 检查缺弦琴";if(Input.GetKeyDown(KeyCode.E)){location=true;Say("底板记录：主旋律已移交北声库。");}}
   else if(note&&(CanInspect("INSTRUMENT_FLUTE")||CanInspect("INSTRUMENT_BELL"))){prompt="E 检查乐器";if(Input.GetKeyDown(KeyCode.E))Say("这不是记录中缺弦的琴。观察琴面，再试一次。");}
   if(prompt.Length==0){
    string[] ids={"entry_w","instrument","archive_s","archive_n","music_hall"};
    string[] texts={"访客记录：水院东西两廊相通，可以绕行，不必穿过中央桥。","修缮便笺：缺弦不是废弃，工匠仍保留着每一件乐器的来历。","对照目录：这里是试听与比对室，不是存放主旋律的北声库。","保管记录：旋律只需稳定录下两段；中途离开会丢失当前段，已完成段保留。","礼院记录：回廊连着各间工房。礼乐堂可从正阶或两侧坡道进入。"};
    for(int i=0;i<ids.Length;i++)if(CanInspect("NOTE_"+ids[i])){prompt="E 检查室内记录";if(Input.GetKeyDown(KeyCode.E)){examined.Add(ids[i]);Say(texts[i]+"（已检查 "+examined.Count+"/5 份支线记录）");}break;}
   }
   if(expanded)ChapterActions(ref prompt);
   bool recording=LiyuanExploreRules.CanRecord(location,!expanded||sealOpened,done,phase,CanInspect("RECORDING"),Input.GetKey(KeyCode.E));
   if(recording){record+=Time.deltaTime;if(record>=3){phase++;record=0;Say(phase==2?"录音已收妥，返回南门。":"第一段已保存，再录三秒完成。");}}
   else record=0;
   if(location&&Near("RECORDING")&&phase<2&&(!expanded||sealOpened))prompt="按住 E 录音："+phase+"/2 段 · "+record.ToString("0.0")+"/3 秒";
   if(phase==2&&Near("ENTRY")){prompt="E 带回录音";if(Input.GetKeyDown(KeyCode.E)&&!done){if(expanded)RequestExit();else{done=true;Say("录音带回。开发验证不写入正式存档。");}}}
   help.text=(expanded?"":Time.unscaledTime<flashUntil?flash+"\n":"")+prompt+(expanded?"":"\nWASD 移动 · 鼠标观察 · Shift 跑步 · Space 跳跃 · M 地图 · Q 试听 · Esc 暂停");
  }
  IEnumerator CheckRooms(){
   yield return new WaitForSecondsRealtime(1);
   checking=true;
   var result=new System.Collections.Generic.List<string>();
   foreach(var c in new[]{new Vector2(0,-44),new Vector2(-25,-39),new Vector2(25,-39),new Vector2(-28,-8),new Vector2(-28,16),new Vector2(28,-8),new Vector2(28,16),new Vector2(0,35)}){
    player.enabled=false;
    float z=c.y==35?2.4f:0,offset=c.y==-44?1.5f:4;var pos=W(c.x,c.y-offset,z+2);bool floor=Physics.Raycast(pos,Vector3.down,out var hit,3);
    bool clear=!Physics.CheckCapsule(W(c.x,c.y-offset,z+.45f),W(c.x,c.y-offset,z+1.5f),.28f);
    result.Add((floor&&clear?"PASS ":"FAIL ")+"room floor/standing volume "+c+" floor="+floor+" clear="+clear);
    float depth=c.y==-44?8:c.y==-39?14:16;
    player.enabled=false;player.transform.position=W(c.x,c.y-depth/2-2,z+.25f);player.enabled=true;
    for(int k=0;k<65;k++){player.Move(north*.1f+Vector3.down*.05f);yield return null;}
    float arrived=Vector3.Dot(player.transform.position-origin,north);
    result.Add((arrived>c.y-depth/2+2?"PASS ":"FAIL ")+"door traversal "+c+" reached north="+arrived.ToString("0.00"));
   }
   result.Add("LIMIT: floor/clearance and south-door traversal only; not all map branches, visual fidelity, puzzles or enemies.");
   string dir=Path.Combine(Application.dataPath,"../LiyuanValidation");Directory.CreateDirectory(dir);File.WriteAllLines(Path.Combine(dir,"Rooms.txt"),result);
   player.enabled=false;player.transform.position=W(-28,-11,.15f);player.enabled=true;player.transform.rotation=Quaternion.LookRotation(north);
   yield return new WaitForEndOfFrame();
   var target=new RenderTexture(1600,900,24);target.Create();eye.targetTexture=target;eye.Render();RenderTexture.active=target;
   var pixels=new Texture2D(1600,900,TextureFormat.RGB24,false);pixels.ReadPixels(new Rect(0,0,1600,900),0,0);pixels.Apply();File.WriteAllBytes(Path.Combine(dir,"Workshop.png"),pixels.EncodeToPNG());eye.targetTexture=null;RenderTexture.active=null;target.Release();Destroy(target);Destroy(pixels);
   yield return new WaitForSecondsRealtime(1);Application.Quit();
  }
 }
}
