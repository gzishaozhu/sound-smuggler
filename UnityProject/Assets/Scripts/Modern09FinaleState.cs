using System;
using UnityEngine;

namespace SoundSmuggler
{
    /// <summary>
    /// Modern 09 objective loop: investigate -> configure -> record -> extract.
    /// It is intentionally small and deterministic so UI, audio and encounter
    /// systems can subscribe without duplicating progression rules.
    /// </summary>
    public sealed class Modern09FinaleState : MonoBehaviour
    {
        public enum Stage { Investigate, Configure, Record, Extract, Complete, Failed }

        [SerializeField] private Stage stage = Stage.Investigate;
        [SerializeField] private int clues;
        [SerializeField] private bool channelsConfigured;
        [SerializeField] private bool toneCalibrated;
        [SerializeField] private bool recordingComplete;
        [SerializeField] private bool extractionPowered;
        [SerializeField] private float extractionWindow;

        public Stage CurrentStage => stage;
        public int CluesFound => clues;
        public bool ExtractionOpen => stage == Stage.Extract && extractionPowered;
        public string Objective { get; private set; } = "调查入口检查站，找到第一段载波线索。";
        public string LastMessage { get; private set; }

        public event Action<Stage> StageChanged;
        public event Action<string> MessageRaised;

        public bool DiscoverClue(string clueId)
        {
            if (stage != Stage.Investigate || string.IsNullOrEmpty(clueId))
                return false;
            var clue = FindClue(clueId);
            if (clue.Id == null || (clues & MaskFor(clue.Id)) != 0)
                return false;
            clues |= MaskFor(clue.Id);
            Raise($"已记录线索：{clue.Title}");
            if ((clues & 0x3F) == 0x3F)
                MoveTo(Stage.Configure, "六段线索齐全：前往中央监听塔配置声道。");
            return true;
        }

        public bool ConfigureChannels(int leftChannel, int rightChannel, int latencyMs)
        {
            if (stage != Stage.Configure || leftChannel != 1 || rightChannel != 2 || latencyMs != 180)
            {
                Raise("声道配置不匹配：左声道 1、右声道 2、延迟 180ms。");
                return false;
            }
            channelsConfigured = true;
            MoveTo(Stage.Record, "声道锁定。按 2-1-3 校准中央监听塔音调。");
            return true;
        }

        public bool CalibrateTone(int[] notes)
        {
            if (stage != Stage.Record || notes == null || notes.Length != 3 || notes[0] != 2 || notes[1] != 1 || notes[2] != 3)
            {
                Raise("音调顺序错误：需要 2-1-3。");
                return false;
            }
            toneCalibrated = true;
            Raise("主监听环稳定，开始收录完整音频。");
            return true;
        }

        public bool CompleteRecording(float durationSeconds)
        {
            if (stage != Stage.Record || !channelsConfigured || !toneCalibrated || durationSeconds < 6f)
            {
                Raise("录音条件不足：完成声道配置、音调校准，并保持录音至少 6 秒。");
                return false;
            }
            recordingComplete = true;
            MoveTo(Stage.Extract, "完整音频已录入。前往海堤提取码头完成撤离校验。");
            return true;
        }

        public bool PowerExtraction(string chorusFragmentA, string chorusFragmentB, string chorusFragmentC)
        {
            if (stage != Stage.Extract || !recordingComplete)
            {
                Raise("撤离码头尚未满足供电条件。");
                return false;
            }
            if (chorusFragmentA != "A" || chorusFragmentB != "B" || chorusFragmentC != "C")
            {
                Raise("副歌片段顺序错误：A-B-C。");
                return false;
            }
            extractionPowered = true;
            extractionWindow = 20f;
            Raise("撤离码头已供电，20 秒内完成撤离。");
            return true;
        }

        public bool CompleteExtraction()
        {
            if (!ExtractionOpen)
                return false;
            MoveTo(Stage.Complete, "广播脊柱终局完成：音频已安全带出。");
            return true;
        }

        public void Tick(float deltaTime, bool paused)
        {
            if (paused || !ExtractionOpen)
                return;
            extractionWindow = Mathf.Max(0f, extractionWindow - Mathf.Max(0f, deltaTime));
            if (extractionWindow <= 0f)
            {
                extractionPowered = false;
                MoveTo(Stage.Failed, "撤离窗口关闭，本局失败；已保留已发现线索。");
            }
        }

        public void ResetForRetry()
        {
            clues = 0;
            channelsConfigured = false;
            toneCalibrated = false;
            recordingComplete = false;
            extractionPowered = false;
            extractionWindow = 0f;
            MoveTo(Stage.Investigate, "重新调查入口检查站，寻找第一段载波线索。");
        }

        private void MoveTo(Stage next, string objective)
        {
            stage = next;
            Objective = objective;
            StageChanged?.Invoke(stage);
            Raise(objective);
        }

        private void Raise(string message)
        {
            LastMessage = message;
            MessageRaised?.Invoke(message);
        }

        private static int MaskFor(string clueId)
        {
            switch (clueId)
            {
                case "A_SCAN": return 1;
                case "B_PHASE": return 2;
                case "C_TONE": return 4;
                case "D_POWER": return 8;
                case "E_ARCHIVE": return 16;
                case "F_EXIT": return 32;
                default: return 0;
            }
        }

        private static Modern09EncounterCatalog.Clue FindClue(string clueId)
        {
            for (var i = 0; i < Modern09EncounterCatalog.Clues.Length; i++)
                if (Modern09EncounterCatalog.Clues[i].Id == clueId)
                    return Modern09EncounterCatalog.Clues[i];
            return default;
        }
    }
}
