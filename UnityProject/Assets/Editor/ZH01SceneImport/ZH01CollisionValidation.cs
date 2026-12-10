using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

namespace SoundSmuggler.EnvironmentArt.Editor
{
    // Physics assets are independent of the full-resolution visual meshes.
    public static class ZH01CollisionValidation
    {
        const string Root="Assets/Art/Environments/ZhouChapter01";
        const string Output=@"E:\game\ZH01_Blender_Rebuild\UnityValidation\v145";
        [Serializable] class Position { public float[] v; }
        [Serializable] class Route { public string name; public Position[] positions; }
        [Serializable] class Routes { public Route[] routes; }
        [Serializable] class Problem { public string kind,collider; public Vector3 expected,actual; }
        [Serializable] class Result { public string name; public int samples,groundFailures,clearanceFailures,controllerFailures; public List<Problem> problems=new List<Problem>(); }
        [Serializable] class AnchorResult { public string name; public Vector3 world,floor; public bool groundFound,clearance; }
        [Serializable] class Report
        {
            public string revision="v145",status,limitations="Native Unity Physics and representative CharacterController in an editor scene. Does not certify gameplay tasks, all possible paths, runtime performance or image fidelity.";
            public int sourceMeshes,chunks,triangles; public List<Result> routes=new List<Result>(); public List<AnchorResult> anchors=new List<AnchorResult>();
        }
        class Chunk { public List<Vector3> vertices=new List<Vector3>(); public List<int> triangles=new List<int>(); public int part; }
        static bool reuse,proxyBoxes;
        public static void ValidateExisting(){reuse=true;BuildAndValidate();}
        public static void OptimizeAndValidate(){reuse=false;proxyBoxes=true;BuildAndValidate();}
        static readonly int[] BoxTriangles={0,1,2,0,2,3,4,7,6,4,6,5,0,4,5,0,5,1,3,2,6,3,6,7,0,3,7,0,7,4,1,5,6,1,6,2};
        static Vector3[] BoxVertices(Bounds b)
        {
            var a=b.min;var z=b.max;return new[]{new Vector3(a.x,a.y,a.z),new Vector3(z.x,a.y,a.z),new Vector3(z.x,a.y,z.z),new Vector3(a.x,a.y,z.z),new Vector3(a.x,z.y,a.z),new Vector3(z.x,z.y,a.z),new Vector3(z.x,z.y,z.z),new Vector3(a.x,z.y,z.z)};
        }
        static readonly string[] Floors={"paving","floor","step","stair","deck","landing","podium","platform","foundation","causeway","tier base","ground","island","path","flagstone","plaza","central stone ramp","central ceremonial ramp","stair carved central ramp","side courtyard"};
        static readonly string[] FloorExclude={"roof","column","shoe","rail","guard","baluster","pier","panel","plant","buttress","atmospheric","mist","forest"};
        static readonly string[] Obstacles={"column","door","wall","rail","baluster","window","timber panel","vessel","ding","bracket","frieze","ceiling","rafter","eave","archive","chest","lattice","instrument service table","instrument fitted wooden case","lantern"};
        static readonly string[] Exclude={"tile roll","tile cross","tile course","heightfield","mountain","atmospheric","mist","forest","moss","relief inset","foliage","leaf atlas","leaf card","leaf spray","needle","ivy","water surface"};
        static bool Has(string n,string[] words){return words.Any(n.Contains);}
        static Vector3 V(Position p){return new Vector3(p.v[0],p.v[1],p.v[2]);}
        static Matrix4x4 Calibration(GameObject model)
        {
            var ts=model.GetComponentsInChildren<Transform>(true);Func<string,Vector3> p=n=>ts.Single(t=>t.name=="ZH01_CAL_"+n).position;
            var origin=p("ORIGIN");var m=Matrix4x4.identity;m.SetColumn(0,(p("EAST")-origin)/10);m.SetColumn(1,(p("UP")-origin)/10);m.SetColumn(2,(p("NORTH")-origin)/10);m.SetColumn(3,new Vector4(origin.x,origin.y,origin.z,1));
            var c=m.inverse;if((c.MultiplyPoint3x4(p("UP"))-Vector3.up*10).magnitude>.001f)throw new Exception("Invalid FBX calibration");return c;
        }
        static void SaveChunk(string key,Chunk c,Transform parent,Report report)
        {
            if(c.vertices.Count==0)return;
            string name=key+"_"+c.part++;var mesh=new Mesh{name="ZH01_collision_"+name,indexFormat=IndexFormat.UInt32};mesh.SetVertices(c.vertices);mesh.SetTriangles(c.triangles,0);mesh.RecalculateBounds();
            string path=Root+"/Generated/Collisions/"+name+".asset";var old=AssetDatabase.LoadAssetAtPath<Mesh>(path);
            if(old){EditorUtility.CopySerialized(mesh,old);UnityEngine.Object.DestroyImmediate(mesh);mesh=old;EditorUtility.SetDirty(old);}else AssetDatabase.CreateAsset(mesh,path);
            var go=new GameObject("ZH01_collision_"+name);go.transform.SetParent(parent,false);var collider=go.AddComponent<MeshCollider>();collider.sharedMesh=mesh;collider.convex=false;go.isStatic=true;
            report.chunks++;report.triangles+=c.triangles.Count/3;c.vertices.Clear();c.triangles.Clear();
        }
        [MenuItem("SoundSmuggler/ZH01/Build dedicated collisions and validate native routes")]
        public static void BuildAndValidate()
        {
            Directory.CreateDirectory(Root+"/Generated/Collisions");Directory.CreateDirectory(Output);AssetDatabase.Refresh();
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
            string prefabPath=Root+"/Prefabs/ZH01_Environment.prefab";
            var environment=(GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(prefabPath));PrefabUtility.UnpackPrefabInstance(environment,PrefabUnpackMode.Completely,InteractionMode.AutomatedAction);
            var previous=environment.transform.Find("ZH01_StaticCollisions");if(previous&&!reuse)UnityEngine.Object.DestroyImmediate(previous.gameObject);
            var root=reuse?previous:new GameObject("ZH01_StaticCollisions").transform;if(!root)throw new Exception("No existing collisions to validate");root.SetParent(environment.transform,false);
            var report=new Report();var chunks=new Dictionary<string,Chunk>();var vertexCache=new Dictionary<Mesh,Vector3[]>();var triangleCache=new Dictionary<Mesh,int[]>();var classification=new List<string>();
            foreach(var file in (reuse?new string[0]:Directory.GetFiles(Root+"/SourceModels","*.fbx").OrderBy(x=>x).ToArray()))
            {
                var model=AssetDatabase.LoadAssetAtPath<GameObject>(file.Replace('\\','/'));var correction=Calibration(model);
                foreach(var f in model.GetComponentsInChildren<MeshFilter>(true))
                {
                    string n=f.name.ToLowerInvariant();bool floor=Has(n,Floors)&&!Has(n,FloorExclude);bool obstacle=Has(n,Obstacles)&&!Has(n,Exclude)&&!n.Contains("paving");
                    if(!floor&&!obstacle)continue;var mesh=f.sharedMesh;if(!mesh)continue;
                    var renderer=f.GetComponent<MeshRenderer>();if(renderer&&renderer.sharedMaterials.Any(m=>m&&m.name=="canal water"))continue;
                    var matrix=correction*f.transform.localToWorldMatrix;var center=matrix.MultiplyPoint3x4(mesh.bounds.center);
                    bool thinFloor=n=="corner pavilion fitted upper floor around stair shaft.002"||n=="corner pavilion fitted upper floor around stair shaft.006";
                    if(proxyBoxes&&thinFloor){var top=new Vector3(0,13.75f,0);matrix=Matrix4x4.Translate(top)*Matrix4x4.Scale(new Vector3(1,.2f,1))*Matrix4x4.Translate(-top)*matrix;}
                    // Full geometry on all included floors, stairs, bridges, open doors and structures.
                    // No world-axis boxes that seal openings or flatten slopes.
                    if(Mathf.Abs(center.x)>210||center.z< -150||center.z>550||center.y>45)continue;
                    string key=(floor?"floor_":"structure_")+Mathf.FloorToInt(center.x/32)+"_"+Mathf.FloorToInt(center.z/32);
                    if(!chunks.TryGetValue(key,out var chunk)){chunk=new Chunk();chunks.Add(key,chunk);}
                    // Structural bounds can span real openings in a door frame or frieze.
                    // Preserve those meshes; only regular floor pieces use compact oriented boxes.
                    bool box=proxyBoxes&&floor&&!new[]{"bridge","ramp","arched","arch ring","arch span","curved","continuous guard"}.Any(n.Contains);
                    Vector3[] vertices;int[] triangles;
                    if(box){vertices=BoxVertices(mesh.bounds);triangles=BoxTriangles;}
                    else{if(!vertexCache.TryGetValue(mesh,out vertices)){vertices=mesh.vertices;vertexCache.Add(mesh,vertices);triangleCache.Add(mesh,mesh.triangles);}triangles=triangleCache[mesh];}
                    if(chunk.vertices.Count+vertices.Length>100000)SaveChunk(key,chunk,root,report);
                    int start=chunk.vertices.Count;foreach(var v in vertices)chunk.vertices.Add(matrix.MultiplyPoint3x4(v));
                    bool reverse=matrix.determinant<0;
                    for(int i=0;i<triangles.Length;i+=3){chunk.triangles.Add(start+triangles[i]);chunk.triangles.Add(start+triangles[i+(reverse?2:1)]);chunk.triangles.Add(start+triangles[i+(reverse?1:2)]);}
                    classification.Add((floor?"floor\t":"structure\t")+f.name+"\t"+key+"\t"+(box?"oriented local bounds":"full source geometry")+"\t"+(triangles.Length/3));report.sourceMeshes++;
                }
                Debug.Log("ZH01_COLLISION_SOURCE "+Path.GetFileName(file)+" selected="+report.sourceMeshes);
            }
            foreach(var pair in chunks)SaveChunk(pair.Key,pair.Value,root,report);
            if(!reuse)File.WriteAllLines(Output+"/collision_sources.tsv",classification);
            else{report.chunks=root.GetComponentsInChildren<MeshCollider>().Length;report.triangles=root.GetComponentsInChildren<MeshCollider>().Sum(c=>c.sharedMesh.triangles.Length/3);}
            AssetDatabase.SaveAssets();Physics.SyncTransforms();
            var bindings=environment.GetComponent<SoundSmuggler.ZH01EnvironmentBindings>();bindings.coordinatesVerified=false;
            var routes=JsonUtility.FromJson<Routes>(File.ReadAllText(@"E:\game\ZH01_Blender_Rebuild\UnityExport\v145\unity_walk_routes.json"));
            foreach(var route in routes.routes)
            {
                var result=new Result{name=route.name,samples=route.positions.Length};report.routes.Add(result);
                foreach(var sample in route.positions)
                {
                    var p=V(sample);bool found=Physics.Raycast(p+Vector3.up*.6f,Vector3.down,out var hit,1.5f,1,QueryTriggerInteraction.Ignore);
                    if(!found||Mathf.Abs(hit.point.y-p.y)>.18f){result.groundFailures++;Add(result,"floor mismatch",p,found?hit.point:p+Vector3.down*10,found?hit.collider.name:"");}
                    if(found)
                    {
                        var bottom=new Vector3(p.x,hit.point.y+.37f,p.z);var top=bottom+Vector3.up*1.08f;
                        // Adjacent treads legitimately touch a standing capsule's feet.
                        // Structural clearance is separate; controller movement tests the floors, including ceilings.
                        var contacts=Physics.OverlapCapsule(bottom,top,.34f,1,QueryTriggerInteraction.Ignore).Where(c=>c.name.StartsWith("ZH01_collision_structure_")).ToArray();
                        if(contacts.Length>0){result.clearanceFailures++;Add(result,"standing capsule contact",p,hit.point,contacts[0].name);}
                    }
                }
                var player=new GameObject("ZH01_PhysicsValidation_Controller");var controller=player.AddComponent<CharacterController>();controller.height=1.8f;controller.radius=.3f;controller.center=new Vector3(0,.9f,0);controller.stepOffset=.3f;controller.slopeLimit=46;controller.skinWidth=.015f;controller.minMoveDistance=0;
                player.transform.position=V(route.positions[0])+Vector3.up*.04f;Physics.SyncTransforms();
                float vertical=-2;const float dt=1f/60f;const float speed=3.5f;
                for(int j=0;j<12;j++)controller.Move(Vector3.down*.02f);
                for(int i=1;i<route.positions.Length;i++)
                {
                    var target=V(route.positions[i]);var start=player.transform.position;var horizontal=new Vector3(target.x-start.x,0,target.z-start.z);int steps=Mathf.Max(1,Mathf.CeilToInt(horizontal.magnitude/(speed*dt)));
                    // Move horizontally and apply gravity, never teleport the controller up onto a stair.
                    for(int j=0;j<steps;j++){if(controller.isGrounded&&vertical<0)vertical=-2;else vertical-=9.81f*dt;controller.Move(horizontal/steps+Vector3.up*(vertical*dt));}
                    // Let real gravity settle the capsule when descending. No vertical teleports.
                    for(int j=0;j<45&&player.transform.position.y>target.y+.15f&&!controller.isGrounded;j++){vertical-=9.81f*dt;controller.Move(Vector3.up*(vertical*dt));}
                    var actual=player.transform.position;float planar=Vector2.Distance(new Vector2(actual.x,actual.z),new Vector2(target.x,target.z));
                    if(planar>.22f||Mathf.Abs(actual.y-target.y)>.4f){result.controllerFailures++;Add(result,"controller failed to follow route",target,actual,"");if(planar>2)break;}
                }
                UnityEngine.Object.DestroyImmediate(player);Debug.Log("ZH01_NATIVE_ROUTE "+route.name+" samples="+result.samples+" floor="+result.groundFailures+" clearance="+result.clearanceFailures+" controller="+result.controllerFailures);
            }
            foreach(var t in new[]{bindings.spawn,bindings.extraction,bindings.mainSource,bindings.optionalRhythm,bindings.optionalAccompaniment,bindings.clueEntry,bindings.clueHome,bindings.workshopNote,bindings.instrument})
            {
                var a=new AnchorResult{name=t.name,world=t.position};a.groundFound=Physics.Raycast(t.position+Vector3.up*.2f,Vector3.down,out var hit,3f,1,QueryTriggerInteraction.Ignore);a.floor=hit.point;
                a.clearance=a.groundFound&&!Physics.OverlapCapsule(hit.point+Vector3.up*.37f,hit.point+Vector3.up*1.45f,.34f,1,QueryTriggerInteraction.Ignore).Any(c=>c.name.StartsWith("ZH01_collision_structure_"));report.anchors.Add(a);
            }
            bool passed=report.routes.All(r=>r.groundFailures==0&&r.clearanceFailures==0&&r.controllerFailures==0)&&report.anchors.All(a=>a.groundFound&&a.clearance);
            report.status=passed?"NATIVE_PHYSICS_ROUTES_PASS_GAMEPLAY_PENDING":"NATIVE_PHYSICS_ISSUES_REQUIRE_REPAIR";
            // Logic readiness stays disabled until reviewed and communicated, even if this test passes.
            PrefabUtility.SaveAsPrefabAsset(environment,prefabPath);AssetDatabase.SaveAssets();
            File.WriteAllText(Output+"/native_physics_report.json",JsonUtility.ToJson(report,true));
            EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene(),Root+"/Scenes/ZH01_Environment_PhysicsReview.unity");Debug.Log("ZH01_NATIVE_PHYSICS_COMPLETE "+report.status+" source="+report.sourceMeshes+" chunks="+report.chunks+" triangles="+report.triangles);
        }
        static void Add(Result r,string kind,Vector3 expected,Vector3 actual,string collider){if(r.problems.Count<80)r.problems.Add(new Problem{kind=kind,expected=expected,actual=actual,collider=collider});}
    }
}
