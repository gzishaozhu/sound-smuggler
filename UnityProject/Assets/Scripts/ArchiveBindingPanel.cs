using System;
using UnityEngine;
using UnityEngine.UI;
namespace SoundSmuggler {
 public sealed partial class ArchiveFrontEnd {
  string bindingCapture;int bindingFrame;Text bindingNotice;
  void OpenBindingPanel(){
   if(craftModal)Destroy(craftModal.gameObject);
   craftModal=Panel(craftRoot,0,0,1672,941,new Color(0,0,0,.82f)).transform;
   ChoicePaper(craftModal,"按键绑定纸卷",CR(355,105,968,730));
   CraftText(craftModal,"按键绑定",395,130,790,49,34).font=titleFont;
   bindingNotice=CraftText(craftModal,"点击条目，再按新键。重复按键会被拒绝；Esc 取消当前操作。",395,186,860,53,20);
   ChoiceLine(craftModal,395,235,860);
   for(int i=0;i<ArchiveBindings.Actions.Length;i++){
    int n=i;string id=ArchiveBindings.Actions[i];float x=395+(i/9)*445,y=249+(i%9)*51;
    var r=CR(x,y,420,45);var art=SettingsPaper(craftModal,"绑定_"+id,r);art.raycastTarget=true;
    var t=CraftText(art.transform,ArchiveBindings.Names[n],12,5,228,35,21);t.alignment=TextAnchor.MiddleLeft;
    var keyArt=ApprovedArt(art.transform,"铜框按键",ApprovedTexture("Profile",true),CR(250,3,158,38),CR(1116,716,263,66),false,false,24,true);
    var keyText=CraftText(keyArt.transform,ArchiveBindings.Label(ArchiveBindings.Key(settingsDraft,id)),7,3,144,32,18,craftGold);keyText.alignment=TextAnchor.MiddleCenter;
    ChoiceLine(art.transform,12,44,396);
    var btn=art.gameObject.AddComponent<Button>();btn.targetGraphic=art;btn.onClick.AddListener(()=>{bindingCapture=id;bindingFrame=Time.frameCount;bindingNotice.text="请按新键："+ArchiveBindings.Names[n]+" · Esc 取消";});
   }
   CraftControl(craftModal,"关闭按键绑定","完成 · 返回设置",CR(649,744,370,60),()=>{bindingCapture=null;Destroy(craftModal.gameObject);craftModal=null;});
  }
  bool UpdateBindingPanel(){
   if(!craftModal||resolutionPending)return false;
   if(Input.GetKeyDown(KeyCode.Escape)){if(bindingCapture!=null){bindingCapture=null;bindingNotice.text="已取消本次改键";}else{Destroy(craftModal.gameObject);craftModal=null;}return true;}
   if(bindingCapture==null||Time.frameCount<=bindingFrame)return true;
   foreach(KeyCode key in Enum.GetValues(typeof(KeyCode)))if(Input.GetKeyDown(key)){
    if(ArchiveBindings.Assign(settingsDraft,bindingCapture,key,out var error)){bindingCapture=null;OpenBindingPanel();bindingNotice.text="已修改 · 关闭面板后点击应用保存";}else bindingNotice.text=error;
    break;
   }return true;
  }
 }
}
