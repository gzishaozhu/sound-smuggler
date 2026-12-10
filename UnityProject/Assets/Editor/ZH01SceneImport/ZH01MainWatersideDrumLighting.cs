using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace SoundSmuggler.EnvironmentArt.Editor
{
    public static class ZH01MainWatersideDrumLighting
    {
        const string AuditRoot = "D:/SoundSmuggler_Validation/ZH01DoorAudit";
        const string ArtFolder = "Assets/Art/Environments/ZhouChapter01/SourceModels/HallInteriors/WatersideDrumIrradiance";
        const string SourceScene = "Assets/Scenes/ZhouChapter01.unity";

        public static void Build()
        {
            var scene = EditorSceneManager.OpenScene(SourceScene, OpenSceneMode.Single);
            var environment = UnityEngine.Object.FindObjectOfType<ZH01InstancedEnvironment>();
            var room = environment ? environment.transform.Find("ZH01 Waterside Hall Interior") : null;
            if (!room) throw new InvalidOperationException("Waterside interior is missing");

            Install(room, 1, "ZH01 waterside front drumhead.002");
            Install(room, 4, "ZH01 waterside front drumhead.003");

            InstallRearCabinet(room);

            EditorSceneManager.MarkSceneDirty(scene);
            if (!EditorSceneManager.SaveScene(scene))
                throw new InvalidOperationException("Could not save the Waterside drum lighting");
            AssetDatabase.SaveAssets();
            Debug.Log("ZH01_MAIN_WATERSIDE_DRUM_ATLASES_READY count=2");
        }

        static void InstallRearCabinet(Transform room)
        {
            const string name = "ZH01 joined carved cabinet bay fitted to rear jamb.001";
            var filter = room.GetComponentsInChildren<MeshFilter>(true).Single(item => item.name == name);
            var renderer = filter.GetComponent<MeshRenderer>();
            var oldMesh = filter.sharedMesh;
            if (!renderer || filter.GetComponent<Collider>() ||
                !AssetDatabase.TryGetGUIDAndLocalFileIdentifier(oldMesh, out string guid, out long id) ||
                guid != "b069f924d98a0fe4c939f2c8eeaed301" || id != -4384758429917160770L)
                throw new InvalidOperationException("Unexpected Waterside rear cabinet source geometry");

            string path = AssetDatabase.GUIDToAssetPath("46528085bbef5a54bab78038dcc7af48");
            var mesh = AssetDatabase.LoadAllAssetsAtPath(path).OfType<Mesh>().Single(item =>
                AssetDatabase.TryGetGUIDAndLocalFileIdentifier(item, out string _, out long assetId) &&
                assetId == -2198461144264469988L);
            var material = AssetDatabase.LoadAssetAtPath<Material>(
                AssetDatabase.GUIDToAssetPath("1622434d314fbb74b8209cec1714879e"));
            if (!material || mesh.uv.Length != mesh.vertexCount || mesh.subMeshCount != 4)
                throw new InvalidOperationException("Rear cabinet texture bake or UVs are missing");

            // The baked cabinet has 32 additional triangles from triangulation.
            // All world vertices and total surface area matched the source in the hall mesh review.
            var matrix = filter.transform.localToWorldMatrix;
            var original = new ZH01HallSpatialMeshAudit.SpatialVertices(oldMesh, matrix);
            var candidate = new ZH01HallSpatialMeshAudit.SpatialVertices(mesh, matrix);
            if (original.CountOutside(candidate) != 0 || candidate.CountOutside(original) != 0 ||
                Vector3.Distance(original.Bounds.center, candidate.Bounds.center) >= .001f ||
                Vector3.Distance(original.Bounds.size, candidate.Bounds.size) >= .002f)
                throw new InvalidOperationException("Rear cabinet baked mesh did not match the reviewed bounds");

            filter.sharedMesh = mesh;
            renderer.sharedMaterials = Enumerable.Repeat(material, mesh.subMeshCount).ToArray();
            Debug.Log($"ZH01_MAIN_WATERSIDE_CABINET_BAKE_READY mesh={mesh.name} material={material.name}");
        }

        static void Install(Transform room, int index, string expectedName)
        {
            var audit = File.ReadAllLines($"{AuditRoot}/waterside_skin_irradiance_{index}.log");
            if (!audit.Any(line => line.StartsWith($"ZH01_DRUM_ATLAS_PARITY {index} ", StringComparison.Ordinal)) ||
                !audit.Any(line => line.StartsWith($"ZH01_DRUM_IRRADIANCE_READY {index} ", StringComparison.Ordinal)))
                throw new InvalidOperationException("Missing drum bake and UV parity for " + expectedName);

            var renderers = room.GetComponentsInChildren<MeshRenderer>(true)
                .Where(renderer => renderer.name == expectedName && renderer.enabled &&
                    renderer.gameObject.activeInHierarchy && !renderer.forceRenderingOff).ToArray();
            if (renderers.Length != 1 || renderers[0].sharedMaterials.Length != 1)
                throw new InvalidOperationException("Expected one visible source drum renderer for " + expectedName);
            var renderer = renderers[0];
            var mesh = renderer.GetComponent<MeshFilter>().sharedMesh;
            string expectedGuid = index == 1 ? "23a269e8d2da61f4c82c42c6011be4b6" : "37f84dcec118ba549ad50ecc885e2830";
            long expectedLocalId = index == 1 ? 3175247701853382539L : 3175247701853382539L;
            if (!mesh || mesh.uv.Length != mesh.vertexCount || mesh.subMeshCount != 1 ||
                mesh.GetIndexCount(0) != 124 * 3 ||
                !AssetDatabase.TryGetGUIDAndLocalFileIdentifier(mesh, out string guid, out long meshId) ||
                guid != expectedGuid || meshId != expectedLocalId)
                throw new InvalidOperationException("Drum mesh or UV identity differs from the Blender bake: " + expectedName);
            var current = renderer.sharedMaterial;
            if (!current || current.shader.name != "SoundSmuggler/ZH01/SourceSurface" ||
                !current.HasProperty("_HallIrradianceTex") || !current.HasProperty("_HasHallIrradiance"))
                throw new InvalidOperationException("Source drum material cannot consume the diffuse atlas: " + expectedName);

            string folder = ArtFolder + "/" + index;
            string image = folder + "/DrumSkinIrradiance.exr";
            Directory.CreateDirectory(folder);
            File.Copy($"{AuditRoot}/WatersideDrumIrradiance/{index}/DrumSkinIrradiance.exr", image, true);
            AssetDatabase.ImportAsset(image, ImportAssetOptions.ForceSynchronousImport);
            var importer = AssetImporter.GetAtPath(image) as TextureImporter;
            if (!importer) throw new InvalidOperationException("Missing drum irradiance texture importer");
            importer.sRGBTexture = false;
            importer.wrapMode = TextureWrapMode.Clamp;
            importer.mipmapEnabled = true;
            importer.npotScale = TextureImporterNPOTScale.None;
            var platform = importer.GetPlatformTextureSettings("Standalone");
            platform.name = "Standalone";
            platform.overridden = true;
            platform.maxTextureSize = 1024;
            platform.format = TextureImporterFormat.RGBAHalf;
            importer.SetPlatformTextureSettings(platform);
            importer.SaveAndReimport();

            var texture = AssetDatabase.LoadAssetAtPath<Texture2D>(image);
            if (!texture || texture.width != 1024 || texture.height != 1024)
                throw new InvalidOperationException("Drum irradiance source dimensions changed");
            var material = new Material(current) { name = current.name + " - Blender drum diffuse lighting" };
            material.SetTexture("_HallIrradianceTex", texture);
            material.SetFloat("_HasHallIrradiance", 1);
            string materialPath = folder + "/DrumSkinLighting.mat";
            var previous = AssetDatabase.LoadAssetAtPath<Material>(materialPath);
            if (previous)
            {
                EditorUtility.CopySerialized(material, previous);
                UnityEngine.Object.DestroyImmediate(material);
                material = previous;
                EditorUtility.SetDirty(material);
            }
            else AssetDatabase.CreateAsset(material, materialPath);
            renderer.sharedMaterial = material;
            Debug.Log($"ZH01_DRUM_LIGHTING_BOUND index={index} renderer={renderer.name} texture={texture.name} source={current.name}");
        }
    }
}
