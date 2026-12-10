using System;
using System.IO;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
public static class ArchivePropBuild
{
    const string Destination="Assets/Resources/ArchiveProps";
    public static void Prepare()
    {
        Directory.CreateDirectory(Destination);AssetDatabase.Refresh();
        Bake("01_SoundCase","Recorder",false);Bake("05_ArchiveModule","Terminal",true);
        AssetDatabase.SaveAssets();
    }
    static void Bake(string source,string name,bool terminal)
    {
        string path="Assets/Art/CoreSource/"+source+".fbx";
        var importer=AssetImporter.GetAtPath(path) as ModelImporter;
        if(importer==null)throw new Exception("Missing prop source "+path);
        importer.isReadable=true;importer.importAnimation=false;importer.SaveAndReimport();
        var original=UnityEngine.Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(path));
        var root=new GameObject(name);var groups=new Dictionary<string,List<CombineInstance>>();
        var temporary=new List<Mesh>();Bounds bounds=new Bounds();bool first=true;
        try
        {
            foreach(var renderer in original.GetComponentsInChildren<Renderer>())
            {
                string part=renderer.name;
                if(part.StartsWith("Spare cartridge")||part.StartsWith("Cartridge glass"))continue;
                if(terminal&&(part.StartsWith("Acoustic wall")||part.StartsWith("Archive cabinet")||part.StartsWith("Archive tape")||part.StartsWith("Catalog label")||part.StartsWith("Leather stool")||part.StartsWith("Stool leg")))continue;
                Mesh mesh;
                // These two rigid props are exported in bind pose, with no animation clips.
                // Use bind-pose geometry directly; BakeMesh applies FBX armature scaling again.
                if(renderer is SkinnedMeshRenderer skin){mesh=skin.sharedMesh;}
                else {var filter=renderer.GetComponent<MeshFilter>();if(!filter)continue;mesh=filter.sharedMesh;}
                if(renderer.localToWorldMatrix.determinant<0)
                {
                    mesh=UnityEngine.Object.Instantiate(mesh);temporary.Add(mesh);
                    for(int sub=0;sub<mesh.subMeshCount;sub++)
                    {
                        var triangles=mesh.GetTriangles(sub);for(int i=0;i<triangles.Length;i+=3){int swap=triangles[i];triangles[i]=triangles[i+2];triangles[i+2]=swap;}mesh.SetTriangles(triangles,sub);
                    }
                }
                // FBX skinned-renderer bounds can disagree with baked geometry (centimetre conversion).
                // Derive physical normalization from precisely the vertices we will combine.
                foreach(var vertex in mesh.vertices)
                {
                    Vector3 world=renderer.localToWorldMatrix.MultiplyPoint3x4(vertex);
                    if(first){bounds=new Bounds(world,Vector3.zero);first=false;}else bounds.Encapsulate(world);
                }
                for(int sub=0;sub<mesh.subMeshCount;sub++)
                {
                    var materials=renderer.sharedMaterials;string key=sub<materials.Length&&materials[sub]?materials[sub].name.Replace(" (Instance)",""):"Graphite";
                    if(!groups.ContainsKey(key))groups[key]=new List<CombineInstance>();
                    groups[key].Add(new CombineInstance{mesh=mesh,subMeshIndex=sub,transform=renderer.localToWorldMatrix});
                }
            }
            if(first||bounds.size.y<.001f)throw new Exception("Empty prop "+source);
            // Normalize to one metre tall, bottom centred. Caller supplies physical size.
            Matrix4x4 normalize=Matrix4x4.Rotate(Quaternion.Euler(0,180,0))*Matrix4x4.Scale(Vector3.one/bounds.size.y)*Matrix4x4.Translate(-new Vector3(bounds.center.x,bounds.min.y,bounds.center.z));
            foreach(var entry in groups)
            {
                var instances=entry.Value.ToArray();for(int i=0;i<instances.Length;i++)instances[i].transform=normalize*instances[i].transform;
                var mesh=new Mesh{name=name+"_"+entry.Key,indexFormat=UnityEngine.Rendering.IndexFormat.UInt32};mesh.CombineMeshes(instances,true,true);mesh.RecalculateBounds();
                string meshPath=Destination+"/"+mesh.name+".asset";
                var stored=AssetDatabase.LoadAssetAtPath<Mesh>(meshPath);
                if(stored){EditorUtility.CopySerialized(mesh,stored);UnityEngine.Object.DestroyImmediate(mesh);mesh=stored;}else AssetDatabase.CreateAsset(mesh,meshPath);
                EditorUtility.SetDirty(mesh);
                Debug.Log("PROP_PART "+name+" "+entry.Key+" bounds="+mesh.bounds);
                var part=new GameObject(entry.Key,typeof(MeshFilter),typeof(MeshRenderer));part.transform.SetParent(root.transform,false);part.GetComponent<MeshFilter>().sharedMesh=mesh;
                string materialPath=Destination+"/"+entry.Key+".mat";var material=AssetDatabase.LoadAssetAtPath<Material>(materialPath);
                if(!material){material=new Material(Resources.Load<Shader>("ChapterEnvironment"));AssetDatabase.CreateAsset(material,materialPath);}
                string key=entry.Key.ToLowerInvariant();Color color=new Color(.045f,.054f,.058f);float metallic=.55f,smooth=.34f;
                if(key.Contains("enamel")||key.Contains("ivory")){color=new Color(.72f,.67f,.55f);metallic=.15f;smooth=.4f;}
                if(key.Contains("bronze")||key.Contains("brass")){color=new Color(.46f,.29f,.105f);metallic=.8f;smooth=.48f;}
                if(key.Contains("rubber")||key.Contains("leather")){color=new Color(.035f,.026f,.02f);metallic=0;smooth=.16f;}
                bool light=key.Contains("amber")||key.Contains("cyan");
                if(light){color=key.Contains("amber")?new Color(.95f,.45f,.12f):new Color(.2f,.57f,.51f);metallic=0;smooth=.45f;}
                material.color=color;material.SetFloat("_Metallic",metallic);material.SetFloat("_Glossiness",smooth);material.SetColor("_EmissionColor",light?color*.4f:Color.black);EditorUtility.SetDirty(material);
                part.GetComponent<MeshRenderer>().sharedMaterial=material;
            }
            PrefabUtility.SaveAsPrefabAsset(root,Destination+"/"+name+".prefab");
            Debug.Log("ARCHIVE_PROP_BAKED "+name+" materialGroups="+groups.Count+" sourceBounds="+bounds);
        }
        finally {foreach(var mesh in temporary)UnityEngine.Object.DestroyImmediate(mesh);UnityEngine.Object.DestroyImmediate(original);UnityEngine.Object.DestroyImmediate(root);}
    }
}
