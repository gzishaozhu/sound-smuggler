using UnityEngine;
namespace SoundSmuggler {
 public sealed partial class LiyuanRoomLab {
  GameObject listenerGuard; ArchiveModelInstance guardModel; CharacterController guardBody;
  float playerHealth=100f, guardNotice, guardSearch, attackTimer, cloakTime, cloakCooldown, pulseCooldown, guardStun;
  Vector3 guardLastSeen; bool guardAlert; int patrolIndex;
  readonly Vector2[] patrolRoute={new Vector2(-9,-17),new Vector2(-9,-4),new Vector2(9,-4),new Vector2(9,-17)};
  string GuardState(){if(!listenerGuard)return "等待巡听者";return "生命 "+Mathf.CeilToInt(playerHealth)+" · "+(guardStun>0?"巡听者失谐":guardAlert?"巡听者搜索中":cloakTime>0?"静默隐身中":"巡听者巡逻中");}
  void SetupGuard(){
   listenerGuard=new GameObject("巡听者 · Blender 动画模型");
   listenerGuard.transform.position=W(-9,-17,.05f);guardLastSeen=listenerGuard.transform.position;guardNotice=0;
   guardBody=listenerGuard.AddComponent<CharacterController>();guardBody.height=2.15f;guardBody.radius=.34f;guardBody.center=Vector3.up*1.07f;guardBody.stepOffset=.28f;
   guardModel=ArchiveModelInstance.Create(listenerGuard.transform,"Listener",2.15f);
  }
  void UpdateGuard(){
   if(!listenerGuard||paused||freeMouse)return;
   float dt=Time.deltaTime;cloakTime=Mathf.Max(0,cloakTime-dt);cloakCooldown=Mathf.Max(0,cloakCooldown-dt);pulseCooldown=Mathf.Max(0,pulseCooldown-dt);guardStun=Mathf.Max(0,guardStun-dt);attackTimer=Mathf.Max(0,attackTimer-dt);
   if(Input.GetKeyDown(KeyCode.C)){if(cloakCooldown<=0){cloakTime=5;cloakCooldown=20;guardAlert=false;guardNotice=0;Say("静默隐身 5 秒。奔跑、录音或干扰会提前暴露。");}else Say("隐身还需冷却 "+Mathf.CeilToInt(cloakCooldown)+" 秒");}
   if(Input.GetKeyDown(KeyCode.F)){if(pulseCooldown<=0&&phase>0){pulseCooldown=12;cloakTime=0;if(Vector3.Distance(player.transform.position,listenerGuard.transform.position)<7){guardStun=4;guardAlert=false;Say("录音脉冲命中：巡听者失谐 4 秒，趁机绕行。");}else Say("脉冲未命中：距离超过 7 米。");}else Say(phase==0?"先录下第一段声音，才能发出干扰脉冲。":"干扰还需冷却 "+Mathf.CeilToInt(pulseCooldown)+" 秒");}
   if(guardStun>0){guardModel.Animate("Hurt");return;}
   float dist=Vector3.Distance(player.transform.position,listenerGuard.transform.position);Vector3 to=player.transform.position-listenerGuard.transform.position;
   bool noisy=Input.GetKey(KeyCode.LeftShift)&&new Vector2(player.velocity.x,player.velocity.z).magnitude>2;
   if(noisy||record>0||replay.isPlaying)cloakTime=0;
   bool visual=cloakTime<=0&&dist<12&&Vector3.Dot(listenerGuard.transform.forward,to.normalized)>.35f&&!Physics.Linecast(listenerGuard.transform.position+Vector3.up*1.4f,player.transform.position+Vector3.up*1.1f,~(1<<2),QueryTriggerInteraction.Ignore);
   bool heard=cloakTime<=0&&((noisy&&dist<9)||(record>0&&dist<13)||(replay.isPlaying&&dist<10));
   if(visual||heard){guardAlert=true;guardLastSeen=player.transform.position;guardNotice=visual?3:1.7f;guardSearch=4;}
   guardNotice=Mathf.Max(0,guardNotice-dt);
   Vector3 target;if(guardAlert){target=guardLastSeen;if(guardNotice<=0){guardSearch-=dt;if(guardSearch<=0){guardAlert=false;patrolIndex=0;}}}
   else {var p=patrolRoute[patrolIndex];target=W(p.x,p.y,.05f);if(Vector3.Distance(listenerGuard.transform.position,target)<1)patrolIndex=(patrolIndex+1)%patrolRoute.Length;}
   Vector3 flat=target-listenerGuard.transform.position;flat.y=0;
   if(flat.magnitude>.45f){listenerGuard.transform.rotation=Quaternion.Slerp(listenerGuard.transform.rotation,Quaternion.LookRotation(flat),dt*5);guardBody.Move((flat.normalized*(guardAlert?2.25f:1.25f)+Vector3.down*2)*dt);guardModel.Animate("Walk");}else guardModel.Animate("Idle");
   if(visual&&dist<2.1f&&attackTimer<=0){attackTimer=1.35f;playerHealth=Mathf.Max(0,playerHealth-25);guardModel.Animate("Attack");Say("巡听者击中你：生命 -25。利用柱廊和转角脱离视线。");}
   if(playerHealth<=0){playerHealth=100;player.enabled=false;player.transform.position=W(0,-49,.2f);player.enabled=true;phase=0;record=0;guardAlert=false;guardNotice=0;guardBody.enabled=false;listenerGuard.transform.position=W(-9,-17,.05f);guardBody.enabled=true;Say("返回南门检查点。已归档收藏不丢失，本次录音需要重来。");}
  }
 }
}
