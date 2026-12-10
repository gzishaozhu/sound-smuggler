using System;

namespace SoundSmuggler
{
    // No frame-before-impact requirement. One authored swing can consume exactly one impact.
    public sealed class ZH01AttackImpactWindow
    {
        readonly float duration, phase;
        float started;
        bool active;
        static bool Finite(float value) { return !float.IsNaN(value) && !float.IsInfinity(value); }
        public ZH01AttackImpactWindow(float duration, float phase)
        {
            if (!Finite(duration) || duration <= 0 || !Finite(phase) || phase <= 0 || phase >= 1)
                throw new ArgumentOutOfRangeException("duration/phase");
            this.duration = duration; this.phase = phase;
        }
        public void Begin(float now) { started = now; active = Finite(now); }
        public void Cancel() { active = false; }
        public bool TryConsume(float now, float normalizedTime, bool inAttackState)
        {
            if (!active || !Finite(now)) return false;
            float elapsed = now - started;
            if (elapsed > duration || elapsed < 0) { active = false; return false; }
            // The time gate rejects stale Animator state immediately after Play(..., 0).
            // The pose gate rejects damage while another animation is actually playing.
            if (elapsed < duration * phase || !inAttackState || !Finite(normalizedTime) ||
                normalizedTime < phase || normalizedTime > 1) return false;
            active = false; return true;
        }
    }
}
