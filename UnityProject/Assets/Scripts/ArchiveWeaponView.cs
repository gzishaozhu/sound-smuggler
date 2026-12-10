using UnityEngine;
namespace SoundSmuggler {
public sealed class ArchiveWeaponView:MonoBehaviour {
 GameObject model;string current;float timeLeft,duration;
 ChapterSurvival owner;
 public void Bind(ChapterSurvival survival){owner=survival;Refresh();}
 public void Swing(float seconds){timeLeft=duration=seconds;Refresh();}
 void Refresh(){string id=owner?owner.CurrentWeapon:"fists";if(current==id)return;current=id;if(model)Destroy(model);if(id=="fists")return;
  var prefab=Resources.Load<GameObject>(ArchiveLoadout.ModelPath(id));if(!prefab)return;
  model=new GameObject("Equipped "+id);model.transform.SetParent(transform,false);Instantiate(prefab,model.transform,false);
  var rs=model.GetComponentsInChildren<Renderer>();if(rs.Length>0){Bounds b=rs[0].bounds;foreach(var r in rs)b.Encapsulate(r.bounds);model.transform.localScale=Vector3.one*(.7f/Mathf.Max(.001f,b.size.y));}
  foreach(var col in model.GetComponentsInChildren<Collider>())Destroy(col);
 }
 void LateUpdate(){
  if(ArchiveFrontEnd.Active&&ArchiveFrontEnd.Instance.Paused)return;Refresh();timeLeft=Mathf.Max(0,timeLeft-Time.deltaTime);
  if(!model)return;var playerView=GetComponent<ArchivePlayerView>();bool third=playerView&&playerView.ThirdPerson;
  float swing=timeLeft>0?Mathf.Sin((1-timeLeft/duration)*Mathf.PI):0;
  model.SetActive(timeLeft>0||current=="projector");
  if(third){var body=GetComponentInParent<CharacterController>();model.transform.position=body.transform.position+body.transform.right*.4f+Vector3.up*.95f+body.transform.forward*.35f;model.transform.rotation=body.transform.rotation*Quaternion.Euler(-30+swing*105,0,-25+swing*65);}
  else{model.transform.localPosition=new Vector3(.32f-swing*.3f,-.45f,.65f);model.transform.localRotation=Quaternion.Euler(-20+swing*95,0,-20+swing*60);}
 }
 void OnDestroy(){if(model)Destroy(model);}
}
}
