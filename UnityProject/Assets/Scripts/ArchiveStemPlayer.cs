using UnityEngine;
using UnityEngine.UI;
namespace SoundSmuggler {
// Own generated test composition. All tracks share one sample clock, length and DSP start.
public sealed class ArchiveStemPlayer:MonoBehaviour {
 public const float Duration=12;
 public const int Rate=24000;
 readonly AudioSource[] tracks=new AudioSource[3];readonly bool[] muted=new bool[3];
 double start;float offset;bool playing;int solo=-1;Text status;Slider scrub;
 public bool Playing=>playing;
 public float Position=>playing?Mathf.Min(Duration,offset+(float)System.Math.Max(0,AudioSettings.dspTime-start)):offset;
 public int Solo=>solo;
 public bool IsMuted(int n)=>muted[n];
 public AudioSource Track(int n)=>tracks[n];
 public void Initialize(){
  for(int n=0;n<3;n++){
   var go=new GameObject("同步音轨"+n);go.transform.SetParent(transform,false);var a=go.AddComponent<AudioSource>();tracks[n]=a;
   a.playOnAwake=false;a.ignoreListenerPause=true;a.spatialBlend=0;a.loop=false;
   a.clip=AudioClip.Create("原创测试轨"+n,(int)(Duration*Rate),1,Rate,false);a.clip.SetData(Generate(n),0);
  }ApplyVolumes();
 }
 public static float[] Generate(int track){
  var data=new float[(int)(Duration*Rate)];int[] melody={0,4,7,12,7,4,2,5,9,12,9,5,0,4,7,9,7,4,2,0,2,4,7,0};
  for(int i=0;i<data.Length;i++){
   float t=(float)i/Rate,beat=t%.5f,envelope=Mathf.Sin(Mathf.PI*Mathf.Clamp01(beat/.5f));
   if(track==0){int note=melody[Mathf.Min(23,(int)(t*2))];float frequency=261.6256f*Mathf.Pow(2,note/12f);data[i]=.22f*envelope*Mathf.Sin(2*Mathf.PI*frequency*t);}
   else if(track==1){float frequency=65.406f*Mathf.Pow(2,((int)(t/3)%2==0?0:5)/12f);data[i]=.20f*envelope*Mathf.Sin(2*Mathf.PI*frequency*t);}
   else {float phase=t%.5f;data[i]=.16f*Mathf.Exp(-phase*22)*Mathf.Sin(2*Mathf.PI*(70*phase+24*(1-Mathf.Exp(-phase*8))));}
  }return data;
 }
 void ApplyVolumes(){for(int n=0;n<3;n++)if(tracks[n])tracks[n].volume=muted[n]||(solo>=0&&solo!=n)?0:ArchiveV20Progression.ForSession(ArchiveFrontEnd.Instance&&ArchiveFrontEnd.Instance.IsGuest).Options.soundVolume;}
 public void ToggleMute(int n){if(n<0||n>2)return;muted[n]=!muted[n];ApplyVolumes();}
 public void ToggleSolo(int n){if(n<0||n>2)return;solo=solo==n?-1:n;ApplyVolumes();}
 public void Ensemble(){solo=-1;for(int n=0;n<3;n++)muted[n]=false;ApplyVolumes();}
 public void Toggle(){if(playing){offset=Position;StopTracks();playing=false;}else{if(offset>=Duration)offset=0;Schedule();}}
 public void Seek(float seconds){bool resume=playing;StopTracks();offset=Mathf.Clamp(seconds,0,Duration);playing=false;if(resume&&offset<Duration)Schedule();}
 void Schedule(){start=AudioSettings.dspTime+.08;for(int n=0;n<3;n++){tracks[n].timeSamples=Mathf.Min(tracks[n].clip.samples-1,Mathf.RoundToInt(offset*Rate));tracks[n].PlayScheduled(start);}playing=true;}
 void StopTracks(){foreach(var a in tracks)if(a)a.Stop();}
 public void Bind(Text label,Slider slider){status=label;scrub=slider;}
 void Update(){if(playing&&Position>=Duration){StopTracks();playing=false;offset=Duration;}if(scrub)scrub.SetValueWithoutNotify(Position);if(status)status.text=Position.ToString("0.0")+" / 12 秒 · "+(playing?"播放中":"暂停")+"\n"+string.Join("  ",new[]{State(0),State(1),State(2)});}
 string State(int n)=>new[]{"旋律","低音","节奏"}[n]+(muted[n]?"静音":solo>=0&&solo!=n?"停声":"发声");
 void OnDestroy(){StopTracks();foreach(var a in tracks)if(a&&a.clip)Destroy(a.clip);}
}
}
