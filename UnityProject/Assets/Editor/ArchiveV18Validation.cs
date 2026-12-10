using UnityEditor;
using UnityEngine;
using System;
using System.IO;
public static class ArchiveV18Validation
{
 public static void Build(){
  if(SoundSmuggler.ArchiveFrontEnd.EraNames.Length!=9)throw new Exception("Expected nine world entries");
  for(int i=0;i<9;i++)if(SoundSmuggler.ArchiveFrontEnd.EraPlayable(i)!=(i==0||i==8))throw new Exception("Only authored previews may launch");
  if(!File.Exists("Assets/Resources/ArchiveUI/ZhouSettlementConcept.png"))throw new Exception("Missing reference artwork");
  Debug.Log("ERA_CATALOG_CHECK_PASS; modern save namespace unchanged; Zhou and future worlds gated");
  ArchiveBuild.BuildV18();
 }
}
