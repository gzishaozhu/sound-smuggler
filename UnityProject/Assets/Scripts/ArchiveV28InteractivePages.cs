using System;
using UnityEngine;
using UnityEngine.UI;

namespace SoundSmuggler
{
    public sealed partial class ArchiveFrontEnd
    {
        readonly Color v28Wood = new Color(.065f,.047f,.032f,1);
        readonly Color v28Wood2 = new Color(.12f,.082f,.048f,1);
        readonly Color v28Paper = new Color(.88f,.82f,.69f,1);
        readonly Color v28Ink = new Color(.09f,.065f,.045f,1);
        readonly Color v28Bronze = new Color(.58f,.36f,.16f,1);
        readonly Color v28Jade = new Color(.10f,.72f,.67f,1);
        readonly Color v28Red = new Color(.62f,.15f,.10f,1);
        int v28CollectionTab;
        string v28CollectionFilter="全部", v28SelectedSong="MOD-01";
        string[] v28SongNames={"寂静公寓 · 回声底稿","广播脊柱 · 断线残响","无声博物馆 · 失语展厅","现代篇 · 终末合奏"};

        Image V28Card(Transform p,float x,float y,float w,float h,Color c,float radius=14)
        {var im=Panel(p,x,y,w,h,c);var r=im as ArchiveRoundedImage;if(r)r.radius=radius;return im;}
        Text V28Text(Transform p,string value,float x,float y,float w,float h,int size,bool title=false,Color? color=null)
        {var t=Label(p,value,x,y,w,h,size,title,color??v28Paper);t.alignment=TextAnchor.UpperLeft;return t;}
        Button V28Button(Transform p,string value,float x,float y,float w,Action action,bool primary=false,bool enabled=true)
        {
            var im=V28Card(p,x,y,w,48,primary?v28Red:v28Wood2,9);im.raycastTarget=true;
            var b=im.gameObject.AddComponent<Button>();b.targetGraphic=im;b.interactable=enabled;
            var c=b.colors;c.normalColor=Color.white;c.highlightedColor=new Color(1.15f,1.08f,.92f);c.pressedColor=new Color(.75f,.68f,.54f);c.disabledColor=new Color(.4f,.4f,.35f,.55f);b.colors=c;
            var t=V28Text(im.transform,value,12,10,w-24,28,17,false,primary?v28Paper:v28Paper);t.alignment=TextAnchor.MiddleCenter;b.onClick.AddListener(()=>action());return b;
        }
        void V28Rule(Transform p,float x,float y,float w,Color c){var r=V28Card(p,x,y,w,2,c,0);r.raycastTarget=false;}
        void V28Heading(Transform p,string title,string sub)
        {V28Text(p,title,42,28,900,48,38,true,v28Paper);V28Text(p,sub,44,80,940,28,16,false,new Color(.65f,.72f,.64f));V28Rule(p,42,122,1280,v28Bronze);}
        void V28Tabs(Transform p,string active)
        {
            string[] names={"声音收藏","档案与等级","装备"};string[] pages={"collection","progress","shop"};
            for(int i=0;i<3;i++){int n=i;bool sel=pages[i]==active;var tab=V28Card(p,20,160+i*76,185,56,sel?v28Red:v28Wood2,8);var b=tab.gameObject.AddComponent<Button>();b.targetGraphic=tab;b.onClick.AddListener(()=>Show(pages[n]));V28Text(tab.transform,names[i],20,14,145,28,19,false,v28Paper);}
            V28Rule(p,20,410,185,v28Bronze);V28Button(p,"返回大厅",20,690,185,()=>Show("lobby"),false);
        }
        void V28TopData(Transform p)
        {var ledger=Ledger;V28Text(p,"◈  "+ledger.Coins+" 金币",1110,30,220,26,18,false,v28Paper);V28Text(p,"等级 "+ledger.Level+"  ·  XP "+ledger.XP,1110,61,260,26,16,false,v28Jade);}
        void BuildV28Page(string page)
        {
            var frame=V28Card(root,95,60,1410,770,v28Wood,18);frame.raycastTarget=false;V28Heading(frame.transform,page=="collection"?"声音收藏":page=="progress"?"档案与等级":"装备与预设",page=="collection"?"卷宗入耳，声迹成谱。":page=="progress"?"每一次远征，都改变档案的厚度。":"把工具带进正确的声音现场。");V28Tabs(frame.transform,page);V28TopData(frame.transform);
            if(page=="collection")BuildV28Collection(frame.transform);else if(page=="progress")BuildV28Progress(frame.transform);else BuildV28Loadout(frame.transform);
        }
        void BuildV28Collection(Transform p)
        {
            V28Text(p,"歌曲卷宗",245,155,300,32,22,true,v28Paper);
            string[] filters={"全部","现代篇","已完成","待发现"};
            for(int i=0;i<filters.Length;i++){int n=i;V28Button(p,filters[i],540+i*122,151,110,()=>{v28CollectionFilter=filters[n];Show("collection");},v28CollectionFilter==filters[i]);}
            V28Text(p,"搜索：曲名 / 章节 / 线索",1020,164,280,24,15,false,new Color(.63f,.69f,.62f));
            for(int i=0;i<v28SongNames.Length;i++){int n=i;float x=245+(i%2)*300,y=212+(i/2)*132;bool sel=v28SelectedSong==("MOD-0"+(i+1));var card=V28Card(p,x,y,278,108,sel?new Color(.22f,.14f,.075f,1):v28Wood2,12);V28Rule(card.transform,0,0,6,i==3?v28Red:v28Jade);V28Text(card.transform,"MOD-0"+(i+1),18,14,90,20,14,false,i==3?v28Red:v28Jade);V28Text(card.transform,v28SongNames[i],18,39,240,26,18,true,v28Paper);V28Text(card.transform,i<3?"旋律 1/3 · 节奏 1/3 · 伴奏 1/3":"未开放 · 完成现代篇九章",18,75,240,20,13,false,new Color(.64f,.64f,.54f));var b=card.gameObject.AddComponent<Button>();b.targetGraphic=card;b.onClick.AddListener(()=>{v28SelectedSong="MOD-0"+(n+1);Show("collection");});}
            var detail=V28Card(p,245,500,890,192,new Color(.11f,.075f,.045f,1),12);V28Text(detail.transform,"卷宗  "+v28SelectedSong+"  ·  "+v28SongNames[Mathf.Clamp(int.Parse(v28SelectedSong.Substring(5))-1,0,3)],20,17,800,28,21,true,v28Paper);V28Text(detail.transform,"主线声部",20,60,140,22,14,false,v28Jade);V28Text(detail.transform,"旋律  ·  节奏  ·  伴奏",155,60,300,22,16,false,v28Paper);V28Text(detail.transform,"线索来源",20,96,140,22,14,false,v28Jade);V28Text(detail.transform,"调查记录 → 配置音调 → A/B 路由 → 撤离归档",155,96,650,22,16,false,v28Paper);V28Text(detail.transform,"音调 D4    节拍 3/4    可试听版本：基础 / 三星变体",20,132,650,22,15,false,new Color(.75f,.68f,.54f));V28Button(detail.transform,"试听",700,132,82,()=>{notice="正在试听 "+v28SelectedSong+"。";Show("collection");},true);V28Button(detail.transform,"回看线索",790,132,100,()=>{notice="线索回看：先确认区域，再用侦听比较 A/B 声路。";Show("collection");});
            V28Text(p,notice,245,714,900,25,15,false,v28Jade);
        }
        void BuildV28Progress(Transform p)
        {
            V28Text(p,"档案卷轴",245,155,350,32,22,true,v28Paper);var ledger=Ledger;
            var profileCard=V28Card(p,245,205,440,235,v28Paper,12);V28Text(profileCard.transform,"PERSONNEL DOSSIER",22,20,300,22,13,false,v28Ink);V28Text(profileCard.transform,"SOUND SMUGGLER",22,55,380,35,25,true,v28Ink);V28Text(profileCard.transform,"称号 · 回声寻迹者\n时代 · 现代篇\n状态 · 调查标杆制作中",22,108,250,90,17,false,v28Ink);V28Text(profileCard.transform,"等级 "+ledger.Level,300,55,120,36,27,true,v28Red);V28Text(profileCard.transform,"XP "+ledger.XP,300,102,120,22,15,false,v28Ink);V28Card(profileCard.transform,300,145,105,8,new Color(.55f,.4f,.2f),4);V28Card(profileCard.transform,300,145,105*Mathf.Clamp01((ledger.XP%180)/180f),8,v28Jade,4);
            string[] skills={"侦听","解析","潜行","干扰"};for(int i=0;i<4;i++){float x=715+(i%2)*260,y=205+(i/2)*90;var c=V28Card(p,x,y,240,72,v28Wood2,10);V28Text(c.transform,skills[i],16,13,120,24,17,true,v28Paper);V28Text(c.transform,i==0?"已解锁":"等级 "+(i+1)+" 解锁",16,42,170,19,13,false,i==0?v28Jade:new Color(.62f,.55f,.43f));}
            V28Text(p,"现代篇通行",715,408,300,28,20,true,v28Paper);V28Text(p,"歌曲 3 / 9  ·  已开放章节 3 / 9",715,445,480,24,16,false,new Color(.72f,.72f,.62f));V28Card(p,715,482,450,9,new Color(.34f,.24f,.13f),4);V28Card(p,715,482,150,9,v28Jade,4);V28Text(p,"完成现代篇九章基础歌曲后，开启下一时代。",715,515,490,24,15,false,v28Paper);
            V28Text(p,"章节评级",245,500,300,28,20,true,v28Paper);for(int i=0;i<3;i++){var c=V28Card(p,245+i*160,542,145,86,v28Wood2,9);V28Text(c.transform,"第 "+(i+1)+" 章",14,13,110,22,16,true,v28Paper);V28Text(c.transform,i==0?"★ ☆ ☆":"未完成",14,49,110,20,15,false,i==0?v28Jade:new Color(.58f,.53f,.43f));}
            V28Button(p,"技能说明",715,580,145,()=>{notice="技能只在安全区换装；隐身仍会被脚步和录音暴露。";Show("progress");});V28Button(p,"评级规则",875,580,145,()=>{notice="一星主目标，二星额外调查，三星本章三段声音。";Show("progress");});V28Text(p,notice,245,714,900,25,15,false,v28Jade);
        }
        void BuildV28Loadout(Transform p)
        {
            V28Text(p,"行装与器具",245,155,350,32,22,true,v28Paper);V28Text(p,"安全区内选择预设，进入关卡后保持冷却与资源状态。",245,187,620,22,15,false,new Color(.65f,.69f,.61f));
            var mannequin=V28Card(p,245,225,310,390,new Color(.09f,.065f,.045f,1),12);V28Text(mannequin.transform,"FIELD OPERATIVE",22,20,240,22,13,false,new Color(.65f,.72f,.64f));V28Text(mannequin.transform,"玩家 / 古风行旅装",22,55,240,28,20,true,v28Paper);V28Text(mannequin.transform,"◈",118,140,85,100,74,true,v28Jade);V28Text(mannequin.transform,"装备会同步到角色外观和 HUD 技能状态。",22,325,270,40,14,false,new Color(.62f,.59f,.5f));
            string[] slots={"头部设备","鞋履","干扰器","收音设备","行囊"};string[] ids={"recorder_head","quiet_boots","pulse_coil","recorder_head","medkit"};for(int i=0;i<5;i++){int n=i;float x=590+(i%2)*270,y=225+(i/2)*92;var c=V28Card(p,x,y,245,74,v28Wood2,9);V28Text(c.transform,slots[i],15,11,150,22,16,true,v28Paper);bool owned=Ledger.HasEquipment(ids[i])||(ids[i]=="medkit"&&Ledger.Medkits>0);V28Text(c.transform,owned?"已装备 / 可调整":"未拥有",15,42,140,18,13,false,owned?v28Jade:new Color(.62f,.55f,.43f));V28Button(c.transform,owned?"查看":"购买",155,21,75,()=>{if(!owned){if(Ledger.Buy(ids[n]))notice="购买成功："+slots[n];else notice="金币不足或已经拥有该装备。";}else notice="已选中："+slots[n];Show("shop");},owned);}
            var compare=V28Card(p,590,510,515,105,v28Paper,10);V28Text(compare.transform,"当前预设 · 侦听构筑",18,15,300,23,18,true,v28Ink);V28Text(compare.transform,"侦听距离 +12%   脚步噪声 -10%   干扰冷却 -2s",18,53,470,22,15,false,v28Ink);V28Button(p,"装备当前选择",590,642,160,()=>{notice="已装备当前选择。";Show("shop");},true);V28Button(p,"升级",765,642,120,()=>{notice="升级需要金币与固定时代材料。";Show("shop");});V28Button(p,"保存预设",900,642,160,()=>{notice="预设已保存：侦听构筑。";Show("shop");});V28Text(p,notice,245,714,900,25,15,false,v28Jade);
        }
    }
}
