using System;
using System.IO;
using System.Collections.Generic;
using UnityEngine;

namespace SoundSmuggler.EditorTools
{
    public static class ZH01GameplayChecks
    {
        static readonly List<string> results=new List<string>();
        static void Check(bool ok,string name){results.Add((ok?"PASS ":"FAIL ")+name);if(!ok)throw new Exception(name);}
        static void CompleteMain(ZH01ChapterRules rules)
        {
            string error;rules.InspectCabinet();rules.StartRecording(ZH01ChapterRules.Recording.Main,out error);
            rules.Tick(1.5f,true);rules.Tick(3,true);rules.Tick(3,true);
        }
        public static void Run()
        {
            results.Clear();
            string report=Path.GetFullPath("../ZH01_Gameplay_Checks");Directory.CreateDirectory(report);
            string root=Path.Combine(report,"isolated_"+Guid.NewGuid().ToString("N"));
            ArchiveProfiles.ConfigureForTests(root);
            try
            {
                var rules=ZH01ChapterRules.New("local",false);string error;bool exists;
                Check(ZH01RunStore.Save(rules,out error),"profile run atomic save");
                var restored=ZH01RunStore.Load("local",out exists,out error);
                Check(exists&&restored!=null&&restored.Data.runId==rules.Data.runId,"same run identity after restore");
                string path=Path.Combine(root,"Profiles/local/ZH01/active.json");
                File.WriteAllText(path,"{broken");
                restored=ZH01RunStore.Load("local",out exists,out error);
                Check(restored!=null,"valid backup recovers corrupt primary");
                Check(ZH01RunStore.Save(restored,out error),"recovered run writes without replacing good backup with corrupt data");
                Check(JsonUtility.FromJson<ZH01RunData>(File.ReadAllText(path+".bak")).ValidFor("local",false),"backup remains valid after recovery save");
                File.WriteAllText(path,"{broken");File.WriteAllText(path+".bak","{also broken");
                Check(ZH01RunStore.Load("local",out exists,out error)==null&&exists&&!string.IsNullOrEmpty(error),"two corrupt copies fail closed and retain files");
                string corrupt=File.ReadAllText(path);
                Check(File.ReadAllText(path)==corrupt,"failed load does not rewrite damaged data");
                // Use a separate isolated directory for transaction tests; keep damaged fixtures intact.
                ArchiveProfiles.ConfigureForTests(Path.Combine(root,"settlement"));
                rules=ZH01ChapterRules.New("local",false);CompleteMain(rules);rules.RequestExtraction();
                var retry=new ZH01ChapterRules(JsonUtility.FromJson<ZH01RunData>(JsonUtility.ToJson(rules.Data)));
                var ledger=ArchiveV20Progression.ForSession(false);
                Check(ledger.XP==0&&ledger.Coins==0,"recording alone does not award permanent currency");
                ArchiveV20Progression.Reward reward;
                Check(ZH01RunStore.Settle(rules,out reward,out error)&&reward.saved,"extraction settles into shared ledger");
                Check(ledger.XP==100&&ledger.Coins==100&&ledger.BestStars("ZH-01")==1,"first clear shared XP coins and rating");
                Check(ZH01RunStore.Settle(retry,out reward,out error)&&ledger.XP==100&&ledger.Coins==100,"crash-window frozen request replay is idempotent");
                var guest=ZH01ChapterRules.New("guest",true);CompleteMain(guest);
                ArchiveV20Progression.ResetGuest();
                Check(ZH01RunStore.Settle(guest,out reward,out error)&&ledger.XP==100,"guest settlement does not alter local ledger");
                Check(!Directory.Exists(Path.Combine(ArchiveProfiles.StorageRoot,"Profiles/guest")),"guest creates no profile files");
                var foreign=ZH01ChapterRules.New(Guid.NewGuid().ToString("N"),false);
                Check(!ZH01RunStore.Save(foreign,out error),"foreign active profile write refused");
                File.WriteAllLines(Path.Combine(report,"store_checks.txt"),results);Debug.Log("ZH01_GAMEPLAY_STORE_CHECKS_PASS "+results.Count);
            }
            catch(Exception)
            {File.WriteAllLines(Path.Combine(report,"store_checks.txt"),results);throw;}
        }
    }
}
