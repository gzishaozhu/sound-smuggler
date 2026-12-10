using UnityEngine;
namespace SoundSmuggler {
 public sealed partial class ArchiveFrontEnd {
  Transform inquiryReading;
  public void ReadInvestigationDocument(int n){
   if(n<0||n>=BroadcastSurvey.Notes.Length)return;
   Pause(true);ArchiveReferenceHud.InteractHeld=false;
   if(inquiryReading)Destroy(inquiryReading.gameObject);
   inquiryReading=Rect("调查文书阅读遮罩",root,0,0,1672,941);inquiryReading.localScale=new Vector3(1600f/1672,900f/941,1);
   Panel(inquiryReading,0,0,1672,941,new Color(0,0,0,.8f)).raycastTarget=true;
   ChoicePaper(inquiryReading,"铜框文书",new Rect(374,164,924,620));
   CraftText(inquiryReading,BroadcastSurvey.Titles[n],432,211,800,72,38).font=titleFont;
   ChoiceLine(inquiryReading,432,296,800);
   CraftText(inquiryReading,ArchiveBindings.Instruction(BroadcastSurvey.Notes[n]),432,324,800,259,28);
   CraftText(inquiryReading,"记录已收入本局线索；地图可以回看和追踪区域。",432,610,800,44,22);
   CraftControl(inquiryReading,"关闭调查文书","继续调查 · Esc",new Rect(602,691,468,58),CloseInquiryReading);
  }
  void CloseInquiryReading(){if(inquiryReading)Destroy(inquiryReading.gameObject);inquiryReading=null;ArchiveReferenceHud.InteractHeld=false;Resume();}
 }
}
