using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using static SoundSmuggler.EnvironmentArt.Editor.ZH01HallSpatialMeshAudit;

namespace SoundSmuggler.EnvironmentArt.Editor
{
    public static class ZH01CentralBannerAtlasPilot
    {
        const string Chapter = "Assets/Scenes/ZhouChapter01.unity";
        const string Source = "D:/SoundSmuggler_Validation/ZH01DoorAudit/CentralBannerIrradiance/010";
        const string Destination = "Assets/Art/Environments/ZhouChapter01/SourceModels/HallInteriors/CentralBannerIrradiance/010";
        const string Banner = "ZH01 ceremonial red woven panel with brass fret.010";
        const string RunMarker = "ZH01_CENTRAL_BANNER_GEOMETRY_PARITY";

        public static void Measure() => Process(false);

        public static void Apply() => Process(true);

        static void Process(bool apply)
        {
            var scene = EditorSceneManager.OpenScene(Chapter, OpenSceneMode.Single);
            var transforms = scene.GetRootGameObjects().SelectMany(item => item.GetComponentsInChildren<Transform>(true)).ToArray();
            var hall = transforms.Single(item => item.name == "ZH01 Central Hall Interior");
            var target = hall.GetComponentsInChildren<MeshFilter>(true).Single(item => item.name == Banner);
            if (target.GetComponent<Collider>() || !target.TryGetComponent<MeshRenderer>(out var renderer) || !renderer.enabled)
                throw new InvalidOperationException("Pilot target must be an active standalone visual banner");

            const string name = "BannerIrradiance_BakeUV.fbx";
            var path = Destination + "/" + name;
            Directory.CreateDirectory(Destination);
            File.Copy(Source + "/" + name, path, true);
            AssetDatabase.ImportAsset(path, ImportAssetOptions.ForceSynchronousImport);
            var model = AssetDatabase.LoadAssetAtPath<GameObject>(path);
            if (!model) throw new InvalidOperationException("Baked banner failed to import");
            var baked = model.GetComponentsInChildren<MeshFilter>(true).Single();
            if (!baked.sharedMesh || baked.sharedMesh.vertexCount == 0 ||
                baked.sharedMesh.uv.Length != baked.sharedMesh.vertexCount)
                throw new InvalidOperationException("Baked banner lacks a complete texture UV atlas");

            var matrix = ZH01EnvironmentImporter.Calibrate(model) * baked.transform.localToWorldMatrix;
            var original = new SpatialVertices(target.sharedMesh, target.transform.localToWorldMatrix);
            var candidate = new SpatialVertices(baked.sharedMesh, matrix);
            int originalOnly = original.CountOutside(candidate);
            int candidateOnly = candidate.CountOutside(original);
            float center = Vector3.Distance(original.Bounds.center, candidate.Bounds.center);
            float size = Vector3.Distance(original.Bounds.size, candidate.Bounds.size);
            long oldIndices = Enumerable.Range(0, target.sharedMesh.subMeshCount).Sum(id => (long)target.sharedMesh.GetIndexCount(id));
            long newIndices = Enumerable.Range(0, baked.sharedMesh.subMeshCount).Sum(id => (long)baked.sharedMesh.GetIndexCount(id));
            var result = FormattableString.Invariant(
                $"mesh={Banner} missing={originalOnly} extra={candidateOnly} center_delta={center:R} size_delta={size:R} old_indices={oldIndices} new_indices={newIndices}");
            Debug.Log("ZH01_CENTRAL_BANNER_GEOMETRY_MEASURED " + result);
            if (originalOnly != 0 || candidateOnly != 0 || center >= .002f || size >= .002f || oldIndices != newIndices)
                throw new InvalidOperationException("Banner UV geometry does not match the current runtime banner");
            Debug.Log(RunMarker + " " + result);
            if (!apply) return;

            var originalMaterials = renderer.sharedMaterials;
            if (baked.sharedMesh.subMeshCount != originalMaterials.Length ||
                originalMaterials.Any(item => !item || item.shader.name != "SoundSmuggler/ZH01/SourceSurface"))
                throw new InvalidOperationException("Banner source shader or material slots changed");
            var color = ImportTexture("BannerBaseColor.png", true);
            var roughness = ImportTexture("BannerRoughness.png", false);
            var metallic = ImportTexture("BannerMetallic.png", false);
            var irradiance = ImportTexture("BannerIrradiance.exr", false);
            var localFromBake = target.transform.worldToLocalMatrix * matrix;
            if (localFromBake.determinant <= 0)
                throw new InvalidOperationException("Reviewed banner atlas reverses mesh winding");
            if (baked.sharedMesh.normals.Length != baked.sharedMesh.vertexCount)
                throw new InvalidOperationException("Banner UV geometry is missing its reviewed normals");
            var bakedMesh = UnityEngine.Object.Instantiate(baked.sharedMesh);
            var positions = bakedMesh.vertices;
            var normals = bakedMesh.normals;
            var tangents = bakedMesh.tangents;
            var normalFromBake = localFromBake.inverse.transpose;
            for (int i = 0; i < positions.Length; i++)
            {
                positions[i] = localFromBake.MultiplyPoint3x4(positions[i]);
                normals[i] = normalFromBake.MultiplyVector(normals[i]).normalized;
                if (i < tangents.Length)
                {
                    var sourceTangent = tangents[i];
                    Vector3 tangent = localFromBake.MultiplyVector(sourceTangent).normalized;
                    tangents[i] = new Vector4(tangent.x, tangent.y, tangent.z, sourceTangent.w);
                }
            }
            bakedMesh.vertices = positions;
            bakedMesh.normals = normals;
            bakedMesh.tangents = tangents;
            bakedMesh.RecalculateBounds();
            bakedMesh.name = Banner + " - approved bake UV";
            var colors = new Material[originalMaterials.Length];
            for (int slot = 0; slot < colors.Length; slot++)
            {
                var material = new Material(originalMaterials[slot]);
                material.name = originalMaterials[slot].name + " - approved banner lighting";
                material.SetColor("_Color", Color.white);
                material.SetTexture("_MainTex", color);
                material.SetTexture("_RoughTex", roughness);
                material.SetTexture("_MetalTex", metallic);
                material.SetTexture("_HallIrradianceTex", irradiance);
                material.SetFloat("_HasTexture", 1);
                material.SetFloat("_UseUV", 1);
                material.SetFloat("_HasRoughness", 1);
                material.SetFloat("_HasMetalTexture", 1);
                material.SetFloat("_HasHallIrradiance", 1);
                material.SetFloat("_DecodeSourceSRGB", QualitySettings.activeColorSpace == ColorSpace.Gamma ? 1 : 0);
                material.SetFloat("_SourceColorEnabled", 0);
                material.SetFloat("_SourceRoughnessEnabled", 0);
                material.SetFloat("_SourceColorProgramCount", 0);
                material.SetFloat("_HasNormal", 0);
                material.SetFloat("_HasBakedNormal", 0);
                AssetDatabase.CreateAsset(material, Destination + $"/BannerSlot{slot}.mat");
                colors[slot] = material;
            }
            AssetDatabase.CreateAsset(bakedMesh, Destination + "/BannerLightmappedMesh.asset");
            target.sharedMesh = bakedMesh;
            renderer.sharedMaterials = colors;
            EditorSceneManager.MarkSceneDirty(scene);
            if (!EditorSceneManager.SaveScene(scene))
                throw new IOException("Could not save reviewed banner material");
            AssetDatabase.SaveAssets();
            Debug.Log("ZH01_CENTRAL_BANNER_APPLIED " + Banner);

        }

        static Texture2D ImportTexture(string filename, bool srgb)
        {
            string path = Destination + "/" + filename;
            File.Copy(Source + "/" + filename, path, true);
            AssetDatabase.ImportAsset(path, ImportAssetOptions.ForceSynchronousImport);
            var importer = AssetImporter.GetAtPath(path) as TextureImporter;
            if (!importer) throw new InvalidOperationException("Missing banner texture importer " + filename);
            importer.sRGBTexture = srgb;
            importer.wrapMode = TextureWrapMode.Clamp;
            importer.mipmapEnabled = true;
            importer.maxTextureSize = 2048;
            if (filename.EndsWith(".exr", StringComparison.Ordinal))
            {
                var settings = importer.GetPlatformTextureSettings("Standalone");
                settings.name = "Standalone";
                settings.overridden = true;
                settings.maxTextureSize = 2048;
                settings.format = TextureImporterFormat.RGBAHalf;
                importer.SetPlatformTextureSettings(settings);
            }
            importer.SaveAndReimport();
            var texture = AssetDatabase.LoadAssetAtPath<Texture2D>(path);
            if (!texture || texture.width != 2048 || texture.height != 2048)
                throw new InvalidOperationException("Banner texture atlas is incomplete " + filename);
            return texture;
        }
    }
}

