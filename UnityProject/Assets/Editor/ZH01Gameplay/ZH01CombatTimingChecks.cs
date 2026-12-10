using System;
using System.Collections.Generic;

namespace SoundSmuggler.EditorTools
{
    public static class ZH01CombatTimingChecks
    {
        public static string[] Run()
        {
            var results = new List<string>();
            Action<bool,string> check = (ok,name) => { results.Add((ok ? "PASS " : "FAIL ") + name); if (!ok) throw new Exception(name); };
            Func<ZH01AttackImpactWindow> create = () => new ZH01AttackImpactWindow(2.208333f,.283f);
            var window=create();
            check(!window.TryConsume(1,.5f,true),"no damage before attack begins");
            window.Begin(0);check(!window.TryConsume(.1f,.9f,true),"stale previous attack pose cannot hit immediately");
            check(!window.TryConsume(.7f,.1f,true),"elapsed time alone cannot hit before authored pose");
            check(window.TryConsume(.8f,.4f,true),"first observed sample beyond impact can hit without earlier frame");
            check(!window.TryConsume(.9f,.5f,true),"same swing consumes only one impact");
            window.Begin(0);window.Cancel();check(!window.TryConsume(.8f,.4f,true),"hurt cancellation prevents later damage");
            window.Begin(0);check(!window.TryConsume(.8f,.4f,false),"non-attack animation cannot deal damage");
            check(window.TryConsume(.9f,.45f,true),"startup transition does not discard a valid later attack pose");
            window.Begin(0);check(!window.TryConsume(2.3f,1,true),"expired swing cannot hit");
            window.Begin(0);check(!window.TryConsume(.8f,1.1f,true),"completed or looping pose cannot hit");
            window.Begin(0);check(!window.TryConsume(float.NaN,.4f,true)&&!window.TryConsume(.8f,float.NaN,true),"invalid clock and pose rejected");
            window.Begin(1);check(!window.TryConsume(.5f,.4f,true)&&!window.TryConsume(1.8f,.4f,true),"clock rollback cancels old swing");
            window.Begin(float.PositiveInfinity);check(!window.TryConsume(1,.4f,true),"invalid begin does not arm attack");
            foreach(int fps in new[]{3,15,30,60})
            {
                window=create();window.Begin(0);int hits=0;
                for(int frame=1;frame<=fps*3;frame++){float t=frame/(float)fps;if(window.TryConsume(t,t/2.208333f,true))hits++;}
                check(hits==1,"exactly one impact at "+fps+" sampled FPS");
            }
            window.Begin(10);check(window.TryConsume(10.8f,.4f,true),"new attack rearms after earlier swing");
            bool rejected=false;try{new ZH01AttackImpactWindow(0,.3f);}catch(ArgumentOutOfRangeException){rejected=true;}
            check(rejected,"invalid duration rejected");
            return results.ToArray();
        }
    }
}
