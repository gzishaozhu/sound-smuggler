using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.SceneManagement;

namespace SoundSmuggler
{
    /// <summary>Small smoke test entry used by -approveduitest. It intentionally does not mutate a user's real profile.</summary>
    public sealed class ArchiveApprovedTest : MonoBehaviour
    {
        readonly List<string> report=new List<string>();
        string folder;bool failed,finished;float deadline;int expectedLoadErrors;
        void Awake(){deadline=Time.realtimeSinceStartup+240;Application.logMessageReceived+=OnLog;}
        void OnDestroy(){Application.logMessageReceived-=OnLog;}
        void OnLog(string message,string stack,LogType type){
            if(type!=LogType.Error&&type!=LogType.Exception)return;
            if(expectedLoadErrors>0&&(message.Contains("该场景未包含")||message.Contains("角色或地图初始化未完成"))){expectedLoadErrors--;report.Add("PASS expected injected load failure: "+message);return;}
            failed=true;report.Add("FAIL runtime: "+message);
        }
        void Update(){if(!finished&&Time.realtimeSinceStartup>deadline){Check(false,"test timeout");Finish();}}
        void Check(bool valid,string name){report.Add((valid?"PASS ":"FAIL ")+name);failed|=!valid;}
        bool Click(string name){string actual=name=="Esc  暂停"&&SceneManager.GetActiveScene().name=="BroadcastSpine"?"HUD暂停":name;foreach(var b in FindObjectsOfType<Button>())if(b.name==actual&&b.interactable){b.onClick.Invoke();return true;}Check(false,"missing button "+actual);return false;}
        void Finish(){if(finished)return;finished=true;Directory.CreateDirectory(folder);report.Add("LIMIT: real UI callbacks and scene loading; not OS clicks, combat coverage, or pixel-perfect approval.");report.Add("RESULT="+(failed?"FAIL":"PASS"));File.WriteAllLines(Path.Combine(folder,"Report.txt"),report);Debug.Log("V45_APPROVED_FLOW "+(failed?"FAIL":"PASS"));Application.Quit(failed?2:0);}
        IEnumerator Capture(string name){
            yield return null;
            var camera=Camera.main;bool temporary=!camera;
            if(temporary){camera=new GameObject("V45 test render camera").AddComponent<Camera>();camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=Color.black;}
            var overlays=new List<Canvas>();
            foreach(var c in FindObjectsOfType<Canvas>())if(c.enabled&&c.renderMode==RenderMode.ScreenSpaceOverlay){overlays.Add(c);c.renderMode=RenderMode.ScreenSpaceCamera;c.worldCamera=camera;c.planeDistance=.5f;}
            var previous=camera.targetTexture;var active=RenderTexture.active;float aspect=camera.aspect;
            var target=new RenderTexture(1600,900,24);target.Create();camera.targetTexture=target;camera.aspect=1600f/900;
            Canvas.ForceUpdateCanvases();camera.Render();RenderTexture.active=target;
            var pixels=new Texture2D(1600,900,TextureFormat.RGB24,false);pixels.ReadPixels(new Rect(0,0,1600,900),0,0);pixels.Apply();File.WriteAllBytes(Path.Combine(folder,name+".png"),pixels.EncodeToPNG());
            camera.targetTexture=previous;camera.aspect=aspect;RenderTexture.active=active;
            foreach(var c in overlays){c.renderMode=RenderMode.ScreenSpaceOverlay;c.worldCamera=null;}
            target.Release();Destroy(target);Destroy(pixels);if(temporary)Destroy(camera.gameObject);
        }
        IEnumerator WaitForPage(string page){float end=Time.realtimeSinceStartup+40;while(ArchiveFrontEnd.Instance.Page!=page&&Time.realtimeSinceStartup<end)yield return null;Check(ArchiveFrontEnd.Instance.Page==page,"page "+page);}
        IEnumerator Start()
        {
            folder=Path.Combine(Application.dataPath,"..","ApprovedValidation");Directory.CreateDirectory(folder);
            yield return null;
            ArchiveProfiles.Ensure();
            Check(ArchiveProfiles.IsTest&&ArchiveProfiles.Healthy,"isolated healthy profile index");
            Click("已有档案");yield return null;
            Check(ArchiveFrontEnd.Instance.ApprovedModalOpen,"empty archive chooser opens");
            var enter=GameObject.Find("进入所选档案");Check(enter&&!enter.GetComponent<Button>().interactable,"empty archive entry disabled");
            yield return Capture("00_empty_archives");Click("关闭确认");yield return null;
            Check(!ArchiveProfiles.ValidateName("",out var error),"empty name rejected");
            Check(ArchiveProfiles.Create("测试甲",0,out error),"create isolated profile A");string first=ArchiveProfiles.ActiveId;string ledger=ArchiveProfiles.LedgerPath;
            Check(!ArchiveProfiles.Create("测试甲",0,out error),"duplicate rejected");
            Check(ArchiveProfiles.Create("测试乙",1,out error),"create isolated profile B");Check(ArchiveProfiles.LedgerPath!=ledger,"separate ledgers");Check(ArchiveProfiles.Select(first),"select profile A");
            Check(ArchiveProfiles.Create("长名边界测试档案甲乙丙丁",2,out error),"create third long-name archive");
            Check(!ArchiveProfiles.Create("第四份",0,out error),"three-profile limit");
            var ui=ArchiveFrontEnd.Instance;Check(ui!=null&&ui.Page=="profile","profile entry");
            yield return Capture("01_profile");Click("已有档案");yield return null;yield return Capture("06_archive_chooser");
            Click("档案卡0");yield return null;Check(ArchiveProfiles.ActiveId!=first,"selection does not switch before confirmation");Click("进入所选档案");yield return null;Check(ui.Page=="lobby"&&ArchiveProfiles.ActiveId==first&&!ui.IsGuest,"confirmed archive enters lobby");
            yield return Capture("11_lobby_new_profile");
            Click("退出游戏");yield return null;yield return Capture("07_exit_saved_profile");Click("关闭确认");yield return null;
            Click("切换档案");yield return null;Click("访客试玩");yield return null;Check(ui.Page=="lobby"&&ui.IsGuest,"guest lobby");yield return Capture("02_lobby");
            Click("时代与章节");yield return null;Check(ui.Page=="chapters","era entry");Click("返回大厅");yield return null;
            Click("退出游戏");yield return null;Check(ui.ApprovedModalOpen,"quit confirmation");
            Check(UnityEngine.EventSystems.EventSystem.current.currentSelectedGameObject.name=="关闭确认","cancel is default quit action");
            yield return Capture("08_exit_guest");
            if(Array.Exists(Environment.GetCommandLineArgs(),a=>a=="-approvedexittest")){File.WriteAllLines(Path.Combine(folder,"ExitRequested.txt"),report);Click("确认操作");yield break;}
            Click("关闭确认");yield return null;Check(!ui.ApprovedModalOpen,"cancel quit");
            foreach(var scene in new[]{"ArchiveTutorial","SilentTenement","BroadcastSpine","UnheardMuseum"}){
                ui.Launch(scene);Check(ui.Page=="loading"&&ui.IsLoading,"loading opened "+scene);yield return Capture("03_loading_"+scene);yield return WaitForPage("hud");
                Check(SceneManager.GetActiveScene().name==scene&&Camera.main,"scene and camera "+scene);Check(!ui.Paused&&Time.timeScale==1,"world resumed "+scene);
                var definition=ArchiveContentCatalog.ForScene(scene);
                Check(ui.CurrentChapterId==(definition==null?"TUTORIAL":definition.id),"catalog chapter bound "+scene);
                if(scene=="BroadcastSpine")Check(ui.CurrentChapterId=="MOD-03"&&ui.CurrentRulesetId=="benchmark","broadcast remains chapter three with benchmark ruleset");
                yield return Capture("04_hud_"+scene);
                Click("Esc  暂停");yield return null;Check(ui.Page=="pause"&&ui.Paused&&Time.timeScale==0,"pause freezes "+scene);yield return Capture("05_pause_"+scene);
                Click("操作说明");yield return null;Check(ui.ApprovedModalOpen,"help modal "+scene);Click("关闭确认");yield return null;
                Click("继续游戏");yield return null;Check(ui.Page=="hud"&&!ui.Paused,"resume "+scene);
                Click("Esc  暂停");yield return null;Click("保存并返回大厅");yield return null;Check(ui.ApprovedModalOpen,"home confirmation "+scene);Click("确认操作");yield return WaitForPage("lobby");Check(SceneManager.GetActiveScene().name=="ArchiveMenu","menu returned "+scene);
            }
            ui.Show("collection");yield return null;
            Click("授权曲目试听");yield return null;
            var song=Resources.Load<AudioClip>(ArchiveLicensedMusic.Resource);AudioSource preview=null;
            foreach(var source in FindObjectsOfType<AudioSource>())if(source.clip==song)preview=source;
            Check(song&&preview&&preview.isPlaying,"licensed song preview plays");
            yield return Capture("09_music_preview");
            Click("授权曲目试听");yield return null;Check(preview&&!preview.isPlaying,"licensed song preview stops");
            ui.Show("profile");yield return null;Click("已有档案");yield return null;
            Click("档案卡0");yield return null;Click("进入所选档案");yield return null;
            Check(!ui.IsGuest,"real isolated profile for save failure test");
            ui.Launch("BroadcastSpine");yield return WaitForPage("hud");
            ui.CommitProgress();yield return null;
            string runs=Path.Combine(ArchiveProfiles.StorageRoot,"Profiles",ArchiveProfiles.ActiveId,"Runs");
            var snapshots=Directory.GetFiles(runs,"*.json");Check(snapshots.Length==1,"isolated run snapshot created");
            if(snapshots.Length==1){
                string obstruction=snapshots[0]+".tmp";Directory.CreateDirectory(obstruction);
                Click("Esc  暂停");yield return null;Click("保存并返回大厅");yield return null;Click("确认操作");yield return null;
                Check(SceneManager.GetActiveScene().name=="BroadcastSpine"&&ui.Page=="pause"&&ui.Paused&&ui.ApprovedModalOpen,"failed save stays in paused scene with error");
                yield return Capture("10_save_failure");
                Directory.Delete(obstruction);Click("关闭确认");yield return null;
                Click("保存并返回大厅");yield return null;Click("确认操作");yield return WaitForPage("lobby");
                Check(SceneManager.GetActiveScene().name=="ArchiveMenu","save retry returns home");
                yield return Capture("12_lobby_unsettled");
                var reward=ArchiveV20Progression.ForSession(false).CompleteRun(Path.GetFileNameWithoutExtension(snapshots[0]),"TEST-SETTLED",null,null,1);
                Check(reward.saved,"isolated synthetic settlement for lobby state");ui.Show("lobby");yield return null;
                var main=GameObject.Find("大厅主标题").GetComponent<Text>();
                Check(main.text=="调查已完成","settled lobby does not offer stale continue");
                yield return Capture("13_lobby_settled");
            }
            ui.ShowButtonStateSamples();yield return Capture("14_button_six_states");ui.Show("lobby");
            foreach(var fault in new[]{"missing-scene","initialization-timeout"}){
                expectedLoadErrors=1;ui.LoadFaultForTest=fault;ui.Launch("BroadcastSpine");
                float end=Time.realtimeSinceStartup+40;while(!ui.ApprovedModalOpen&&Time.realtimeSinceStartup<end)yield return null;
                Check(ui.ApprovedModalOpen&&!ui.IsLoading&&ui.Paused,"failure modal "+fault);
                Check(expectedLoadErrors==0,"expected failure observed "+fault);
                yield return Capture("15_"+fault);
                Click("确认操作");yield return WaitForPage("hud");
                Check(FindObjectsOfType<ChapterExpedition>().Length==1&&FindObjectsOfType<ArchiveSupportingActors>().Length==1,"retry has one chapter and actor owner "+fault);
                yield return null;yield return null;
                Check(ui.GameplayInputReady,"gameplay input enabled after load");
                ui.Pause(true);ui.Pause(false);Check(!ui.GameplayInputReady,"resume frame input guarded");
                yield return null;yield return null;Check(ui.GameplayInputReady,"resume input guard expires");
                ui.GoHome();yield return WaitForPage("lobby");
            }
            expectedLoadErrors=1;ui.LoadFaultForTest="missing-scene";ui.Launch("BroadcastSpine");yield return null;
            ui.CancelApprovedDialog();yield return WaitForPage("lobby");
            Check(!ui.Paused&&SceneManager.GetActiveScene().name=="ArchiveMenu","failure cancel returns safely instead of stranded loading");
            Finish();
        }
    }
}
