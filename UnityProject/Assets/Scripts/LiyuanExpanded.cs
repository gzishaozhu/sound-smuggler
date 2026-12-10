using System;
using System.Linq;
using System.IO;
using System.Collections;
using UnityEngine;
using UnityEngine.UI;
namespace SoundSmuggler {
 public sealed partial class LiyuanRoomLab {
  public static bool ExpandedRequested;
  bool expanded,calibrated,listened;int channel=1;bool westReward,eastReward,annexReward;Coroutine channelSample;
  public static void LaunchExpanded(){ExpandedRequested=true;if(!FindObjectOfType<LiyuanRoomLab>())new GameObject("礼院探索试玩").AddComponent<LiyuanRoomLab>();}
  static bool commandBooted;
  [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]static void ExpandedBoot(){if(!commandBooted&&Environment.GetCommandLineArgs().Contains("-liyuanexpanded")){commandBooted=true;LaunchExpanded();}}
  bool NonSolid(string name){return name.Contains("LEAVES")||name.Contains("CANOPY")||name.Contains("FERN")||name.Contains("GRASS")||name.Contains("LILIES")||name.Contains("BAMBOO_LEAF")||name.Contains("_ceiling")||name.Contains("_upper")||name.Contains("Water")||name.Contains("_frieze")||name.Contains("CARVING")||name.Contains("_FRET");}
  void SetupExpanded(){
   foreach(var cam in FindObjectsOfType<Camera>())if(cam!=eye)cam.enabled=false;
   foreach(var listener in FindObjectsOfType<AudioListener>())if(listener.gameObject!=eye.gameObject)listener.enabled=false;
   RenderSettings.ambientMode=UnityEngine.Rendering.AmbientMode.Trilight;RenderSettings.ambientSkyColor=new Color(.42f,.48f,.54f);RenderSettings.ambientEquatorColor=new Color(.32f,.32f,.28f);RenderSettings.ambientGroundColor=new Color(.16f,.15f,.13f);foreach(var l in FindObjectsOfType<Light>())if(l.type==LightType.Directional&&l.enabled)l.intensity=.85f;
   eye.clearFlags=CameraClearFlags.SolidColor;eye.backgroundColor=new Color(.56f,.68f,.76f);eye.farClipPlane=300;
   foreach(var a in plan.buildings){var light=new GameObject("室内柔光 "+a.id).AddComponent<Light>();light.type=LightType.Point;light.range=12;light.intensity=1.4f;light.color=new Color(1,.84f,.63f);light.transform.position=W(a.x,a.y,a.z+3.5f);light.shadows=LightShadows.None;}
   Say("先在南门找便笺。声音藏在建筑中；M 查看实际模型地图。北园新增律房与谱阁，西园可走溪桥。");
   if(Environment.GetCommandLineArgs().Contains("-expandedcheck"))StartCoroutine(CheckExpanded());
  }
  void BuildExpandedMap(Transform canvas){
   var root=Card(canvas,"礼院探索地图",260,40,1080,820,Moss);mapPanel=root.gameObject;
   HudText(root,26,18,950,45,26,"礼院 · 建筑与通路　上北下南");
   var mapObject=new GameObject("模型地面层",typeof(RectTransform),typeof(RawImage));var mr=mapObject.GetComponent<RectTransform>();mr.SetParent(root,false);mr.anchorMin=mr.anchorMax=mr.pivot=new Vector2(0,1);mr.anchoredPosition=new Vector2(25,-75);mr.sizeDelta=new Vector2(630,675);var img=mapObject.GetComponent<RawImage>();img.texture=Resources.Load<Texture2D>("LiyuanPlayable/Map");img.raycastTarget=false;
   foreach(var a in plan.buildings){var pos=ExpandedMapPosition(east*a.x+north*a.y);var badge=Card(root,"楼名 "+a.id,pos.x-42,-pos.y-12,94,27,Moss);var t=HudText(badge,4,3,86,24,12,a.name);t.alignment=TextAnchor.MiddleCenter;}
   mapProgress=HudText(root,700,110,330,540,20,"");
   HudButton(root,"返回探索 · M / Esc",700,700,330,()=>SetMap(false));
   mapDot=MapRect(root,"玩家",0,0,12,12,Clay);mapPanel.SetActive(false);
  }
  Vector2 ExpandedMapPosition(Vector3 delta){float x=Vector3.Dot(delta,east),y=Vector3.Dot(delta,north);return new Vector2(25+315+x*4.5f-4,-(75+337.5f-(y+2)*4.5f-4));}
  void ExpandedInteractions(ref string prompt){
   if(CanInspect("WEST_LISTEN")){
    prompt=!location?"听雨亭：先查清声音档案的去向":"E 播放校音样本 · 1/2/3 选择声道 · R 确认（当前 "+channel+"）";
    if(location){if(Input.GetKeyDown(KeyCode.E)){listened=true;if(channelSample!=null)StopCoroutine(channelSample);replay.Stop();channelSample=StartCoroutine(ChannelSample());Say("亭中刻文：双击者为正声。听三个声道的敲击次数；也可据字幕判断。");}
     if(Input.GetKeyDown(KeyCode.Alpha1))channel=1;if(Input.GetKeyDown(KeyCode.Alpha2))channel=2;if(Input.GetKeyDown(KeyCode.Alpha3))channel=3;
     if(Input.GetKeyDown(KeyCode.R)){if(!listened)Say("先按 E 播放样本。");else if(LiyuanExploreRules.AcceptChannel(listened,channel)){calibrated=true;westReward=true;Say("声道 2 调谐成功。现在可以到北声库录音。");}else Say("这条声道不是双击。可以重听，没有惩罚。");}}
   }else if(CanInspect("ANNEX_W")){
    prompt="北园律房 · E 检查三枚校音钟";
    if(Input.GetKeyDown(KeyCode.E)){if(!location)Say("钟架题记：先找到主旋律的保管地点。");else{listened=true;Say("钟架题记：选择两道刻痕的钟。观察钟身，按 1 / 2 / 3 选择，再按 R 确认。");}}
    if(location&&listened){prompt="观察钟身刻痕 · 1 / 2 / 3 选择（"+channel+"） · R 确认";if(Input.GetKeyDown(KeyCode.Alpha1))channel=1;if(Input.GetKeyDown(KeyCode.Alpha2))channel=2;if(Input.GetKeyDown(KeyCode.Alpha3))channel=3;if(Input.GetKeyDown(KeyCode.R)){if(LiyuanExploreRules.AcceptChannel(listened,channel)){calibrated=true;annexReward=true;Say("两道刻痕对应正声。簧片已装入设备，可去北声库录音。");}else Say("刻痕数量不相符，重新观察；不会扣除资源。");}}
   }else if(CanInspect("ANNEX_E")){
    prompt="北园谱阁 · E 收录残谱札记";if(Input.GetKeyDown(KeyCode.E)){examined.Add("annex_score");Say("残谱札记：同一首曲可分旋律、伴奏、节奏。当前章节只收主旋律，后续章节再逐步增加声部。");}
   }else if(CanInspect("EAST_CACHE")){
    prompt="溪岸亭 · E 收录环境声音";if(Input.GetKeyDown(KeyCode.E)){eastReward=true;replay.Play();Say("已记下溪水声音的收藏记录（音频仍使用测试音色）。不会阻挡本关通关。");}
   }
  }
  IEnumerator ChannelSample(){for(int c=1;c<=3;c++){if(paused||freeMouse)break;Say("声道 "+c+"："+(c==2?"咚 · 咚（两次）":"咚（一次）"));for(int k=0;k<(c==2?2:1);k++){if(paused||freeMouse){channelSample=null;yield break;}replay.Play();yield return new WaitForSeconds(.16f);replay.Stop();yield return new WaitForSeconds(.24f);}yield return new WaitForSeconds(.7f);}channelSample=null;}
  void SaveExpandedResult(){int found=(westReward?1:0)+(eastReward?1:0)+(annexReward?1:0)+examined.Count;PlayerPrefs.SetInt("LiyuanExpanded_Completed",1);PlayerPrefs.SetInt("LiyuanExpanded_BestExploration",Mathf.Max(found,PlayerPrefs.GetInt("LiyuanExpanded_BestExploration",0)));PlayerPrefs.Save();Say("主旋律已带回。探索记录 "+found+" 项，已保存；不改动现代篇存档，也不提前解锁未完成时代。");}
  IEnumerator CheckExpanded(){
   checking=true;yield return new WaitForSecondsRealtime(2);var rows=new System.Collections.Generic.List<string>();
   rows.Add((!LiyuanExploreRules.AcceptChannel(false,2)&&!LiyuanExploreRules.AcceptChannel(true,1)&&LiyuanExploreRules.AcceptChannel(true,2)&&!LiyuanExploreRules.AcceptChannel(true,3)?"PASS":"FAIL")+" channel puzzle gating");
   bool gates=LiyuanExploreRules.CanRecord(true,true,false,0,true,true);for(int i=0;i<6;i++)gates&=!LiyuanExploreRules.CanRecord(i!=0,i!=1,i==2,i==3?2:0,i!=4,i!=5);rows.Add((gates?"PASS":"FAIL")+" recording prerequisite gates");
   foreach(var a in plan.buildings){float door=a.y-a.d/2;player.enabled=false;player.transform.position=W(a.x,door-2,a.z+.25f);player.enabled=true;for(int k=0;k<65;k++){player.Move(north*.1f+Vector3.down*.06f);yield return null;}float reached=Vector3.Dot(player.transform.position-origin,north);rows.Add((reached>door+2?"PASS ":"FAIL ")+a.id+" door north="+reached.ToString("0.00"));}
   foreach(string id in new[]{"CLUE_ENTRY","CLUE_HOME","WORKSHOP_NOTE","INSTRUMENT_QIN","RECORDING","WEST_LISTEN","ANNEX_W","ANNEX_E","EAST_CACHE"}){
    player.enabled=false;var pos=Marker(id).position-north*(id.StartsWith("ANNEX")||id=="EAST_CACHE"?.8f:1.5f);if(Physics.Raycast(pos+Vector3.up*.8f,Vector3.down,out var floorHit,4))pos.y=floorHit.point.y+.06f;player.transform.position=pos;player.enabled=true;yield return null;var ray=Marker(id).position+Vector3.up*.3f-eye.transform.position;bool blocked=Physics.Raycast(eye.transform.position,ray.normalized,out var blocker,ray.magnitude-.2f);rows.Add((CanInspect(id)?"PASS ":"FAIL ")+" interaction line-of-sight "+id+" near="+Near(id)+" player="+player.transform.position+" marker="+Marker(id).position+" blocker="+(blocked?blocker.collider.name:"none"));
   }
   string dir=Path.Combine(Application.dataPath,"../ExpandedValidation");Directory.CreateDirectory(dir);
   foreach(var spot in new[]{new Vector3(-48,-11,.22f),new Vector3(-25,54,.2f),new Vector3(-28,-12,.2f)}){
    player.enabled=false;player.transform.position=W(spot.x,spot.y,spot.z);player.enabled=true;player.transform.rotation=Quaternion.LookRotation(north);eye.transform.localRotation=Quaternion.identity;
    yield return new WaitForEndOfFrame();var rt=new RenderTexture(1600,900,24);eye.targetTexture=rt;eye.Render();RenderTexture.active=rt;var tex=new Texture2D(1600,900,TextureFormat.RGB24,false);tex.ReadPixels(new Rect(0,0,1600,900),0,0);tex.Apply();File.WriteAllBytes(Path.Combine(dir,"View_"+spot.x+"_"+spot.y+".png"),tex.EncodeToPNG());eye.targetTexture=null;RenderTexture.active=null;rt.Release();Destroy(rt);Destroy(tex);
   }
   rows.Add("LIMIT: automated door traversals and screenshots; no assertion of full branch, quest or enemy testing.");File.WriteAllLines(Path.Combine(dir,"Report.txt"),rows);Application.Quit();
  }
 }
}
