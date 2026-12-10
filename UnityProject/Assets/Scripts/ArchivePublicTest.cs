using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.UI;
namespace SoundSmuggler {
public sealed class ArchivePublicTest:MonoBehaviour {
 readonly List<string> report=new List<string>();bool failed;string folder;
 [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]static void Boot(){if(Array.Exists(Environment.GetCommandLineArgs(),x=>x=="-publictest"))new GameObject("Public systems validation").AddComponent<ArchivePublicTest>();}
 void Check(bool ok,string name){report.Add((ok?"PASS ":"FAIL ")+name);failed|=!ok;}
 void Click(string name){foreach(var button in FindObjectsOfType<Button>())if(button.name==name&&button.interactable){button.onClick.Invoke();return;}Check(false,"Missing button "+name);}
 IEnumerator Capture(string name){
  yield return null;var camera=new GameObject("Public capture").AddComponent<Camera>();camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=Color.black;
  var canvases=FindObjectsOfType<Canvas>();foreach(var c in canvases){c.renderMode=RenderMode.ScreenSpaceCamera;c.worldCamera=camera;c.planeDistance=.5f;}
  var rt=new RenderTexture(1672,941,24);rt.Create();camera.targetTexture=rt;camera.aspect=1672f/941;Canvas.ForceUpdateCanvases();camera.Render();
  var old=RenderTexture.active;RenderTexture.active=rt;var texture=new Texture2D(1672,941,TextureFormat.RGB24,false);texture.ReadPixels(new Rect(0,0,1672,941),0,0);texture.Apply();File.WriteAllBytes(Path.Combine(folder,name+".png"),texture.EncodeToPNG());
  RenderTexture.active=old;camera.targetTexture=null;foreach(var c in canvases){c.renderMode=RenderMode.ScreenSpaceOverlay;c.worldCamera=null;}Destroy(texture);rt.Release();Destroy(rt);Destroy(camera.gameObject);yield return null;
 }
 IEnumerator Start(){
  folder=Path.Combine(Application.dataPath,"..","PublicValidation");Directory.CreateDirectory(folder);yield return null;yield return null;
  Click("访客试玩");yield return null;var ui=ArchiveFrontEnd.Instance;var ledger=ArchiveV20Progression.ForSession(true);
  for(int n=0;n<12;n++)ledger.Complete("PUBLIC-TEST"+n,null,null,1);
  ui.Show("shop");yield return null;int coins=ledger.Coins;Click("购买选中装备");yield return null;
  Check(ledger.Coins==coins,"Confirmation does not debit");Click("确认操作");yield return null;Check(ledger.HasEquipment("recorder_head")&&ledger.Coins==coins-200,"Confirmed purchase");Click("关闭详情");yield return null;
  Click("真实商品3");yield return null;Check(GameObject.Find("拆解")&&!GameObject.Find("拆解").GetComponent<Button>().interactable,"Consumable cannot dismantle");yield return Capture("shop");
  ledger.EquipWeapon("blade");ledger.EquipSkill(0,"cloak");ledger.SavePreset();ledger.EquipWeapon("fists");Check(ledger.LoadPreset()&&ledger.MeleeWeapon=="blade","Full preset applies");
  ui.Show("progress");yield return null;for(int i=0;i<9;i++)Check(GameObject.Find("完整时代"+i),"Nine era selection "+i);yield return Capture("progress");
  Click("完整时代0");yield return null;Click("章节档案0");yield return null;Check(!GameObject.Find("确认操作"),"Unbuilt chapter no launch button");Click("关闭详情");yield return null;
  ui.Show("collection");yield return null;Click("分轨播放器");yield return null;var player=FindObjectOfType<ArchiveStemPlayer>();
  Check(player&&player.Track(0).clip.samples==player.Track(1).clip.samples,"Equal installed tracks");Click("三轨播放");yield return new WaitForSecondsRealtime(.3f);
  Check(player.Playing&&player.Position>0,"Playback runs while menu paused");Click("三轨播放");float before=player.Position;yield return new WaitForSecondsRealtime(.2f);Check(player.Position==before,"Shared pause clock");
  player.Seek(5);Check(player.Position==5,"Scrub seeks all tracks");player.ToggleSolo(1);Check(player.Solo==1&&player.Track(0).volume==0&&player.Track(1).volume>0,"Solo routing");
  player.Ensemble();Check(player.Solo==-1&&player.Track(0).volume>0,"Ensemble routing");yield return Capture("stem_player");Click("关闭详情");yield return null;Check(!FindObjectOfType<ArchiveStemPlayer>(),"Closing destroys all tracks");
  ui.Show("bestiary");yield return null;Click("猎犬卡");yield return null;Check(GameObject.Find("守卫批准设计图")&&!FindObjectOfType<ArchiveModelPreview>(),"Guard uses approved design not model");yield return Capture("guard_design");
  report.Add(failed?"RESULT FAIL":"RESULT PASS");File.WriteAllLines(Path.Combine(folder,"Report.txt"),report);Application.Quit(failed?2:0);
 }
}
}
