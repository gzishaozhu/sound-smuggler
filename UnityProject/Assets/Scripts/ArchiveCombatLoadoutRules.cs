using System;

/// <summary>
/// D09-D13 的配装层规则。技能只能占两个主动槽；武器的伤害、噪声和冷却必须同时计入遭遇系统。
/// </summary>
public static class ArchiveCombatLoadoutRules
{
    public struct WeaponSpec
    {
        public string id; public int damage; public float cooldown; public float noise; public float reach;
    }

    public static WeaponSpec Weapon(string id)
    {
        switch (id)
        {
            case "dagger": return new WeaponSpec{id="dagger",damage=22,cooldown=.55f,noise=.35f,reach=2.3f};
            case "sword": return new WeaponSpec{id="sword",damage=30,cooldown=1.05f,noise=.65f,reach=2.6f};
            case "pistol": return new WeaponSpec{id="pistol",damage=38,cooldown=1.4f,noise=1f,reach=12f};
            default: return new WeaponSpec{id="fists",damage=12,cooldown=.7f,noise=.18f,reach=2.1f};
        }
    }

    public static bool ValidSlot(int slot) { return slot == 0 || slot == 1; }
    public static bool CanEquipSkill(string id, int slot, bool unlocked, bool inSafeZone)
    {
        return ValidSlot(slot) && unlocked && inSafeZone && id != null && (id=="pulse"||id=="decoy"||id=="cloak"||id=="quiet"||id=="parry"||id=="echo");
    }
    public static float TickCooldown(float value, float dt, bool paused) { return paused ? value : Math.Max(0f,value-Math.Max(0f,dt)); }
    public static float NoiseAfterAttack(float current, WeaponSpec weapon, bool recording) { return Math.Min(1f,current+(recording?0.18f:0f)+weapon.noise); }
    public static bool CanUseSkill(string id, int sampleMask, float cooldown, bool paused)
    {
        if (paused || cooldown > 0f || id == null) return false;
        return (id=="pulse"||id=="decoy"||id=="echo") ? sampleMask != 0 : true;
    }
}
