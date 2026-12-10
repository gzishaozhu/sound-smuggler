using System;
using System.Collections.Generic;

namespace SoundSmuggler
{
    [Serializable]
    public sealed class ZH01RunData
    {
        public int version = 1;
        public string runId, profileId;
        public string loadoutJson;
        public string effectiveLoadoutJson;
        public float calibrationSeconds = 1.5f, jamDuration = 12;
        public bool guest, entryRead, directoryRead, instrumentRead, workshopRead;
        public bool cabinetInspected, calibrated, rhythmRecorded, accompRecorded, healingUsed;
        public int mainSegments, tone = 1;
        public float health = 100, lureCooldown, jamCooldown;
        public bool extractionRequested, settled;
        public float checkpointX, checkpointY = -.21f, checkpointZ = -75;
        public List<string> observedGuards = new List<string>();
        public List<string> successfulCounters = new List<string>();

        public bool ValidFor(string profile, bool isGuest)
        {
            Guid id;
            if (version != 1 || profileId != profile || guest != isGuest || !Guid.TryParseExact(runId, "N", out id)) return false;
            if (tone < 0 || tone > 2 || mainSegments < 0 || mainSegments > 2 || health < 0 || health > 100 ||
                lureCooldown < 0 || lureCooldown > ZH01ChapterRules.LureSeconds || jamCooldown < 0 || jamCooldown > ZH01ChapterRules.JamSeconds) return false;
            foreach (float f in new[] { health, lureCooldown, jamCooldown, checkpointX, checkpointY, checkpointZ, calibrationSeconds, jamDuration }) if (float.IsNaN(f) || float.IsInfinity(f)) return false;
            if (calibrationSeconds < .1f || calibrationSeconds > 10 || jamDuration < .1f || jamDuration > 12) return false;
            if (mainSegments > 0 && (!cabinetInspected || !calibrated)) return false;
            if (calibrated && !cabinetInspected || extractionRequested && mainSegments != 2 || settled && !extractionRequested) return false;
            if (observedGuards == null || successfulCounters == null) return false;
            return true;
        }
    }

    // Deterministic chapter rules, deliberately independent of renderer/input/physics.
    // Distance, facing and occlusion must be measured by the runtime controller.
    public sealed class ZH01ChapterRules
    {
        public const string ChapterId = "ZH-01", MainFragment = "ZH-01-MAIN";
        public const string RhythmSound = "ZH-01-RHYTHM", AccompSound = "ZH-01-ACCOMP";
        public const float LureSeconds = 10, JamSeconds = 12;
        public enum Clue { Entry, Directory, Instrument, Workshop }
        public enum Recording { None, Main, Rhythm, Accompaniment }
        public readonly ZH01RunData Data;
        public Recording ActiveRecording { get; private set; }
        public float PartialSeconds { get; private set; }
        public bool MainRecorded { get { return Data.mainSegments == 2; } }
        public bool Alive { get { return Data.health > 0; } }
        public bool Frozen { get { return Data.extractionRequested || Data.settled; } }
        public bool TargetRegionKnown { get { return Data.entryRead || Data.directoryRead || Data.instrumentRead || Data.workshopRead || Data.cabinetInspected; } }
        public float Progress
        {
            get
            {
                if (ActiveRecording == Recording.Main) return Data.calibrated ? (Data.mainSegments + PartialSeconds / 3f) / 2f : PartialSeconds / Data.calibrationSeconds;
                return PartialSeconds / (ActiveRecording == Recording.Rhythm ? 2f : 3f);
            }
        }
        public int Stars { get { return !MainRecorded ? 0 : Data.rhythmRecorded && Data.accompRecorded ? 3 : Data.instrumentRead ? 2 : 1; } }

        public ZH01ChapterRules(ZH01RunData data)
        {
            if (data == null || !data.ValidFor(data.profileId, data.guest)) throw new ArgumentException("Invalid ZH01 run data");
            Data = data;
        }
        public static ZH01ChapterRules New(string profileId, bool guest)
        {
            if (string.IsNullOrWhiteSpace(profileId)) throw new ArgumentException("Profile required");
            return new ZH01ChapterRules(new ZH01RunData { profileId = profileId, guest = guest, runId = Guid.NewGuid().ToString("N") });
        }
        public bool Read(Clue clue)
        {
            if (Frozen || !Alive) return false;
            switch (clue)
            {
                case Clue.Entry: if (Data.entryRead) return false; Data.entryRead = true; break;
                case Clue.Directory: if (Data.directoryRead) return false; Data.directoryRead = true; break;
                case Clue.Instrument: if (Data.instrumentRead) return false; Data.instrumentRead = true; break;
                case Clue.Workshop: if (Data.workshopRead) return false; Data.workshopRead = true; break;
                default: return false;
            }
            return true;
        }
        public bool InspectCabinet()
        {
            if (Frozen || !Alive || Data.cabinetInspected) return false;
            // Finding the cabinet physically is valid: no artificial mandatory clue gate.
            Data.cabinetInspected = true; return true;
        }
        public bool SelectTone(int tone)
        {
            if (Frozen || !Alive || tone < 0 || tone > 2) return false;
            Interrupt(); Data.tone = tone; return true;
        }
        public bool StartRecording(Recording kind, out string reason)
        {
            reason = "";
            if (Frozen || !Alive) { reason = "当前不能录音"; return false; }
            if (kind < Recording.Main || kind > Recording.Accompaniment || kind == Recording.Main && MainRecorded || kind == Recording.Rhythm && Data.rhythmRecorded || kind == Recording.Accompaniment && Data.accompRecorded) { reason = "该声音已经收录或目标无效"; return false; }
            if (kind == Recording.Main)
            {
                if (!Data.cabinetInspected) { reason = "先核对声匣封印"; return false; }
                if (Data.tone != 1) { reason = Data.tone == 0 ? "音调偏低，与中音样本比较" : "音调偏高，与中音样本比较"; return false; }
            }
            ActiveRecording = kind; PartialSeconds = 0; return true;
        }
        public void Tick(float seconds, bool recordingConditionsValid)
        {
            if (!FiniteNonnegative(seconds) || Frozen) return;
            Data.lureCooldown = Math.Max(0, Data.lureCooldown - seconds); Data.jamCooldown = Math.Max(0, Data.jamCooldown - seconds);
            if (ActiveRecording == Recording.None) return;
            if (!recordingConditionsValid || !Alive) { Interrupt(); return; }
            PartialSeconds += seconds;
            if (ActiveRecording == Recording.Main)
            {
                if (!Data.calibrated)
                {
                    if (PartialSeconds >= Data.calibrationSeconds) { Data.calibrated = true; PartialSeconds = 0; }
                }
                else if (PartialSeconds >= 3)
                {
                    Data.mainSegments++; PartialSeconds = 0;
                    if (MainRecorded) Interrupt();
                }
            }
            else if (PartialSeconds >= (ActiveRecording == Recording.Rhythm ? 2 : 3))
            {
                if (ActiveRecording == Recording.Rhythm) Data.rhythmRecorded = true; else Data.accompRecorded = true;
                Interrupt();
            }
        }
        public void Interrupt() { ActiveRecording = Recording.None; PartialSeconds = 0; }
        public bool Damage(float amount)
        {
            if (!Alive || Frozen || !FiniteNonnegative(amount) || amount == 0) return false;
            Interrupt(); Data.health = Math.Max(0, Data.health - amount); return true;
        }
        public bool HealOnce()
        {
            if (!Alive || Frozen || Data.healingUsed || Data.health >= 100) return false;
            Data.health = 100; Data.healingUsed = true; return true;
        }
        public bool UseLure()
        {
            if (!Alive || Frozen || Data.lureCooldown > 0) return false;
            Data.lureCooldown = LureSeconds; return true;
        }
        public bool UseJam()
        {
            if (!Alive || Frozen || Data.jamCooldown > 0) return false;
            Data.jamCooldown = Data.jamDuration; return true;
        }
        public bool Revive()
        {
            if (Alive || Frozen) return false;
            Interrupt(); Data.health = 100; return true; // No cooldown/healing-use reset.
        }
        public bool RequestExtraction()
        {
            if (!Alive || !MainRecorded || Data.settled) return false;
            Interrupt(); Data.extractionRequested = true; return true;
        }
        public void ConfirmSettlement() { if (Data.extractionRequested) Data.settled = true; }
        public string[] OptionalSounds()
        {
            var sounds = new List<string>(); if (Data.rhythmRecorded) sounds.Add(RhythmSound); if (Data.accompRecorded) sounds.Add(AccompSound); return sounds.ToArray();
        }
        static bool FiniteNonnegative(float v) { return !float.IsNaN(v) && !float.IsInfinity(v) && v >= 0; }
    }
}
