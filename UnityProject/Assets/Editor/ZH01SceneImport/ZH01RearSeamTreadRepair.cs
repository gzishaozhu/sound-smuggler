using System;
using System.IO;
using System.Linq;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace SoundSmuggler.EnvironmentArt.Editor
{
    public static class ZH01RearSeamTreadRepair
    {
        const string PatchName = "ZH01 central rear stair tread seam collision";
        const float Tread = 5.875444f;
        static readonly RaycastHit[] Hits = new RaycastHit[32];

        static bool TrySupport(Transform root, float x, float z, out RaycastHit closest)
        {
            int count = Physics.RaycastNonAlloc(new Vector3(x,6.55f,z),Vector3.down,Hits,1f,
                ~0,QueryTriggerInteraction.Ignore);
            if(count==Hits.Length)throw new InvalidOperationException("Rear stair probe overflow");
            closest=default;
            for(int i=0;i<count;i++)
            {
                var hit=Hits[i];
                if(!hit.collider || !hit.collider.transform.IsChildOf(root) || hit.normal.y < .55f ||
                   hit.collider.GetComponentInParent<ZH01HallDoor>())continue;
                if(!closest.collider || hit.distance<closest.distance)closest=hit;
            }
            return closest.collider;
        }

        static bool BoundsGap(Transform root, float x)
        {
            return !TrySupport(root,x,131.65f,out _) &&
                TrySupport(root,x,131.54f,out var upper) && upper.collider.name=="ZH01_collision_floor_0_3_0" &&
                Mathf.Abs(upper.point.y-6.123748f)<.003f &&
                TrySupport(root,x,131.73f,out var lower) && lower.collider.name=="ZH01_collision_floor_0_4_0" &&
                Mathf.Abs(lower.point.y-Tread)<.003f;
        }

        public static void Apply()
        {
            var scene=EditorSceneManager.OpenScene("Assets/Scenes/ZhouChapter01.unity",OpenSceneMode.Single);
            var root=scene.GetRootGameObjects().Single(go=>go.name=="ZH01_Environment").transform;
            if(root.Find(PatchName))throw new InvalidOperationException("Rear stair patch already present");
            Physics.SyncTransforms();
            if(!BoundsGap(root,0))throw new InvalidOperationException("Reviewed seam geometry changed before repair");
            const float step=.025f;
            int left=0,right=0;
            while(left>-1600 && BoundsGap(root,(left-1)*step))left--;
            while(right<1600 && BoundsGap(root,(right+1)*step))right++;
            if(left==-1600 || right==1600 || right-left<20)
                throw new InvalidOperationException("Could not bound the seam by stable stair contacts");
            float x0=left*step-.006f,x1=right*step+.006f;
            const float z0=131.545f,z1=131.735f;
            // A continuation of the lower tread keeps the existing riser height.
            var child=new GameObject(PatchName);
            child.transform.SetParent(root,true);
            child.transform.position=new Vector3((x0+x1)*.5f,Tread-.04f,(z0+z1)*.5f);
            var box=child.AddComponent<BoxCollider>();
            box.size=new Vector3(x1-x0,.08f,z1-z0);
            Physics.SyncTransforms();
            int checks=0;
            for(int ix=left;ix<=right;ix++)
            for(int iz=13156;iz<=13172;iz+=2)
            {
                if(!TrySupport(root,ix*step,iz*.01f,out var hit) || hit.point.y<Tread-.003f ||
                  hit.point.y>6.127f)
                    throw new InvalidOperationException("Seam closure did not provide continuous support");
                checks++;
            }
            if(!TrySupport(root,0,131.659f,out var exact) || exact.collider!=box)
                throw new InvalidOperationException("Original flagged sample still lacks the repaired tread");
            if(!EditorSceneManager.SaveScene(scene))throw new IOException("Could not save rear stair seam repair");
            Debug.Log(FormattableString.Invariant(
                $"ZH01_REAR_SEAM_CLOSED x=[{x0:R},{x1:R}] z=[{z0:R},{z1:R}] y={Tread:R} samples={checks}"));
        }
    }
}
