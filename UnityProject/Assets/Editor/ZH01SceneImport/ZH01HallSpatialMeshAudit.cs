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
    public static class ZH01HallSpatialMeshAudit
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
                Audit + "jueying_main_hall_uv_combined.json"));
            var scene = EditorSceneManager.OpenScene(Chapter, OpenSceneMode.Single);
            var transforms = scene.GetRootGameObjects().SelectMany(root => root.GetComponentsInChildren<Transform>(true)).ToArray();
            var csv = new List<string> { "hall,object,source_triangles,reference_triangles,reference_uv_vertices,verdict,source_vertices_outside_tolerance,reference_vertices_outside_tolerance,center_delta_m,extent_delta_m" };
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
                    int forwardMisses = -1, reverseMisses = -1;
                    float centerDelta = -1, extentDelta = -1;
                    string verdict;
                    if (!filter) verdict = "original_renderer_missing_or_ambiguous";
                    else if (!candidate) verdict = "missing_imported_mesh";
                    else if (uvCount == 0 || uvCount != candidate.vertexCount) verdict = "incomplete_reference_uv_channel";
                    else
                    {
                        var original = filter.sharedMesh;
                        var matrix = filter.transform.localToWorldMatrix;
                        var originalPositions = new SpatialVertices(original, matrix);
                        var reviewPositions = new SpatialVertices(candidate, matrix);
                        forwardMisses = originalPositions.CountOutside(reviewPositions);
                        reverseMisses = reviewPositions.CountOutside(originalPositions);
                        aCount = TriangleCount(original);
                        bCount = TriangleCount(candidate);
                        centerDelta = Vector3.Distance(originalPositions.Bounds.center, reviewPositions.Bounds.center);
                        extentDelta = Vector3.Distance(originalPositions.Bounds.size, reviewPositions.Bounds.size);
                        bool aligned = aCount > 0 && aCount == bCount && forwardMisses == 0 && reverseMisses == 0 &&
                            centerDelta <= .001f && extentDelta <= .002f;
                        verdict = aligned ? "world_positions_and_counts_match" : "shape_needs_review";
                    }
                    csv.Add(FormattableString.Invariant($"\"{hall.name}\",\"{row.name.Replace("\"", "\"\"")}\",{aCount},{bCount},{uvCount},{verdict},{forwardMisses},{reverseMisses},{centerDelta:R},{extentDelta:R}"));
                }
            }
            File.WriteAllLines(Audit + "jueying_main_hall_uv_combined_geometry_check.csv", csv);
            Debug.Log("ZH01_HALL_UV_COMBINED_AUDIT_FINISHED cases=" + (csv.Count - 1));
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

        static int TriangleCount(Mesh mesh)
        {
            int count = 0;
            for (int index = 0; index < mesh.subMeshCount; index++)
            {
                if (mesh.GetTopology(index) != MeshTopology.Triangles) return 0;
                count += (int)mesh.GetIndexCount(index) / 3;
            }
            return count;
        }

        internal sealed class SpatialVertices
        {
            // Source and bake exports may duplicate UV seam vertices and round FBX
            // positions differently. Compare both directions in world space.
            const float Tolerance = .001f;
            readonly HashSet<Vector3> vertices = new HashSet<Vector3>();
            readonly Dictionary<Vector3Int, List<Vector3>> grid = new Dictionary<Vector3Int, List<Vector3>>();
            public Bounds Bounds { get; }

            public SpatialVertices(Mesh mesh, Matrix4x4 matrix)
            {
                var points = mesh.vertices;
                var bounds = new Bounds(matrix.MultiplyPoint3x4(points[0]), Vector3.zero);
                foreach (var point in points)
                {
                    Vector3 world = matrix.MultiplyPoint3x4(point);
                    if (!vertices.Add(world)) continue;
                    Vector3Int key = Cell(world);
                    if (!grid.TryGetValue(key, out var neighbors))
                        grid.Add(key, neighbors = new List<Vector3>());
                    neighbors.Add(world);
                    bounds.Encapsulate(world);
                }
                Bounds = bounds;
            }

            public int CountOutside(SpatialVertices destination)
            {
                int result = 0;
                foreach (var point in vertices)
                    if (!destination.HasNear(point)) result++;
                return result;
            }

            bool HasNear(Vector3 point)
            {
                if (vertices.Contains(point)) return true;
                Vector3Int key = Cell(point);
                for (int x = -1; x <= 1; x++)
                for (int y = -1; y <= 1; y++)
                for (int z = -1; z <= 1; z++)
                    if (grid.TryGetValue(key + new Vector3Int(x,y,z), out var near))
                        foreach (var candidate in near)
                            if ((candidate - point).sqrMagnitude <= Tolerance * Tolerance) return true;
                return false;
            }

            static Vector3Int Cell(Vector3 point) => new Vector3Int(
                Mathf.FloorToInt(point.x / Tolerance), Mathf.FloorToInt(point.y / Tolerance),
                Mathf.FloorToInt(point.z / Tolerance));
        }
    }
}
