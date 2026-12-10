using System;

namespace SoundSmuggler
{
    [Serializable]
    public struct ZH01EvidencePoint
    {
        public float x, y, z;
        public ZH01EvidencePoint(float x, float y, float z) { this.x = x; this.y = y; this.z = z; }
    }
    public struct ZH01GuardSenses
    {
        // visible must already pass distance + view cone + unobstructed raycast.
        public bool visible, freshNoise, reachedEvidence;
        public float visibleDistance;
        public ZH01EvidencePoint seenPoint, heardPoint;
    }
    // Two hostile NPCs use the same fair evidence rules with different profiles.
    // Neutral archivist is never instantiated with this hostile brain.
    public sealed class ZH01GuardRules
    {
        public enum Mode { Patrol, Suspicious, Investigate, Chase, Search, Windup, Recovery, Stunned, Defeated }
        public Mode State { get; private set; }
        public ZH01EvidencePoint LastEvidence { get; private set; }
        public ZH01EvidencePoint LockedAttackPoint { get; private set; }
        public bool AttackThisTick { get; private set; }
        public float Health { get; private set; } = 60;
        public float Suspicion { get; private set; }
        public float WindupSeconds = .8f, RecoverySeconds = 1.1f, AttackReach = 2;
        float timeInState, lossSeconds, searchSeconds;
        public bool CanMove { get { return State == Mode.Patrol || State == Mode.Investigate || State == Mode.Chase || State == Mode.Search; } }
        void Enter(Mode mode) { State = mode; timeInState = 0; }
        public void Tick(float dt, ZH01GuardSenses sense)
        {
            AttackThisTick = false;
            if (dt < 0 || float.IsNaN(dt) || float.IsInfinity(dt) || State == Mode.Defeated) return;
            timeInState += dt;
            if (State == Mode.Stunned) { if (timeInState >= 3) { searchSeconds = 0; Enter(Mode.Search); } return; }
            if (State == Mode.Windup)
            {
                // Intentionally ignore live player position: committed attacks cannot turn mid-swing.
                if (timeInState >= WindupSeconds) { AttackThisTick = true; Enter(Mode.Recovery); }
                return;
            }
            if (State == Mode.Recovery) { if (timeInState >= RecoverySeconds) Enter(Mode.Search); return; }
            if (sense.visible)
            {
                LastEvidence = sense.seenPoint; lossSeconds = 0; searchSeconds = 0;
                Suspicion = Math.Min(1, Suspicion + dt / .6f);
                if (Suspicion < 1) { Enter(Mode.Suspicious); return; }
                if (sense.visibleDistance <= AttackReach)
                {
                    LockedAttackPoint = sense.seenPoint; Enter(Mode.Windup); return;
                }
                Enter(Mode.Chase); return;
            }
            lossSeconds += dt;
            // Fresh audible evidence is an EVENT position, never a hidden Transform reference.
            if (sense.freshNoise)
            {
                LastEvidence = sense.heardPoint; searchSeconds = 0; Enter(Mode.Investigate); return;
            }
            if (State == Mode.Chase && lossSeconds < 1.2f) return;
            if (State == Mode.Investigate && !sense.reachedEvidence && timeInState < 12) return;
            if (State == Mode.Investigate || State == Mode.Chase || State == Mode.Suspicious)
            { searchSeconds = 0; Enter(Mode.Search); }
            if (State == Mode.Search)
            {
                searchSeconds += dt;
                if (searchSeconds >= 6) { Suspicion = 0; Enter(Mode.Patrol); }
            }
            else Suspicion = Math.Max(0, Suspicion - dt / 2);
        }
        public bool Damage(float amount)
        {
            if (State == Mode.Defeated || amount <= 0 || float.IsNaN(amount) || float.IsInfinity(amount)) return false;
            Health = Math.Max(0, Health - amount);
            if (Health <= 0) { AttackThisTick = false; Enter(Mode.Defeated); }
            else { AttackThisTick = false; searchSeconds = 0; Enter(Mode.Stunned); }
            return true;
        }
        public bool Jam()
        {
            if (State == Mode.Defeated) return false;
            AttackThisTick = false; searchSeconds = 0; Enter(Mode.Stunned); return true;
        }
    }
}
