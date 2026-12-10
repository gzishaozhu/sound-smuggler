using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
namespace SoundSmuggler {
 // Inspect existing normal-entry actors. This probe never instantiates or relocates a guard.
 public sealed class BroadcastActorEntryAudit:MonoBehaviour {
  IEnumerator Start(){
   var c=GetComponent<ChapterExpedition>();float timeout=Time.realtimeSinceStartup+35;
   while((!c.Survival||!c.SupportingActors||!c.SupportingActors.Ready||!ArchiveFrontEnd.Active||ArchiveFrontEnd.Instance.IsLoading)&&Time.realtimeSinceStartup<timeout)yield return null;
   yield return new WaitForSeconds(2);
   string folder=Path.Combine(Application.dataPath,"..","ActorEntryValidation");Directory.CreateDirectory(folder);
   var lines=new List<string>{"Normal launch; no -chaptertest, no test actor spawn, no actor relocation.","Inspection camera images are not player-approach recordings."};bool ok=!c.AutomatedTraversal&&c.SupportingActors&&c.SupportingActors.Ready;
   foreach(var title in new[]{"巡听者监管者","静默猎犬","校音员"}){
    var actor=GameObject.Find(title);if(!actor){ok=false;lines.Add("FAIL Missing "+title);continue;}
    var renderers=actor.GetComponentsInChildren<Renderer>();bool has=renderers.Length>0;Bounds bounds=has?renderers[0].bounds:new Bounds(actor.transform.position,Vector3.zero);
    foreach(var r in renderers){bounds.Encapsulate(r.bounds);has&=r.enabled&&!r.forceRenderingOff;foreach(var m in r.sharedMaterials)has&=m&&m.shader&&m.shader.isSupported;}
    bool size=bounds.size.y>.3f&&bounds.size.y<3;bool floor=Physics.Raycast(actor.transform.position+Vector3.up*.25f,Vector3.down,out var hit,1.8f,~0,QueryTriggerInteraction.Ignore);
    lines.Add((has&&size&&floor?"PASS ":"FAIL ")+title+" position="+actor.transform.position+" bounds="+bounds.size+" renderers="+renderers.Length+" grounded="+floor+" collider="+(floor?hit.collider.name:"none"));ok&=has&&size&&floor;
    var eye=new GameObject("Actor audit inspection camera").AddComponent<Camera>();eye.transform.position=bounds.center+new Vector3(2.2f,1,2.5f);eye.transform.LookAt(bounds.center);eye.fieldOfView=40;eye.nearClipPlane=.05f;
    var target=new RenderTexture(960,720,24);eye.targetTexture=target;eye.Render();var previous=RenderTexture.active;RenderTexture.active=target;var tex=new Texture2D(960,720,TextureFormat.RGB24,false);tex.ReadPixels(new Rect(0,0,960,720),0,0);tex.Apply();File.WriteAllBytes(Path.Combine(folder,title+".png"),tex.EncodeToPNG());RenderTexture.active=previous;eye.targetTexture=null;Destroy(tex);target.Release();Destroy(target);Destroy(eye.gameObject);
   }
   var first=c.Survival?c.Survival.EnemyPosition:Vector3.zero;yield return new WaitForSeconds(2);float travel=c.Survival?Vector3.Distance(first,c.Survival.EnemyPosition):0;lines.Add("Normal listener movement over two seconds: "+travel+" m; state="+(c.Survival?c.Survival.State:"missing"));bool patrol=travel>.05f;ok&=patrol;lines.Add((patrol?"PASS":"FAIL")+" Normal patrol changes position");
   lines.Add("RESULT="+(ok?"PASS":"FAIL"));File.WriteAllLines(Path.Combine(folder,"Report.txt"),lines);Application.Quit(ok?0:2);
  }
 }
}
