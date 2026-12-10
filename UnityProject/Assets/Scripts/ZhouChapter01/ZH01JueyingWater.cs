using System.Collections.Generic;
using UnityEngine;
using SoundSmuggler.EnvironmentArt;

namespace SoundSmuggler
{
    // Uses the actual rendered canal triangles. A reflection culling AABB is not a swim volume.
    public sealed class ZH01JueyingWater
    {
        struct Surface { public Vector3 a,b,c; }
        readonly List<Surface> surfaces=new List<Surface>();
        public int Count=>surfaces.Count;
        public ZH01JueyingWater(ZH01InstancedEnvironment world)
        {
            if(!world||!world.data||world.data.batches==null)return;
            foreach(var batch in world.data.batches)
            {
                if(batch==null||!batch.material||batch.material.name!="canal water"||!batch.mesh||!batch.mesh.isReadable||batch.matrices==null)continue;
                var v=batch.mesh.vertices;var ix=batch.mesh.GetTriangles(batch.submesh);
                foreach(var matrix in batch.matrices)
                for(int i=0;i<ix.Length;i+=3)
                {
                    var a=matrix.MultiplyPoint3x4(v[ix[i]]);
                    var b=matrix.MultiplyPoint3x4(v[ix[i+1]]);
                    var c=matrix.MultiplyPoint3x4(v[ix[i+2]]);
                    if(Vector3.Cross(b-a,c-a).sqrMagnitude>1e-6f)
                        surfaces.Add(new Surface{a=a,b=b,c=c});
                }
            }
        }
        public bool TrySurface(Vector3 feet, bool wasSwimming, out float height)
        {
            height=float.NegativeInfinity;
            foreach(var t in surfaces)
            {
                var ab=t.b-t.a;var ac=t.c-t.a;var d=feet-t.a;
                float det=ab.x*ac.z-ac.x*ab.z;
                if(Mathf.Abs(det)<1e-6f)continue;
                float u=(d.x*ac.z-ac.x*d.z)/det;
                float v=(ab.x*d.z-d.x*ab.z)/det;
                if(u<0||v<0||u+v>1)continue;
                float y=t.a.y+u*ab.y+v*ac.y;
                if(y>height&&y-feet.y>(wasSwimming?.38f:.64f)&&y-feet.y<3.5f)height=y;
            }
            if(float.IsNegativeInfinity(height))return false;
            // A deck, dry floor or shallow edge above the desired floating depth suppresses swimming.
            return !Physics.Raycast(new Vector3(feet.x,height+.08f,feet.z),Vector3.down,.68f,Physics.DefaultRaycastLayers,QueryTriggerInteraction.Ignore);
        }
    }
}
