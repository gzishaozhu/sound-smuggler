using System;
using System.Collections;
using System.IO;
using UnityEngine;
using UnityEngine.UI;
namespace SoundSmuggler{
 public class ArchiveEraNavigationTest:MonoBehaviour{
 [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
 static void Boot(){if(Array.Exists(Environment.GetCommandLineArgs(),x=>x=="-erauitest")){var o=new GameObject("Era navigation test");DontDestroyOnLoad(o);o.AddComponent<ArchiveEraNavigationTest>();}}
 IEnumerator Start(){
  yield return new WaitForSecondsRealtime(2);
  var front=ArchiveFrontEnd.Instance;if(!front){Debug.LogError("ERA_UI_FAIL missing front");Application.Quit(2);yield break;}
  string dir=Path.Combine(Application.dataPath,"../EraValidation");Directory.CreateDirectory(dir);
  front.Show("worlds");yield return new WaitForEndOfFrame();
  ScreenCapture.CaptureScreenshot(Path.Combine(dir,"01_Worlds.png"));
  int count=0;Button modern=null;
  foreach(var b in FindObjectsOfType<Button>())if(b.name.StartsWith("选择时代 ")){count++;if(b.name=="选择时代 现代")modern=b;}
  if(count!=9||modern==null){Debug.LogError("ERA_UI_FAIL world cards");Application.Quit(2);yield break;}
  modern.onClick.Invoke();yield return null;front.Show("worldchapters");yield return new WaitForEndOfFrame();
  ScreenCapture.CaptureScreenshot(Path.Combine(dir,"02_ModernChapters.png"));
  int prototypes=0,chapters=0;foreach(var b in FindObjectsOfType<Button>()){
   if(b.name.StartsWith("旧版原型试玩 ")&&b.interactable)prototypes++;
   if(b.name.StartsWith("查看章节 "))chapters++;
  }
  if(prototypes!=3||chapters!=9){Debug.LogError("ERA_UI_FAIL modern chapter plan or prototypes");Application.Quit(2);yield break;}
  front.Show("worlds");yield return null;
  foreach(var b in FindObjectsOfType<Button>())if(b.name=="选择时代 周"){b.onClick.Invoke();break;}
  yield return null;front.Show("worldchapters");yield return new WaitForEndOfFrame();
  ScreenCapture.CaptureScreenshot(Path.Combine(dir,"03_ZhouChapters.png"));
  foreach(var b in FindObjectsOfType<Button>())if(b.name=="正式关卡制作中"&&b.interactable){Debug.LogError("ERA_UI_FAIL unfinished chapter playable");Application.Quit(2);yield break;}
  yield return new WaitForSecondsRealtime(1);
  File.WriteAllText(Path.Combine(dir,"Report.txt"),"PASS: 9 world cards; modern nine formal chapter previews and three distinct legacy prototype entries; Zhou unfinished chapter gated; 3 UI screenshots captured. Does not verify scene gameplay or visual fidelity.");
  Debug.Log("ERA_UI_PASS");Application.Quit();
 }
 }}
