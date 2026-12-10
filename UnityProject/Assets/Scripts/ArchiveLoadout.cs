using UnityEngine;
namespace SoundSmuggler {
public static class ArchiveLoadout {
 public static readonly string[] Ids={"fists","dagger","blade","projector"};
 public static bool ValidWeapon(string id)=>System.Array.IndexOf(Ids,id)>=0;
 public static string Name(string id)=>id=="blade"?"破阵大刀":id=="dagger"?"藏锋短刃":id=="projector"?"声束发射器":"徒手";
 public static string Model(string id)=>id=="blade"?"Blade":id=="dagger"?"Dagger":id=="projector"?"Projector":"";
 public static int Damage(string id)=>id=="blade"?45:id=="dagger"?18:id=="projector"?20:25;
 public static float Reach(string id)=>id=="blade"?3:id=="dagger"?1.8f:id=="projector"?18:2.3f;
 public static float Cooldown(string id)=>id=="blade"?1.5f:id=="dagger"?.45f:id=="projector"?.7f:.85f;
 public static float Windup(string id)=>id=="blade"?.32f:id=="dagger"?.10f:id=="projector"?.15f:0;
 public static string ModelPath(string id)=>"ArchiveWeapons/"+Model(id);
 public static ArchiveV20Progression Ledger=>ArchiveV20Progression.ForSession(ArchiveFrontEnd.Active&&ArchiveFrontEnd.Instance.IsGuest);
}
}
