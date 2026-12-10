using UnityEngine;
namespace SoundSmuggler {
 public static class BroadcastDeviceRules {
  public const string Id="MOD-LEGACY-02-DEVICE-RELAY";
  public static readonly Vector3 Position=new Vector3(-7,.2f,-21.2f);
  public static bool Unlock(int clues,int band,int rhythm,int strength,int route,bool guardDown)=>guardDown||((clues&2)!=0&&band==2&&rhythm==1&&strength==1&&route==1);
  public static int Stars(ArchiveRunEvidence e){if(e==null||!e.extracted)return 0;int optional=(e.environmentRecorded?1:0)+(e.deviceRecorded?1:0);return optional==2&&(e.clueMask&15)==15?3:optional>0?2:1;}
 }
 public sealed class BroadcastTrapWindow {
  public float Warning {get;private set;} public float Cooldown {get;private set;}
  public bool Tick(float dt,bool near,bool disabled,bool paused){
   if(paused)return false;dt=Mathf.Max(0,dt);Cooldown=Mathf.Max(0,Cooldown-dt);
   if(disabled||!near||Cooldown>0){Warning=0;return false;}
   Warning+=dt;if(Warning<1.4f)return false;Warning=0;Cooldown=6;return true;
  }
 }
 public sealed class BroadcastOptionalDevice:MonoBehaviour {
  ChapterExpedition chapter;float recording;Material metal,signal;Transform lid;AudioSource relayAudio;readonly BroadcastTrapWindow trap=new BroadcastTrapWindow();
  public string Message {get;private set;}public string TakeMessage(){var s=Message;Message="";return s;}
  public bool Near=>chapter&&Vector3.Distance(chapter.PlayerPosition,BroadcastDeviceRules.Position)<1.35f;
  public string Prompt=>!Near?"":chapter.RunEvidence.deviceRecorded?"设备节拍已收入本局档案":!chapter.RunEvidence.trapDisabled?"维修旁路：按交互关闭声压报警；无记录时可绕开侧台":!chapter.RunEvidence.deviceUnlocked?"设备声匣：按交互核对维修依据或击倒驻守猎犬":"按住交互收录设备节拍 "+Mathf.RoundToInt(recording/3*100)+"%";
  GameObject Cube(string name,Vector3 p,Vector3 scale,Material m){var g=GameObject.CreatePrimitive(PrimitiveType.Cube);g.name=name;g.transform.SetParent(transform,false);g.transform.position=p;g.transform.localScale=scale;g.GetComponent<Renderer>().sharedMaterial=m;Destroy(g.GetComponent<Collider>());return g;}
  void Start(){
   chapter=GetComponent<ChapterExpedition>();metal=new Material(Shader.Find("Standard")){color=new Color(.14f,.17f,.16f)};signal=new Material(Shader.Find("Standard")){color=new Color(.73f,.43f,.15f)};
   var p=BroadcastDeviceRules.Position;
   Cube("东侧继电声匣",p+new Vector3(.85f,.55f,0),new Vector3(.65f,1.1f,.5f),metal);
   lid=Cube("设备声匣检修盖",p+new Vector3(.85f,.90f,-.29f),new Vector3(.61f,.4f,.035f),signal).transform;
   for(int i=0;i<5;i++)Cube("节拍继电器_"+i,p+new Vector3(.63f+i*.11f,.5f,-.29f),new Vector3(.06f,.18f,.03f),signal);
   Cube("声压陷阱可见警戒边",p+new Vector3(0,.02f,0),new Vector3(1.4f,.015f,.12f),signal);
   var speaker=new GameObject("继电节拍空间声源");speaker.transform.SetParent(transform,false);speaker.transform.position=p+Vector3.up*.7f;relayAudio=speaker.AddComponent<AudioSource>();relayAudio.clip=new AcousticRecipe{band=2,rhythm=1,intensity=1}.Clip(true);relayAudio.loop=true;relayAudio.spatialBlend=1;relayAudio.minDistance=1;relayAudio.maxDistance=5;relayAudio.rolloffMode=AudioRolloffMode.Linear;relayAudio.volume=.14f;relayAudio.Play();
  }
  void Update(){
   if(relayAudio&&ArchiveFrontEnd.Active)relayAudio.volume=.14f*ArchiveFrontEnd.Instance.LiveOptions.soundVolume;
   if(!chapter||!chapter.IsRunActive)return;
   if(lid)lid.localRotation=Quaternion.Slerp(lid.localRotation,Quaternion.Euler(chapter.RunEvidence.deviceUnlocked?-70:0,0,0),Time.deltaTime*4);
   if(!Near)recording=0;
   bool hit=trap.Tick(Time.deltaTime,Near,chapter.RunEvidence.trapDisabled,chapter.AutomatedTraversal);
   signal.color=trap.Warning>0?Color.Lerp(new Color(.73f,.43f,.15f),new Color(.95f,.12f,.04f),trap.Warning/1.4f):new Color(.73f,.43f,.15f);
   if(trap.Warning>0)Message="声压报警蓄能！离开铜色警戒边，或用维修记录关闭。";
   if(hit&&chapter.Survival){recording=0;chapter.Survival.ReceiveDamage(12,"声压报警：生命 -12；可绕路或凭维修记录关闭。");chapter.Survival.EmitSound(BroadcastDeviceRules.Position);}
  }
  public bool Interact(bool pressed,bool held,float dt){
   if(!Near){recording=0;return false;}if(chapter.RunEvidence.deviceRecorded)return true;
   var e=chapter.RunEvidence;bool down=chapter.SupportingActors&&chapter.SupportingActors.CombatTarget&&chapter.SupportingActors.CombatTarget.Downed;
   if(!e.trapDisabled){if(pressed){if((e.clueMask&2)!=0||down){e.trapDisabled=true;Message="声压报警已关闭；请检查设备声匣。";Save();}else Message="未取得维修依据：到东段工作台阅读记录，或先击倒驻守猎犬。";}return true;}
   if(!e.deviceUnlocked){if(pressed){if(BroadcastDeviceRules.Unlock(e.clueMask,chapter.SelectedBand,chapter.SelectedRhythm,chapter.SelectedIntensity,chapter.BroadcastRoute,down)){e.deviceUnlocked=true;Message=down?"驻守解除，声匣已开启。":"维修核对通过：中频脉冲、轻声旁路打开声匣。";Save();}else Message="需维修记录与中频、脉冲、轻声、B旁路；也可击倒猎犬后开启。";}return true;}
   if(!held){recording=0;return true;}if(recording==0&&chapter.Survival){chapter.Survival.BeginRecording(true);chapter.Survival.EmitSound(chapter.PlayerPosition);}recording+=Mathf.Max(0,dt);
   if(recording>=3){e.deviceRecorded=true;e.RecordCompleted(BroadcastDeviceRules.Id);Message="设备节拍已收录；撤离后进入收藏，不是主线必需品。";Save();}return true;
  }
  void Save(){if(ArchiveFrontEnd.Active)ArchiveFrontEnd.Instance.CommitProgress();}
  void OnDestroy(){if(relayAudio&&relayAudio.clip)Destroy(relayAudio.clip);if(metal)Destroy(metal);if(signal)Destroy(signal);}
 }
}
