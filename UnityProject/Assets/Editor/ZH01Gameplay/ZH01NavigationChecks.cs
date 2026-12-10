using System;
using System.IO;
using System.Collections.Generic;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.AI;

namespace SoundSmuggler.EditorTools
{
    public static class ZH01NavigationChecks
    {
        [Serializable] class AnchorFile{public Anchor[] anchors;}
        [Serializable] class Anchor{public string name;public Vector3 world,floor;}
        [Serializable] class RouteFile{public Route[] routes;}
        [Serializable] class Route{public string name;public Position[] positions;}
        [Serializable] class Position{public float[] v;}
        public static void Diagnose()
        {
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
            var data=AssetDatabase.LoadAssetAtPath<NavMeshData>("Assets/Navigation/ZH01/ZH01_MainNavigation.asset");
            if(!data)throw new Exception("No navigation asset");
            var instance=NavMesh.AddNavMeshData(data);var lines=new List<string>();
            try
            {
                var anchors=JsonUtility.FromJson<AnchorFile>(File.ReadAllText("E:/game/ScenePreview/Anchor_floors.json")).anchors;
                NavMeshHit spawn;NavMesh.SamplePosition(anchors[0].floor,out spawn,.5f,NavMesh.AllAreas);
                foreach(var anchor in anchors)
                {
                    NavMeshHit floor,interact;bool found=NavMesh.SamplePosition(anchor.floor,out floor,.5f,NavMesh.AllAreas);
                    NavMesh.SamplePosition(anchor.world,out interact,2,NavMesh.AllAreas);var path=new NavMeshPath();
                    bool complete=found&&NavMesh.CalculatePath(spawn.position,floor.position,NavMesh.AllAreas,path)&&path.status==NavMeshPathStatus.PathComplete;
                    lines.Add(anchor.name+" connected="+complete+" floorSample="+floor.position+" interactionSample="+interact.position+" status="+path.status+" partialEnd="+(path.corners.Length>0?path.corners[path.corners.Length-1].ToString():"none"));
                }
                NavMeshHit cornerStart,cornerEnd;
                if(NavMesh.SamplePosition(new Vector3(-52.2f,.92f,81.49f),out cornerStart,1,NavMesh.AllAreas)&&NavMesh.SamplePosition(new Vector3(0,1.654f,58.1f),out cornerEnd,.65f,NavMesh.AllAreas))
                {
                    var cornerPath=new NavMeshPath();NavMesh.CalculatePath(cornerStart.position,cornerEnd.position,NavMesh.AllAreas,cornerPath);
                    lines.Add("WEST_STEP_SIDE_PROBE start="+cornerStart.position+" status="+cornerPath.status);
                    for(int i=0;i<cornerPath.corners.Length;i++)lines.Add("CORNER "+i+" "+cornerPath.corners[i].ToString("F4"));
                }
                var routes=JsonUtility.FromJson<RouteFile>(File.ReadAllText("Assets/Art/Environments/ZhouChapter01/SourceMetadata/unity_walk_routes.json")).routes;
                foreach(var route in routes)
                {
                    int failures=0;Vector3 previous=Vector3.zero;bool previousFound=false;
                    foreach(var point in route.positions)
                    {
                        var raw=new Vector3(point.v[0],point.v[1],point.v[2]);NavMeshHit hit;
                        bool found=NavMesh.SamplePosition(raw,out hit,.65f,NavMesh.AllAreas);var path=new NavMeshPath();
                        bool connected=found&&(!previousFound||NavMesh.CalculatePath(previous,hit.position,NavMesh.AllAreas,path)&&path.status==NavMeshPathStatus.PathComplete);
                        if(!connected&&failures++<4)lines.Add("BREAK "+route.name+" at="+raw+" previous="+previous+" found="+found+" sampled="+hit.position);
                        previous=hit.position;previousFound=found;
                    }
                    lines.Add("ROUTE "+route.name+" breaks="+failures);
                }
                File.WriteAllLines("D:/SoundSmuggler_Validation/nav_topology_1101.txt",lines);
                Debug.Log("ZH01_NAV_DIAG_COMPLETE");
            }
            finally{instance.Remove();}
        }
    }
}
