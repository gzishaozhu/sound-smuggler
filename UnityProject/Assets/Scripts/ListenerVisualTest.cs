using System;
using System.IO;
using System.Collections;
using UnityEngine;
namespace SoundSmuggler {
 public sealed class ListenerVisualTest:MonoBehaviour {
  [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)] static void Boot(){if(Array.IndexOf(Environment.GetCommandLineArgs(),"-listenervisualtest")>=0){var g=new GameObject("Listener visual validation");g.AddComponent<ListenerVisualTest>();DontDestroyOnLoad(g);}}
  IEnumerator Start(){
   float deadline=Time.realtimeSinceStartup+45;ChapterExpedition c=null;
   while(Time.realtimeSinceStartup<deadline){c=FindObjectOfType<ChapterExpedition>();if(c&&c.Survival&&c.Survival.HasEnemy)break;yield return null;}
   if(!c||!c.Survival||!c.Survival.HasEnemy){Debug.LogError("LISTENER_VISUAL_TEST missing actor");Application.Quit(2);yield break;}
   yield return new WaitForSecondsRealtime(2);
   var actor=GameObject.Find("Listener visual anchor");var rs=actor.GetComponentsInChildren<Renderer>();
   Bounds bounds=rs[0].bounds;foreach(var r in rs)bounds.Encapsulate(r.bounds);
   Vector3 initial=c.Survival.EnemyPosition;
   bool correct=bounds.size.y>1.7f&&bounds.size.y<2.4f;
   string folder=Path.Combine(Application.dataPath,"..","ActorValidation");Directory.CreateDirectory(folder);
   var cam=Camera.main;Vector3 oldPosition=cam.transform.position;Quaternion oldRotation=cam.transform.rotation;
   // Observer camera only: enemy remains on its normal patrol and is never teleported.
   cam.transform.position=initial+new Vector3(0,1.4f,-4);cam.transform.LookAt(initial+Vector3.up);
   var rt=new RenderTexture(1600,900,24);var previous=RenderTexture.active;cam.targetTexture=rt;cam.Render();RenderTexture.active=rt;
   var tex=new Texture2D(1600,900,TextureFormat.RGB24,false);tex.ReadPixels(new Rect(0,0,1600,900),0,0);tex.Apply();File.WriteAllBytes(Path.Combine(folder,"listener_patrol.png"),tex.EncodeToPNG());
   cam.targetTexture=null;RenderTexture.active=previous;rt.Release();Destroy(rt);Destroy(tex);cam.transform.SetPositionAndRotation(oldPosition,oldRotation);
   yield return new WaitForSecondsRealtime(2);
   Bounds later=rs[0].bounds;foreach(var r in rs)later.Encapsulate(r.bounds);
   bool stable=later.size.y>1.7f&&later.size.y<2.4f;bool moved=Vector3.Distance(initial,c.Survival.EnemyPosition)>.05f;
   File.WriteAllLines(Path.Combine(folder,"checks.txt"),new[]{"Height after animation: "+bounds.size.y,"Height after patrol: "+later.size.y,"Normal AI moved: "+moved,"RESULT="+(correct&&stable&&moved?"PASS":"FAIL"),"Camera observation capture; not a manual encounter test."});Application.Quit(correct&&stable&&moved?0:2);
  }
 }
}
