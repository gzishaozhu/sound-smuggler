using UnityEngine;
namespace SoundSmuggler {
 public sealed class BroadcastDiversionState {
  public int Route {get;private set;}=-1;
  public float Remaining {get;private set;}
  public float Cooldown {get;private set;}
  public bool Start(int route,bool sampled){if(!sampled||route<0||route>1||Cooldown>0)return false;Route=route;Remaining=14;Cooldown=22;return true;}
  public void Tick(float dt,bool paused){if(paused)return;dt=Mathf.Max(0,dt);Remaining=Mathf.Max(0,Remaining-dt);Cooldown=Mathf.Max(0,Cooldown-dt);}
  public bool Masks(int terminal)=>terminal>=0&&terminal<2&&Remaining>0&&Route!=BroadcastRouting.RequiredRoute(terminal);
 }
 public sealed class BroadcastDiversion:MonoBehaviour {
  public static readonly Vector3[] Speakers={new Vector3(-20,.2f,-16),new Vector3(-2,.2f,-16)};
  public readonly BroadcastDiversionState State=new BroadcastDiversionState();
  ChapterExpedition chapter;AudioSource[] audioSources=new AudioSource[2];Light[] lamps=new Light[2];Transform[] flaps=new Transform[2];float pulse;
  Material brass;
  public void Initialize(ChapterExpedition owner){chapter=owner;
   brass=new Material(Shader.Find("Standard"));brass.color=new Color(.38f,.28f,.13f);brass.SetFloat("_Metallic",.7f);
   for(int i=0;i<2;i++){
    var g=new GameObject("广播分流扬声器 "+(i==0?"A":"B"));g.transform.SetParent(transform,false);g.transform.position=Speakers[i];
    ArchiveProp.Place("Recorder",g.transform,Vector3.up*1.1f,Quaternion.identity,.35f);
    var label=new GameObject("线路铭牌").AddComponent<TextMesh>();label.transform.SetParent(g.transform,false);label.transform.localPosition=new Vector3(0,1.75f,-.1f);label.text=i==0?"A":"B";label.characterSize=.12f;label.fontSize=48;label.anchor=TextAnchor.MiddleCenter;label.color=new Color(.9f,.78f,.5f);
    audioSources[i]=g.AddComponent<AudioSource>();audioSources[i].spatialBlend=1;audioSources[i].rolloffMode=AudioRolloffMode.Linear;audioSources[i].minDistance=2;audioSources[i].maxDistance=22;audioSources[i].loop=true;
    lamps[i]=new GameObject("分流状态灯").AddComponent<Light>();lamps[i].transform.SetParent(g.transform,false);lamps[i].transform.localPosition=Vector3.up*1.6f;lamps[i].range=3;lamps[i].color=new Color(.25f,.85f,.7f);
    var flap=GameObject.CreatePrimitive(PrimitiveType.Cube);flap.name="声学继电器挡片";flap.transform.SetParent(g.transform,false);flap.transform.localPosition=new Vector3(0,.95f,0);flap.transform.localScale=new Vector3(.4f,.025f,.3f);flap.GetComponent<Renderer>().sharedMaterial=brass;Destroy(flap.GetComponent<Collider>());flaps[i]=flap.transform;
   }
  }
  public bool Activate(int route,AudioClip clip){if(!clip||!State.Start(route,chapter.SampleMask!=0))return false;audioSources[route].clip=clip;audioSources[route].Play();pulse=0;Emit();return true;}
  void Emit(){if(chapter.Survival)chapter.Survival.EmitSound(Speakers[State.Route]);pulse=2;}
  void Update(){if(!chapter)return;bool paused=ArchiveFrontEnd.Active&&ArchiveFrontEnd.Instance.Paused;State.Tick(Time.deltaTime,paused);
   for(int i=0;i<2;i++){bool active=State.Remaining>0&&State.Route==i;lamps[i].intensity=active?1.3f:.08f;flaps[i].localRotation=Quaternion.Euler(active?65:0,0,0);audioSources[i].volume=.55f*(ArchiveFrontEnd.Active?ArchiveFrontEnd.Instance.LiveOptions.soundVolume:1);if(paused)audioSources[i].Pause();else if(active)audioSources[i].UnPause();else audioSources[i].Stop();}
   if(!paused&&State.Remaining>0){pulse-=Time.deltaTime;if(pulse<=0)Emit();}
  }
  void OnDestroy(){if(brass)Destroy(brass);}
 }
}
