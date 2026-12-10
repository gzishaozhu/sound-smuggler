using UnityEngine;
using UnityEngine.UI;

namespace SoundSmuggler {
 internal sealed class ArchiveCollectionSeekDisplay:MonoBehaviour {
  Slider slider;
  AudioSource source;
  AudioClip clip;
  AudioClip preview;
  AudioClip shownClip;
  Text clock;
  int shownSecond=-1;
  internal void Bind(Slider control,AudioSource player,AudioClip song,AudioClip fragment,Text label){slider=control;source=player;clip=song;preview=fragment;clock=label;Update();}
  static string Stamp(int seconds)=>$"{seconds/60:00}:{seconds%60:00}";
  void Update(){
   if(!slider||!source||!clip)return;
   var current=preview&&source.clip==preview?preview:clip;
   if(shownClip!=current){shownClip=current;shownSecond=-1;slider.SetValueWithoutNotify(0);slider.maxValue=current.length;}
   float elapsed=source.clip==current?source.time:0;
   slider.SetValueWithoutNotify(elapsed);
   int second=Mathf.FloorToInt(elapsed);
   if(clock&&second!=shownSecond){
    shownSecond=second;
    clock.text=Stamp(second)+" / "+Stamp(Mathf.FloorToInt(current.length));
   }
  }
 }
}
