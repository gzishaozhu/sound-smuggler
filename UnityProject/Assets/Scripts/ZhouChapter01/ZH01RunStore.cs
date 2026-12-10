using System;
using System.IO;
using UnityEngine;

namespace SoundSmuggler
{
    // Profile-scoped atomic active-run store; guest sessions never touch disk.
    public static class ZH01RunStore
    {
        static readonly System.Collections.Generic.HashSet<string> recoveredBackups = new System.Collections.Generic.HashSet<string>();
        static string PathFor(string profile)
        {
            Guid parsed;
            if (profile != "local" && !Guid.TryParseExact(profile, "N", out parsed)) throw new ArgumentException("Invalid profile ID");
            return Path.Combine(ArchiveProfiles.StorageRoot, "Profiles", profile, "ZH01", "active.json");
        }
        public static bool Save(ZH01ChapterRules rules, out string error)
        {
            error = "";
            if (rules == null) { error = "没有活动章节"; return false; }
            if (rules.Data.guest) return true;
            if (rules.Data.profileId != ArchiveProfiles.ActiveId || !rules.Data.ValidFor(ArchiveProfiles.ActiveId, false)) { error = "档案已切换或本局数据无效"; return false; }
            try { string path = PathFor(rules.Data.profileId); ArchiveSafeFile.Write(path, JsonUtility.ToJson(rules.Data, true), recoveredBackups.Contains(path)); recoveredBackups.Remove(path); return true; }
            catch (Exception e) { error = "本局保存失败：" + e.Message; return false; }
        }
        // exists=true with null result means corruption, never permission to overwrite a fresh run.
        public static ZH01ChapterRules Load(string profile, out bool exists, out string error)
        {
            exists = false; error = "";
            try
            {
                string path = PathFor(profile);
                foreach (string candidate in new[] { path, path + ".bak" })
                {
                    if (!File.Exists(candidate)) continue;
                    exists = true;
                    try
                    {
                        var d = JsonUtility.FromJson<ZH01RunData>(File.ReadAllText(candidate));
                        if (d != null && d.ValidFor(profile, false)) { if (candidate.EndsWith(".bak", StringComparison.Ordinal)) recoveredBackups.Add(path); return new ZH01ChapterRules(d); }
                    }
                    catch (Exception) { }
                }
                if (exists) error = "第一章存档及备份无法读取，已保留原文件，禁止覆盖";
            }
            catch (Exception e) { exists = true; error = e.Message; }
            return null;
        }
        public static ArchiveRunEvidence Evidence(ZH01ChapterRules rules)
        {
            var d = rules.Data;
            var e = new ArchiveRunEvidence { extracted = d.extractionRequested, cabinetOpened = d.cabinetInspected,
                clueMask = (d.entryRead ? 1 : 0) | (d.directoryRead ? 2 : 0) | (d.instrumentRead ? 4 : 0) | (d.workshopRead ? 8 : 0) };
            if (rules.MainRecorded) e.RecordCompleted(ZH01ChapterRules.MainFragment);
            foreach (string id in rules.OptionalSounds()) e.RecordCompleted(id);
            foreach (string id in d.observedGuards) e.GuardObserved(id);
            foreach (string id in d.successfulCounters) e.CounterSucceeded(id);
            return e;
        }
        public static bool Settle(ZH01ChapterRules rules, out ArchiveV20Progression.Reward reward, out string error)
        {
            reward = default(ArchiveV20Progression.Reward); error = "";
            if (!rules.Data.guest && rules.Data.profileId != ArchiveProfiles.ActiveId) { error = "活动档案已切换"; return false; }
            if (!rules.RequestExtraction()) { error = "先完成主旋律并在南门撤离"; return false; }
            // Persist the frozen request BEFORE applying rewards. A retry has identical evidence/payload.
            if (!Save(rules, out error)) return false;
            reward = ArchiveV20Progression.ForSession(rules.Data.guest).CompleteRun(rules.Data.runId, ZH01ChapterRules.ChapterId,
                ZH01ChapterRules.MainFragment, rules.OptionalSounds(), rules.Stars, Evidence(rules));
            if (!reward.saved) { error = "归档写入失败，本局已保留，可重试"; return false; }
            rules.ConfirmSettlement();
            // A failure here is safe: receipt makes replay of the frozen request idempotent.
            string cleanupError; if (!Save(rules, out cleanupError)) Debug.LogWarning(cleanupError);
            return true;
        }
    }
}
