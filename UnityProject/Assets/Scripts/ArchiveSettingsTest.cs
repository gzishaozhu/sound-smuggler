using System;
using System.IO;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
namespace SoundSmuggler {
public sealed class ArchiveSettingsTest:MonoBehaviour {
 List<string> results=new List<string>();bool failed;string folder;
 void Check(bool ok,string s){results.Add((ok?"PASS ":"FAIL ")+s);failed|=!ok;}
 void Click(string name){foreach(var b in FindObjectsOfType<Button>())if(b.name==name&&b.interactable){b.onClick.Invoke();return;}Check(false,"Missing "+name);}
 void Slide(string name,float v){foreach(var s in FindObjectsOfType<Slider>())if(s.name==name){s.value=v;return;}Check(false,"Missing slider "+name);}
 IEnumerator Capture(string name){
  yield return null;var camera=new GameObject("Settings validation camera").AddComponent<Camera>();camera.clearFlags=CameraClearFlags.SolidColor;
  var canvases=FindObjectsOfType<Canvas>();foreach(var c in canvases){c.renderMode=RenderMode.ScreenSpaceCamera;c.worldCamera=camera;c.planeDistance=.5f;}
  var rt=new RenderTexture(1672,941,24);rt.Create();camera.targetTexture=rt;camera.aspect=1672f/941;Canvas.ForceUpdateCanvases();camera.Render();var previous=RenderTexture.active;RenderTexture.active=rt;
  var tex=new Texture2D(1672,941,TextureFormat.RGB24,false);tex.ReadPixels(new Rect(0,0,1672,941),0,0);tex.Apply();File.WriteAllBytes(Path.Combine(folder,name+".png"),tex.EncodeToPNG());
  RenderTexture.active=previous;camera.targetTexture=null;foreach(var c in canvases){c.renderMode=RenderMode.ScreenSpaceOverlay;c.worldCamera=null;}Destroy(tex);rt.Release();Destroy(rt);Destroy(camera.gameObject);yield return null;
 }
 IEnumerator Start(){folder=Path.Combine(Application.dataPath,"..","SettingsValidation");Directory.CreateDirectory(folder);yield return null;
  Click("访客试玩");yield return null;var ui=ArchiveFrontEnd.Instance;var ledger=ArchiveV20Progression.ForSession(true);Check(ui.IsGuest,"Guest isolation");Click("设置");yield return null;
  yield return Capture("01_audio");float original=ledger.Options.masterVolume;Slide("主音量",.42f);Check(Mathf.Approximately(AudioListener.volume,.42f),"Live audio preview");Check(Mathf.Approximately(ledger.Options.masterVolume,original),"Draft not saved");
  Click("取消设置");yield return null;Check(Mathf.Approximately(AudioListener.volume,original),"Cancel restores audio");
  Click("设置");yield return null;Slide("主音量",.65f);Click("应用设置");Check(Mathf.Approximately(ledger.Options.masterVolume,.65f),"Apply persists options");
  Click("设置分类1");yield return null;yield return Capture("02_video");Slide("环境亮度",1.2f);Check(Mathf.Approximately(RenderSettings.ambientIntensity,1.2f),"Brightness preview");
  Click("分辨率");yield return null;Click("应用设置");yield return new WaitForSecondsRealtime(1);Check(GameObject.Find("保留显示设置")!=null,"Display confirmation");Click("恢复原显示");yield return new WaitForSecondsRealtime(1);Check(ledger.Options.width==1600,"Display revert preserves stored resolution");
  Click("设置分类2");yield return null;yield return Capture("03_controls");Slide("视角灵敏度",1.6f);Slide("视野范围",88);Click("反转垂直视角");yield return null;
  Click("按键绑定");yield return null;Check(GameObject.Find("绑定_interact")!=null,"18-action binding panel opens");yield return Capture("05_bindings");Click("关闭按键绑定");yield return null;
  Click("应用设置");Check(ledger.Options.invertY&&Mathf.Approximately(ledger.Options.mouseSensitivity,1.6f)&&ledger.Options.fieldOfView==88,"Controls and FOV saved");
  Click("设置分类1");yield return null;Click("分辨率");yield return null;Click("应用设置");yield return new WaitForSecondsRealtime(16);Check(GameObject.Find("保留显示设置")==null&&ledger.Options.width==1600,"15 second automatic display rollback");
  Click("设置分类3");yield return null;yield return Capture("04_accessibility");Click("单声道辅助");yield return null;Click("反馈字幕");yield return null;Click("可视声纹");yield return null;Click("应用设置");Check(ledger.Options.monoAssist&&!ledger.Options.subtitles&&!ledger.Options.rhythmAssist,"Three assist switches saved");
  Click("恢复默认");yield return null;Check(ledger.Options.monoAssist,"Defaults require apply");Click("取消设置");yield return null;Check(ledger.Options.monoAssist,"Cancel default reset");
  results.Add(failed?"RESULT FAIL":"RESULT PASS");File.WriteAllLines(Path.Combine(folder,"checks.txt"),results);Application.Quit(failed?1:0);
 }
}}
