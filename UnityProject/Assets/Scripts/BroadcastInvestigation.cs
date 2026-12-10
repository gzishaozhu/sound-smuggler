using System.Collections.Generic;
using UnityEngine;
namespace SoundSmuggler {
 public static class BroadcastInquiryRules {
  public static bool CanOpen(int clues,int samples)=>((clues&1)!=0)||((clues&8)!=0&&(samples&2)!=0);
  public static readonly Vector3 Branch=new Vector3(-20,.2f,-24);
  public static readonly string OptionalId="MOD-LEGACY-02-ENV-MAINTENANCE";
 }
 // C04-C06: clues narrow a region; the cabinet itself must still be approached.
 public sealed class BroadcastInvestigation:MonoBehaviour {
  ChapterExpedition chapter;Transform door;float record;Material steel,brass,paper;
  public string Message {get;private set;}
  public string TakeMessage(){var text=Message;Message="";return text;}
  public bool Opened=>chapter&&chapter.RunEvidence.cabinetOpened;
  public bool AtCabinet=>chapter&&Vector3.Distance(chapter.PlayerPosition,chapter.MapNodes[0])<2.1f;
  public bool AtBranch=>chapter&&Vector3.Distance(chapter.PlayerPosition,BroadcastInquiryRules.Branch)<1.8f;
  public string Prompt=>AtCabinet&&!Opened?ArchiveBindings.Label("interact")+" 检查封存柜":AtBranch?(chapter.RunEvidence.environmentRecorded?"维护风声已收入本局档案":ArchiveBindings.Label("interact")+" 按住收录维护风声 "+Mathf.RoundToInt(record/3*100)+"%"):"";
  GameObject Part(string name,Vector3 p,Vector3 scale,Material material,Transform parent=null){
   var go=GameObject.CreatePrimitive(PrimitiveType.Cube);go.name=name;go.transform.SetParent(parent?parent:transform,false);
   go.transform.localPosition=p;go.transform.localScale=scale;go.GetComponent<Renderer>().sharedMaterial=material;Destroy(go.GetComponent<Collider>());return go;
  }
  void Start(){
   chapter=GetComponent<ChapterExpedition>();steel=new Material(Shader.Find("Standard")){color=new Color(.075f,.095f,.1f)};brass=new Material(Shader.Find("Standard")){color=new Color(.52f,.35f,.14f)};paper=new Material(Shader.Find("Standard")){color=new Color(.70f,.60f,.42f)};
   // Surveyed old steel extends below walking grade here. Bridge the depression, not the entire map.
   foreach(var spec in new[]{new Vector4(-22,-22,2.4f,8),new Vector4(-21,-24,4.4f,2.6f)}){
    var deck=GameObject.CreatePrimitive(PrimitiveType.Cube);deck.name="Environment_C64_MaintenanceDeck";deck.transform.SetParent(transform,false);deck.transform.position=new Vector3(spec.x,-.06f,spec.y);deck.transform.localScale=new Vector3(spec.z,.18f,spec.w);deck.GetComponent<Renderer>().sharedMaterial=steel;
   }
   foreach(var edge in new[]{new Vector4(-23.17f,-22,.05f,7.9f),new Vector4(-21,-25.25f,4.35f,.05f)}){
    var rail=GameObject.CreatePrimitive(PrimitiveType.Cube);rail.name="Environment_C65_MaintenanceRail";rail.transform.SetParent(transform,false);rail.transform.position=new Vector3(edge.x,.57f,edge.y);rail.transform.localScale=new Vector3(edge.z,1.1f,edge.w);rail.GetComponent<Renderer>().sharedMaterial=brass;
   }
   var root=new GameObject("西录音区_封存录音柜").transform;root.SetParent(transform,false);root.position=chapter.MapNodes[0]+new Vector3(0,0,1.4f);
   Part("柜背",new Vector3(0,.7f,.31f),new Vector3(.83f,1.4f,.05f),steel,root);
   foreach(float x in new[]{-.39f,.39f})Part("柜侧",new Vector3(x,.7f,0),new Vector3(.05f,1.4f,.68f),steel,root);
   foreach(float y in new[]{.035f,1.365f})Part("柜顶底",new Vector3(0,y,0),new Vector3(.83f,.07f,.68f),steel,root);
   Part("声匣面板",new Vector3(0,.83f,-.16f),new Vector3(.65f,.42f,.075f),paper,root);
   foreach(float x in new[]{-.17f,.17f}){
    var reel=GameObject.CreatePrimitive(PrimitiveType.Cylinder);reel.name="录音带盘";reel.transform.SetParent(root,false);reel.transform.localPosition=new Vector3(x,.89f,-.22f);reel.transform.localRotation=Quaternion.Euler(90,0,0);reel.transform.localScale=new Vector3(.23f,.018f,.23f);reel.GetComponent<Renderer>().sharedMaterial=steel;Destroy(reel.GetComponent<Collider>());
    Part("带盘轴",new Vector3(x,.89f,-.25f),new Vector3(.038f,.038f,.025f),brass,root);
    for(int i=0;i<3;i++){var spoke=Part("带盘辐条",new Vector3(x,.89f,-.245f),new Vector3(.17f,.015f,.012f),brass,root);spoke.transform.localRotation=Quaternion.Euler(0,0,i*60);}
   }
   Part("录音指示屏",new Vector3(-.09f,.70f,-.21f),new Vector3(.30f,.045f,.015f),steel,root);
   Part("录音开关",new Vector3(.23f,.70f,-.23f),new Vector3(.07f,.035f,.035f),brass,root);
   Part("底层档案架",new Vector3(0,.40f,0),new Vector3(.74f,.035f,.60f),brass,root);
   for(int i=0;i<4;i++)Part("档案声匣_"+i,new Vector3(-.22f+i*.145f,.23f,-.03f),new Vector3(.11f,.28f,.32f),paper,root);
   var lamp=new GameObject("柜内检修灯").AddComponent<Light>();lamp.transform.SetParent(root,false);lamp.transform.localPosition=new Vector3(0,1.22f,-.25f);lamp.type=LightType.Point;lamp.color=new Color(1,.78f,.48f);lamp.range=1.4f;lamp.intensity=.55f;lamp.shadows=LightShadows.None;
   var hinge=new GameObject("封存柜门轴").transform;hinge.SetParent(root,false);hinge.localPosition=new Vector3(-.42f,0,-.42f);door=hinge;
   Part("开合柜门",new Vector3(.42f,.7f,0),new Vector3(.84f,1.4f,.035f),steel,hinge);
   Part("旧铜封条",new Vector3(.44f,.95f,-.025f),new Vector3(.08f,.42f,.025f),brass,hinge);
   Part("录音柜铭牌",new Vector3(.42f,1.22f,-.025f),new Vector3(.40f,.10f,.02f),paper,hinge);
   Part("柜门把手",new Vector3(.71f,.72f,-.08f),new Vector3(.025f,.18f,.09f),brass,hinge);
   // Authored proxy at the cabinet already provides collision; the new visual meshes do not add duplicate colliders.
   var duct=new GameObject("维护支路_风管采集站").transform;duct.SetParent(transform,false);duct.position=BroadcastInquiryRules.Branch+new Vector3(-.75f,0,0);
   Part("通风箱",new Vector3(0,.64f,0),new Vector3(.72f,1.28f,.5f),steel,duct);
   for(int i=0;i<7;i++)Part("风栅_"+i,new Vector3(0,.37f+i*.085f,-.27f),new Vector3(.56f,.026f,.03f),brass,duct);
   var audio=duct.gameObject.AddComponent<AudioSource>();audio.clip=ProceduralAudio.CreateSweep("维护管道风声",95,140,3);audio.loop=true;audio.spatialBlend=1;audio.maxDistance=7;audio.rolloffMode=AudioRolloffMode.Linear;audio.Play();
   branchAudio=audio;
  }
  AudioSource branchAudio;
  void Update(){
   if(!chapter)return;if(door)door.localRotation=Quaternion.Slerp(door.localRotation,Quaternion.Euler(0,Opened?-105:0,0),Time.deltaTime*5);
   if(branchAudio&&ArchiveFrontEnd.Instance)branchAudio.volume=ArchiveFrontEnd.Instance.LiveOptions.ambienceVolume*.14f;
  }
  public bool Interact(bool pressed,bool held,float dt){
   if(AtCabinet&&!Opened){if(pressed){Message=TryOpen()?"封条核对通过，柜门已开启。先采样，再配置录音。":"封存柜缺少开启依据：回看交接单，或调查维护登记并试听东录音区。";}return true;}
   if(!AtBranch){record=0;return false;}
   if(chapter.RunEvidence.environmentRecorded)return true;
   if(!held){record=0;return true;}
   if(record==0&&chapter.Survival){chapter.Survival.BeginRecording(true);chapter.Survival.EmitSound(chapter.PlayerPosition);}
   record+=dt;if(record>=3){chapter.RunEvidence.environmentRecorded=true;chapter.RunEvidence.RecordCompleted(BroadcastInquiryRules.OptionalId);Message="维护风声已收录；撤离后进入声音收藏，可漏收仍通关。";if(ArchiveFrontEnd.Active)ArchiveFrontEnd.Instance.CommitProgress();}return true;
  }
  public bool TryOpen(){
   if(!AtCabinet||!BroadcastInquiryRules.CanOpen(chapter.RunEvidence.clueMask,chapter.SampleMask))return false;
   chapter.RunEvidence.cabinetOpened=true;if(ArchiveFrontEnd.Active)ArchiveFrontEnd.Instance.CommitProgress();return true;
  }
  void OnDestroy(){if(branchAudio&&branchAudio.clip)Destroy(branchAudio.clip);foreach(var m in new[]{steel,brass,paper})if(m)Destroy(m);}
 }
}
