using System;
using System.IO;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
namespace SoundSmuggler {
 public sealed class BroadcastMapTest:MonoBehaviour {
  string folder;readonly List<string> results=new List<string>();bool failed;
  [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
  static void Boot(){if(Array.IndexOf(Environment.GetCommandLineArgs(),"-broadcastmaptest")>=0){var fixture=ArchiveV20Progression.ForSession(true);fixture.EquipSkill(0,"cloak");fixture.EquipSkill(1,"pulse");var go=new GameObject("Broadcast map validation");DontDestroyOnLoad(go);go.AddComponent<BroadcastMapTest>();}}
  void Check(bool ok,string name){results.Add((ok?"PASS ":"FAIL ")+name);failed|=!ok;}
  bool Click(string name){foreach(var b in FindObjectsOfType<UnityEngine.UI.Button>())if(b.name==name&&b.interactable){
   var rt=(RectTransform)b.transform;var canvas=b.GetComponentInParent<Canvas>();var point=RectTransformUtility.WorldToScreenPoint(canvas.renderMode==RenderMode.ScreenSpaceOverlay?null:canvas.worldCamera,rt.TransformPoint(rt.rect.center));
   var data=new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current){position=point};var hits=new List<UnityEngine.EventSystems.RaycastResult>();UnityEngine.EventSystems.EventSystem.current.RaycastAll(data,hits);
   Check(hits.Count>0&&(hits[0].gameObject==b.gameObject||hits[0].gameObject.transform.IsChildOf(b.transform)),"Button is not blocked: "+name+" hit="+(hits.Count>0?hits[0].gameObject.name:"none")+" at="+point);b.onClick.Invoke();return true;
  }Check(false,"Missing button: "+name);return false;}
  IEnumerator Start(){
   folder=Path.Combine(Application.dataPath,"..","MapValidation");Directory.CreateDirectory(folder);
   ChapterExpedition chapter=null;float deadline=Time.realtimeSinceStartup+120;
   while(Time.realtimeSinceStartup<deadline){chapter=FindObjectOfType<ChapterExpedition>();if(chapter&&chapter.Survey&&chapter.Survey.Ready)break;yield return null;}
   Check(chapter&&chapter.Survey&&chapter.Survey.Ready,"Scene-derived map ready");if(failed){Finish();yield break;}
   while(ArchiveFrontEnd.Instance.IsLoading&&Time.realtimeSinceStartup<deadline)yield return null;
   ArchiveFrontEnd.Instance.Pause(true);
   var survey=chapter.Survey;
   for(int i=0;i<2;i++){File.WriteAllBytes(Path.Combine(folder,"floor_"+i+".png"),survey.Floors[i].EncodeToPNG());int floorPixels=0,wallPixels=0;foreach(var p in survey.Floors[i].GetPixels32()){if(p.r==105)floorPixels++;if(p.r==210)wallPixels++;}Check(floorPixels>100&&wallPixels>100,"Floor "+i+" has geometry surfaces and walls: "+floorPixels+" / "+wallPixels);}
   Check((BroadcastSurvey.WorldUV(new Vector3(-52,0,-41))-Vector2.zero).sqrMagnitude<.0001f,"World minimum projection");
   Check((BroadcastSurvey.WorldUV(new Vector3(52,0,41))-Vector2.one).sqrMagnitude<.0001f,"World maximum projection");
   var player=GameObject.Find("ChapterPlayer");var body=player?player.GetComponent<CharacterController>():null;Check(body!=null,"Player controller exists");
   if(body){body.enabled=false;body.transform.position=new Vector3(-40,0,-30);body.enabled=true;Check(!survey.ReadNearby(),"Cannot remotely read a clue");}
   if(body){for(int i=0;i<3;i++){body.enabled=false;body.transform.position=BroadcastSurvey.CluePositions[i];body.enabled=true;Check(survey.ReadNearby()&&survey.Tracked==i,"Read and track clue "+i);}}
   Check(survey.FoundMask==7,"All clue bits independently recorded");
   ArchiveFrontEnd.Instance.ReadInvestigationDocument(0);yield return null;yield return Capture("reading_document");Click("关闭调查文书");yield return null;
   Check(!ArchiveFrontEnd.Instance.Paused,"Document close resumes world");ArchiveFrontEnd.Instance.Pause(true);
   ArchiveFrontEnd.Instance.Show("map");yield return null;yield return Capture("detail_ground");
   bool clicked=Click("中层 · 12 米");yield return null;var detail=Array.Find(FindObjectsOfType<BroadcastMapView>(),v=>v.transform.parent.name=="详细地图");Check(clicked&&detail&&detail.SelectedFloor==1,"Real floor button changes map");yield return Capture("detail_upper");
   Click("地图线索0");yield return null;Check(survey.Tracked==2,"Selecting a clue does not silently change tracking");Click("追踪此线索");yield return null;Check(survey.Tracked==0,"Track selected clue");yield return Capture("tracked_ground");Click("追踪此线索");yield return null;Check(survey.Tracked==-1,"Cancel tracking");Click("地图线索2");yield return null;Click("追踪此线索");yield return null;Check(survey.Tracked==2,"Track upper clue");yield return Capture("detail_selected_upper");
   Click("关闭地图");yield return null;Check(!ArchiveFrontEnd.Instance.Paused&&ArchiveFrontEnd.Instance.Page=="hud","Close map resumes gameplay");
   ArchiveFrontEnd.Instance.Pause(false);ArchiveFrontEnd.Instance.Show("hud");for(int i=0;i<5;i++)yield return null;yield return Capture("hud_upper");
   if(FindObjectOfType<BroadcastBenchmarkHud>()){
    ArchiveReferenceHud.SetPointerMode(true);Click("HUD线路B");Check(chapter.BroadcastRoute==1,"HUD B selects bypass");Click("HUD线路A");Check(chapter.BroadcastRoute==0,"HUD A selects main route");
    var view=Camera.main.GetComponent<ArchivePlayerView>();bool before=view.ThirdPerson;Click("HUD视角");Check(view.ThirdPerson!=before,"HUD toggles actual camera view");Click("HUD视角");
    Click("HUD隐身");Check(chapter.Survival.CloakCooldown>0,"HUD cloak invokes cloak skill");
    if(body){body.enabled=false;body.transform.position=chapter.MapNodes[0];body.enabled=true;if(chapter.Investigation)chapter.Investigation.TryOpen();chapter.TrySampleNearest();}
    Click("HUD线路B");Click("HUD试听");Check(chapter.Diversion&&chapter.Diversion.State.Masks(0),"Q activates physical bypass speaker and masks main-route recording");Click("HUD线路A");Check(chapter.Diversion.State.Masks(0),"Switching back preserves diversion window");
    Click("HUD干扰");Check(chapter.Survival.PulseCooldown>0&&chapter.Survival.DecoyCooldown<=0,"HUD interference invokes pulse not decoy");
    var hold=Array.Find(FindObjectsOfType<ArchiveHudHold>(),h=>h.name=="HUD录音");Check(hold!=null,"Record control has hold handler");if(hold){hold.OnPointerDown(null);Check(ArchiveReferenceHud.InteractHeld,"Pointer hold begins interaction");hold.OnPointerUp(null);Check(!ArchiveReferenceHud.InteractHeld,"Pointer release ends interaction");}
    Click("HUD近战");Check(chapter.Survival.MeleeCooldown>0,"HUD melee invokes attack with cooldown");
    yield return null;yield return Capture("hud_audio_and_cooldown");
    Click("HUD暂停");yield return null;Check(ArchiveFrontEnd.Instance.Paused&&ArchiveFrontEnd.Instance.Page=="pause","HUD pause opens pause page");
   }
   Finish();
  }
  IEnumerator Capture(string name){yield return null;var camera=Camera.main;if(!camera){Check(false,"Capture camera");yield break;}var canvases=FindObjectsOfType<Canvas>();foreach(var c in canvases){c.renderMode=RenderMode.ScreenSpaceCamera;c.worldCamera=camera;c.planeDistance=.5f;}var rt=new RenderTexture(1672,941,24);rt.Create();var previous=RenderTexture.active;var oldTarget=camera.targetTexture;float aspect=camera.aspect;camera.targetTexture=rt;camera.aspect=1672f/941;Canvas.ForceUpdateCanvases();camera.Render();RenderTexture.active=rt;var texture=new Texture2D(1672,941,TextureFormat.RGB24,false);texture.ReadPixels(new Rect(0,0,1672,941),0,0);texture.Apply();File.WriteAllBytes(Path.Combine(folder,name+".png"),texture.EncodeToPNG());camera.targetTexture=oldTarget;camera.aspect=aspect;RenderTexture.active=previous;foreach(var c in canvases){c.renderMode=RenderMode.ScreenSpaceOverlay;c.worldCamera=null;}Destroy(texture);rt.Release();Destroy(rt);
   // Restore overlay layout before testing clicks; capture dimensions differ from the live window.
   Canvas.ForceUpdateCanvases();yield return null;Canvas.ForceUpdateCanvases();
  }
  void Finish(){results.Add(failed?"RESULT FAIL":"RESULT PASS");File.WriteAllLines(Path.Combine(folder,"checks.txt"),results);Application.Quit(failed?1:0);}
 }
}
