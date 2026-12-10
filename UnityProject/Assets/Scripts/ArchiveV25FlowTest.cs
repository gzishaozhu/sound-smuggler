using System;
using System.Collections;
using System.IO;
using UnityEngine;
using UnityEngine.UI;
namespace SoundSmuggler {
 public sealed class ArchiveV25FlowTest:MonoBehaviour {
  [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
  static void Boot(){if(Array.Exists(Environment.GetCommandLineArgs(),a=>a=="-v25flowcheck"))new GameObject("V25 entry verification").AddComponent<ArchiveV25FlowTest>();}
  IEnumerator Start(){
   yield return null;yield return null;
   var front=ArchiveFrontEnd.Instance;if(!front){Debug.LogError("V25_FLOW_FAIL front end missing");Application.Quit(1);yield break;}
   front.Show("lobby");Button entry=null;
   foreach(var button in FindObjectsOfType<Button>())if(button.name=="周代第一章 · 庭前初声"){entry=button;break;}
   if(!entry){Debug.LogError("V25_FLOW_FAIL chapter button missing");Application.Quit(1);yield break;}
   entry.onClick.Invoke();yield return new WaitForSecondsRealtime(5);
   bool room=FindObjectOfType<LiyuanRoomLab>()!=null;
   bool listener=GameObject.Find("巡听者 · Blender 动画模型")!=null;
   bool player=GameObject.Find("Blender player gameplay model")!=null;
   string report="MENU_TO_CHAPTER "+(room?"PASS":"FAIL")+"\nBLENDER_LISTENER "+(listener?"PASS":"FAIL")+"\nBLENDER_PLAYER "+(player?"PASS":"FAIL")+"\n";
   File.WriteAllText(Path.Combine(Application.dataPath,"../EntryValidation.txt"),report);Debug.Log("V25_FLOW "+report.Replace('\n',' '));Application.Quit(room&&listener&&player?0:1);
  }
 }
}
