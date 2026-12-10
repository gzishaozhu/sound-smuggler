using UnityEngine;
using System.Collections.Generic;
namespace SoundSmuggler
{
    // Bounded local routing over actual ground and standing clearance. Never teleports.
    // This is not a cross-floor navmesh: floors must remain within one step of start height.
    public sealed class ArchiveLocalPath
    {
        readonly CharacterController self,player;
        readonly List<Vector3> path=new List<Vector3>();int cursor;float nextPlan;Vector3 previousTarget;
        const int Width=25,Half=12;const float Cell=1;
        public ArchiveLocalPath(CharacterController actor,CharacterController target){self=actor;player=target;}
        bool Blocker(Collider collider)=>collider!=self&&collider!=player&&!collider.transform.IsChildOf(self.transform)&&!collider.transform.IsChildOf(player.transform);
        bool Clear(Vector3 a,Vector3 b)
        {
            Vector3 delta=b-a;float distance=delta.magnitude;if(distance<.02f)return true;
            foreach(var hit in Physics.CapsuleCastAll(a+Vector3.up*.30f,a+Vector3.up*1.55f,.24f,delta/distance,distance,~0,QueryTriggerInteraction.Ignore))if(Blocker(hit.collider))return false;
            return true;
        }
        bool Ground(Vector3 guess,out Vector3 result)
        {
            result=guess;bool found=false;float best=float.NegativeInfinity;
            foreach(var hit in Physics.RaycastAll(guess+Vector3.up*.55f,Vector3.down,1.1f,~0,QueryTriggerInteraction.Ignore))
                if(Blocker(hit.collider)&&hit.normal.y>.75f&&hit.point.y>best){best=hit.point.y;result=new Vector3(guess.x,hit.point.y+.025f,guess.z);found=true;}
            if(!found||Mathf.Abs(result.y-guess.y)>.34f)return false;
            foreach(var collider in Physics.OverlapCapsule(result+Vector3.up*.3f,result+Vector3.up*1.55f,.24f,~0,QueryTriggerInteraction.Ignore))if(Blocker(collider))return false;
            return true;
        }
        public Vector3 Steering(Vector3 target)
        {
            Vector3 origin=self.transform.position;
            // Short, sampled direct path: do not walk straight across a void.
            bool direct=Vector3.Distance(origin,target)<10&&Clear(origin,target);
            if(direct){int steps=Mathf.CeilToInt(Vector3.Distance(origin,target)/.7f);for(int i=1;i<=steps;i++)if(!Ground(Vector3.Lerp(origin,target,(float)i/steps),out var ground)){direct=false;break;}}
            if(direct)return target-origin;
            if(Time.time>=nextPlan&&(cursor>=path.Count||Vector3.Distance(target,previousTarget)>1.5f||!Clear(origin,path[cursor])))
            {Plan(origin,target);previousTarget=target;nextPlan=Time.time+1.2f;}
            while(cursor<path.Count&&Vector2.Distance(new Vector2(origin.x,origin.z),new Vector2(path[cursor].x,path[cursor].z))<.25f)cursor++;
            if(cursor>=path.Count)return Vector3.zero;
            if(!Clear(origin,path[cursor])){cursor=path.Count;return Vector3.zero;}
            return path[cursor]-origin;
        }
        void Plan(Vector3 origin,Vector3 target)
        {
            path.Clear();cursor=0;int count=Width*Width,start=Half*Width+Half;
            var positions=new Vector3[count];var valid=new sbyte[count];var cost=new float[count];var parent=new int[count];var closed=new bool[count];var open=new List<int>{start};
            for(int i=0;i<count;i++){cost[i]=float.PositiveInfinity;parent[i]=-1;positions[i]=origin+new Vector3((i%Width-Half)*Cell,0,(i/Width-Half)*Cell);}
            valid[start]=1;cost[start]=0;int best=start;float bestDistance=FlatDistance(origin,target);
            for(int iteration=0;iteration<count&&open.Count>0;iteration++)
            {
                int chosen=0;float score=float.PositiveInfinity;for(int i=0;i<open.Count;i++){int n=open[i];float f=cost[n]+FlatDistance(positions[n],target);if(f<score){score=f;chosen=i;}}
                int current=open[chosen];open.RemoveAt(chosen);closed[current]=true;
                float distance=FlatDistance(positions[current],target);if(distance<bestDistance){best=current;bestDistance=distance;}if(distance<.7f)break;
                foreach(var direction in new[]{Vector2Int.left,Vector2Int.right,Vector2Int.up,Vector2Int.down})
                {
                    int x=current%Width+direction.x,z=current/Width+direction.y;if(x<0||z<0||x>=Width||z>=Width)continue;int n=z*Width+x;if(closed[n])continue;
                    if(valid[n]==0){bool ok=Ground(positions[n],out var ground);positions[n]=ground;valid[n]=(sbyte)(ok?1:-1);}
                    if(valid[n]<0||!Clear(positions[current],positions[n]))continue;
                    float proposed=cost[current]+Cell;if(proposed>=cost[n])continue;cost[n]=proposed;parent[n]=current;if(!open.Contains(n))open.Add(n);
                }
            }
            if(best==start)return;
            for(int node=best;node!=start&&node>=0;node=parent[node])path.Add(positions[node]);path.Reverse();
        }
        float FlatDistance(Vector3 a,Vector3 b)=>Vector2.Distance(new Vector2(a.x,a.z),new Vector2(b.x,b.z));
    }
}
