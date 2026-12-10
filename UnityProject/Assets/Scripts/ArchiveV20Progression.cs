using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace SoundSmuggler
{
    // Permanent V20 progression. Chapter checkpoints remain in the old session system.
    public sealed partial class ArchiveV20Progression
    {
        [Serializable] public sealed class ChapterRecord
        {
            public string id;
            public int bestStars;
            public int clears;
            // Zero in legacy saves: no date was recorded.
            public long lastClearedUtcTicks;
        }

        [Serializable] public sealed class Data
        {
            public int schemaVersion = 1;
            public int xp;
            public int coins;
            public List<string> fragments = new List<string>();
            public List<string> optionalSounds = new List<string>();
            public List<ChapterRecord> chapters = new List<ChapterRecord>();
            public List<string> equipment = new List<string>();
            public int medkits;
            public List<string> unequipped = new List<string>();
            public List<string> lockedItems = new List<string>();
            public List<string> upgradedItems = new List<string>();
            public List<string> preset = new List<string>();
            public bool hasPreset;
            public string activeOne = "pulse", activeTwo = "decoy";
            // `weapon` is retained for V20 save compatibility and represents the melee slot.
            public string weapon = "fists";
            public string meleeWeapon = "fists";
            public string rangedWeapon = "";
            public int loadoutVersion;
            public bool lightPassive, steadyPassive;
            public int growthVersion = 1;
            public List<string> legacySkills = new List<string>();
            public LoadoutPreset fullPreset;
            public List<PurchaseReceipt> purchases=new List<PurchaseReceipt>();
            public Settings settings = new Settings();
            public List<SettlementReceipt> receipts = new List<SettlementReceipt>();
            public List<string> recordedEvidence=new List<string>(),observedGuards=new List<string>(),successfulCounters=new List<string>();
        }
        [Serializable] public sealed class SettlementReceipt {public string runId,payload;public Reward reward;}
        [Serializable] public sealed class PurchaseReceipt {public string id,item;}
        [Serializable] public sealed class LoadoutPreset {
            public string melee,ranged,one,two;public bool light,steady;public List<string> equipment=new List<string>();
        }
        public enum PurchaseResult {Purchased,AlreadyProcessed,Invalid,AlreadyOwned,InsufficientCoins,CapacityFull,SaveFailed}
        [Serializable] sealed class SettlementRequest {public string chapter,fragment;public string[] optional;public int stars;}

        [Serializable] public sealed class Settings
        {
            public float masterVolume = .8f;
            public float ambienceVolume = .8f;
            public float soundVolume = .8f;
            public float uiVolume = .7f;
            public bool invertY;
            public float brightness = 1f;
            public float mouseSensitivity = 1f;
            public float fieldOfView = 72f;
            public List<ArchiveBindings.Binding> bindings = new List<ArchiveBindings.Binding>();
            public int width = 1600, height = 900, frameLimit = 60;
            public bool fullScreen = true, subtitles = true, monoAssist, rhythmAssist = true;
        }

        [Serializable] public struct Reward
        {
            public bool saved;
            public bool firstClear;
            public bool newFragment;
            public int xp;
            public int coins;
            public int bestStars;
        }

        static ArchiveV20Progression local, guest;
        static string localPath;
        public static void ResetGuest(){guest=null;}
        readonly string savePath;
        Data data;
        bool storageHealthy = true;
        bool recoveredFromBackup;

        ArchiveV20Progression(string path, bool importLegacy)
        {
            savePath = path;
            data = Load(path);
            if (importLegacy && storageHealthy && !File.Exists(path) && !File.Exists(path + ".bak")) ImportLegacy();
        }

        public static ArchiveV20Progression ForSession(bool isGuest)
        {
            if (isGuest) return guest ?? (guest = new ArchiveV20Progression(null, false));
            string path=ArchiveProfiles.LedgerPath;
            if(local==null||localPath!=path){localPath=path;local=new ArchiveV20Progression(path,ArchiveProfiles.ActiveId=="local"&&!ArchiveProfiles.IsTest);}
            return local;
        }

        // A fresh in-memory ledger for deterministic tests; it cannot change the player's save.
        public static ArchiveV20Progression NewForTest() { return new ArchiveV20Progression(null, false); }
        public static ArchiveV20Progression OpenIsolatedForTest(string path) { if(!ArchiveProfiles.IsTest)throw new InvalidOperationException("Requires isolated profile root");return new ArchiveV20Progression(path,false); }
        public int XP { get { return data.xp; } }
        public int Coins { get { return data.coins; } }
        public int Level
        {
            get
            {
                int level = 1, left = data.xp;
                while (level < 10 && left >= 100 + 40 * (level - 1)) { left -= 100 + 40 * (level - 1); level++; }
                return level;
            }
        }
        public bool Healthy { get { return storageHealthy; } }
        public Settings Options { get { return data.settings; } }
        public Settings CopyOptions() { return JsonUtility.FromJson<Settings>(JsonUtility.ToJson(data.settings)); }
        public int Medkits { get { return data.medkits; } }
        public string ActiveSkill(int slot) { var id=slot==0?data.activeOne:data.activeTwo; return ValidSkill(id)?id:(slot==0?"pulse":"decoy"); }
        public static bool ValidSkill(string id) { return id=="pulse"||id=="decoy"||id=="cloak"||id=="quiet"||id=="parry"||id=="echo"; }
        public static string SkillName(string id) { return id=="pulse"?"干扰脉冲":id=="decoy"?"诱饵":id=="cloak"?"隐身":id=="quiet"?"静步":id=="parry"?"共振格挡":id=="echo"?"回声分身":"未开放"; }
        public string Weapon=>ArchiveLoadout.ValidWeapon(data.meleeWeapon)&&data.meleeWeapon!="projector"?data.meleeWeapon:"fists";
        public string MeleeWeapon=>Weapon;
        public string RangedWeapon=>data.rangedWeapon=="projector"?data.rangedWeapon:"";
        public bool HasWeapon(string id)=>ArchiveLoadout.ValidWeapon(id)&&(id=="fists"||data.chapters.Count>0);
        public bool EquipWeapon(string id){
            if(!HasWeapon(id))return false;
            return EquipmentChange(()=>{
                data.loadoutVersion=1;
                if(id=="projector") data.rangedWeapon=id;
                else {data.meleeWeapon=id;data.weapon=id;}
            });
        }
        public bool HasPassive(string id)=>id=="light"?data.lightPassive:id=="steady"&&data.steadyPassive;
        public bool TogglePassive(string id){if(id!="light"&&id!="steady")return false;return EquipmentChange(()=>{if(id=="light")data.lightPassive=!data.lightPassive;else data.steadyPassive=!data.steadyPassive;});}
        public bool EquipSkill(int slot,string id) {
            if(slot<0||slot>1||!HasSkill(id))return false;
            return EquipmentChange(()=>{var old=ActiveSkill(slot);if(ActiveSkill(1-slot)==id){if(slot==0)data.activeTwo=old;else data.activeOne=old;}if(slot==0)data.activeOne=id;else data.activeTwo=id;});
        }
        public bool HasEquipment(string id) { return data.equipment.Contains(id); }
        public bool IsEquipped(string id) { return HasEquipment(id) && !data.unequipped.Contains(id); }
        public bool IsLocked(string id) { return data.lockedItems.Contains(id); }
        public bool IsUpgraded(string id) { return data.upgradedItems.Contains(id); }
        public bool HasPreset { get { return data.hasPreset; } }
        public string[] OwnedItems { get { return data.equipment.ToArray(); } }
        public ChapterRecord[] Records { get { return data.chapters.ToArray(); } }
        public SettlementReceipt[] RewardHistory=>JsonUtility.FromJson<Data>(JsonUtility.ToJson(data)).receipts.ToArray();
        public int LevelXP { get { int n=data.xp;for(int i=1;i<Level;i++)n-=100+40*(i-1);return n; } }
        public int NextLevelXP { get { return 100+40*(Level-1); } }
        bool EquipmentChange(Action action) {
            if(!storageHealthy)return false;var old=Clone(data);action();if(Save())return true;data=old;return false;
        }
        public bool ToggleEquip(string id) {
            if(!HasEquipment(id))return false;
            return EquipmentChange(()=>{if(!data.unequipped.Remove(id))data.unequipped.Add(id);});
        }
        public bool ToggleLock(string id) {
            if(!HasEquipment(id))return false;
            return EquipmentChange(()=>{if(!data.lockedItems.Remove(id))data.lockedItems.Add(id);});
        }
        public bool Upgrade(string id) {
            if(!HasEquipment(id)||IsUpgraded(id)||data.coins<100)return false;
            return EquipmentChange(()=>{data.coins-=100;data.upgradedItems.Add(id);});
        }
        public bool Dismantle(string id) {
            if(!HasEquipment(id)||IsLocked(id))return false;
            return EquipmentChange(()=>{data.equipment.Remove(id);data.unequipped.Remove(id);data.upgradedItems.Remove(id);data.coins+=id=="pulse_coil"?200:100;});
        }
        public bool SavePreset() { return EquipmentChange(()=>{
            data.preset.Clear();foreach(var id in data.equipment)if(IsEquipped(id))data.preset.Add(id);
            data.fullPreset=new LoadoutPreset{melee=MeleeWeapon,ranged=RangedWeapon,one=ActiveSkill(0),two=ActiveSkill(1),light=data.lightPassive,steady=data.steadyPassive,equipment=new List<string>(data.preset)};data.hasPreset=true;
        }); }
        public string PresetError {
            get{
                if(!data.hasPreset)return "尚未保存预设";
                var items=data.fullPreset==null?data.preset:data.fullPreset.equipment;
                if(items==null)return "预设内容损坏";
                foreach(var id in items)if(!HasEquipment(id))return "预设缺少装备："+id;
                var p=data.fullPreset;
                if(p!=null&&(!HasWeapon(p.melee)||(p.ranged!=""&&!HasWeapon(p.ranged))||!HasSkill(p.one)||!HasSkill(p.two)||p.one==p.two))return "预设包含无法使用的武器或技能";
                return "";
            }
        }
        public bool LoadPreset() {
            if(PresetError.Length>0)return false;
            return EquipmentChange(()=>{
                var p=data.fullPreset;var items=p==null?data.preset:p.equipment;
                data.unequipped.Clear();foreach(var id in data.equipment)if(!items.Contains(id))data.unequipped.Add(id);
                if(p!=null){data.meleeWeapon=data.weapon=p.melee;data.rangedWeapon=p.ranged;data.activeOne=p.one;data.activeTwo=p.two;data.lightPassive=p.light;data.steadyPassive=p.steady;}
            });
        }
        public bool SetOptions(Settings options)
        {
            if (!storageHealthy || options == null || !ArchiveBindings.Validate(options)) return false;
            Data old = Clone(data); data.settings = JsonUtility.FromJson<Settings>(JsonUtility.ToJson(options));
            if (Save()) return true;
            data = old; return false;
        }
        public bool Buy(string id)
        {return Purchase(id,Guid.NewGuid().ToString("N"))==PurchaseResult.Purchased;}
        public static int Price(string id)=>id=="recorder_head"?200:id=="quiet_boots"?200:id=="pulse_coil"?400:id=="medkit"?30:-1;
        public PurchaseResult Purchase(string id,string transactionId)
        {
            int cost=Price(id);
            if(cost<0||string.IsNullOrWhiteSpace(transactionId))return PurchaseResult.Invalid;
            var prior=data.purchases.Find(x=>x.id==transactionId);
            if(prior!=null)return prior.item==id?PurchaseResult.AlreadyProcessed:PurchaseResult.Invalid;
            if(!storageHealthy)return PurchaseResult.SaveFailed;
            if(id!="medkit"&&HasEquipment(id))return PurchaseResult.AlreadyOwned;
            if(id=="medkit"&&data.medkits>=3)return PurchaseResult.CapacityFull;
            if(data.coins<cost)return PurchaseResult.InsufficientCoins;
            Data old = Clone(data); data.coins -= cost;
            if (id == "medkit") data.medkits++; else data.equipment.Add(id);
            data.purchases.Add(new PurchaseReceipt{id=transactionId,item=id});
            if (Save()) return PurchaseResult.Purchased;
            data = old; return PurchaseResult.SaveFailed;
        }
        public bool UseMedkit()
        {
            if (!storageHealthy || data.medkits < 1) return false;
            Data old = Clone(data); data.medkits--;
            if (Save()) return true;
            data = old; return false;
        }
        public bool HasFragment(string id) { return data.fragments.Contains(id); }
        public bool HasOptional(string id) { return data.optionalSounds.Contains(id); }
        public string[] OptionalSounds=>data.optionalSounds.ToArray();
        public int DisplayStars(string chapterId){
            int stars=BestStars(chapterId);
            foreach(var record in data.chapters)if(ArchiveContentCatalog.AdaptLegacyRecord(record.id)==chapterId)stars=Math.Max(stars,record.bestStars);
            return stars;
        }
        public bool HasObservedGuard(string id)=>data.observedGuards.Contains(id);
        public bool HasRecordedEvidence(string id)=>data.recordedEvidence.Contains(id);
        public bool HasCounterEvidence(string id)=>data.successfulCounters.Contains(id);
        public int SongFragments(string world, int song)
        {
            if(song<0||song>2||string.IsNullOrEmpty(world))return 0;
            int found = 0;
            for (int n = 1 + song * 3; n <= 3 + song * 3; n++) if (HasMainFragment(world,n)) found++;
            return found;
        }
        // Catalog source IDs use FRAGMENT-; older chapter saves omit that prefix.
        // Recognize either spelling without granting a duplicate or rewriting saves.
        public bool HasMainFragment(string world,int chapter){
            if(string.IsNullOrEmpty(world)||chapter<1||chapter>9)return false;
            string id=world+"-"+chapter.ToString("00")+"-MAIN";
            return HasFragment(id)||HasFragment("FRAGMENT-"+id);
        }
        public bool WorldComplete(string world)
        {
            return SongFragments(world, 0) == 3 && SongFragments(world, 1) == 3 && SongFragments(world, 2) == 3;
        }
        public int BestStars(string chapterId)
        {
            ChapterRecord record = data.chapters.Find(x => x.id == chapterId);
            return record == null ? 0 : record.bestStars;
        }

        public Reward Complete(string chapterId, string mainFragment, string[] optional, int stars)
        { return CompleteRun(Guid.NewGuid().ToString("N"),chapterId,mainFragment,optional,stars); }
        public bool HasSettlement(string runId){return data.receipts!=null&&data.receipts.Exists(r=>r.runId==runId);}
        public Reward CompleteRun(string runId,string chapterId,string mainFragment,string[] optional,int stars,ArchiveRunEvidence evidence=null)
        {
            Reward failed = new Reward();
            if(evidence!=null&&(!evidence.extracted||evidence.recordings==null||evidence.guards==null||evidence.counters==null))return failed;
            if (!storageHealthy || String.IsNullOrEmpty(chapterId)||String.IsNullOrWhiteSpace(runId)||stars<1||stars>3) return failed;
            var sounds=new List<string>();if(optional!=null)foreach(var id in optional)if(!string.IsNullOrEmpty(id)&&!sounds.Contains(id))sounds.Add(id);sounds.Sort(StringComparer.Ordinal);
            string payload=JsonUtility.ToJson(new SettlementRequest{chapter=chapterId,fragment=mainFragment??"",optional=sounds.ToArray(),stars=stars});
            if(evidence!=null)payload+="|events:"+JsonUtility.ToJson(evidence);
            if(data.receipts==null)data.receipts=new List<SettlementReceipt>();
            var previous=data.receipts.Find(r=>r.runId==runId);
            if(previous!=null)return previous.payload==payload?previous.reward:failed;
            Data before = Clone(data);
            if(evidence!=null){
                foreach(var id in evidence.recordings)AddUnique(data.recordedEvidence,id);
                foreach(var id in evidence.guards)AddUnique(data.observedGuards,id);
                foreach(var id in evidence.counters)AddUnique(data.successfulCounters,id);
            }
            ChapterRecord record = data.chapters.Find(x => x.id == chapterId);
            bool first = record == null;
            if (first) { record = new ChapterRecord { id = chapterId }; data.chapters.Add(record); }
            record.clears++;
            record.lastClearedUtcTicks=DateTime.UtcNow.Ticks;
            record.bestStars = Math.Max(record.bestStars, Math.Max(1, Math.Min(3, stars)));
            bool newFragment = AddUnique(data.fragments, mainFragment);
            if (optional != null) foreach (string id in optional) AddUnique(data.optionalSounds, id);
            int xp = first ? 100 : 20, coins = first ? 100 : 20;
            data.xp += xp;
            data.coins += coins;
            var reward=new Reward { saved = true, firstClear = first, newFragment = newFragment, xp = xp, coins = coins, bestStars = record.bestStars };
            data.receipts.Add(new SettlementReceipt{runId=runId,payload=payload,reward=reward});
            if (!Save()) { data = before; return failed; }
            return reward;
        }

        static bool AddUnique(List<string> list, string id)
        {
            if (String.IsNullOrEmpty(id) || list.Contains(id)) return false;
            list.Add(id); return true;
        }
        static Data Clone(Data source) { return JsonUtility.FromJson<Data>(JsonUtility.ToJson(source)); }
        Data Load(string path)
        {
            if (path == null) return new Data();
            if (!File.Exists(path) && !File.Exists(path + ".bak")) return new Data();
            foreach (string candidate in new[] { path, path + ".bak" })
            {
                if (!File.Exists(candidate)) continue;
                try
                {
                    string savedJson=File.ReadAllText(candidate);
                    Data loaded = JsonUtility.FromJson<Data>(savedJson);
                    if (loaded != null && loaded.schemaVersion == 1 && loaded.fragments != null && loaded.optionalSounds != null && loaded.chapters != null)
                    {
                        if (loaded.equipment == null) loaded.equipment = new List<string>();
                        if (loaded.settings == null) loaded.settings = new Settings();
                        if(loaded.settings.fieldOfView < 50)loaded.settings.fieldOfView=72;
                        if(loaded.settings.bindings==null)loaded.settings.bindings=new List<ArchiveBindings.Binding>();
                        if(loaded.legacySkills==null)loaded.legacySkills=new List<string>();
                        if(!savedJson.Contains("\"growthVersion\"")||loaded.growthVersion<1){AddUnique(loaded.legacySkills,"parry");AddUnique(loaded.legacySkills,"echo");loaded.growthVersion=1;}
                        if (loaded.unequipped == null) loaded.unequipped = new List<string>();
                        if (loaded.lockedItems == null) loaded.lockedItems = new List<string>();
                        if (loaded.upgradedItems == null) loaded.upgradedItems = new List<string>();
                        if (loaded.preset == null) loaded.preset = new List<string>();
                        if (loaded.receipts == null) loaded.receipts = new List<SettlementReceipt>();
                        if(loaded.purchases==null)loaded.purchases=new List<PurchaseReceipt>();
                        if(loaded.recordedEvidence==null)loaded.recordedEvidence=new List<string>();
                        if(loaded.observedGuards==null)loaded.observedGuards=new List<string>();
                        if(loaded.successfulCounters==null)loaded.successfulCounters=new List<string>();
                        if (loaded.loadoutVersion < 1) {
                            // V53 already had two fields but no version. Preserve a saved ranged slot.
                            if (loaded.weapon == "projector") { loaded.meleeWeapon="fists"; loaded.rangedWeapon="projector"; }
                            else if (ArchiveLoadout.ValidWeapon(loaded.weapon)) loaded.meleeWeapon=loaded.weapon;
                            loaded.loadoutVersion=1;
                        }
                        if (!ArchiveLoadout.ValidWeapon(loaded.meleeWeapon)||loaded.meleeWeapon=="projector") loaded.meleeWeapon="fists";
                        if (loaded.rangedWeapon == null) loaded.rangedWeapon = "";
                        recoveredFromBackup=candidate.EndsWith(".bak",StringComparison.Ordinal);
                        return loaded;
                    }
                }
                catch (Exception e) { Debug.LogWarning("V20 progress read failed: " + e.Message); }
            }
            storageHealthy = false;
            Debug.LogError("V20 progress and backup unreadable; refusing to overwrite them.");
            return new Data();
        }
        bool Save()
        {
            if (savePath == null) return true;
            string temp = savePath + ".tmp";
            try
            {
                if(!storageHealthy)return false;
                ArchiveSafeFile.Write(savePath,JsonUtility.ToJson(data,true),recoveredFromBackup);
                recoveredFromBackup=false;
                return true;
            }
            catch (Exception e)
            {
                Debug.LogError("V20 progress save failed: " + e.Message);
                return false;
            }
        }
        void ImportLegacy()
        {
            data.settings.masterVolume = PlayerPrefs.GetFloat("archive_v7_volume", .8f);
            // Old modern chapters are prototype records, never the new nine-chapter song fragments.
            for (int n = 1; n <= 3; n++) if (PlayerPrefs.GetInt("archive_v7_local_done" + n, 0) == 1)
                data.chapters.Add(new ChapterRecord { id = "MOD-LEGACY-" + n.ToString("00"), clears = 1, bestStars = 1 });
            if (PlayerPrefs.GetInt("Zhou01_Main", 0) == 1)
            {
                data.chapters.Add(new ChapterRecord { id = "ZH-01", clears = 1, bestStars = Math.Max(1, PlayerPrefs.GetInt("Zhou01_BestStars", 1)) });
                AddUnique(data.fragments, "ZH-01-MAIN");
                if (PlayerPrefs.GetInt("Zhou01_Rhythm", 0) == 1) AddUnique(data.optionalSounds, "ZH-01-RHYTHM");
                if (PlayerPrefs.GetInt("Zhou01_Accompaniment", 0) == 1) AddUnique(data.optionalSounds, "ZH-01-ACCOMP");
                data.coins = Math.Max(0, PlayerPrefs.GetInt("Zhou01_Coins", 0));
            }
            if (data.chapters.Count > 0 && !Save()) Debug.LogError("V20 legacy import could not be saved; old keys are intact.");
        }
    }
}
