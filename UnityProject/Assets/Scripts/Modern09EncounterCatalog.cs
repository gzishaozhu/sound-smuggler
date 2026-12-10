using System;
using UnityEngine;

namespace SoundSmuggler
{
    /// <summary>
    /// Content catalog for the Modern 09 finale. It keeps clues and guard
    /// entry points separate from scene objects, so the same data can drive
    /// the minimap, investigation UI and runtime encounter spawners.
    /// </summary>
    public static class Modern09EncounterCatalog
    {
        public static readonly Clue[] Clues =
        {
            new Clue("A_SCAN", "检查站残留扫描", "在 7.2kHz 载波里寻找三次短脉冲", "A", new Vector3(-88f, 0.8f, 42f), ClueKind.Carrier),
            new Clue("B_PHASE", "磁带机相位记录", "左声道先于右声道 180ms，顺序指向 B3", "B", new Vector3(-60f, 1.2f, 46f), ClueKind.Channel),
            new Clue("C_TONE", "中央塔音调校准", "按 2-1-3 音调顺序稳定主监听环", "C", new Vector3(0f, 1.5f, 38f), ClueKind.Pitch),
            new Clue("D_POWER", "涡轮谐波日志", "断电期间只保留偶次谐波，才能打开维护桥", "D", new Vector3(58f, 1f, 42f), ClueKind.Harmonic),
            new Clue("E_ARCHIVE", "档案员私人频谱", "把环境底噪与人声分离，找出隐藏缓存位置", "E", new Vector3(-52f, 1f, -45f), ClueKind.Spectrum),
            new Clue("F_EXIT", "海堤撤离校验", "将三段音频拼成完整副歌后，撤离码头才会供电", "F", new Vector3(76f, 1f, -48f), ClueKind.Extraction)
        };

        public static readonly GuardSpawn[] Guards =
        {
            new GuardSpawn("LISTENER_B", "巡听者·录音工厂", GuardKind.Listener, "B", new Vector3(-48f, 0f, 44f), PatrolMode.SoundCheck),
            new GuardSpawn("LISTENER_C", "巡听者·中央塔", GuardKind.Listener, "C", new Vector3(8f, 0f, 42f), PatrolMode.RelayPatrol),
            new GuardSpawn("HOUND_D", "静音猎犬·电力场", GuardKind.SilentHound, "D", new Vector3(66f, 0f, 34f), PatrolMode.ScentLoop),
            new GuardSpawn("HOUND_UG", "静音猎犬·地下环", GuardKind.SilentHound, "UG", new Vector3(12f, -12f, -22f), PatrolMode.Intercept),
            new GuardSpawn("TUNER_F", "校音者·提取码头", GuardKind.Tuner, "F", new Vector3(70f, 0f, -42f), PatrolMode.SignalLock)
        };

        public enum ClueKind { Carrier, Channel, Pitch, Harmonic, Spectrum, Extraction }
        public enum GuardKind { Listener, SilentHound, Tuner }
        public enum PatrolMode { SoundCheck, RelayPatrol, ScentLoop, Intercept, SignalLock }

        [Serializable]
        public struct Clue
        {
            public string Id;
            public string Title;
            public string Instruction;
            public string AreaId;
            public Vector3 Position;
            public ClueKind Kind;

            public Clue(string id, string title, string instruction, string areaId, Vector3 position, ClueKind kind)
            {
                Id = id;
                Title = title;
                Instruction = instruction;
                AreaId = areaId;
                Position = position;
                Kind = kind;
            }
        }

        [Serializable]
        public struct GuardSpawn
        {
            public string Id;
            public string DisplayName;
            public GuardKind Kind;
            public string AreaId;
            public Vector3 Position;
            public PatrolMode Patrol;

            public GuardSpawn(string id, string displayName, GuardKind kind, string areaId, Vector3 position, PatrolMode patrol)
            {
                Id = id;
                DisplayName = displayName;
                Kind = kind;
                AreaId = areaId;
                Position = position;
                Patrol = patrol;
            }
        }
    }
}
