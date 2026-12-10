using System;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;
namespace SoundSmuggler {
 public sealed partial class ArchiveFrontEnd {
  // Only the isolated validation session can open this component sheet.
  internal void ShowButtonStateSamples(){
   if(!ArchiveProfiles.IsTest)throw new InvalidOperationException("Validation session required");
   Show("pause");
   var shade=Rect("按钮六态样张",approvedRoot,210,160,1260,630).gameObject.AddComponent<Image>();
   shade.color=new Color(.08f,.065f,.04f,1);
   ApprovedText(shade.transform,"样张标题","木铜按钮 · 交互状态对照",new Rect(50,20,1150,70),36,approvedGold);
   string[] names={"默认","悬停","按下","键盘焦点","不可用","处理中"};
   for(int i=0;i<names.Length;i++){
    var box=new Rect(65+i%3*405,130+i/3*185,330,82);
    var im=ApprovedArt(shade.transform,"样张-"+names[i],ApprovedTexture("Profile",true),box,new Rect(1116,716,263,66),true,true,24,true);
    var button=SetupApprovedButton(im,()=>{},i<4);var colors=button.colors;colors.fadeDuration=0;button.colors=colors;
    ApprovedText(im.transform,"按钮文字",i==4?"尚未解锁":i==5?"正在处理":"继续游戏",new Rect(12,0,306,82),30,approvedGold,false,TextAnchor.MiddleCenter);
    ApprovedText(shade.transform,"状态"+i,names[i],new Rect(box.x,box.y+90,330,50),24,approvedGold,false,TextAnchor.MiddleCenter);
    var pointer=new PointerEventData(EventSystem.current){button=PointerEventData.InputButton.Left};
    if(i==1||i==2){button.OnPointerEnter(pointer);im.GetComponent<ArchiveApprovedButton>().OnPointerEnter(pointer);}
    if(i==2)button.OnPointerDown(pointer);
    if(i==3){button.OnSelect(new BaseEventData(EventSystem.current));im.GetComponent<ArchiveApprovedButton>().OnSelect(null);}
   }
   ApprovedText(shade.transform,"字体来源","当前字体："+approvedFont.name+" · 系统字体回退，未分发字体文件",new Rect(50,530,1160,70),22,approvedGold);
  }
 }
}
