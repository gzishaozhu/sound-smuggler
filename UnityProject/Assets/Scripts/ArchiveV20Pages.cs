using System;
using UnityEngine;
using UnityEngine.UI;

namespace SoundSmuggler
{
    public sealed partial class ArchiveFrontEnd
    {
        ArchiveV20Progression Ledger { get { return ArchiveV20Progression.ForSession(guest); } }
        string PageReturn { get { return Paused ? "pause" : "lobby"; } }

        void ApplyV20Options()
        {
            var o = Ledger.Options;
            AudioListener.volume = o.masterVolume;
            if (collectionPlayer) collectionPlayer.volume = .6f * o.soundVolume;
            RenderSettings.ambientIntensity = o.brightness;
            Application.targetFrameRate = o.frameLimit;
            QualitySettings.vSyncCount = 0;
            if (Screen.width != o.width || Screen.height != o.height || Screen.fullScreen != o.fullScreen)
                Screen.SetResolution(o.width, o.height, o.fullScreen);
        }

        void V20Heading(Transform sheet, string title, string subtitle)
        {
            Label(sheet, title, 44, 34, 1030, 63, 43, true);
            Label(sheet, subtitle, 46, 106, 1220, 47, 20, false, green);
            Panel(sheet, 46, 158, 1250, 2, new Color(.50f, .45f, .36f, .45f)).raycastTarget = false;
        }
        Transform V20Sheet()
        {
            var sheet = Panel(root, 95, 60, 1410, 770, new Color(paper.r, paper.g, paper.b, .97f)).transform;
            return sheet;
        }
        void V20Back(Transform sheet)
        {
            Button(sheet, Paused ? "返回暂停菜单" : "返回大厅", 46, 672, 315, () => Show(PageReturn));
        }
        string[] V20WorldIds = { "ZH", "QI", "HA", "TA", "SY", "MI", "Q2", "NE", "MOD" };
        string[] V20WorldNames = { "周", "秦", "汉", "隋唐", "宋元", "明", "清", "近代", "现代" };

        void BuildV20Page(string page)
        {
            var sheet = V20Sheet();
            if (!Ledger.Healthy)
                Label(sheet, "警告：公共档案与备份均无法读取，已暂停写入以保护原文件。", 48, 734, 1270, 32, 17, false, red);
            if (page == "settings") { BuildV20Settings(sheet); return; }
            if (page == "shop") { BuildV20Shop(sheet); return; }
            if (page == "progress") { BuildV20Progress(sheet); return; }
            if (page == "inventory") { BuildV20Inventory(sheet); return; }
            BuildV20Collection(sheet);
        }
        void BuildV20Progress(Transform sheet)
        {
            var p = Ledger;
            V20Heading(sheet, "档案与等级", "完成任务获得经验；时代通行只取决于三首基础歌曲。");
            Label(sheet, "等级 " + p.Level + " / 10", 52, 203, 490, 72, 38, true);
            Label(sheet, "累计经验 " + p.XP + "    金币 " + p.Coins, 52, 289, 670, 50, 25);
            Label(sheet, "周代歌曲 1：" + p.SongFragments("ZH", 0) + "/3   歌曲 2：" + p.SongFragments("ZH", 1) + "/3   歌曲 3：" + p.SongFragments("ZH", 2) + "/3", 52, 382, 1240, 54, 25);
            Label(sheet, "庭前初声 · 最佳评级 " + (p.BestStars("ZH-01") == 0 ? "未完成" : new string('★', p.BestStars("ZH-01")) + new string('☆', 3 - p.BestStars("ZH-01"))), 52, 433, 850, 40, 22);
            Label(sheet, p.WorldComplete("ZH") ? "周代歌曲已集齐；秦世界满足音乐通行条件。" : "集齐周代九个主线片段后满足秦世界的音乐通行条件。后续关卡仍按制作状态开放。", 52, 501, 1220, 104, 23);
            V20Back(sheet);
        }
        void BuildV20Collection(Transform sheet)
        {
            V20Heading(sheet, "声音收藏", "每章一个主线片段；每三章合成一首歌。额外声音不阻挡通行。");
            var p = Ledger;
            for (int world = 0; world < V20WorldIds.Length; world++)
            {
                int col = world % 3, row = world / 3;
                float x = 52 + col * 430, y = 198 + row * 138;
                Panel(sheet, x, y, 395, 118, new Color(.83f, .81f, .72f, .75f)).raycastTarget = false;
                Label(sheet, V20WorldNames[world] + " · 三首歌", x + 18, y + 12, 354, 35, 25, true);
                Label(sheet, "Ⅰ " + p.SongFragments(V20WorldIds[world], 0) + "/3     Ⅱ " + p.SongFragments(V20WorldIds[world], 1) + "/3     Ⅲ " + p.SongFragments(V20WorldIds[world], 2) + "/3", x + 18, y + 64, 355, 34, 21);
            }
            Label(sheet, "周 · 庭前初声：主线 " + (p.HasFragment("ZH-01-MAIN") ? "已归档" : "未取得") + "；节奏 " + (p.HasOptional("ZH-01-RHYTHM") ? "已收藏" : "未取得") + "；伴奏 " + (p.HasOptional("ZH-01-ACCOMP") ? "已收藏" : "未取得"), 52, 621, 1230, 34, 18);
            Label(sheet, "当前收录为测试声纹；正式歌曲音频制作后才会开放完整播放。", 391, 672, 890, 45, 17);
            V20Back(sheet);
        }
        void BuildV20Inventory(Transform sheet)
        {
            var p = Ledger;
            V20Heading(sheet, "声音背包", "永久收藏、任务声纹和装备分开记录。地图与背包在游戏中会暂停。");
            Label(sheet, "等级 " + p.Level + "    金币 " + p.Coins + "    医疗包 " + p.Medkits + "/3", 52, 195, 1210, 50, 28, true);
            Label(sheet, "武器、技能与装备", 52, 257, 650, 45, 29, true);
            Label(sheet,"近战："+ArchiveLoadout.Name(p.MeleeWeapon)+" · 远程："+(p.RangedWeapon.Length==0?"空":ArchiveLoadout.Name(p.RangedWeapon))+"\n主动："+ArchiveV20Progression.SkillName(p.ActiveSkill(0))+" / "+ArchiveV20Progression.SkillName(p.ActiveSkill(1))+"\n被动：轻装 "+(p.HasPassive("light")?"开":"关")+" · 稳握 "+(p.HasPassive("steady")?"开":"关"),52,305,660,100,20);
            string[] ids = { "recorder_head", "quiet_boots", "pulse_coil" };
            string[] names = { "精密拾音头", "隔振靴", "脉冲线圈" };
            for (int n = 0; n < ids.Length; n++) Label(sheet, names[n] + "  ·  " + (!p.HasEquipment(ids[n])?"未购买":p.IsEquipped(ids[n])?"已装备":"未装备"), 52, 418 + n * 40, 650, 35, 21);
            var chapter = FindObjectOfType<ChapterExpedition>();
            if (chapter != null && chapter.Survival != null)
                Button(sheet, "使用医疗包 · 生命 +30", 52, 559, 595, () =>
                {
                    if (p.Medkits < 1 || chapter.Survival.Health >= 100 || chapter.Survival.Health <= 0) notice = "生命已满或医疗包不足。";
                    else if (p.UseMedkit()) { chapter.Survival.RestoreHealthFromInventory(30); notice = "已使用医疗包。"; }
                    else notice = "医疗包记录未能保存，未恢复生命。";
                    Show("inventory");
                }, p.Medkits > 0 && chapter.Survival.Health < 100 && chapter.Survival.Health > 0);
            if (chapter != null)
            {
                Label(sheet, "当前任务声纹", 760, 277, 490, 45, 29, true);
                for (int n = 0; n < 3; n++)
                {
                    int index = n;
                    bool found = (chapter.SampleMask & (1 << n)) != 0;
                    Button(sheet, found ? "试听声纹 0" + (n + 1) : "声纹 0" + (n + 1) + " 未采样", 760, 339 + n * 71, 460, () => PlayCollection(chapter.chapter, index), found);
                }
            }
            else
            {
                var zhou=FindObjectOfType<ZH01ChapterSession>();
                if(zhou&&zhou.IsReady)
                {
                    var run=zhou.Rules;
                    Label(sheet,"本局携带 · 撤离后归档",760,277,490,45,29,true);
                    Label(sheet,"主旋律："+(run.MainRecorded?"已携带":"尚未收录")+"\n器物声音："+(run.Data.rhythmRecorded?"已携带":"可选，未收录")+"\n临水合鸣："+(run.Data.accompRecorded?"已携带":"可选，未收录"),760,345,480,160,23);
                    Label(sheet,"出发配装已锁定，本局不随大厅换装刷新。",52,548,650,54,19);
                }
                else Label(sheet,"任务声纹入场后在此显示。",760,345,480,90,22);
            }
            Label(sheet, notice, 760, 591, 485, 52, 18, false, red);
            Button(sheet, "查看声音收藏", 389, 672, 320, () => Show("collection"));
            V20Back(sheet);
        }
        void BuildV20Shop(Transform sheet)
        {
            var p = Ledger;
            V20Heading(sheet, "装备工作台", "金币来自任务；商店物品不作为主线解谜的门票。");
            Label(sheet, "当前金币 " + p.Coins, 52, 190, 500, 52, 30, true);
            string[] ids = { "recorder_head", "quiet_boots", "pulse_coil", "medkit" };
            string[] names = { "精密拾音头", "隔振靴", "脉冲线圈", "医疗包" };
            string[] details = { "终端校准 1.8 秒→1.5 秒 · 200", "移动噪声降低 35% · 200", "干扰脉冲冷却 10 秒→8 秒 · 400", "恢复 30 生命 · 30" };
            int[] prices = { 200, 200, 400, 30 };
            for (int n = 0; n < ids.Length; n++)
            {
                int index = n; float x = 52 + (n % 2) * 645, y = 270 + (n / 2) * 179;
                Panel(sheet, x, y, 603, 154, new Color(.82f, .81f, .72f, .8f)).raycastTarget = false;
                Label(sheet, names[n], x + 16, y + 12, 380, 45, 27, true);
                Label(sheet, details[n], x + 16, y + 55, 565, 42, 18);
                bool owned = n != 3 && p.HasEquipment(ids[n]);
                Button(sheet, owned ? "已拥有" : "购买 " + prices[n] + " 金币", x + 16, y + 98, 568, () =>
                {
                    notice = Ledger.Buy(ids[index]) ? names[index] + " 已存入背包。" : "金币不足、已拥有或医疗包已满。";
                    Show("shop");
                }, !owned);
            }
            Label(sheet, notice, 743, 664, 530, 53, 20, false, red);
            V20Back(sheet);
        }
        void BuildV20Settings(Transform sheet)
        {
            V20Heading(sheet, "设置", "更改立即保存；音量和亮度支持随时回调。");
            var o = Ledger.Options;
            V20Slider(sheet, "主音量", 52, 204, o.masterVolume, v => ChangeOption(s => s.masterVolume = v));
            V20Slider(sheet, "环境音量", 52, 290, o.ambienceVolume, v => ChangeOption(s => s.ambienceVolume = v));
            V20Slider(sheet, "声音线索音量", 52, 376, o.soundVolume, v => ChangeOption(s => s.soundVolume = v));
            V20Slider(sheet, "亮度", 715, 204, (o.brightness - .7f) / .7f, v => ChangeOption(s => s.brightness = .7f + v * .7f));
            V20Slider(sheet, "鼠标灵敏度", 715, 290, (o.mouseSensitivity - .5f) / 1.5f, v => ChangeOption(s => s.mouseSensitivity = .5f + v * 1.5f));
            Button(sheet, "帧率 " + o.frameLimit + " · 切换", 715, 382, 575, () => { ChangeOption(s => s.frameLimit = s.frameLimit == 30 ? 60 : s.frameLimit == 60 ? 120 : 30); Show("settings"); });
            Button(sheet, o.fullScreen ? "全屏 · 切换窗口" : "窗口 · 切换全屏", 52, 494, 590, () => { ChangeOption(s => s.fullScreen = !s.fullScreen); Show("settings"); });
            Button(sheet, "分辨率 " + o.width + "×" + o.height + " · 切换", 715, 494, 575, () => { ChangeOption(s => { if (s.width == 1280) { s.width = 1600; s.height = 900; } else if (s.width == 1600) { s.width = 1920; s.height = 1080; } else { s.width = 1280; s.height = 720; } }); Show("settings"); });
            Button(sheet, o.monoAssist ? "声纹单声道 开" : "声纹单声道 关", 52, 563, 590, () => { ChangeOption(s => s.monoAssist = !s.monoAssist); Show("settings"); });
            Label(sheet, "声音配方文字保持显示，避免听力差异造成卡关。", 715, 570, 575, 52, 18);
            V20Back(sheet);
        }
        void V20Slider(Transform sheet, string name, float x, float y, float value, Action<float> changed)
        {
            Label(sheet, name, x, y, 420, 34, 23);
            var baseImage = Panel(sheet, x, y + 42, 470, 12, new Color(.66f, .66f, .58f));
            var slider = baseImage.gameObject.AddComponent<Slider>(); slider.minValue = 0; slider.maxValue = 1;
            var handle = Panel(baseImage.transform, 0, -12, 32, 37, green);
            slider.handleRect = handle.rectTransform; slider.targetGraphic = handle;
            slider.SetValueWithoutNotify(Mathf.Clamp01(value)); slider.onValueChanged.AddListener(v => changed(v));
            var number = Label(sheet, Mathf.RoundToInt(Mathf.Clamp01(value) * 100) + "%", x + 485, y + 37, 80, 32, 18);
            slider.onValueChanged.AddListener(v => number.text = Mathf.RoundToInt(v * 100) + "%");
        }
        void ChangeOption(Action<ArchiveV20Progression.Settings> change)
        {
            var copy = Ledger.CopyOptions(); change(copy);
            if (Ledger.SetOptions(copy)) ApplyV20Options();
            else notice = "设置保存失败，请检查档案文件。";
        }
    }
}
