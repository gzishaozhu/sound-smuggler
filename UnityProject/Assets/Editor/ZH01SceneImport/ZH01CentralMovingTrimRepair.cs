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
    public static class ZH01CentralMovingTrimRepair
    {
        const string Art = "Assets/Art/Environments/ZhouChapter01";
        const string Generated = Art + "/Generated/CentralMovingTrim";
        const string Scene = "Assets/Scenes/ZhouChapter01.unity";

        sealed class Part
        {
            public string name;
            public Transform hinge;
            public bool alreadyMoving;
            public Bounds bounds;
            public HashSet<(Vector3Int, Vector3Int, Vector3Int)> triangles;
            public readonly HashSet<(Vector3Int, Vector3Int, Vector3Int)> found =
                new HashSet<(Vector3Int, Vector3Int, Vector3Int)>();
        }

        sealed class BatchPatch
        {
            public int index;
            public Mesh original, current;
            public ZH01DrawBatch batch;
            public Matrix4x4 matrix;
            public int[] triangles;
            public readonly Dictionary<Part, List<int>> removed = new Dictionary<Part, List<int>>();
        }

        public static void Apply()
        {
            var scene = EditorSceneManager.OpenScene(Scene, OpenSceneMode.Single);
            var environment = UnityEngine.Object.FindObjectOfType<ZH01InstancedEnvironment>();
            if (!environment || !environment.data) throw new InvalidOperationException("Chapter render data is missing");
            var component = environment.GetComponent<ZH01HallDoorRenderPatch>();
            var door = environment.GetComponentsInChildren<ZH01HallDoor>(true).Single(item => item.name.Contains("Central"));
            var model = AssetDatabase.LoadAssetAtPath<GameObject>(Art + "/SourceModels/04_PrimaryHall.fbx");
            var calibration = ZH01EnvironmentImporter.Calibrate(model);
            var authored = model.GetComponentsInChildren<MeshFilter>(true).Where(filter => filter.sharedMesh && (filter.name.StartsWith("paired door continuous stepped fretwork", StringComparison.Ordinal) || filter.name.StartsWith("main door lower carved panel shadow mould", StringComparison.Ordinal) || filter.name.StartsWith("main door rounded outer recessed shadow mould", StringComparison.Ordinal)))
                .ToDictionary(filter => filter.name, filter => filter);
            var doors = door.GetComponentsInChildren<Transform>(true);
            var parts = new List<Part>();
            var targets = new[] { "paired door continuous stepped fretwork", "main door lower carved panel shadow mould",
                                  "main door rounded outer recessed shadow mould" };
            var names = new[] { ".006", ".007", ".008", ".009" };
            for (int i = 0; i < names.Length; i++)
            {
                var pivot = doors.Single(item => item.name == $"ZH01_PRIMARY_DOOR_HINGE_{i + 1:00}_EXPORT");
                foreach (string target in targets)
                {
                    string name = target + names[i];
                    var source = authored[name];
                    var transform = calibration * source.transform.localToWorldMatrix;
                    var vertices = source.sharedMesh.vertices.Select(transform.MultiplyPoint3x4).ToArray();
                    var bounds = new Bounds(vertices[0], Vector3.zero);
                    foreach (var point in vertices) bounds.Encapsulate(point);
                    bounds.Expand(.01f);
                    if (bounds.center.z < 109f || bounds.center.z > 111f ||
                        Mathf.Abs(bounds.center.x - pivot.position.x) > 3f)
                        throw new InvalidOperationException("Source trim is not in the door leaf: " + name);
                    var indices = source.sharedMesh.triangles;
                    var triangles = new HashSet<(Vector3Int, Vector3Int, Vector3Int)>();
                    for (int t = 0; t < indices.Length; t += 3) triangles.Add(Key(vertices, indices, t));
                    parts.Add(new Part { name = name, hinge = pivot, bounds = bounds, triangles = triangles,
                        alreadyMoving = pivot.GetComponentsInChildren<MeshFilter>(true)
                            .Any(filter => filter.name == "ZH01_MOVING_" + name) });
                }
            }

            var serialized = new SerializedObject(component);
            var entries = serialized.FindProperty("replacements");
            var existing = Enumerable.Range(0, entries.arraySize).ToDictionary(
                i => entries.GetArrayElementAtIndex(i).FindPropertyRelative("batch").intValue,
                i => entries.GetArrayElementAtIndex(i));
            var patches = FindStaticCopies(environment.data.batches, existing, parts);
            foreach (var part in parts)
            {
                Debug.Log($"ZH01_CENTRAL_TRIM_SCAN {part.name} source={part.triangles.Count} matched={part.found.Count} already_moving={part.alreadyMoving}");
                if (!part.alreadyMoving && part.found.Count != part.triangles.Count)
                    throw new InvalidOperationException("Incomplete source coverage for moving trim: " + part.name);
                if (part.alreadyMoving && part.found.Count != 0 && part.found.Count != part.triangles.Count)
                    throw new InvalidOperationException("Partial duplicate coverage: " + part.name);
            }

            if (!AssetDatabase.IsValidFolder(Generated))
                AssetDatabase.CreateFolder(Art + "/Generated", "CentralMovingTrim");
            foreach (var patch in patches)
            {
                var removed = patch.removed.Values.SelectMany(selected => selected).ToHashSet();
                var remaining = new List<int>();
                for (int i = 0; i < patch.triangles.Length; i += 3)
                    if (!removed.Contains(i)) remaining.AddRange(new[] {patch.triangles[i], patch.triangles[i+1], patch.triangles[i+2]});
                var mesh = Clone(patch.current, patch.batch.submesh, remaining, "StaticBatch_" + patch.index);
                int entryIndex;
                if (existing.ContainsKey(patch.index))
                    entryIndex = Enumerable.Range(0, entries.arraySize).Single(i =>
                        entries.GetArrayElementAtIndex(i).FindPropertyRelative("batch").intValue == patch.index);
                else { entryIndex = entries.arraySize; entries.arraySize++; }
                var entry = entries.GetArrayElementAtIndex(entryIndex);
                entry.FindPropertyRelative("batch").intValue = patch.index;
                entry.FindPropertyRelative("original").objectReferenceValue = patch.original;
                entry.FindPropertyRelative("replacement").objectReferenceValue = mesh;
                foreach (var pair in patch.removed.Where(pair => !pair.Key.alreadyMoving))
                {
                    var part = pair.Key;
                    var indices = pair.Value.SelectMany(i => new[] {patch.triangles[i], patch.triangles[i+1], patch.triangles[i+2]});
                    string name = "ZH01_MOVING_" + part.name + "_" + patch.index;
                    var go = new GameObject(name);
                    go.transform.SetParent(part.hinge, false);
                    ApplyTransform(go.transform, part.hinge.worldToLocalMatrix * patch.matrix);
                    go.layer = patch.batch.layer;
                    var filter = go.AddComponent<MeshFilter>();
                    filter.sharedMesh = Clone(patch.current, patch.batch.submesh, indices, name, true);
                    go.AddComponent<MeshRenderer>().sharedMaterial = patch.batch.material;
                }
            }
            serialized.ApplyModifiedPropertiesWithoutUndo();
            if (patches.Count == 0) throw new InvalidOperationException("No static door trim found");
            AssetDatabase.SaveAssets();
            EditorSceneManager.MarkSceneDirty(scene);
            if (!EditorSceneManager.SaveScene(scene)) throw new IOException("Could not save Central Hall door repair");
            Debug.Log($"ZH01_CENTRAL_TRIM_PATCH_OK batches={patches.Count} moved={parts.Count(part => !part.alreadyMoving)}");
        }

        static List<BatchPatch> FindStaticCopies(ZH01DrawBatch[] batches,
            Dictionary<int, SerializedProperty> existing, List<Part> parts)
        {
            var patches = new List<BatchPatch>();
            for (int i = 0; i < batches.Length; i++)
            {
                var batch = batches[i];
                if (batch == null || !batch.mesh || batch.matrices == null) continue;
                var candidates = parts.Where(part => part.bounds.Intersects(batch.bounds)).ToArray();
                if (candidates.Length == 0) continue;
                var current = existing.TryGetValue(i, out var patch) ?
                    (Mesh)patch.FindPropertyRelative("replacement").objectReferenceValue : batch.mesh;
                if (current.GetTopology(batch.submesh) != MeshTopology.Triangles) continue;
                var triangleIndices = current.GetTriangles(batch.submesh);
                var verts = current.vertices;
                for (int instance = 0; instance < batch.matrices.Length; instance++)
                {
                    var matrix = batch.matrices[instance];
                    var world = verts.Select(matrix.MultiplyPoint3x4).ToArray();
                    var item = new BatchPatch { index = i, original = batch.mesh, current = current, matrix = matrix,
                        batch = batch, triangles = triangleIndices };
                    for (int t = 0; t < triangleIndices.Length; t += 3)
                    {
                        Vector3 first = world[triangleIndices[t]];
                        var possible = candidates.Where(part => part.bounds.Contains(first)).ToArray();
                        if (possible.Length == 0) continue;
                        var key = Key(world, triangleIndices, t);
                        var match = possible.Where(part => part.triangles.Contains(key)).ToArray();
                        if (match.Length == 0) continue;
                        if (match.Length != 1 || batch.matrices.Length != 1)
                            throw new InvalidOperationException("Door trim shares an ambiguous batch: " + i);
                        var owner = match[0];
                        if (!item.removed.TryGetValue(owner, out var selection))
                            item.removed.Add(owner, selection = new List<int>());
                        selection.Add(t);
                        owner.found.Add(key);
                    }
                    if (item.removed.Count > 0) patches.Add(item);
                }
            }
            return patches;
        }

        static (Vector3Int, Vector3Int, Vector3Int) Key(Vector3[] vertices, int[] indices, int offset)
        {
            var a = Vector3Int.RoundToInt(vertices[indices[offset]] * 1000);
            var b = Vector3Int.RoundToInt(vertices[indices[offset + 1]] * 1000);
            var c = Vector3Int.RoundToInt(vertices[indices[offset + 2]] * 1000);
            if (Compare(a,b) > 0) (a,b) = (b,a);
            if (Compare(b,c) > 0) (b,c) = (c,b);
            if (Compare(a,b) > 0) (a,b) = (b,a);
            return (a,b,c);
        }

        static int Compare(Vector3Int a, Vector3Int b)
        {
            if (a.x != b.x) return a.x.CompareTo(b.x);
            if (a.y != b.y) return a.y.CompareTo(b.y);
            return a.z.CompareTo(b.z);
        }

        static Mesh Clone(Mesh source, int submesh, IEnumerable<int> indices, string name, bool moving = false)
        {
            var mesh = UnityEngine.Object.Instantiate(source);
            mesh.name = name;
            if (moving) mesh.subMeshCount = 1;
            var triangleIndices = indices.ToArray();
            mesh.SetTriangles(triangleIndices, moving ? 0 : submesh, false);
            if (moving)
            {
                var vertices = source.vertices;
                var bounds = new Bounds(vertices[triangleIndices[0]], Vector3.zero);
                foreach (int index in triangleIndices) bounds.Encapsulate(vertices[index]);
                mesh.bounds = bounds;
            }
            string path = Generated + "/" + name + ".asset";
            var previous = AssetDatabase.LoadAssetAtPath<Mesh>(path);
            if (!previous) { AssetDatabase.CreateAsset(mesh, path); return mesh; }
            EditorUtility.CopySerialized(mesh, previous);
            UnityEngine.Object.DestroyImmediate(mesh);
            EditorUtility.SetDirty(previous);
            return previous;
        }

        static void ApplyTransform(Transform target, Matrix4x4 matrix)
        {
            Vector3 x = matrix.GetColumn(0), y = matrix.GetColumn(1), z = matrix.GetColumn(2);
            var scale = new Vector3(x.magnitude, y.magnitude, z.magnitude);
            if (matrix.determinant < 0) scale.x = -scale.x;
            Vector3 position = matrix.GetColumn(3);
            var rotation = Quaternion.LookRotation(z, y);
            var reconstructed = Matrix4x4.TRS(position, rotation, scale);
            for (int i = 0; i < 16; i++)
                if (Mathf.Abs(matrix[i] - reconstructed[i]) > .002f)
                    throw new InvalidOperationException("Could not represent door leaf trim transform");
            target.localPosition = position;
            target.localRotation = rotation;
            target.localScale = scale;
        }
    }
}
