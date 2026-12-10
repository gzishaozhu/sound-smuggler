using UnityEngine;
namespace SoundSmuggler {
 public sealed class ArchiveCombatTarget:MonoBehaviour {
  public int Health {get;private set;}
  public int MaxHealth {get;private set;}
  public string Title {get;private set;}
  public bool Downed=>Health<=0;
  public float AimHeight {get;private set;}
  Transform visual;Quaternion restRotation;Vector3 restPosition;float collapse,flashUntil;bool flashing;
  public void Initialize(string title,int health,float height,Transform model){Title=title;Health=MaxHealth=health;AimHeight=height;visual=model;}
  public bool CanHit(Transform attacker,Vector3 facing,float range){
   if(Downed||!attacker)return false;Vector3 delta=transform.position-attacker.position;
   if(delta.magnitude>range||Mathf.Abs(delta.y)>1.7f)return false;
   delta.y=0;facing.y=0;if(delta.sqrMagnitude>.001f&&Vector3.Dot(facing.normalized,delta.normalized)<.65f)return false;
   Vector3 from=attacker.position+Vector3.up,to=transform.position+Vector3.up*AimHeight;
   foreach(var hit in Physics.RaycastAll(from,(to-from).normalized,(to-from).magnitude,~0,QueryTriggerInteraction.Ignore))
    if(!hit.transform.IsChildOf(attacker)&&hit.transform!=attacker&&!hit.transform.IsChildOf(transform)&&hit.transform!=transform)return false;
   return true;
  }
  public bool Damage(int amount){if(Downed||amount<=0)return false;Health=Mathf.Max(0,Health-amount);
   var block=new MaterialPropertyBlock();block.SetColor("_Color",new Color(1,.5f,.2f));foreach(var r in GetComponentsInChildren<Renderer>())r.SetPropertyBlock(block);flashUntil=Time.time+.15f;flashing=true;
   if(Downed){var controller=GetComponent<CharacterController>();if(controller)controller.enabled=false;
    foreach(var animation in GetComponentsInChildren<Animation>()){animation.Stop();animation.enabled=false;}
    if(visual){restRotation=visual.localRotation;restPosition=visual.localPosition;}
   }
   return true;
  }
  void Update(){if(ArchiveFrontEnd.Active&&ArchiveFrontEnd.Instance.Paused)return;if(flashing&&Time.time>=flashUntil){foreach(var r in GetComponentsInChildren<Renderer>())r.SetPropertyBlock(null);flashing=false;}if(!Downed||!visual)return;collapse=Mathf.Min(1,collapse+Time.deltaTime*2.5f);visual.localRotation=Quaternion.Slerp(restRotation,Quaternion.Euler(0,0,-80)*restRotation,collapse);visual.localPosition=restPosition+Vector3.up*.12f*collapse;}
 }
}
