using System;
using System.IO;
using System.Reflection;
using UnityEngine;
using SoundSmuggler;
public static class ArchiveV30DataCheck {
 public static void Run(){
  string path=Path.GetFullPath("Temp/craft-save-"+DateTime.UtcNow.Ticks+".json");
  Func<ArchiveV20Progression> read=()=> (ArchiveV20Progression)Activator.CreateInstance(typeof(ArchiveV20Progression),BindingFlags.Instance|BindingFlags.NonPublic,null,new object[]{path,false},null);
  var a=read();for(int i=0;i<12;i++)a.Complete("TEST-"+i,null,null,3);
  if(!a.Buy("recorder_head")||!a.Upgrade("recorder_head")||!a.SavePreset()||!a.ToggleLock("recorder_head")||!a.ToggleEquip("recorder_head"))throw new Exception("Setup failed");
  var b=read();if(!b.HasEquipment("recorder_head")||!b.IsUpgraded("recorder_head")||!b.IsLocked("recorder_head")||b.IsEquipped("recorder_head")||!b.HasPreset)throw new Exception("Reload lost state");
  if(b.Dismantle("recorder_head"))throw new Exception("Locked dismantle succeeded");
  if(!b.LoadPreset()||!b.IsEquipped("recorder_head"))throw new Exception("Preset reload failed");
  b.ToggleLock("recorder_head");int coins=b.Coins;if(!b.Dismantle("recorder_head")||b.Coins!=coins+100||b.HasEquipment("recorder_head"))throw new Exception("Dismantle failed");
  var c=read();if(c.HasEquipment("recorder_head")||c.Coins!=coins+100)throw new Exception("Dismantle persistence failed");
  Directory.CreateDirectory("Builds/ArchiveV30/CraftValidation");File.WriteAllText("Builds/ArchiveV30/CraftValidation/persistence.txt","PASS save/reload equipment, upgrades, lock, unequip and preset\nPASS locked dismantle protection\nPASS preset restoration\nPASS dismantle refund and reload\nIsolated test file: "+path);
  Debug.Log("CRAFT_PERSISTENCE_PASS");
 }
}
