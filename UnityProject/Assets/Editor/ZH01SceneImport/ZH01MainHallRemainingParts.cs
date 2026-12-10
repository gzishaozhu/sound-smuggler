using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using static SoundSmuggler.EnvironmentArt.Editor.ZH01HallSpatialMeshAudit;

namespace SoundSmuggler.EnvironmentArt.Editor
{
    public static class ZH01MainHallRemainingParts
    {
        [Serializable] sealed class Manifest { public Part[] parts; }
        [Serializable] sealed class Part
        {
            public string hall, name, reason;
            public Reference source, candidate;
            public Reference[] materials;
        }
        [Serializable] sealed class Reference { public string guid; public long id; }

        const string Audit = "D:/SoundSmuggler_Validation/ZH01DoorAudit/";

        public static void Apply()
        {
            var manifest = JsonUtility.FromJson<Manifest>(File.ReadAllText(Audit+"jueying_hall_four_part_stage.json"));
            var scene = EditorSceneManager.OpenScene("Assets/Scenes/ZhouChapter01.unity", OpenSceneMode.Single);
            var transforms = scene.GetRootGameObjects().SelectMany(root => root.GetComponentsInChildren<Transform>(true)).ToArray();
            var results = new List<string>();
            var accepted = new List<(MeshFilter filter, MeshRenderer renderer, Mesh mesh, Material[] materials)>();
            foreach (var part in manifest.parts)
            {
                var hall = transforms.Single(root => root.name == "ZH01 " + part.hall + " Hall Interior");
                var filter = hall.GetComponentsInChildren<MeshFilter>(true)
                    .Single(item => item.name == part.name && IsReference(item.sharedMesh, part.source));
                var renderer = filter.GetComponent<MeshRenderer>();
                if (!renderer || filter.GetComponent<Collider>())
                    throw new InvalidOperationException("Expected a standalone visual renderer: " + part.name);
                var mesh = FindAsset<Mesh>(part.candidate);
                var materials = part.materials.Select(FindAsset<Material>).ToArray();
                if (mesh.subMeshCount != materials.Length || mesh.uv.Length != mesh.vertexCount || mesh.vertexCount == 0)
                    throw new InvalidOperationException("The reviewed mesh UVs or material slots are incomplete for " + part.name);

                var oldMesh = filter.sharedMesh;
                var matrix = filter.transform.localToWorldMatrix;
                var oldPositions = new SpatialVertices(oldMesh, matrix);
                var newPositions = new SpatialVertices(mesh, matrix);
                int oldMisses = oldPositions.CountOutside(newPositions);
                int newMisses = newPositions.CountOutside(oldPositions);
                var oldShape = Measure(oldMesh, matrix);
                var newShape = Measure(mesh, matrix);
                double areaError = Math.Abs(oldShape.area - newShape.area) / Math.Max(oldShape.area, 1e-6);
                bool geometry = oldMisses == 0 && newMisses == 0 &&
                    oldShape.nondegenerate == newShape.nondegenerate && areaError < .0005 &&
                    Vector3.Distance(oldPositions.Bounds.center,newPositions.Bounds.center) < .001f &&
                    Vector3.Distance(oldPositions.Bounds.size,newPositions.Bounds.size) < .002f;
                results.Add(FormattableString.Invariant(
                    $"{part.hall} | {part.name} | accepted={geometry} | old/new nondegenerate={oldShape.nondegenerate}/{newShape.nondegenerate} | old/new missing vertices={oldMisses}/{newMisses} | relative area error={areaError:R}"));
                if (geometry) accepted.Add((filter, renderer, mesh, materials));
            }
            foreach (var change in accepted)
            {
                change.filter.sharedMesh = change.mesh;
                change.renderer.sharedMaterials = change.materials;
            }
            if (accepted.Count > 0)
            {
                EditorSceneManager.MarkSceneDirty(scene);
                if (!EditorSceneManager.SaveScene(scene))
                    throw new IOException("Could not save reviewed hall visual parts");
            }
            File.WriteAllLines(Audit+"jueying_hall_four_part_result.txt",results);
            Debug.Log("ZH01_HALL_REMAINING_PARTS_FINISHED changed=" + accepted.Count + " reviewed=" + manifest.parts.Length);
        }

        static (int nondegenerate,double area) Measure(Mesh mesh,Matrix4x4 matrix)
        {
            var vertices = mesh.vertices;
            for (int i = 0; i < vertices.Length; i++) vertices[i] = matrix.MultiplyPoint3x4(vertices[i]);
            int nondegenerate = 0;
            double area = 0;
            for (int slot = 0; slot < mesh.subMeshCount; slot++)
            {
                if (mesh.GetTopology(slot) != MeshTopology.Triangles)
                    throw new InvalidOperationException("Hall visual mesh must use triangle submeshes");
                var corners = mesh.GetIndices(slot);
                for (int i = 0; i < corners.Length; i += 3)
                {
                    Vector3 a = vertices[corners[i]], b = vertices[corners[i+1]], c = vertices[corners[i+2]];
                    double area2 = Vector3.Cross(b-a,c-a).magnitude;
                    if (area2 <= 1e-8) continue;
                    nondegenerate++;
                    area += .5 * area2;
                }
            }
            return (nondegenerate,area);
        }

        static bool IsReference(UnityEngine.Object item,Reference reference) =>
            item && AssetDatabase.TryGetGUIDAndLocalFileIdentifier(item,out string guid,out long localId) &&
            guid == reference.guid && localId == reference.id;

        static T FindAsset<T>(Reference reference) where T : UnityEngine.Object
        {
            var path = AssetDatabase.GUIDToAssetPath(reference.guid);
            if (string.IsNullOrEmpty(path)) throw new InvalidOperationException("Missing reviewed asset: " + reference.guid);
            return AssetDatabase.LoadAllAssetsAtPath(path).OfType<T>().Single(item => IsReference(item, reference));
        }
    }
}
