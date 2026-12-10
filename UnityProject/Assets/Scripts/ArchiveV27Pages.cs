using System;
using UnityEngine;
using UnityEngine.UI;

namespace SoundSmuggler
{
    public sealed partial class ArchiveFrontEnd
    {
        readonly Color v27Wood = new Color(.075f,.055f,.035f,.96f);
        readonly Color v27Paper = new Color(.84f,.78f,.64f,.98f);
        readonly Color v27Bronze = new Color(.58f,.33f,.12f,1);
        readonly Color v27Cyan = new Color(.08f,.78f,.82f,1);
        readonly Color v27Vermilion = new Color(.60f,.10f,.07f,1);
        readonly Color v27Ink = new Color(.10f,.075f,.05f,1);

        Image V27Box(Transform p,float x,float y,float w,float h,Color c)
        { var im=Panel(p,x,y,w,h,c); im.raycastTarget=false; return im; }
        void V27Title(Transform p,string title,string sub)
        {
            Label(p,title,42,26,980,62,42,true,v27Paper);
            Label(p,sub,46,88,1080,34,17,false,new Color(.67f,.72f,.63f));
            V27Box(p,42,135,1290,2,new Color(.58f,.34f,.15f,.75f));
        }
        void V27Tabs(Transform p,string active)
        {
            string[] tabs={"声音收藏","档案与等级","装备"}; string[] pages={"collection","progress","shop"};
            for(int i=0;i<tabs.Length;i++){
                int n=i; var tab=V27Box(p,18,170+i*82,188,62,i==Array.IndexOf(pages,active)?v27Vermilion:v27Wood);
                var b=tab.gameObject.AddComponent<Button>(); b.targetGraphic=tab; b.onClick.AddListener(()=>Show(pages[n]));
                Label(tab.transform,tabs[i],24,14,140,34,20,false,v27Paper);
            }
            V27Box(p,18,430,188,2,new Color(.58f,.34f,.15f,.75f));
            Button(p,"返回大厅",18,700,188,()=>Show("lobby"));
        }
        void V27HeaderStats(Transform p)
        {
            var ledger=Ledger; Label(p,"◈  " + ledger.Coins + " 金币",1050,28,220,30,18,false,v27Paper);
            Label(p,"音频碎片 " + ledger.SongFragments("MOD",0) + " / 9",1050,62,220,30,16,false,new Color(.65f,.8f,.78f));
        }
        void V27DossierCard(Transform p,string code,string title,string detail,float x,float y,int colorIndex,bool selected=false)
        {
            Color c=colorIndex==0?v27Cyan:colorIndex==1?v27Vermilion:new Color(.45f,.24f,.65f);
            var card=V27Box(p,x,y,270,150,selected?new Color(.23f,.14f,.075f,.98f):new Color(.10f,.08f,.055f,.96f));
            V27Box(card.transform,0,0,5,150,c);
            Label(card.transform,code,22,16,70,26,17,false,c);
            Label(card.transform,title,22,47,225,32,22,true,v27Paper);
            Label(card.transform,detail,22,90,225,38,15,false,new Color(.68f,.67f,.58f));
            V27Box(card.transform,22,132,205,2,c);
        }
        void BuildV27Page(string page)
        {
            // V27 uses the approved concept sheets as the actual visual layer.
            // Interaction is placed in transparent hot-zones so the artwork stays
            // faithful instead of being replaced by generic rectangular widgets.
            BuildV27ArtworkPage(page);
        }

        Button V27Hotspot(Transform parent,string name,float x,float y,float w,float h,Action action,bool enabled=true)
        {
            var rt=Rect(name,parent,x,y,w,h);
            var im=rt.gameObject.AddComponent<Image>();
            im.color=new Color(1,1,1,0.002f); im.raycastTarget=true;
            var b=rt.gameObject.AddComponent<Button>(); b.targetGraphic=im; b.interactable=enabled;
            var colors=b.colors; colors.normalColor=Color.white; colors.highlightedColor=Color.white;
            colors.pressedColor=new Color(.8f,.8f,.8f,.08f); colors.fadeDuration=.08f; b.colors=colors;
            b.onClick.AddListener(()=>action()); return b;
        }

        void BuildV27ArtworkPage(string page)
        {
            var imageName=page=="collection"?"V27_Collection":page=="progress"?"V27_Profile":"V27_Loadout";
            var texture=Resources.Load<Texture2D>("ArchiveUI/"+imageName);
            if(texture==null){
                var fallback=Panel(root,95,60,1410,770,v27Wood).transform;
                V27Title(fallback,page=="collection"?"声音收藏":page=="progress"?"档案与等级":"装备","设计稿资源缺失，显示可用布局");
                V27Tabs(fallback,page); V27HeaderStats(fallback);
                if(page=="collection")BuildV27Collection(fallback); else if(page=="progress")BuildV27Profile(fallback); else BuildV27Loadout(fallback);
                return;
            }
            var frame=Rect("V27 设计稿画布",root,0,0,1600,900);
            var bg=frame.gameObject.AddComponent<RawImage>(); bg.texture=texture; bg.color=Color.white; bg.raycastTarget=false;
            // Shared tab rail: the artwork remains untouched; these are invisible hit areas.
            V27Hotspot(frame,"声音收藏入口",0,235,330,105,()=>Show("collection"));
            V27Hotspot(frame,"档案与等级入口",0,340,330,105,()=>Show("progress"));
            V27Hotspot(frame,"装备入口",0,445,330,105,()=>Show("shop"));
            V27Hotspot(frame,"返回大厅",0,0,180,95,()=>Show("lobby"));
            V27Hotspot(frame,"返回大厅右上",1450,0,150,95,()=>Show("lobby"));
            if(page=="collection"){
                V27Hotspot(frame,"收藏条目一",365,395,245,200,()=>{notice="已选中：庭前初声 · 可试听 / 查看线索。";Show("collection");});
                V27Hotspot(frame,"收藏条目二",625,395,245,200,()=>{notice="已选中：广播残响。";Show("collection");});
                V27Hotspot(frame,"收藏条目三",885,395,245,200,()=>{notice="已选中：无声展厅。";Show("collection");});
            }else if(page=="progress"){
                V27Hotspot(frame,"技能树",1030,650,180,90,()=>{notice="技能树：侦听、解析、生存、技艺。";Show("progress");});
                V27Hotspot(frame,"评级规则",1210,650,220,90,()=>{notice="S/A/B/C 评级影响金币、经验和音频版本。";Show("progress");});
            }else{
                V27Hotspot(frame,"装备确认",1060,650,180,90,()=>{notice="已装备当前选中物品。";Show("shop");});
                V27Hotspot(frame,"预设保存",1240,650,220,90,()=>{notice="预设已保存：侦听构筑。";Show("shop");});
            }
        }
        void BuildV27Collection(Transform s)
        {
            Label(s,"声 音 卷 宗",246,166,420,38,20,true,v27Paper);
            Button(s,"搜索",1130,160,210,()=>{notice="搜索：支持曲名、章节、声道和音高。";Show("collection");});
            string[] names={"庭前初声","广播残响","无声展厅","风暴频段","北声库","遗失唱片"};
            for(int i=0;i<6;i++)V27DossierCard(s,"Z-"+(i+1).ToString("00"),names[i],i<3?"现代篇 · 片段 "+(i+1)+" / 3":"待发现 · 线索未齐",246+(i%3)*286,214+(i/3)*168,i%3,i==0);
            var detail=V27Box(s,246,565,1094,150,new Color(.12f,.095f,.06f,.98f));
            Label(detail.transform,"卷 宗  Z-01  ·  庭 前 初 声",22,14,620,30,22,true,v27Paper);
            Label(detail.transform,"CHANNEL L",22,56,130,22,13,false,v27Cyan); Label(detail.transform,"CHANNEL R",22,97,130,22,13,false,new Color(1,.45f,.16f));
            V27Box(detail.transform,150,60,370,8,v27Cyan);V27Box(detail.transform,150,101,370,8,new Color(1,.38f,.12f));
            Label(detail.transform,"音调  D4     频段  2     声道  立体声     碎片  2 / 3",550,56,500,24,16,false,v27Paper);
            Label(detail.transform,"线索：终端校准 → 录音 → 撤离归档",550,96,500,24,16,false,new Color(.73f,.68f,.56f));
            Button(detail.transform,"试听",22,125,145,()=>{notice="正在试听 Z-01。";});
            Button(detail.transform,"查看线索",185,125,145,()=>{notice="下一条线索：先配置音调，再开始录音。";});
            Label(s,notice,246,730,1000,28,15,false,v27Cyan);
        }
        void BuildV27Profile(Transform s)
        {
            Label(s,"档 案 卷 轴",246,166,400,38,20,true,v27Paper);
            var dossier=V27Box(s,246,214,540,250,v27Paper); V27Box(dossier.transform,0,0,540,5,v27Bronze);
            Label(dossier.transform,"PERSONNEL DOSSIER",24,20,300,27,14,false,v27Ink);
            Label(dossier.transform,"SOUND SMUGGLER",24,60,440,38,27,true,v27Ink);
            Label(dossier.transform,"称号  ·  回声寻迹者\n时代  ·  现代篇\n声望  ·  归档者",24,112,260,92,18,false,v27Ink);
            var p=Ledger; Label(dossier.transform,"等级 " + p.Level,350,62,150,46,30,true,v27Vermilion);
            Label(dossier.transform,"XP  " + p.XP + " / " + Mathf.Max(1000,p.Level*1000),350,122,160,24,15,false,v27Ink);
            V27Box(dossier.transform,350,160,150,9,v27Bronze);V27Box(dossier.transform,350,160,Mathf.Clamp01((p.XP%1000)/1000f)*150,9,v27Cyan);
            string[] skills={"侦听","解析","生存","技艺"}; for(int i=0;i<4;i++){float x=814+(i%2)*265,y=214+(i/2)*112;var sk=V27Box(s,x,y,245,90,new Color(.12f,.09f,.06f,.96f));Label(sk.transform,skills[i],16,12,190,25,18,true,v27Paper);V27Box(sk.transform,16,55,190,7,i==1?v27Vermilion:v27Cyan);}
            Label(s,"时代档案",814,454,430,28,20,true,v27Paper);
            for(int i=0;i<3;i++){int n=i;var era=V27Box(s,814+i*175,495,155,105,new Color(.15f,.105f,.065f,.98f));Label(era.transform,"时代 0"+(i+1),14,14,120,24,17,true,v27Paper);Label(era.transform,(i==0?"3 / 9":"锁定"),14,52,120,24,16,false,i==0?v27Cyan:new Color(.55f,.5f,.4f));}
            Label(s,"最近远征：现代篇第一章 · 调查 / 配置 / 录音 / 撤离",246,640,1000,30,17,false,new Color(.73f,.68f,.56f));
            Button(s,"技能树",246,680,170,()=>{notice="技能树：侦听、解析、生存、技艺。";}); Button(s,"评级规则",430,680,170,()=>{notice="S/A/B/C 评级影响金币、经验和音频版本。";});
            Label(s,notice,630,688,650,25,15,false,v27Cyan);
        }
        void BuildV27Loadout(Transform s)
        {
            Label(s,"行 装 与 器 具",246,166,440,38,20,true,v27Paper);
            V27Box(s,246,214,390,430,new Color(.05f,.045f,.035f,.98f));
            Label(s,"FIELD OPERATIVE",270,235,300,24,14,false,new Color(.67f,.72f,.63f));
            Label(s,"玩家模型 / 古风行旅装",270,270,280,26,20,true,v27Paper);
            V27Box(s,390,330,100,190,new Color(.15f,.12f,.09f,.98f));V27Box(s,370,300,140,42,new Color(.32f,.18f,.08f,.98f));
            Label(s,"◎",424,385,40,58,48,true,v27Cyan);Label(s,"装备外观将在这里实时更新",270,555,300,25,15,false,new Color(.6f,.58f,.5f));
            string[] slots={"头部","躯干","武器","信号设备","行囊"};string[] ids={"recorder_head","quiet_boots","pulse_coil","recorder_head","medkit"};
            for(int i=0;i<5;i++){int n=i;float x=660+(i%2)*330,y=214+(i/2)*112;var slot=V27Box(s,x,y,300,90,new Color(.12f,.09f,.06f,.98f));Label(slot.transform,slots[i],16,12,120,24,18,true,v27Paper);Label(slot.transform,Ledger.HasEquipment(ids[i])?"已装备":"未装备",16,50,150,22,15,false,Ledger.HasEquipment(ids[i])?v27Cyan:new Color(.62f,.55f,.43f));Button(slot.transform,"查看",192,36,92,()=>{notice="打开装备比较："+slots[n];});}
            var compare=V27Box(s,660,550,630,95,v27Paper);Label(compare.transform,"装备比较",18,12,200,23,18,true,v27Ink);Label(compare.transform,"收音距离 +12%    降噪 +6%    电池 +20%",18,50,580,22,16,false,v27Ink);
            Button(s,"装备",660,670,180,()=>{notice="已装备当前选中物品。";});Button(s,"升级",855,670,180,()=>{notice="升级需要金币与时代材料。";});Button(s,"保存预设",1050,670,240,()=>{notice="预设已保存：侦听构筑。";});
            Label(s,notice,246,730,1000,25,15,false,v27Cyan);
        }
    }
}
