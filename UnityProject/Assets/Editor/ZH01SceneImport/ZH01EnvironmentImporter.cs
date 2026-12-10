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
    public static class ZH01EnvironmentImporter
    {
        const string Root = "Assets/Art/Environments/ZhouChapter01";
        const string Handoff = @"E:\game\ZH01_Blender_Rebuild\ENVIRONMENT_EXPORT_MANIFEST.json";
        public static void CheckToolsCompile() { Debug.Log("ZH01_TOOLING_COMPILE_PASS; source geometry import and visual acceptance remain pending."); }
        [Serializable] class Anchor { public string name; public float[] unity_target; }
        [Serializable] class Manifest { public Anchor[] anchors; }
        sealed class Item { public Mesh mesh; public Material material; public int submesh,layer; public Matrix4x4 matrix; public Bounds bounds; public string name; }

        static string Safe(string s) { foreach (char c in Path.GetInvalidFileNameChars()) s = s.Replace(c, '_'); return s; }
        static Bounds WorldBounds(Mesh m, Matrix4x4 matrix)
        {
            Bounds b = m.bounds;
            Vector3 c = matrix.MultiplyPoint3x4(b.center), e = b.extents;
            Vector3 a = matrix.MultiplyVector(new Vector3(e.x, 0, 0));
            Vector3 d = matrix.MultiplyVector(new Vector3(0, e.y, 0));
            Vector3 f = matrix.MultiplyVector(new Vector3(0, 0, e.z));
            return new Bounds(c, new Vector3(Mathf.Abs(a.x) + Mathf.Abs(d.x) + Mathf.Abs(f.x), Mathf.Abs(a.y) + Mathf.Abs(d.y) + Mathf.Abs(f.y), Mathf.Abs(a.z) + Mathf.Abs(d.z) + Mathf.Abs(f.z)) * 2);
        }
        static string Cell(Bounds b) { return Mathf.FloorToInt(b.center.x / 48) + "_" + Mathf.FloorToInt(b.center.z / 48); }
        public static Matrix4x4 Calibrate(GameObject model)
        {
            var ts = model.GetComponentsInChildren<Transform>(true);
            Func<string, Vector3> p = n => ts.Single(t => t.name == "ZH01_CAL_" + n).position;
            var origin = p("ORIGIN"); var basis = Matrix4x4.identity;
            basis.SetColumn(0, (p("EAST") - origin) / 10); basis.SetColumn(1, (p("UP") - origin) / 10); basis.SetColumn(2, (p("NORTH") - origin) / 10);
            basis.SetColumn(3, new Vector4(origin.x, origin.y, origin.z, 1));
            if (Mathf.Abs(basis.determinant) < 1e-9f) throw new Exception("Degenerate actual FBX calibration: " + model.name);
            var correction = basis.inverse;
            if ((correction.MultiplyPoint3x4(p("EAST")) - Vector3.right * 10).magnitude > .001f ||
                (correction.MultiplyPoint3x4(p("NORTH")) - Vector3.forward * 10).magnitude > .001f ||
                (correction.MultiplyPoint3x4(p("UP")) - Vector3.up * 10).magnitude > .001f)
                throw new Exception("Actual FBX metre/axis calibration failed: " + model.name);
            Debug.Log("ZH01_CALIBRATED " + model.name + " determinant=" + correction.determinant + " matrix=" + correction);
            return correction;
        }
        static Mesh SaveMesh(Mesh mesh, string name)
        {
            string path = Root + "/Generated/Meshes/" + name + ".asset";
            var prior = AssetDatabase.LoadAssetAtPath<Mesh>(path);
            if (prior) { EditorUtility.CopySerialized(mesh, prior); UnityEngine.Object.DestroyImmediate(mesh); EditorUtility.SetDirty(prior); return prior; }
            AssetDatabase.CreateAsset(mesh, path); return mesh;
        }
        static Mesh ExtractSubmesh(Mesh source, int sub, int serial)
        {
            var triangles = source.GetTriangles(sub); var oldToNew = new Dictionary<int, int>(); var old = new List<int>();
            for (int j = 0; j < triangles.Length; j++)
            { int index = triangles[j]; if (!oldToNew.TryGetValue(index, out var next)) { next = old.Count; oldToNew.Add(index, next); old.Add(index); } triangles[j] = next; }
            var vertices = source.vertices; var normals = source.normals; var uv = source.uv; var colors = source.colors; var tangents = source.tangents;
            var mesh = new Mesh { name = source.name + "_part_" + sub, indexFormat = IndexFormat.UInt32 };
            mesh.vertices = old.Select(i => vertices[i]).ToArray();
            if (normals.Length == vertices.Length) mesh.normals = old.Select(i => normals[i]).ToArray();
            if (uv.Length == vertices.Length) mesh.uv = old.Select(i => uv[i]).ToArray();
            var originalNormals=new List<Vector3>();source.GetUVs(3,originalNormals);if(originalNormals.Count==vertices.Length)mesh.SetUVs(3,old.Select(i=>originalNormals[i]).ToList());
            if (colors.Length == vertices.Length) mesh.colors = old.Select(i => colors[i]).ToArray();
            if (tangents.Length == vertices.Length) mesh.tangents = old.Select(i => tangents[i]).ToArray();
            mesh.triangles = triangles; mesh.RecalculateBounds();
            return SaveMesh(mesh, "submesh_" + serial.ToString("D5"));
        }
        static Material RebuildMaterial(Material source, Dictionary<string, Material> cache)
        {
            string name = source ? source.name : "Missing_source_material";
            if (cache.TryGetValue(name, out var found)) return found;
            string path = Root + "/Materials/" + Safe(name) + ".mat";
            var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (!mat) { mat = new Material(Shader.Find("Standard")); AssetDatabase.CreateAsset(mat, path); }
            if (source) { mat.CopyPropertiesFromMaterial(source); mat.shader = Shader.Find("Standard"); }
            ZH01MaterialRecipes.Apply(mat, name);
            mat.name = name; mat.enableInstancing = true;
            cache.Add(name, mat); EditorUtility.SetDirty(mat); return mat;
        }
        static void AddBatch(List<ZH01DrawBatch> batches, Mesh mesh, int submesh, Material mat, List<Item> list)
        {
            for (int start = 0; start < list.Count; start += 1023)
            {
                int count = Math.Min(1023, list.Count - start); var matrices = new Matrix4x4[count]; Bounds bounds = list[start].bounds;
                for (int i = 0; i < count; i++) { matrices[i] = list[start + i].matrix; bounds.Encapsulate(list[start + i].bounds); }
                batches.Add(new ZH01DrawBatch { mesh = mesh, submesh = submesh, material = mat,layer=list[0].layer, matrices = matrices, bounds = bounds });
            }
        }

        [MenuItem("SoundSmuggler/ZH01/Import calibrated environment (visual calibration pending)")]
        public static void BuildEnvironment()
        {
            foreach (string p in new[] { "/Generated/Meshes", "/Materials", "/Prefabs", "/Scenes", "/Reports" }) Directory.CreateDirectory(Root + p);
            AssetDatabase.Refresh(); var items = new List<Item>(); var mats = new Dictionary<string, Material>(); var report = new List<string>();
            var splitMeshes = new Dictionary<string, Mesh>();
            string[] files = Directory.GetFiles(Root + "/SourceModels", "*.fbx").OrderBy(p => p).ToArray();
            if (files.Length != 8) throw new Exception("Expected all eight complete exported geometry files, found " + files.Length);
            foreach (string file in files)
            {
                var model = AssetDatabase.LoadAssetAtPath<GameObject>(file.Replace('\\', '/'));
                if (!model) throw new Exception("Native Unity FBX import failed: " + file);
                var correction = Calibrate(model);
                foreach (var f in model.GetComponentsInChildren<MeshFilter>(true))
                {
                    var mesh = f.sharedMesh; var renderer = f.GetComponent<MeshRenderer>(); if (!mesh || !renderer||mesh.vertexCount==0||Enumerable.Range(0,mesh.subMeshCount).All(s=>mesh.GetIndexCount(s)==0)) continue;
                    var matrix = correction * f.transform.localToWorldMatrix;mesh=ZH01OriginalObjectFrames.Prepare(mesh,f.transform,matrix);var bounds = WorldBounds(mesh, matrix);
                    for (int sub = 0; sub < mesh.subMeshCount; sub++)
                    {
                        var sourceMat = sub < renderer.sharedMaterials.Length ? renderer.sharedMaterials[sub] : null;
                        var drawMesh = mesh; int drawSub = sub;
                        if (mesh.subMeshCount > 1)
                        {
                            string key = mesh.GetInstanceID() + "_" + sub;
                            if (!splitMeshes.TryGetValue(key, out drawMesh)) { drawMesh = ExtractSubmesh(mesh, sub, splitMeshes.Count); splitMeshes.Add(key, drawMesh); }
                            drawSub = 0;
                        }
                        items.Add(new Item { mesh = drawMesh, submesh = drawSub,layer=ZH01ExactLightLinks.Available?ZH01ExactLightLinks.LayerFor(f.transform,sourceMat&&sourceMat.name=="canal water"):0, material = RebuildMaterial(sourceMat, mats), matrix = matrix, bounds = WorldBounds(drawMesh, matrix), name = f.name });
                    }
                }
                report.Add(file + " calibrated from four native imported markers.");
            }
            ZH01OriginalObjectFrames.Flush();
            var counts = items.GroupBy(i => i.mesh).ToDictionary(g => g.Key, g => g.Select(i => i.matrix).Distinct().Count());
            var batches = new List<ZH01DrawBatch>(); int merged = 0;
            var combineGroups = items.Where(i => counts[i.mesh] <= 2 && i.mesh.vertexCount < 16000).GroupBy(i => i.material.GetInstanceID() + "_"+i.layer+"_" + Cell(i.bounds));
            foreach (var group in combineGroups)
            {
                var list = group.ToList(); int pos = 0;
                while (pos < list.Count)
                {
                    var combine = new List<CombineInstance>(); int vertices = 0; var mat = list[pos].material;
                    while (pos < list.Count && (vertices < 100000 || combine.Count == 0))
                    {
                        var i = list[pos++]; combine.Add(new CombineInstance { mesh = i.mesh, subMeshIndex = i.submesh, transform = i.matrix }); vertices += i.mesh.vertexCount;
                    }
                    var mesh = new Mesh { name = "ZH01_spatial_" + merged, indexFormat = IndexFormat.UInt32 };
                    mesh.CombineMeshes(combine.ToArray(), true, true, false); mesh.RecalculateBounds(); mesh = SaveMesh(mesh, "spatial_" + merged.ToString("D5")); merged++;
                    batches.Add(new ZH01DrawBatch { mesh = mesh, submesh = 0, material = mat,layer=list[0].layer, matrices = new[] { Matrix4x4.identity }, bounds = mesh.bounds });
                }
            }
            var instanced = items.Where(i => !(counts[i.mesh] <= 2 && i.mesh.vertexCount < 16000));
            foreach (var group in instanced.GroupBy(i => i.mesh.GetInstanceID() + "_" + i.submesh + "_" + i.material.GetInstanceID() + "_"+i.layer+"_" + Cell(i.bounds)))
            { var list = group.ToList(); AddBatch(batches, list[0].mesh, list[0].submesh, list[0].material, list); }
            var dataPath = Root + "/Generated/ZH01_RenderData.asset"; var data = AssetDatabase.LoadAssetAtPath<ZH01RenderData>(dataPath);
            if (!data) { data = ScriptableObject.CreateInstance<ZH01RenderData>(); AssetDatabase.CreateAsset(data, dataPath); }
            data.revision = ZH01ExactLightLinks.Available?"v148_source_light_linked_full_geometry_calibration_pending":"v145_geometry_imported_material_lighting_calibration_pending"; data.batches = batches.ToArray(); data.sourceRenderers = items.Count;
            data.worldBounds = batches[0].bounds; foreach (var b in batches) data.worldBounds.Encapsulate(b.bounds); EditorUtility.SetDirty(data);
            var priorPrefab=AssetDatabase.LoadAssetAtPath<GameObject>(Root+"/Prefabs/ZH01_Environment.prefab");var root=priorPrefab?(GameObject)PrefabUtility.InstantiatePrefab(priorPrefab):new GameObject("ZH01_Environment_v147");if(priorPrefab)PrefabUtility.UnpackPrefabInstance(root,PrefabUnpackMode.Completely,InteractionMode.AutomatedAction);root.name="ZH01_Environment_v147";
            var manager=root.GetComponent<ZH01InstancedEnvironment>();if(!manager)manager=root.AddComponent<ZH01InstancedEnvironment>();manager.data=data;
            var bindings = root.GetComponent<SoundSmuggler.ZH01EnvironmentBindings>();if(!bindings)bindings=root.AddComponent<SoundSmuggler.ZH01EnvironmentBindings>();bindings.sourceRevision = "v147_light_link_calibration_pending";
            var manifest = JsonUtility.FromJson<Manifest>(File.ReadAllText(Handoff));
            foreach (var a in manifest.anchors)
            {
                var t=root.transform.Find(a.name);if(!t){t = new GameObject(a.name).transform;t.SetParent(root.transform,false);}t.localPosition = new Vector3(a.unity_target[0], a.unity_target[1], a.unity_target[2]);
                switch (a.name) { case "ANCHOR_SPAWN": bindings.spawn = t; break; case "ANCHOR_EXIT": bindings.extraction = t; break; case "SOURCE_MAIN": bindings.mainSource = t; break; case "SOURCE_OPTIONAL_RHYTHM": bindings.optionalRhythm = t; break; case "SOURCE_OPTIONAL_ACCOMP": bindings.optionalAccompaniment = t; break; case "CLUE_ENTRY": bindings.clueEntry = t; break; case "CLUE_HOME": bindings.clueHome = t; break; case "WORKSHOP_NOTE": bindings.workshopNote = t; break; case "INSTRUMENT_QIN": bindings.instrument = t; break; }
            }
            PrefabUtility.SaveAsPrefabAsset(root, Root + "/Prefabs/ZH01_Environment.prefab"); UnityEngine.Object.DestroyImmediate(root);
            AssetDatabase.SaveAssets(); report.Add("Draw batches=" + batches.Count + "; material count=" + mats.Count + "; combined chunks=" + merged + "; submesh instances=" + items.Count);
            report.Add("GEOMETRY ONLY. Material/lighting/AgX matching, dedicated colliders and real Unity navigation verification pending. No gameplay scene or global pipeline settings changed.");
            File.WriteAllLines(Root + "/Reports/ImportReport.txt", report); Debug.Log("ZH01_GEOMETRY_IMPORT_COMPLETE " + report[report.Count - 2]);
        }
    }
}
