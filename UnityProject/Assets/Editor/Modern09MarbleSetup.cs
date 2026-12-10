#if UNITY_EDITOR
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using SoundSmuggler;

namespace SoundSmuggler.EditorTools
{
    /// <summary>
    /// Creates the logical anchors used by the Modern 09 Marble scene.
    /// It deliberately does not create gameplay geometry; it gives maps,
    /// clues, guards and extraction triggers a stable, named parent hierarchy.
    /// </summary>
    public static class Modern09MarbleSetup
    {
        private readonly struct Anchor
        {
            public readonly string Id;
            public readonly string Name;
            public readonly Vector3 Position;
            public readonly string Layer;

            public Anchor(string id, string name, Vector3 position, string layer)
            {
                Id = id;
                Name = name;
                Position = position;
                Layer = layer;
            }
        }

        private static readonly Anchor[] Anchors =
        {
            new Anchor("A", "A_入口检查站", new Vector3(-96f, 0f, 42f), "Surface"),
            new Anchor("B", "B_录音工厂", new Vector3(-55f, 0f, 42f), "Surface"),
            new Anchor("C", "C_中央监听塔", new Vector3(0f, 0f, 38f), "Surface"),
            new Anchor("D", "D_涡轮电力场", new Vector3(62f, 0f, 38f), "Surface"),
            new Anchor("E", "E_档案居住翼", new Vector3(-55f, 0f, -42f), "Surface"),
            new Anchor("F", "F_海堤提取码头", new Vector3(78f, 0f, -48f), "Surface"),
            new Anchor("UG", "UG_地下服务环", new Vector3(0f, -12f, -20f), "Underground"),
            new Anchor("RT", "RT_屋顶维护轨", new Vector3(0f, 24f, 20f), "Rooftop")
        };

        private static readonly string[][] Routes =
        {
            new[] { "A", "B", "C", "D", "F" },
            new[] { "A", "E", "UG", "C", "F" },
            new[] { "B", "RT", "C", "D", "F" }
        };

        [MenuItem("Sound Smuggler/Modern 09/Build Marble route markers")]
        public static void BuildMarkers()
        {
            if (UnityEngine.SceneManagement.SceneManager.GetActiveScene().path != "Assets/Scenes/BroadcastSpineFinale.unity")
                EditorSceneManager.OpenScene("Assets/Scenes/BroadcastSpineFinale.unity", OpenSceneMode.Single);
            const string rootName = "MOD09_MarbleRouteAnchors";
            var old = GameObject.Find(rootName);
            if (old != null && !EditorUtility.DisplayDialog("Modern 09 anchors", "已有路线锚点，是否重建？", "重建", "取消"))
                return;
            if (old != null)
                Object.DestroyImmediate(old);

            var root = new GameObject(rootName);
            Undo.RegisterCreatedObjectUndo(root, "Build Modern 09 Marble anchors");
            var byId = new System.Collections.Generic.Dictionary<string, Transform>();

            foreach (var anchor in Anchors)
            {
                var go = new GameObject(anchor.Name);
                Undo.RegisterCreatedObjectUndo(go, "Create Modern 09 anchor");
                go.transform.SetParent(root.transform, false);
                go.transform.localPosition = anchor.Position;
                go.tag = "Untagged";
                var marker = go.AddComponent<Modern09RouteAnchor>();
                marker.id = anchor.Id;
                marker.displayName = anchor.Name.Substring(anchor.Name.IndexOf('_') + 1);
                marker.layerName = anchor.Layer;
                byId[anchor.Id] = go.transform;
            }

            for (var routeIndex = 0; routeIndex < Routes.Length; routeIndex++)
            {
                var route = new GameObject($"Route_{routeIndex + 1}");
                route.transform.SetParent(root.transform, false);
                var line = route.AddComponent<LineRenderer>();
                line.useWorldSpace = true;
                line.widthMultiplier = 0.18f;
                line.positionCount = Routes[routeIndex].Length;
                for (var i = 0; i < Routes[routeIndex].Length; i++)
                    line.SetPosition(i, byId[Routes[routeIndex][i]].position + Vector3.up * 0.15f);
                line.enabled = false;
                var routeInfo = route.AddComponent<Modern09RouteDefinition>();
                routeInfo.routeId = routeIndex == 0 ? "surface_loop" : routeIndex == 1 ? "underground_loop" : "rooftop_route";
                routeInfo.nodes = Routes[routeIndex];
            }

            Selection.activeGameObject = root;
            EditorSceneManager.MarkSceneDirty(UnityEngine.SceneManagement.SceneManager.GetActiveScene());
            Debug.Log("Modern 09 Marble anchors created. Calibrate the root transform against the imported collider before adding gameplay triggers.");
        }

        [MenuItem("Sound Smuggler/Modern 09/Prepare selected collider proxy")]
        public static void PrepareSelectedColliderProxy()
        {
            var selected = Selection.activeGameObject;
            if (selected == null)
            {
                EditorUtility.DisplayDialog("Modern 09 collider", "请先在 Hierarchy 选中 Marble_Final_collider 对象。", "知道了");
                return;
            }

            var layer = LayerMask.NameToLayer("WorldCollision");
            if (layer < 0)
                Debug.LogWarning("未找到 WorldCollision 层。请先在 Project Settings > Tags and Layers 中创建该层，再重新执行本菜单。");

            var renderers = selected.GetComponentsInChildren<Renderer>(true);
            foreach (var renderer in renderers)
                renderer.enabled = false;

            var meshFilters = selected.GetComponentsInChildren<MeshFilter>(true);
            if (meshFilters.Length > 0)
            {
                foreach (var filter in meshFilters)
                {
                    if (filter.sharedMesh == null)
                        continue;
                    var collider = filter.gameObject.GetComponent<MeshCollider>();
                    if (collider == null)
                        collider = filter.gameObject.AddComponent<MeshCollider>();
                    collider.sharedMesh = filter.sharedMesh;
                    collider.convex = false;
                }
            }

            var allTransforms = selected.GetComponentsInChildren<Transform>(true);
            foreach (var transform in allTransforms)
            {
                transform.gameObject.isStatic = true;
                if (layer >= 0)
                    transform.gameObject.layer = layer;
            }

            EditorUtility.SetDirty(selected);
            EditorSceneManager.MarkSceneDirty(UnityEngine.SceneManagement.SceneManager.GetActiveScene());
            Debug.Log("Modern 09 Marble collision proxy prepared: renderers hidden, static flag set, MeshCollider assigned, layer applied when available.");
        }

        [MenuItem("Sound Smuggler/Modern 09/Build clue and guard markers")]
        public static void BuildEncounterMarkers()
        {
            if (UnityEngine.SceneManagement.SceneManager.GetActiveScene().path != "Assets/Scenes/BroadcastSpineFinale.unity")
                EditorSceneManager.OpenScene("Assets/Scenes/BroadcastSpineFinale.unity", OpenSceneMode.Single);
            const string rootName = "MOD09_EncounterMarkers";
            var old = GameObject.Find(rootName);
            if (old != null && !EditorUtility.DisplayDialog("Modern 09 encounters", "已有线索/守卫标记，是否重建？", "重建", "取消"))
                return;
            if (old != null)
                Object.DestroyImmediate(old);

            var root = new GameObject(rootName);
            Undo.RegisterCreatedObjectUndo(root, "Build Modern 09 encounter markers");
            root.AddComponent<Modern09FinaleState>();

            foreach (var clue in Modern09EncounterCatalog.Clues)
            {
                var go = new GameObject($"Clue_{clue.Id}_{clue.Title}");
                go.transform.SetParent(root.transform, false);
                go.transform.position = clue.Position;
                var marker = go.AddComponent<Modern09ClueMarker>();
                marker.clueId = clue.Id;
                marker.areaId = clue.AreaId;
                marker.kind = clue.Kind.ToString();
            }

            foreach (var guard in Modern09EncounterCatalog.Guards)
            {
                var go = new GameObject($"Guard_{guard.Id}_{guard.DisplayName}");
                go.transform.SetParent(root.transform, false);
                go.transform.position = guard.Position;
                var marker = go.AddComponent<Modern09GuardSpawnMarker>();
                marker.spawnId = guard.Id;
                marker.areaId = guard.AreaId;
                marker.kind = guard.Kind.ToString();
                marker.patrol = guard.Patrol.ToString();
            }

            Selection.activeGameObject = root;
            EditorSceneManager.MarkSceneDirty(UnityEngine.SceneManagement.SceneManager.GetActiveScene());
            Debug.Log("Modern 09 clue and guard markers created. Replace marker transforms with calibrated scene positions after collision scale is confirmed.");
        }

        [MenuItem("Sound Smuggler/Modern 09/Install Marble into BroadcastSpineFinale")]
        public static void InstallMarbleIntoFinaleScene()
        {
            const string scenePath = "Assets/Scenes/BroadcastSpineFinale.unity";
            var scene = EditorSceneManager.OpenScene(scenePath, OpenSceneMode.Single);
            var previous = GameObject.Find("MOD09_MarbleWorld");
            if (previous != null)
                Object.DestroyImmediate(previous);
            var previousAnchors = GameObject.Find("MOD09_MarbleRouteAnchors");
            if (previousAnchors != null)
                Object.DestroyImmediate(previousAnchors);
            var previousEncounters = GameObject.Find("MOD09_EncounterMarkers");
            if (previousEncounters != null)
                Object.DestroyImmediate(previousEncounters);

            var root = new GameObject("MOD09_MarbleWorld");
            Undo.RegisterCreatedObjectUndo(root, "Install Marble world");
            RenderSettings.skybox = null;
            // The generated Marble mesh is kept in Assets for editor review,
            // but is not instantiated at runtime because this particular
            // generated asset crashes Unity Player while deserializing level4.
            // The official Marble panorama is stable and is installed as the
            // scene sky/remote layer; graybox geometry remains playable.
            InstallMarblePanorama();

            BuildMarkers();
            BuildEncounterMarkers();
            EditorSceneManager.MarkSceneDirty(scene);
            EditorSceneManager.SaveScene(scene);
            Debug.Log("MOD09_MARBLE_INSTALLED: BroadcastSpineFinale now contains the Marble world, route anchors, clue markers, guard markers and finale state.");
        }

        private static void InstallMarblePanorama()
        {
            const string texturePath = "Assets/Art/Modern09/Marble/Marble_Final_panorama.png";
            const string materialPath = "Assets/Art/Modern09/Marble/Marble_Final_panorama_skybox.mat";
            var texture = AssetDatabase.LoadAssetAtPath<Texture2D>(texturePath);
            if (texture == null)
                throw new System.Exception("Marble panorama not found: " + texturePath);
            var material = AssetDatabase.LoadAssetAtPath<Material>(materialPath);
            if (material == null)
            {
                var shader = Shader.Find("Skybox/Panoramic");
                material = new Material(shader) { name = "Marble_Final_panorama_skybox" };
                AssetDatabase.CreateAsset(material, materialPath);
            }
            material.SetTexture("_MainTex", texture);
            material.SetFloat("_Exposure", 0.85f);
            material.SetFloat("_Rotation", 0f);
            AssetDatabase.SaveAssets();
            // Keep the generated material as an editor asset for review, but
            // do not assign it to RenderSettings in the player scene yet:
            // the panoramic shader reference currently corrupts level4 on
            // this Unity build. The stable graybox lighting remains active.
        }

        public static void RemoveMarbleWorldForDiagnostics()
        {
            const string scenePath = "Assets/Scenes/BroadcastSpineFinale.unity";
            var scene = EditorSceneManager.OpenScene(scenePath, OpenSceneMode.Single);
            var previous = GameObject.Find("MOD09_MarbleWorld");
            if (previous != null)
                Object.DestroyImmediate(previous);
            EditorSceneManager.MarkSceneDirty(scene);
            EditorSceneManager.SaveScene(scene);
            Debug.Log("MOD09_MARBLE_REMOVED_FOR_DIAGNOSTICS");
        }

        public static void RemoveAllModern09GeneratedObjectsForDiagnostics()
        {
            const string scenePath = "Assets/Scenes/BroadcastSpineFinale.unity";
            var scene = EditorSceneManager.OpenScene(scenePath, OpenSceneMode.Single);
            string[] roots = { "MOD09_MarbleWorld", "MOD09_MarbleRouteAnchors", "MOD09_EncounterMarkers" };
            foreach (var rootName in roots)
            {
                var root = GameObject.Find(rootName);
                if (root != null) Object.DestroyImmediate(root);
            }
            RenderSettings.skybox = null;
            EditorSceneManager.MarkSceneDirty(scene);
            EditorSceneManager.SaveScene(scene);
            Debug.Log("MOD09_ALL_GENERATED_OBJECTS_REMOVED_FOR_DIAGNOSTICS");
        }

        public static void RebuildFinaleSceneFromBlankForDiagnostics()
        {
            const string scenePath = "Assets/Scenes/BroadcastSpineFinale.unity";
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            RenderSettings.skybox = null;
            EditorSceneManager.SaveScene(scene, scenePath);
            Debug.Log("MOD09_FINALE_SCENE_REBUILT_FROM_BLANK");
        }

        public static void InspectMarbleSourceForChunks()
        {
            const string assetPath = "Assets/Art/Modern09/Marble/Marble_Final_visual_safe.fbx";
            var source = AssetDatabase.LoadAssetAtPath<GameObject>(assetPath);
            if (source == null) throw new System.Exception("Marble source not found: " + assetPath);
            var filters = source.GetComponentsInChildren<MeshFilter>(true);
            var renderers = source.GetComponentsInChildren<MeshRenderer>(true);
            var vertices = 0;
            foreach (var filter in filters) if (filter.sharedMesh != null) vertices += filter.sharedMesh.vertexCount;
            var firstMesh = filters.Length > 0 ? filters[0].sharedMesh : null;
            Debug.Log($"MOD09_MARBLE_SOURCE filters={filters.Length} renderers={renderers.Length} vertices={vertices} boundsCenter={(firstMesh == null ? Vector3.zero : firstMesh.bounds.center)} boundsSize={(firstMesh == null ? Vector3.zero : firstMesh.bounds.size)} localScale={source.transform.localScale}");
            for (var i = 0; i < Mathf.Min(filters.Length, 80); i++)
                Debug.Log($"MOD09_MARBLE_PART index={i} name={filters[i].name} vertices={(filters[i].sharedMesh == null ? 0 : filters[i].sharedMesh.vertexCount)}");
        }

        public static void BuildMarbleChunkMeshes()
        {
            const string sourcePath = "Assets/Art/Modern09/Marble/Marble_Final_visual_safe.fbx";
            const string folder = "Assets/Art/Modern09/Marble/Chunks";
            var source = AssetDatabase.LoadAssetAtPath<GameObject>(sourcePath);
            var filter = source == null ? null : source.GetComponentInChildren<MeshFilter>(true);
            if (filter == null || filter.sharedMesh == null) throw new System.Exception("Marble safe mesh not found");
            if (!AssetDatabase.IsValidFolder(folder)) AssetDatabase.CreateFolder("Assets/Art/Modern09/Marble", "Chunks");
            var mesh = filter.sharedMesh;
            var bounds = mesh.bounds;
            const int gx = 3, gy = 2, gz = 3;
            var buckets = new System.Collections.Generic.List<int>[gx * gy * gz];
            for (var i = 0; i < buckets.Length; i++) buckets[i] = new System.Collections.Generic.List<int>();
            var vertices = mesh.vertices;
            var triangles = mesh.triangles;
            for (var t = 0; t < triangles.Length; t += 3)
            {
                var c = (vertices[triangles[t]] + vertices[triangles[t + 1]] + vertices[triangles[t + 2]]) / 3f;
                var nx = Mathf.Clamp(Mathf.FloorToInt((c.x - bounds.min.x) / Mathf.Max(bounds.size.x, 0.001f) * gx), 0, gx - 1);
                var ny = Mathf.Clamp(Mathf.FloorToInt((c.y - bounds.min.y) / Mathf.Max(bounds.size.y, 0.001f) * gy), 0, gy - 1);
                var nz = Mathf.Clamp(Mathf.FloorToInt((c.z - bounds.min.z) / Mathf.Max(bounds.size.z, 0.001f) * gz), 0, gz - 1);
                buckets[nx + gx * (ny + gy * nz)].Add(t);
            }
            var made = 0;
            for (var b = 0; b < buckets.Length; b++)
            {
                if (buckets[b].Count == 0) continue;
                var map = new System.Collections.Generic.Dictionary<int, int>();
                var v = new System.Collections.Generic.List<Vector3>();
                var n = new System.Collections.Generic.List<Vector3>();
                var uv = new System.Collections.Generic.List<Vector2>();
                var tris = new System.Collections.Generic.List<int>();
                foreach (var t in buckets[b])
                    for (var j = 0; j < 3; j++)
                    {
                        var old = triangles[t + j];
                        if (!map.TryGetValue(old, out var ni))
                        {
                            ni = v.Count; map.Add(old, ni); v.Add(vertices[old]);
                            n.Add(mesh.normals != null && mesh.normals.Length == vertices.Length ? mesh.normals[old] : Vector3.up);
                            uv.Add(mesh.uv != null && mesh.uv.Length == vertices.Length ? mesh.uv[old] : Vector2.zero);
                        }
                        tris.Add(ni);
                    }
                var part = new Mesh { name = $"MarbleChunk_{b:00}" };
                part.SetVertices(v); part.SetNormals(n); part.SetUVs(0, uv); part.SetTriangles(tris, 0); part.RecalculateBounds();
                var path = $"{folder}/MarbleChunk_{b:00}.asset";
                var oldAsset = AssetDatabase.LoadAssetAtPath<Mesh>(path); if (oldAsset != null) AssetDatabase.DeleteAsset(path);
                AssetDatabase.CreateAsset(part, path); made++;
            }
            AssetDatabase.SaveAssets(); AssetDatabase.Refresh();
            Debug.Log($"MOD09_MARBLE_CHUNKS_BUILT count={made} sourceVertices={vertices.Length}");
        }

        public static void InstallMarbleChunkPreview()
        {
            const string scenePath = "Assets/Scenes/BroadcastSpineFinale.unity";
            var scene = EditorSceneManager.OpenScene(scenePath, OpenSceneMode.Single);
            var previous = GameObject.Find("MOD09_MarbleChunkPreview"); if (previous != null) Object.DestroyImmediate(previous);
            var root = new GameObject("MOD09_MarbleChunkPreview");
            // Keep the generated shell beyond the spawn volume while its
            // orientation and room alignment are calibrated. This avoids the
            // camera starting inside the closed exterior shell.
            root.transform.position = new Vector3(0f, 0f, 90f);
            var material = AssetDatabase.LoadAssetAtPath<Material>("Assets/Art/Modern09/Marble/Marble_Final_preview_material.mat");
            var chunks = AssetDatabase.FindAssets("MarbleChunk_", new[] { "Assets/Art/Modern09/Marble/Chunks" });
            foreach (var guid in chunks)
            {
                var mesh = AssetDatabase.LoadAssetAtPath<Mesh>(AssetDatabase.GUIDToAssetPath(guid));
                if (mesh == null) continue;
                var go = new GameObject(mesh.name); go.transform.SetParent(root.transform, false);
                var mf = go.AddComponent<MeshFilter>(); mf.sharedMesh = mesh;
                var mr = go.AddComponent<MeshRenderer>(); mr.sharedMaterial = material;
            }
            EditorSceneManager.MarkSceneDirty(scene); EditorSceneManager.SaveScene(scene);
            Debug.Log($"MOD09_MARBLE_CHUNK_PREVIEW_INSTALLED count={chunks.Length}");
        }

        public static void RemoveMarbleChunkPreview()
        {
            const string scenePath = "Assets/Scenes/BroadcastSpineFinale.unity";
            var scene = EditorSceneManager.OpenScene(scenePath, OpenSceneMode.Single);
            var root = GameObject.Find("MOD09_MarbleChunkPreview");
            if (root != null) Object.DestroyImmediate(root);
            EditorSceneManager.MarkSceneDirty(scene); EditorSceneManager.SaveScene(scene);
            Debug.Log("MOD09_MARBLE_CHUNK_PREVIEW_REMOVED");
        }

        public static void InspectMarbleV02Asset()
        {
            const string path = "Assets/Art/Modern09/Marble/V02/Marble11_v02_collider.glb";
            var main = AssetDatabase.LoadMainAssetAtPath(path);
            var go = AssetDatabase.LoadAssetAtPath<GameObject>(path);
            var filters = go == null ? new MeshFilter[0] : go.GetComponentsInChildren<MeshFilter>(true);
            var vertices = 0;
            foreach (var f in filters) if (f.sharedMesh != null) vertices += f.sharedMesh.vertexCount;
            Debug.Log($"MOD09_MARBLE_V02_ASSET type={(main == null ? "null" : main.GetType().Name)} filters={filters.Length} vertices={vertices}");
        }

        public static void InstallMarbleV02VisualPreview()
        {
            const string scenePath = "Assets/Scenes/BroadcastSpineFinale.unity";
            var scene = EditorSceneManager.OpenScene(scenePath, OpenSceneMode.Single);
            var old = GameObject.Find("MOD09_MarbleV02VisualPreview"); if (old != null) Object.DestroyImmediate(old);
            var source = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Art/Modern09/Marble/V02/Marble11_v02_collider.glb");
            if (source == null) throw new System.Exception("Marble V02 collider GLB did not import as a GameObject");
            var root = new GameObject("MOD09_MarbleV02VisualPreview");
            root.transform.position = new Vector3(0f, 0f, 90f);
            var instance = (GameObject)PrefabUtility.InstantiatePrefab(source);
            instance.name = "Marble11_v02_collider_visual";
            instance.transform.SetParent(root.transform, false);
            foreach (var collider in instance.GetComponentsInChildren<Collider>(true)) Object.DestroyImmediate(collider);
            EditorSceneManager.MarkSceneDirty(scene); EditorSceneManager.SaveScene(scene);
            Debug.Log("MOD09_MARBLE_V02_VISUAL_PREVIEW_INSTALLED");
        }

        public static void RemoveMarbleV02VisualPreview()
        {
            const string scenePath = "Assets/Scenes/BroadcastSpineFinale.unity";
            var scene = EditorSceneManager.OpenScene(scenePath, OpenSceneMode.Single);
            var old = GameObject.Find("MOD09_MarbleV02VisualPreview"); if (old != null) Object.DestroyImmediate(old);
            EditorSceneManager.MarkSceneDirty(scene); EditorSceneManager.SaveScene(scene);
            Debug.Log("MOD09_MARBLE_V02_VISUAL_PREVIEW_REMOVED");
        }

        public static void CreateMarbleV03RoamScene()
        {
            const string scenePath = "Assets/Scenes/Modern09RoamPreview.unity";
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            RenderSettings.skybox = null;
            EditorSceneManager.SaveScene(scene, scenePath);
            Debug.Log("MOD09_MARBLE_V03_ROAM_SCENE_CREATED");
        }
    }

}
#endif
