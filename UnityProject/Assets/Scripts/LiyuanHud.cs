using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;
namespace SoundSmuggler {
 public sealed partial class LiyuanRoomLab {
  static readonly Color Moss=new Color(.22f,.29f,.18f,.94f), Sand=new Color(.91f,.86f,.78f), Clay=new Color(.78f,.42f,.24f);
  RectTransform miniContent,miniArrow; GameObject hudRoot,promptCard,pauseCard,controlCard; Text hudProgress,mapProgress,toast,threatText; Image recordFill,healthFill; bool freeMouse;
  RectTransform Card(Transform parent,string name,float x,float y,float w,float h,Color color){
   var r=new GameObject(name,typeof(RectTransform),typeof(ArchiveRoundedImage)).GetComponent<RectTransform>();r.SetParent(parent,false);r.anchorMin=r.anchorMax=r.pivot=new Vector2(0,1);r.anchoredPosition=new Vector2(x,-y);r.sizeDelta=new Vector2(w,h);var im=r.GetComponent<ArchiveRoundedImage>();im.radius=22;im.color=color;return r;
  }
  Text HudText(Transform p,float x,float y,float w,float h,int fs,string value){var t=Label(p,new Vector2(x,-y),new Vector2(w,h),fs);t.color=Sand;t.text=value;t.lineSpacing=1.12f;var s=t.GetComponent<Shadow>();if(s)Destroy(s);return t;}
  void HudButton(Transform parent,string value,float x,float y,float w,UnityEngine.Events.UnityAction action){var r=Card(parent,value,x,y,w,48,new Color(.38f,.44f,.25f));var t=HudText(r,10,9,w-20,32,18,value);t.alignment=TextAnchor.MiddleCenter;var b=r.gameObject.AddComponent<Button>();b.targetGraphic=r.GetComponent<ArchiveRoundedImage>();b.onClick.AddListener(action);var c=b.colors;c.highlightedColor=new Color(1,.91f,.72f);b.colors=c;}
  void SetupHud(Transform canvas){
   canvas.gameObject.AddComponent<GraphicRaycaster>();if(!FindObjectOfType<EventSystem>())new GameObject("Liyuan input",typeof(EventSystem),typeof(StandaloneInputModule)).transform.SetParent(transform);
   var root=new GameObject("Garden HUD",typeof(RectTransform)).GetComponent<RectTransform>();root.SetParent(canvas,false);root.anchorMin=Vector2.zero;root.anchorMax=Vector2.one;root.offsetMin=root.offsetMax=Vector2.zero;hudRoot=root.gameObject;
   var task=Card(root,"当前任务",30,28,450,126,Moss);status.transform.SetParent(task,false);status.rectTransform.anchoredPosition=new Vector2(24,-20);status.rectTransform.sizeDelta=new Vector2(403,93);status.fontSize=21;status.color=Sand;Destroy(status.GetComponent<Shadow>());
   var vitality=Card(root,"生命与警戒",30,690,340,78,new Color(.10f,.13f,.10f,.88f));vitality.anchorMin=vitality.anchorMax=new Vector2(0,0);vitality.anchoredPosition=new Vector2(30,210);
   threatText=HudText(vitality,18,9,306,30,16,"生命 100 · 巡听者巡逻中");
   MapRect(vitality,"生命轨道",18,54,304,4,new Color(.42f,.40f,.33f));healthFill=MapRect(vitality,"生命值",18,54,304,4,Clay).GetComponent<Image>();
   var mini=Card(root,"点击展开地图",1300,28,270,280,Moss);mini.anchorMin=mini.anchorMax=new Vector2(1,1);mini.anchoredPosition=new Vector2(-300,-28);
   HudText(mini,20,14,230,30,18,"礼院附近  ·  上北下南");
   var clip=MapRect(mini,"简图范围",20,53,230,184,new Color(.83f,.76f,.62f));clip.gameObject.AddComponent<RectMask2D>();
   miniContent=new GameObject("同源建筑简图",typeof(RectTransform)).GetComponent<RectTransform>();miniContent.SetParent(clip,false);miniContent.anchorMin=miniContent.anchorMax=miniContent.pivot=new Vector2(0,1);miniContent.sizeDelta=new Vector2(1000,1000);
   foreach(float x in new[]{-51f,51f,-17f,17f})MapRect(miniContent,"通廊",x*4-7,-60*4,14,120*4,new Color(.69f,.65f,.48f));
   foreach(float y in new[]{-60f,60f})MapRect(miniContent,"环路",-51*4,-y*4-7,102*4,14,new Color(.69f,.65f,.48f));
   System.Action<PlanItem,Color> draw=(a,c)=>MapRect(miniContent,a.id,(a.x-a.w/2)*4,-(a.y+a.d/2)*4,a.w*4,a.d*4,c);
   draw(plan.pool,new Color(.38f,.58f,.55f));draw(plan.bridge,new Color(.86f,.81f,.65f));foreach(var a in plan.buildings){draw(a,new Color(.38f,.44f,.26f));MapRect(miniContent,"室内 "+a.id,(a.x-a.w/2)*4+2,-(a.y+a.d/2)*4+2,a.w*4-4,a.d*4-4,new Color(.78f,.73f,.57f));foreach(float sign in new[]{-1f,1f})MapRect(miniContent,"入口 "+a.id,(a.x-1.5f)*4,-(a.y+sign*a.d/2)*4-2,12,4,new Color(.86f,.81f,.65f));}draw(plan.stairs,Clay);foreach(var a in plan.ramps)draw(a,Clay);
   miniArrow=new GameObject("玩家朝向",typeof(RectTransform),typeof(LiyuanMapArrow)).GetComponent<RectTransform>();miniArrow.SetParent(clip,false);miniArrow.anchorMin=miniArrow.anchorMax=new Vector2(0,1);miniArrow.sizeDelta=new Vector2(17,22);miniArrow.GetComponent<LiyuanMapArrow>().color=Clay;miniArrow.GetComponent<LiyuanMapArrow>().raycastTarget=false;miniArrow.pivot=new Vector2(.5f,.5f);miniArrow.anchoredPosition=new Vector2(115,-92);
   HudText(mini,20,245,235,28,16,"M 展开  ·  Tab 后可点击");var button=mini.gameObject.AddComponent<Button>();button.targetGraphic=mini.GetComponent<ArchiveRoundedImage>();button.onClick.AddListener(()=>SetMap(true));
   toast=HudText(Card(root,"发现记录",30,175,450,155,Moss),22,18,406,126,19,"");
   var progress=Card(root,"录音档案",30,782,340,88,Moss);progress.anchorMin=progress.anchorMax=new Vector2(0,0);progress.anchoredPosition=new Vector2(30,118);hudProgress=HudText(progress,22,16,300,64,18,"");
   promptCard=Card(root,"近处交互",460,692,680,98,Moss).gameObject;var pr=promptCard.GetComponent<RectTransform>();pr.anchorMin=pr.anchorMax=new Vector2(.5f,0);pr.anchoredPosition=new Vector2(-340,208);help.transform.SetParent(pr,false);help.rectTransform.anchoredPosition=new Vector2(22,-14);help.rectTransform.sizeDelta=new Vector2(636,76);help.fontSize=19;help.color=Sand;Destroy(help.GetComponent<Shadow>());
   recordFill=MapRect(pr,"录音进度",22,88,636,3,Clay).GetComponent<Image>();
   var keys=Card(root,"电脑操作",1060,814,510,56,Moss);keys.anchorMin=keys.anchorMax=new Vector2(1,0);keys.anchoredPosition=new Vector2(-540,86);HudText(keys,18,13,480,30,16,"V 视角   C 隐身   F 干扰   B 收藏   M 地图   Esc 暂停");
   controlCard=Card(root,"操作说明",30,175,450,260,Moss).gameObject;HudText(controlCard.transform,24,20,400,226,19,"WASD 移动 · 鼠标观察\nShift 跑步 · Space 跳跃 · V 视角\nE 检查 / 按住录音 · 右键侦听\nC 隐身 · F 干扰巡听者\n1 / 2 / 3 选声道 · R 确认\nQ 试听 · J 提示 · H 收起说明");controlCard.SetActive(false);
   pauseCard=Card(canvas,"暂停",570,220,460,400,Moss).gameObject;HudText(pauseCard.transform,30,25,400,50,30,"暂停探索");HudButton(pauseCard.transform,"继续探索",40,100,380,()=>SetPause(false));HudButton(pauseCard.transform,"查看礼院地图",40,164,380,()=>SetMap(true));HudButton(pauseCard.transform,"返回大厅",40,228,380,()=>{ExpandedRequested=false;if(ArchiveFrontEnd.Instance)ArchiveFrontEnd.Instance.gameObject.SetActive(true);UnityEngine.SceneManagement.SceneManager.LoadScene("ArchiveMenu");});HudButton(pauseCard.transform,"退出游戏",40,292,380,()=>Application.Quit());pauseCard.SetActive(false);
   mapPanel.transform.SetAsLastSibling();
   if(System.Array.IndexOf(System.Environment.GetCommandLineArgs(),"-hudcheck")>=0)StartCoroutine(CheckHud());
  }
  void SetPause(bool value){paused=value;freeMouse=false;if(pauseCard)pauseCard.SetActive(value);Cursor.lockState=value?CursorLockMode.None:CursorLockMode.Locked;Cursor.visible=value;if(value){soundSource.Pause();replay.Stop();}}
  void SetMap(bool value){mapPanel.SetActive(value);paused=value;freeMouse=false;if(pauseCard)pauseCard.SetActive(false);if(hudRoot)hudRoot.SetActive(!value);Cursor.lockState=value?CursorLockMode.None:CursorLockMode.Locked;Cursor.visible=value;if(value){soundSource.Pause();replay.Stop();}}
  string ProgressSummary(){return "主旋律  "+phase+" / 2"+"\n"+(done?"已带回档案":sealOpened?"盖板已打开 · 可录音":location?"已确认北声库":clue?"已发现迁移记录":"先寻找南门便笺");}
  System.Collections.IEnumerator CheckHud(){
   checking=true;yield return new WaitForSecondsRealtime(3);var checks=new System.Collections.Generic.List<string>();
   player.enabled=false;player.transform.position=W(-25,52,.12f);player.enabled=true;player.transform.rotation=Quaternion.LookRotation(north);eye.transform.localRotation=Quaternion.identity;status.text="周 · 庭前初声 / 探索试玩\n寻找主旋律的保管线索";help.text="";flashUntil=0;
   var canvas=hudRoot.GetComponentInParent<Canvas>();canvas.renderMode=RenderMode.ScreenSpaceCamera;canvas.worldCamera=eye;canvas.planeDistance=.3f;
   string dir=System.IO.Path.Combine(Application.dataPath,"../HudValidation");System.IO.Directory.CreateDirectory(dir);
   for(int state=0;state<3;state++){
    if(state==1){SetMap(true);mapDot.anchoredPosition=ExpandedMapPosition(player.transform.position-origin);checks.Add((paused&&mapPanel.activeSelf&&!hudRoot.activeSelf?"PASS":"FAIL")+" map pauses and hides HUD");}
    if(state==2){SetMap(false);SetPause(true);checks.Add((paused&&pauseCard.activeSelf&&!mapPanel.activeSelf?"PASS":"FAIL")+" pause panel");}
    yield return null;Canvas.ForceUpdateCanvases();yield return new WaitForEndOfFrame();
    var rt=new RenderTexture(1600,900,24);eye.targetTexture=rt;eye.Render();RenderTexture.active=rt;var tex=new Texture2D(1600,900,TextureFormat.RGB24,false);tex.ReadPixels(new Rect(0,0,1600,900),0,0);tex.Apply();System.IO.File.WriteAllBytes(System.IO.Path.Combine(dir,new[]{"HUD.png","Map.png","Pause.png"}[state]),tex.EncodeToPNG());eye.targetTexture=null;RenderTexture.active=null;rt.Release();Destroy(rt);Destroy(tex);
   }
   SetPause(false);checks.Add((!paused&&!pauseCard.activeSelf&&hudRoot.activeSelf?"PASS":"FAIL")+" resume restores HUD");
   var mini=hudRoot.transform.Find("点击展开地图").GetComponent<Button>();mini.onClick.Invoke();checks.Add((mapPanel.activeSelf&&paused?"PASS":"FAIL")+" minimap button opens map");SetMap(false);
   checks.Add((miniContent.childCount==plan.buildings.Length*4+plan.ramps.Length+9?"PASS":"FAIL")+" same-plan schematic components and door gaps");
   var actor=eye.GetComponent<ArchivePlayerView>();checks.Add((actor&&actor.HasModel&&guardModel&&guardModel.Ready?"PASS":"FAIL")+" Blender player and listener model instantiated");
   if(actor){SetPause(false);player.enabled=false;player.transform.position=W(-9,-23,.12f);player.enabled=true;player.transform.rotation=Quaternion.LookRotation(north);actor.Toggle();yield return new WaitForEndOfFrame();var rt=new RenderTexture(1600,900,24);eye.targetTexture=rt;eye.Render();RenderTexture.active=rt;var tex=new Texture2D(1600,900,TextureFormat.RGB24,false);tex.ReadPixels(new Rect(0,0,1600,900),0,0);tex.Apply();System.IO.File.WriteAllBytes(System.IO.Path.Combine(dir,"ThirdPersonAndListener.png"),tex.EncodeToPNG());eye.targetTexture=null;RenderTexture.active=null;rt.Release();Destroy(rt);Destroy(tex);}
   System.IO.File.WriteAllLines(System.IO.Path.Combine(dir,"Report.txt"),checks);Application.Quit();
  }
  void LateUpdate(){if(!expanded||!miniContent||!player)return;var d=player.transform.position-origin;float x=Vector3.Dot(d,east),y=Vector3.Dot(d,north);miniContent.anchoredPosition=new Vector2(115-x*4,-92+y*4);float angle=Mathf.Atan2(Vector3.Dot(player.transform.forward,east),Vector3.Dot(player.transform.forward,north))*Mathf.Rad2Deg;miniArrow.localRotation=Quaternion.Euler(0,0,-angle);hudProgress.text=ProgressSummary();if(threatText)threatText.text=GuardState()+" · C "+Mathf.CeilToInt(cloakCooldown)+"s  F "+Mathf.CeilToInt(pulseCooldown)+"s";if(healthFill)healthFill.rectTransform.sizeDelta=new Vector2(304*Mathf.Clamp01(playerHealth/100),4);toast.text=flash;toast.transform.parent.gameObject.SetActive(!paused&&!controlCard.activeSelf&&Time.unscaledTime<flashUntil);if(mapProgress)mapProgress.text=ProgressSummary()+"\n\n支线记录  "+examined.Count+"\n西园调谐  "+(westReward?"已完成":"未完成")+"\n北园观察  "+(annexReward?"已完成":"未完成")+"\n溪岸收藏  "+(eastReward?"已记录":"未记录")+"\n\n赭色：当前位置\n楼名：建筑用途\n音频位置需自行调查。";recordFill.rectTransform.sizeDelta=new Vector2(636*Mathf.Clamp01(record/3),3);promptCard.SetActive(!paused&&!freeMouse&&help.text.Length>0);}
 }
}
