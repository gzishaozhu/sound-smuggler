using System;
using UnityEngine;
using UnityEngine.UI;

namespace SoundSmuggler
{
    // A separate world namespace deliberately leaves archive_v7 modern progress intact.
    public sealed partial class ArchiveFrontEnd
    {
        int selectedEra, selectedEraChapter;
        public static readonly string[] EraNames={"周","秦","汉","隋唐","宋元","明","清","近代","现代"};
        static readonly string[] EraIds={"ZH","QI","HA","TA","SY","MI","Q2","NE","MOD"};
        static readonly string[] EraThemes={"风雅颂","石室与驿道","乐府与长安","丝路与合乐","市井与山水","戏台与庭院","宫城与雪声","留声与远行","无声之城"};
        static readonly string[][] PlannedChapters={
            new[]{"庭前初声","水畔寻踪","回廊相和","制器余音","钟石之间","静庭问声","来宾之庭","王城合鸣","礼门归档"},
            new[]{"石室回响","驿道更鼓","宫门候声","兵道换岗","铜车暗室","函谷余音","烽火台","夜行驿站","咸阳封声"},
            new[]{"楼船听潮","乐府旧署","长安夜市","驿馆双门","漕渠回声","边塞鼓影","宫墙内外","乐府夜录","汉宫合声"},
            new[]{"曲江入夜","乐坊暗门","城门合乐","水陆驿路","梨园后台","灯市失声","鼓楼三更","西市回路","长安合奏"},
            new[]{"汴河水声","山寺藏谱","戏台幕后","茶坊密谈","运河夜航","书院听雨","山城转台","戏班归途","万家灯火"},
            new[]{"园林隔墙","工坊档案","城中戏楼","水阁双廊","织造回声","内城夜巡","牌楼换声","库房潜入","戏楼终场"},
            new[]{"园门雪声","宫廷档案库","戏班归途","冰面回声","内库密钥","长廊双影","水院残谱","夜宴散场","宫城合声"},
            new[]{"留声档案室","修复间短波","唱片库归档","电台走廊","播音室回线","屋顶天线","地下电缆层","最后唱片","近代终声"},
            new[]{"寂静公寓","洗衣房回声","屋顶水箱","维修层","风暴频段","广播心室","中央展厅","地下库房","无声博物馆终章"}
        };
        static readonly string[] ZhouChapters=PlannedChapters[0];
        static readonly string[] ModernChapters={"寂静公寓","广播脊柱","无声博物馆","广播脊柱·终局"};
        static readonly string[] ModernScenes={"SilentTenement","BroadcastSpine","UnheardMuseum","BroadcastSpineFinale"};
        static Color Sand=new Color32(232,220,199,255),Moss=new Color32(96,108,56,255),Clay=new Color32(176,139,110,255),Sage=new Color32(139,157,131,255);
        public static bool EraPlayable(int era){return era==0||era==8;}
        bool MusicGateOpen(int era){return era==0||Ledger.WorldComplete(EraIds[era-1]);}
        static bool Modern09PreviewAvailable=>false;
        string EraStatus(int era){return era==0?"首章探索试玩":era==8?(Modern09PreviewAvailable?"三章原型 + 第九章场景预览":"三章原型可试玩 · 九章规划"):MusicGateOpen(era)?"音乐通行已满足 · 内容制作中":"需集齐"+EraNames[era-1]+"代三首歌曲";}
        void EraRule(Transform parent,float x,float y,float width)
        {var line=Panel(parent,x,y,width,1,new Color(Clay.r,Clay.g,Clay.b,.6f));line.raycastTarget=false;}
        Button EraButton(Transform parent,string text,float x,float y,float width,Action action,bool enabled=true)
        {
            var bg=Panel(parent,x,y,width,54,Moss);((ArchiveRoundedImage)bg).radius=20;
            var button=bg.gameObject.AddComponent<Button>();bg.gameObject.name=text;button.targetGraphic=bg;button.interactable=enabled;
            var cc=button.colors;cc.normalColor=Color.white;cc.highlightedColor=new Color(1.13f,1.13f,1.08f);cc.pressedColor=new Color(.8f,.85f,.73f);cc.disabledColor=new Color(.65f,.65f,.65f,.55f);button.colors=cc;
            var label=Label(bg.transform,text,16,8,width-32,38,21,false,Sand);label.alignment=TextAnchor.MiddleCenter;
            button.onClick.AddListener(()=>action());return button;
        }
        void EraPicture(Transform parent,string resource,float x,float y,float width,float height,int segment=-1)
        {
            var texture=Resources.Load<Texture2D>(resource);if(!texture)return;
            var image=Rect("场景概念图",parent,x,y,width,height).gameObject.AddComponent<RawImage>();image.texture=texture;image.raycastTarget=false;
            if(segment>=0)image.uvRect=new UnityEngine.Rect(segment/3f,0,1f/3,1);
            else{
                float ratio=(float)texture.width/texture.height,target=width/height;
                image.uvRect=ratio>target?new UnityEngine.Rect((1-target/ratio)/2,0,target/ratio,1):new UnityEngine.Rect(0,(1-ratio/target)/2,1,ratio/target);
            }
        }
        void BuildEraNavigation(string page)
        {
            Panel(root,-2400,-1400,6400,3700,Sand).raycastTarget=false;
            bool chapters=page=="worldchapters";
            Label(root,chapters?"时代回响 / "+EraNames[selectedEra]:"声音走私者 / 世界选择",64,35,1110,40,19,false,Moss);
            Label(root,chapters?EraNames[selectedEra]+" · "+EraThemes[selectedEra]:"时代回响",64,92,1150,82,52,true,ink);
            Label(root,chapters?"先选择章节，再查看任务与开放状态。":"沿着音乐探索时代；规划世界可预览，尚未开放游玩。",67,181,1160,46,22,false,Moss);
            EraButton(root,chapters?"返回时代":"返回大厅",1300,50,236,()=>Show(chapters?"worlds":"lobby"));
            EraRule(root,64,245,1472);
            if(!chapters)BuildWorldGrid();else BuildEraChapters();
            EraRule(root,64,814,1472);
            Label(root,"V20：每时代九关、每三关合成一曲；九个主线片段开启下一时代。现代页包含旧三章原型与第九章终局标杆。",64,842,1450,35,18,false,Moss);
        }
        void BuildWorldGrid()
        {
            for(int i=0;i<EraNames.Length;i++){
                int n=i;float x=64+(i%3)*300,y=275+(i/3)*173;
                bool active=selectedEra==i;
                var tile=Panel(root,x,y,278,149,active?Moss:(Color)new Color32(212,184,149,255));((ArchiveRoundedImage)tile).radius=24;
                var button=tile.gameObject.AddComponent<Button>();button.targetGraphic=tile;
                button.onClick.AddListener(()=>{selectedEra=n;selectedEraChapter=0;Show("worlds");});tile.gameObject.name="选择时代 "+EraNames[i];
                var atlas=Resources.Load<Texture2D>("ArchiveUI/EraDesignAtlas");
                if(atlas){var art=Rect("时代概念插画",tile.transform,8,80,262,61).gameObject.AddComponent<RawImage>();art.texture=atlas;art.raycastTarget=false;art.uvRect=new UnityEngine.Rect((40+i%3*317)/1672f,1-(345+i/3*203)/941f,290/1672f,85/941f);}
                Label(tile.transform,EraNames[i],20,10,238,40,i==2?26:32,true,active?Sand:ink);
                Label(tile.transform,EraStatus(i),22,53,238,25,16,false,active?Sand:Moss);
            }
            var panel=Panel(root,994,275,542,495,new Color32(212,184,149,255));((ArchiveRoundedImage)panel).radius=24;
            EraPicture(panel.transform,selectedEra==0?"ArchiveUI/ZhouSettlementConcept":"ArchiveUI/ChapterPhotosV8",16,16,510,227,selectedEra==8?1:-1);
            // Future eras do not borrow modern art as if it were completed content.
            if(selectedEra!=0&&selectedEra!=8){
                Panel(panel.transform,16,16,510,227,Sage);
                Label(panel.transform,"时代规划",42,70,452,65,42,true,Sand);
                Label(panel.transform,"场景、曲目与史料将逐关研究后制作",42,145,452,64,21,false,Sand);
            }
            Label(panel.transform,EraNames[selectedEra]+" · "+EraThemes[selectedEra],28,265,490,53,29,true);
            Label(panel.transform,selectedEra==0?"九个章节 / 三首原创配乐曲目\n首章试玩；不是古代原曲复原。":selectedEra==8?"现代九章规划；旧三章保留试玩，第九章为当前终局标杆。\n第九章场景正在重新制作。":"九章玩法已规划，正式关卡尚未制作。\n音乐门槛与内容开放分别判断。",28,328,490,85,20);
            EraButton(panel.transform,"查看章节",28,426,486,()=>{selectedEraChapter=0;Show("worldchapters");});
        }
        void BuildEraChapters()
        {
            bool zhou=selectedEra==0,modern=selectedEra==8;
            string[] titles=PlannedChapters[selectedEra];
            for(int i=0;i<titles.Length;i++){
                int n=i;float x=64+i%3*300,y=295+i/3*159;
                var tile=Panel(root,x,y,278,130,selectedEraChapter==i?Moss:(Color)new Color32(212,184,149,255));((ArchiveRoundedImage)tile).radius=22;
                var button=tile.gameObject.AddComponent<Button>();button.targetGraphic=tile;button.onClick.AddListener(()=>{selectedEraChapter=n;Show("worldchapters");});
                tile.gameObject.name="查看章节 "+i;
                Color color=selectedEraChapter==i?Sand:ink;
                Label(tile.transform,(i+1).ToString("00")+"  "+titles[i],18,19,242,49,27,true,color);
                string status=modern&&i==8?(Modern09PreviewAvailable?"场景预览 · 玩法未完成":"场景制作中 · 本包未开放"):zhou&&i==0?"首章探索试玩":MusicGateOpen(selectedEra)?"正式关卡制作中":"需完成前一时代歌曲";
                Label(tile.transform,status,18,84,244,35,17,false,color);
            }
            var detail=Panel(root,994,275,542,495,new Color32(212,184,149,255));((ArchiveRoundedImage)detail).radius=24;
            if(zhou) EraPicture(detail.transform,"ArchiveUI/ZhouSettlementConcept",16,16,510,218);
            else Panel(detail.transform,16,16,510,218,Sage).raycastTarget=false;
            Label(detail.transform,(selectedEraChapter+1).ToString("00")+"  "+titles[selectedEraChapter],28,254,486,58,34,true);
            Label(detail.transform,modern&&selectedEraChapter==8?(Modern09PreviewAvailable?"第九章场景预览；正式玩法未完成。":"第九章正在重新制作，本验证包尚未开放。\n原有三章可从下方试玩。"):modern?"现代九章制作中；旧三章从下方试玩。":zhou&&selectedEraChapter==0?"门楼记录 → 前庭目录 → 隐藏声匣\n校准音调、录音后返回南门归档。":MusicGateOpen(selectedEra)?"独立场景尚未制作。":"需集齐前一时代九个主线片段。",28,326,485,86,20);
            if(modern)for(int j=0;j<4;j++){int index=j;string label=j==3?"第九章漫游":("原型 "+(j+1));EraButton(detail.transform,label,28+j*122,426,114,()=>{if(index==3)LaunchModern09Roam();else Launch(ModernScenes[index]);},j==3?Modern09PreviewAvailable:Application.CanStreamedLevelBeLoaded(ModernScenes[j]));}
            else EraButton(detail.transform,zhou&&selectedEraChapter==0?"进入庭前初声":"正式关卡制作中",28,426,486,()=>{if(zhou&&selectedEraChapter==0)Launch("ZhouChapter01");},zhou&&selectedEraChapter==0&&Application.CanStreamedLevelBeLoaded("ZhouChapter01"));
        }
    }
}
