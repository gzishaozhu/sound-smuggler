namespace SoundSmuggler {
 // The final bus accepts the maintenance pulse, carrier, then high-frequency command.
 public sealed class BroadcastFinaleSequence {
  public int Step {get;private set;}
  public bool Ready=>Step==3;
  public float Remaining {get;private set;}
  public bool Tick(float dt,bool paused){
   if(paused||Ready||Step==0)return false;
   Remaining=UnityEngine.Mathf.Max(0,Remaining-UnityEngine.Mathf.Max(0,dt));
   if(Remaining>0)return false;Step=0;return true;
  }
  public bool Submit(int band,int route){
   if(Ready)return true;
   int[] bands={2,1,3};int[] routes={1,0,0};
   if(band!=bands[Step]||route!=routes[Step]){Step=0;Remaining=0;return false;}
   Step++;Remaining=Ready?0:12;return true;
  }
 }
}
