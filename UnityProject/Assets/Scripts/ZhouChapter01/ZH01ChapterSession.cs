using System;
using UnityEngine;
using UnityEngine.SceneManagement;
using SoundSmuggler.EnvironmentArt;

namespace SoundSmuggler
{
    // Scene-owned adapter. Environment, player and actor installers supply measured bindings.
    // Never creates placeholder architecture, warps to a source, or alters lighting.
    public sealed class ZH01ChapterSession : MonoBehaviour
    {
        public ZH01EnvironmentBindings environment;
        public Transform player;
        public Camera playerCamera;
        public ZH01Hud hud;
        public Transform archivist;
        public bool IsReady { get; private set; }
        public string InitializationError { get; private set; }
        public ZH01ChapterRules Rules { get; private set; }
        public ArchiveResolvedStats Stats { get; private set; }
        public bool SkillCompatibilityApplied { get; private set; }
        public bool suppressPhysicalInput;
        public Action<Vector3> LureEmitted;
        public Action<Vector3, float> JamEmitted;
        public Action<bool> PlayerInputBlocked;
        public Action InventoryRequested;
        public Action PlayerDamaged;
        public Func<bool> IsThreatened;
        readonly ZH01HudState view = new ZH01HudState();
        enum Focus { None, Entry, Directory, Instrument, Workshop, Cabinet, Rhythm, Accompaniment, Exit, Archivist, HallDoor }
        Focus focus;
        Transform focusTarget;
        readonly RaycastHit[] obstructionHits = new RaycastHit[32];
        readonly Collider[] checkpointHits = new Collider[32];
        float invulnerableUntil;
        bool guest, quitting;
        string boundProfile;
        AudioSource referenceAudio;
        AudioClip[] referenceTones;
        int hintLevel;

        public bool Initialize(out string error)
        {
            error = "";
            if (IsReady) return true;
            if (!environment || !player || !playerCamera || !hud) { error = "环境、玩家、相机或界面引用缺失"; InitializationError = error; return false; }
            if (!environment.Validate(out error)) { InitializationError = error; return false; }
            guest = !ArchiveFrontEnd.Instance || ArchiveFrontEnd.Instance.IsGuest;
            hud.IsGuestSession = guest;
            boundProfile = guest ? "guest" : ArchiveProfiles.ActiveId;
            bool exists = false;
            Rules = guest ? null : ZH01RunStore.Load(boundProfile, out exists, out error);
            if (Rules == null && exists) { InitializationError = error; return false; }
            if (Rules != null && Rules.Data.settled) Rules = null;
            if (Rules == null) Rules = ZH01ChapterRules.New(boundProfile, guest);
            var ledger = ArchiveV20Progression.ForSession(guest);
            hud.KeyResolver = id => ArchiveBindings.Key(ledger.Options,id);
            if (string.IsNullOrEmpty(Rules.Data.loadoutJson)) Rules.Data.loadoutJson = JsonUtility.ToJson(ArchiveLoadoutResolver.FromLedger(ledger));
            ArchiveResolvedStats stats;
            string effective;bool trial;
            if(!ZH01ChapterLoadout.TryResolve(Rules.Data.loadoutJson,out effective,out stats,out trial,out error)){InitializationError=error;return false;}
            Rules.Data.effectiveLoadoutJson=effective;SkillCompatibilityApplied=trial;
            Stats = stats; Rules.Data.calibrationSeconds = stats.normalCalibration; Rules.Data.jamDuration = stats.pulseCooldown;
            hud.ToneRequested = n => { if (Rules.SelectTone(n)) hud.Notify(new[] { "低音", "中音", "高音" }[n] + "已选择", 1); };
            hud.RecordingRequested = held =>
            {
                if (!held) { Rules.Interrupt(); return; }
                string why;
                var recording = focus == Focus.Cabinet ? ZH01ChapterRules.Recording.Main : focus == Focus.Rhythm ? ZH01ChapterRules.Recording.Rhythm : focus == Focus.Accompaniment ? ZH01ChapterRules.Recording.Accompaniment : ZH01ChapterRules.Recording.None;
                if (!Rules.StartRecording(recording, out why)) hud.Notify(why);
            };
            Action lure = () =>
            {
                // Do not spend cooldown if the actor/skill integration is missing.
                if (LureEmitted == null) { hud.Notify("诱声控制器尚未就绪"); return; }
                if (!Rules.UseLure()) return;
                RaycastHit hit; var ray = new Ray(playerCamera.transform.position, playerCamera.transform.forward);
                Vector3 p = Physics.Raycast(ray, out hit, 8, ~0, QueryTriggerInteraction.Ignore) ? hit.point : ray.GetPoint(8);
                LureEmitted(p); hud.Notify("诱声已投出，守卫只调查这次声音的位置");
            };
            Action jam = () => { if (JamEmitted == null) { hud.Notify("扰频控制器尚未就绪"); return; } if (Rules.UseJam()) JamEmitted(player.position, 6); };
            hud.LureRequested = stats.skillOne == "pulse" ? jam : lure;
            hud.JamRequested = stats.skillTwo == "pulse" ? jam : lure;
            hud.ModalChanged = blocked => { if (PlayerInputBlocked != null) PlayerInputBlocked(blocked); };
            hud.InventoryRequested = () => { if (InventoryRequested != null) InventoryRequested(); else hud.Notify("背包系统接入待完成"); };
            hud.SaveAndLeaveRequested = SaveAndLeave;
            hud.QuitRequested = SaveAndQuit;
            view.skillOneId = stats.skillOne; view.skillTwoId = stats.skillTwo;
            view.lureDuration = stats.skillOne == "pulse" ? Rules.Data.jamDuration : ZH01ChapterRules.LureSeconds;
            view.jamDuration = stats.skillTwo == "pulse" ? Rules.Data.jamDuration : ZH01ChapterRules.LureSeconds;
            IsReady = true; InitializationError = ""; UpdateView();
            referenceAudio=gameObject.AddComponent<AudioSource>();referenceAudio.playOnAwake=false;referenceAudio.ignoreListenerPause=true;
            referenceTones=new AudioClip[3];
            float[] frequencies={196f,261.63f,329.63f};
            for(int n=0;n<3;n++)
            {
                var samples=new float[44100];
                for(int i=0;i<samples.Length;i++){float t=i/44100f;float envelope=Mathf.Min(1,t/.025f)*Mathf.Exp(-t*3);samples[i]=.16f*envelope*(Mathf.Sin(2*Mathf.PI*frequencies[n]*t)+.18f*Mathf.Sin(4*Mathf.PI*frequencies[n]*t));}
                referenceTones[n]=AudioClip.Create("ZH01 game reference tone "+n,samples.Length,1,44100,false);referenceTones[n].SetData(samples,0);
            }
            if(trial){hud.Notify("本章暂用诱声与扰频；大厅配装不变，原技能尚未接入本章",8);Debug.LogWarning("ZH01_SKILL_COMPATIBILITY_TRIAL original snapshot retained; chapter uses decoy/pulse");}
            return true;
        }
        Transform Target(Focus f)
        {
            switch (f)
            {
                case Focus.Entry: return environment.clueEntry;
                case Focus.Directory: return environment.clueHome;
                case Focus.Instrument: return environment.instrument;
                case Focus.Workshop: return environment.workshopNote;
                case Focus.Cabinet: return environment.mainSource;
                case Focus.Rhythm: return environment.optionalRhythm;
                case Focus.Accompaniment: return environment.optionalAccompaniment;
                case Focus.Exit: return environment.extraction;
                case Focus.Archivist: return archivist;
                default: return null;
            }
        }
        ZH01HallDoor[] hallDoors;
        ZH01HallDoor focusedHallDoor;

        bool Reachable(Transform target, float reach)
        {
            return target && ReachablePoint(target.position, reach, null);
        }

        bool ReachablePoint(Vector3 point, float reach, ZH01HallDoor door)
        {
            // Reach belongs to the body, not the pulled-back third-person camera.
            Vector3 origin=player.position+Vector3.up*1.4f;
            Vector3 delta = point - origin;
            Vector3 cameraAim=point-playerCamera.transform.position;
            if (delta.magnitude > reach || cameraAim.sqrMagnitude > .01f && Vector3.Dot(cameraAim.normalized, playerCamera.transform.forward) < .55f) return false;
            int count = Physics.RaycastNonAlloc(origin, delta.normalized, obstructionHits, delta.magnitude, ~0, QueryTriggerInteraction.Ignore);
            if (count == obstructionHits.Length) return false;
            for (int i = 0; i < count; i++)
            {
                // An interactable can sit on its actual cabinet surface; walls further away still occlude.
                var hit = obstructionHits[i];
                if (door && hit.transform.IsChildOf(door.transform)) continue;
                if (!hit.transform.IsChildOf(player) && (hit.point - point).sqrMagnitude > .36f) return false;
            }
            return true;
        }
        void UpdateFocus()
        {
            focus = Focus.None; focusTarget = null; focusedHallDoor = null; float score = float.MaxValue;
            foreach (Focus f in new[] { Focus.Entry, Focus.Directory, Focus.Instrument, Focus.Workshop, Focus.Cabinet, Focus.Rhythm, Focus.Accompaniment, Focus.Exit, Focus.Archivist })
            {
                Transform target = Target(f);
                if (f == Focus.Exit)
                {
                    if (!target) continue; var offset = target.position - player.position;
                    if (Mathf.Abs(offset.y) > 2 || new Vector2(offset.x, offset.z).sqrMagnitude > 9) continue;
                }
                else if (!Reachable(target, 2.5f)) continue;
                float d = (playerCamera.transform.position - target.position).sqrMagnitude;
                if (d < score) { score = d; focus = f; focusTarget = target; }
            }
            if (hallDoors == null) hallDoors = environment.GetComponentsInChildren<ZH01HallDoor>(true);
            foreach (var door in hallDoors)
            {
                if (!door || !door.isActiveAndEnabled) continue;
                for (int i = 0; i < door.InteractionPointCount; i++)
                {
                    Vector3 point = door.InteractionPoint(i);
                    float distance = (playerCamera.transform.position - point).sqrMagnitude;
                    if (distance >= score || !ReachablePoint(point, 2.5f, door)) continue;
                    score = distance;
                    focus = Focus.HallDoor;
                    focusTarget = null;
                    focusedHallDoor = door;
                }
            }
        }
        void Interact()
        {
            var d = Rules.Data; bool changed = false;
            switch (focus)
            {
                case Focus.HallDoor:
                    if (focusedHallDoor) focusedHallDoor.Toggle();
                    break;
                case Focus.Entry: changed = Rules.Read(ZH01ChapterRules.Clue.Entry); hud.Notify("移交记录：原声保管于东侧档案翼，可从前庭目录或西侧器物查证"); break;
                case Focus.Directory: changed = Rules.Read(ZH01ChapterRules.Clue.Directory); hud.Notify("封条拓印已比对：东侧翼廊有同印记声匣，音调与中音样本一致"); break;
                case Focus.Instrument: changed = Rules.Read(ZH01ChapterRules.Clue.Instrument); hud.Notify("器物铭记：缺弦器物曾移交东侧档案翼；背景记录已收录"); break;
                case Focus.Workshop: changed = Rules.Read(ZH01ChapterRules.Clue.Workshop); hud.Notify("维护记录印记吻合，可沿翼廊近距侦听确认声匣"); break;
                case Focus.Cabinet:
                    if (!d.cabinetInspected) { changed = Rules.InspectCabinet(); hud.Notify("声匣印记已核对。选择中音后按住 "+ArchiveBindings.Label("interact")+"：先校准，再收录两段"); }
                    break;
                case Focus.Archivist:
                    hud.OpenArchivist("我能帮你整理线索、试听中音；也可修复一次受损设备。",()=>
                    {
                        string text=hintLevel++%3==0?view.objective:Rules.TargetRegionKnown?"沿前庭向东侧翼廊寻找同印记声匣；不必两条调查路线都走。":"南门的移交记录、前庭目录和西侧器物都能提供方向。";
                        hud.SetSupportMessage(text,!d.healingUsed&&d.health<100&&Rules.Alive);
                    },()=>PlayReference(1),()=>
                    {
                        if(Rules.HealOnce())Save();
                        hud.SetSupportMessage(d.healingUsed?"设备已修复。本局支援已使用，死亡或读档不会刷新。":"设备没有受损，无需消耗这次支援。",!d.healingUsed&&d.health<100&&Rules.Alive);
                    },!d.healingUsed&&d.health<100&&Rules.Alive);
                    break;
                case Focus.Exit:
                    ArchiveV20Progression.Reward reward; string reason;
                    if (ZH01RunStore.Settle(Rules, out reward, out reason))
                    { hud.Notify("归档成功 · " + Rules.Stars + " 星 · 经验 +" + reward.xp + " · 金币 +" + reward.coins, 8); }
                    else hud.Notify(reason, 6);
                    break;
            }
            if (changed)
            {
                // Only safe investigation moments update the respawn location.
                var motor = player.GetComponent<CharacterController>();
                if (motor && motor.isGrounded && (IsThreatened == null || !IsThreatened())) { d.checkpointX = player.position.x; d.checkpointY = player.position.y; d.checkpointZ = player.position.z; }
                Save();
            }
        }
        public bool TryInteractFocused()
        {
            if(!IsReady||hud.Paused||!Rules.Alive)return false;
            UpdateFocus();if(focus==Focus.None)return false;Interact();UpdateView();return true;
        }
        void Update()
        {
            if (!IsReady || hud.Paused) return;
            if (!guest && boundProfile != ArchiveProfiles.ActiveId) { Rules.Interrupt(); hud.OpenPause(); hud.Notify("档案已切换，请返回大厅后重新进入", 8); return; }
            if (!Rules.Alive) { if (!suppressPhysicalInput&&ArchiveBindings.Down("interact")) TryRespawn(); UpdateView(); return; }
            UpdateFocus();
            if(!suppressPhysicalInput&&ArchiveBindings.Down("sample"))PlayReference(Rules.Data.tone);
            bool wasCalibrated = Rules.Data.calibrated, main = Rules.MainRecorded, rhythm = Rules.Data.rhythmRecorded, accomp = Rules.Data.accompRecorded;
            int segment = Rules.Data.mainSegments;
            bool valid = focusTarget && Reachable(focusTarget, 2.5f) &&
                (Rules.ActiveRecording == ZH01ChapterRules.Recording.Main && focus == Focus.Cabinet || Rules.ActiveRecording == ZH01ChapterRules.Recording.Rhythm && focus == Focus.Rhythm || Rules.ActiveRecording == ZH01ChapterRules.Recording.Accompaniment && focus == Focus.Accompaniment);
            Rules.Tick(Time.deltaTime, valid);
            if (!suppressPhysicalInput&&ArchiveBindings.Down("interact") && !view.canRecord && Rules.Alive) Interact();
            if (!wasCalibrated && Rules.Data.calibrated) hud.Notify("校准完成，继续保持录音；共两段，每段三秒");
            if (!main && Rules.MainRecorded) hud.Notify("主旋律已携带。现在可以回南门归档，可选录音不影响通关", 6);
            if (wasCalibrated != Rules.Data.calibrated || segment != Rules.Data.mainSegments || rhythm != Rules.Data.rhythmRecorded || accomp != Rules.Data.accompRecorded) Save();
            UpdateView();
        }
        void UpdateView()
        {
            var d = Rules.Data;
            view.health = d.health; view.tone = d.tone; view.mainRecorded = Rules.MainRecorded;
            // The two investigation routes are alternatives, not two mandatory checklist items.
            view.clueCount = d.directoryRead || d.instrumentRead || d.cabinetInspected ? 1 : 0; view.clueRequired = 1;
            view.region = NearbyRegion();
            view.recording = Rules.ActiveRecording != ZH01ChapterRules.Recording.None; view.recordingProgress = Rules.Progress;
            view.lureCooldown = Stats.skillOne == "pulse" ? d.jamCooldown : d.lureCooldown;
            view.jamCooldown = Stats.skillTwo == "pulse" ? d.jamCooldown : d.lureCooldown;
            view.playerPosition = player.position; view.playerYaw = player.eulerAngles.y; view.hasPlayerPosition = true;
            view.canRecord = !Rules.Frozen && Rules.Alive && (focus == Focus.Cabinet && d.cabinetInspected && !Rules.MainRecorded || focus == Focus.Rhythm && !d.rhythmRecorded || focus == Focus.Accompaniment && !d.accompRecorded);
            string interactKey=ArchiveBindings.Label("interact");
            view.interaction = focus == Focus.None ? "靠近声源后录音" : focus == Focus.Exit ? interactKey+" 南门归档" : focus == Focus.HallDoor ? interactKey+(focusedHallDoor.OpeningRequested ? " 关门" : " 开门") : interactKey+" 检查";
            if (!Rules.Alive) view.interaction = interactKey+" 返回检查点";
            view.status = d.settled ? "本局已归档" : Rules.Alive ? "状态正常" : "需要返回检查点";
            view.objective = d.settled ? "主旋律已归档，可返回大厅查看收藏" : Rules.MainRecorded ? "回到南侧门楼归档，或继续可选探索" : d.calibrated ? "近距保持朝向，收录两段主旋律" : d.cabinetInspected ? "选择中音，按住 "+interactKey+" 完成校准" : Rules.TargetRegionKnown ? "前往东侧档案翼，依封条与声纹寻找声匣" : "调查南侧门楼的移交记录";
            view.clues.Clear();
            if (d.entryRead) view.clues.Add(new ZH01HudClue { id = "entry", title = "移交记录", detail = "东侧翼廊保管原声，需核对封印。", regionId = "东侧档案翼" });
            if (d.directoryRead || d.instrumentRead) view.clues.Add(new ZH01HudClue { id = "seal", title = d.instrumentRead ? "器物铭记" : "封条拓印", detail = "声匣印记已确认，参考音调为中音。", regionId = "东侧档案翼" });
            hud.Apply(view);
        }
        public bool Save()
        {
            if (Rules == null) return false;
            string error; bool ok = ZH01RunStore.Save(Rules, out error);
            if (!ok && hud) hud.NotifyDepartureFailure(error); return ok;
        }
        public bool TakeDamage(float amount)
        {
            if (!IsReady || hud.Paused || Time.time < invulnerableUntil || !Rules.Damage(amount)) return false;
            if(PlayerDamaged!=null)PlayerDamaged();
            if (!Rules.Alive) hud.Notify("失去行动能力。按 "+ArchiveBindings.Label("interact")+" 返回最近安全检查点", 8);
            return true;
        }
        bool CheckCheckpoint(Vector3 p)
        {
            int count = Physics.OverlapCapsuleNonAlloc(p + Vector3.up * .31f, p + Vector3.up * 1.49f, .29f, checkpointHits, ~0, QueryTriggerInteraction.Ignore);
            if (count == checkpointHits.Length) return false;
            for (int i = 0; i < count; i++) if (!checkpointHits[i].transform.IsChildOf(player)) return false;
            count = Physics.RaycastNonAlloc(p + Vector3.up * .15f, Vector3.down, obstructionHits, .5f, ~0, QueryTriggerInteraction.Ignore);
            for (int i = 0; i < count; i++) if (!obstructionHits[i].transform.IsChildOf(player)) return true;
            return false;
        }
        public bool TryRespawn()
        {
            if (!IsReady || Rules.Alive || Rules.Frozen) return false;
            var motor = player.GetComponent<ZH01PlayerMotor>(); if (!motor) return false;
            var d = Rules.Data; Vector3 p = new Vector3(d.checkpointX, d.checkpointY, d.checkpointZ);
            if (!CheckCheckpoint(p)) p = environment.spawn.position;
            if (!CheckCheckpoint(p)) { hud.Notify("安全落点被占用或未找到地面，请返回大厅；存档未清除", 8); return false; }
            if (!Rules.Revive()) return false;
            motor.RestoreCheckpoint(p); invulnerableUntil = Time.time + 3; Save(); hud.Notify("已返回安全检查点，已完成片段与治疗消耗保留"); return true;
        }
        string NearbyRegion()
        {
            var anchors = new[] { environment.spawn, environment.clueEntry, environment.clueHome, environment.workshopNote, environment.mainSource, environment.instrument, environment.optionalAccompaniment };
            var names = new[] { "南侧门楼", "南侧门楼", "礼乐堂前庭", "东侧档案翼", "东侧档案翼", "西侧器物廊", "临水高台" };
            float nearest = 18 * 18; string region = "礼乐院";
            for (int i = 0; i < anchors.Length; i++)
            {
                if (!anchors[i]) continue; var p = anchors[i].position - player.position; float distance = p.x * p.x + p.z * p.z;
                if (distance < nearest) { nearest = distance; region = names[i]; }
            }
            return region;
        }
        void SaveAndLeave()
        {
            if (!Save()) return;
            if (!Application.CanStreamedLevelBeLoaded("ArchiveMenu")) { hud.NotifyDepartureFailure("当前包缺少大厅场景，未离开本局"); return; }
            Rules.Interrupt(); hud.CloseModal(); SceneManager.LoadScene("ArchiveMenu");
        }
        void SaveAndQuit() { if (Save()) { quitting = true; Application.Quit(); } }
        public void PlayReference(int tone)
        {
            if(!referenceAudio||referenceTones==null||tone<0||tone>2)return;
            referenceAudio.volume=ArchiveV20Progression.ForSession(guest).Options.soundVolume;
            referenceAudio.Stop();referenceAudio.clip=referenceTones[tone];referenceAudio.Play();
        }
        void OnDestroy(){if(referenceTones!=null)foreach(var clip in referenceTones)if(clip)Destroy(clip);}
        void OnApplicationQuit() { if (!quitting && IsReady) Save(); }
        void OnApplicationPause(bool paused) { if (paused && IsReady) { Rules.Interrupt(); Save(); } }
    }
}
