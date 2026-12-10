using System;
using UnityEngine;
namespace SoundSmuggler {
public sealed partial class ArchiveFrontEnd {
 OpeningCgPlayer approvedOpening;
 internal bool OpeningPictureReady=>approvedOpening&&approvedOpening.HasFrames;
 internal Action OpeningPauseForReview;
 void BeginOpeningCinematic(){
  if(approvedOpening||loading)return;
  PlayerPrefs.SetString(Key("scene"),"ZhouChapter01");PlayerPrefs.Save();
  Show("opening-cg");
 }
 void BuildOpeningCinematic(){
  if(approvedOpening)return;
  Pause(true);
  if(canvas)canvas.gameObject.SetActive(false);
  var go=new GameObject("Opening CG");go.transform.SetParent(transform,false);
  approvedOpening=go.AddComponent<OpeningCgPlayer>();
  if(ArchiveProfiles.IsTest)OpeningPauseForReview=()=>approvedOpening.TogglePause();
  approvedOpening.Begin(bodyFont,Ledger.Options.soundVolume,()=>{
   approvedOpening=null;OpeningPauseForReview=null;
   if(canvas)canvas.gameObject.SetActive(true);
   Debug.Log("OPENING_CG_HANDOFF approved-player");
   Launch("ZhouChapter01");
  });
 }
}
}
