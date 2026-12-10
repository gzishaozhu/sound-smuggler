using System;
using UnityEngine;
using UnityEngine.UI;
using SoundSmuggler;
public static class ArchivePageBatchValidation {
 static void Check(bool ok,string message){if(!ok)throw new Exception(message);}
 public static void Validate(){
  ArchiveEvidenceSnapshotValidation.Validate();
  string error;
  Check(!ArchiveProfiles.ValidateName("",out error),"Empty name");
  Check(ArchiveProfiles.ValidateName(new string('音',12),out error),"12 characters");
  Check(!ArchiveProfiles.ValidateName(new string('音',13),out error),"13 characters");
  Check(!ArchiveProfiles.ValidateName("声音\n档案",out error),"Control character");
  Check(ArchiveProfiles.ValidateName("音e\u0301",out error),"Combining mark");
  var go=new GameObject("Button state validation",typeof(RectTransform),typeof(Image),typeof(Button),typeof(Outline));
  try{
   var edge=go.GetComponent<Outline>();var button=go.GetComponent<Button>();
   var state=go.AddComponent<ArchiveApprovedButton>();state.frame=edge;
   state.OnPointerEnter(null);Check(edge.enabled,"Hover");
   state.OnSelect(null);state.OnPointerExit(null);Check(edge.enabled,"Focus survives pointer exit");
   state.OnPointerEnter(null);state.OnDeselect(null);Check(edge.enabled,"Hover survives deselection");
   state.OnPointerExit(null);Check(!edge.enabled,"Idle");
   button.interactable=false;state.OnSelect(null);Check(!edge.enabled,"Disabled cannot highlight");
  }finally{UnityEngine.Object.DestroyImmediate(go);}
  foreach(var page in new[]{"Profile","Lobby","Pause","Loading"})
   foreach(var suffix in new[]{"","Clean"})Check(Resources.Load<Texture2D>("ArchiveUI/V45_"+page+suffix),"Missing approved artwork "+page+suffix);
  var music=Resources.Load<AudioClip>(ArchiveLicensedMusic.Resource);
  Check(music&&music.length>120&&music.length<140,"Licensed song imported at expected duration");
  Debug.Log("B01_B05_PAGE_COMPONENTS_PASS (runtime flows require ApprovedTest)");
 }
 public static void Build(){Validate();ArchiveV45BuildEntry.BuildVersion("ArchiveV57");}
}
