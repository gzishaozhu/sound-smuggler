using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace SoundSmuggler.EnvironmentArt.Editor
{
    public static class ZH01HallBakedMeshAudit
    {
        [Serializable] sealed class Rows
        {
            public Entry[] Central;
            public Entry[] Waterside;
        }

        [Serializable] sealed class Entry
        {
            public string name, current_mesh, reference_mesh, old_material, review_material;
        }

        const string Audit = "D:/SoundSmuggler_Validation/ZH01DoorAudit/";
        const string Chapter = "Assets/Scenes/ZhouChapter01.unity";

        public static void AuditImportedMeshes()
        {
            var rows = JsonUtility.FromJson<Rows>(File.ReadAllText(
                Audit + "jueying_main_hall_mesh_uv_candidates.json"));
            foreach (var meshPath in rows.Central.Concat(rows.Waterside)
                .Select(row =>
                {
                    DecodeReference(row.reference_mesh, out var guid, out _);
                    return AssetDatabase.GUIDToAssetPath(guid);
                }).Distinct(StringComparer.Ordinal))
                if (!string.IsNullOrEmpty(meshPath))
                    AssetDatabase.ImportAsset(meshPath, ImportAssetOptions.ForceUpdate | ImportAssetOptions.ForceSynchronousImport);
            var scene = EditorSceneManager.OpenScene(Chapter, OpenSceneMode.Single);
            var transforms = scene.GetRootGameObjects().SelectMany(root => root.GetComponentsInChildren<Transform>(true)).ToArray();
            var csv = new List<string> { "hall,object,source_triangles,reference_triangles,reference_uv_vertices,verdict" };
            foreach (var hall in new[] { (name: "Central", rows: rows.Central), (name: "Waterside", rows: rows.Waterside) })
            {
                var room = transforms.Single(item => item.name == "ZH01 " + hall.name + " Hall Interior");
                var filters = room.GetComponentsInChildren<MeshFilter>(true);
                foreach (var row in hall.rows)
                {
                    var matches = Array.FindAll(filters, filter => filter.name == row.name &&
                        MatchesReference(filter.sharedMesh, row.current_mesh));
                    var candidate = ResolveReference(row.reference_mesh);
                    var filter = matches.Length == 1 ? matches[0] : null;
                    int aCount = 0, bCount = 0, uvCount = candidate ? candidate.uv.Length : 0;
                    string verdict;
                    if (!filter) verdict = "original_renderer_missing_or_ambiguous";
                    else if (!candidate) verdict = "missing_imported_mesh";
                    else if (uvCount != candidate.vertexCount) verdict = "incomplete_reference_uv_channel";
                    else
                    {
                        var a = Triangles(filter.sharedMesh, filter.transform.localToWorldMatrix);
                        var b = Triangles(candidate, filter.transform.localToWorldMatrix);
                        aCount = a.Length;
                        bCount = b.Length;
                        verdict = a.Length > 0 && a.SequenceEqual(b) ? "world_triangles_match" : "shape_needs_review";
                    }
                    csv.Add(FormattableString.Invariant($"\"{hall.name}\",\"{row.name.Replace("\"", "\"\"")}\",{aCount},{bCount},{uvCount},{verdict}"));
                }
            }
            File.WriteAllLines(Audit + "jueying_main_hall_uv_geometry_check.csv", csv);
            Debug.Log("ZH01_HALL_UV_AUDIT_FINISHED cases=" + (csv.Count - 1));
        }

        static Mesh ResolveReference(string reference)
        {
            DecodeReference(reference, out var guid, out _);
            var asset = AssetDatabase.GUIDToAssetPath(guid);
            return string.IsNullOrEmpty(asset) ? null : AssetDatabase.LoadAllAssetsAtPath(asset).OfType<Mesh>()
                .SingleOrDefault(mesh => MatchesReference(mesh, reference));
        }

        static bool MatchesReference(Mesh mesh, string reference)
        {
            if (!mesh || !AssetDatabase.TryGetGUIDAndLocalFileIdentifier(mesh, out string actualGuid, out long id)) return false;
            DecodeReference(reference, out string guid, out long expected);
            return guid == actualGuid && expected == id;
        }

        static void DecodeReference(string reference, out string guid, out long id)
        {
            const string guidKey = "guid: ";
            const string fileKey = "fileID: ";
            var guidStart = reference.IndexOf(guidKey, StringComparison.Ordinal) + guidKey.Length;
            var idStart = reference.IndexOf(fileKey, StringComparison.Ordinal) + fileKey.Length;
            guid = reference.Substring(guidStart, 32);
            id = long.Parse(reference.Substring(idStart, reference.IndexOf(',', idStart) - idStart),
                CultureInfo.InvariantCulture);
        }

        static string[] Triangles(Mesh mesh, Matrix4x4 matrix)
        {
            var vertices = mesh.vertices;
            var keys = new string[vertices.Length];
            for (int i = 0; i < vertices.Length; i++)
            {
                Vector3 vertex = matrix.MultiplyPoint3x4(vertices[i]);
                keys[i] = FormattableString.Invariant($"{Mathf.RoundToInt(vertex.x * 10000)},{Mathf.RoundToInt(vertex.y * 10000)},{Mathf.RoundToInt(vertex.z * 10000)}");
            }
            var result = new List<string>();
            for (int submesh = 0; submesh < mesh.subMeshCount; submesh++)
            {
                if (mesh.GetTopology(submesh) != MeshTopology.Triangles) return Array.Empty<string>();
                var indices = mesh.GetIndices(submesh);
                for (int index = 0; index < indices.Length; index += 3)
                {
                    var a = keys[indices[index]];
                    var b = keys[indices[index + 1]];
                    var c = keys[indices[index + 2]];
                    var abc = a + ";" + b + ";" + c;
                    var bca = b + ";" + c + ";" + a;
                    var cab = c + ";" + a + ";" + b;
                    var first = string.CompareOrdinal(abc, bca) <= 0 ? abc : bca;
                    result.Add(string.CompareOrdinal(first, cab) <= 0 ? first : cab);
                }
            }
            result.Sort(StringComparer.Ordinal);
            return result.ToArray();
        }
    }
}
