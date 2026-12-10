using System;
using System.IO;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;
namespace SoundSmuggler {
public sealed class ArchiveCraftTest:MonoBehaviour {
 readonly List<string> report=new List<string>();string folder;bool failed;
 void Check(bool ok,string s){report.Add((ok?"PASS ":"FAIL ")+s);failed|=!ok;}
 void Click(string name){foreach(var b in FindObjectsOfType<Button>())if(b.name==name&&b.interactable){b.onClick.Invoke();return;}Check(false,"Missing button "+name);}
 IEnumerator Capture(string name){
  yield return null;var camera=new GameObject("UI validation camera").AddComponent<Camera>();camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=Color.black;
  var canvases=FindObjectsOfType<Canvas>();foreach(var c in canvases){c.renderMode=RenderMode.ScreenSpaceCamera;c.worldCamera=camera;c.planeDistance=.5f;}
  var rt=new RenderTexture(1672,941,24);rt.Create();camera.targetTexture=rt;camera.aspect=1672f/941;Canvas.ForceUpdateCanvases();camera.Render();var previous=RenderTexture.active;RenderTexture.active=rt;
  var tex=new Texture2D(1672,941,TextureFormat.RGB24,false);tex.ReadPixels(new Rect(0,0,1672,941),0,0);tex.Apply();File.WriteAllBytes(Path.Combine(folder,name+".png"),tex.EncodeToPNG());
  RenderTexture.active=previous;camera.targetTexture=null;foreach(var c in canvases){c.renderMode=RenderMode.ScreenSpaceOverlay;c.worldCamera=null;}Destroy(tex);rt.Release();Destroy(rt);Destroy(camera.gameObject);yield return null;
 }
 void Raycasts(){Canvas.ForceUpdateCanvases();foreach(var b in FindObjectsOfType<Button>()){
  var r=b.GetComponent<RectTransform>();var pointer=new PointerEventData(EventSystem.current);pointer.position=RectTransformUtility.WorldToScreenPoint(null,r.TransformPoint(r.rect.center));
  var hits=new List<RaycastResult>();EventSystem.current.RaycastAll(pointer,hits);Check(hits.Count>0&&hits[0].gameObject.GetComponentInParent<Button>()==b,"Raycast "+b.name);
 }}
 IEnumerator Start(){
  folder=Path.Combine(Application.dataPath,"..","CraftValidation");Directory.CreateDirectory(folder);yield return null;
  Click("访客试玩");yield return null;var ui=ArchiveFrontEnd.Instance;Check(ui.IsGuest,"isolated guest data");
  var ledger=ArchiveV20Progression.ForSession(true);
  foreach(var page in new[]{"collection","progress","shop"}){ui.Show(page);yield return null;Raycasts();yield return Capture(page);}
  for(int i=0;i<20;i++)ledger.Complete("UI-TEST-"+i,null,null,3);
  Click("购买选中装备");yield return null;Check(ledger.HasEquipment("recorder_head"),"purchase head");Click("关闭详情");yield return null;
  Click("升级");yield return null;Check(ledger.IsUpgraded("recorder_head"),"upgrade head");Click("关闭详情");yield return null;
  Click("保存预设");yield return null;Check(ledger.HasPreset,"save preset");Click("关闭详情");yield return null;
  Click("装备");yield return null;Check(!ledger.IsEquipped("recorder_head"),"unequip head");Click("关闭详情");yield return null;
  Click("载入预设");yield return null;Check(ledger.IsEquipped("recorder_head"),"load preset");Click("关闭详情");yield return null;
  Click("锁定");yield return null;Check(ledger.IsLocked("recorder_head"),"lock head");Click("关闭详情");yield return null;
  Check(!ledger.Dismantle("recorder_head"),"locked item protected");yield return Capture("equipment_owned");
  ui.RecordSample(1,0);ui.Show("collection");yield return null;Click("播放暂停");yield return null;
  Check(ui.GetComponent<AudioSource>().isPlaying,"real audio playback");yield return Capture("collection_playing");
  Click("播放暂停");Check(!ui.GetComponent<AudioSource>().isPlaying,"pause audio");
  File.WriteAllLines(Path.Combine(folder,"checks.txt"),report);Application.Quit(failed?1:0);
 }
}}
