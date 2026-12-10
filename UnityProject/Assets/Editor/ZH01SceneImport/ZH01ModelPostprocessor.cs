using UnityEditor;
using UnityEngine;
using System.Collections.Generic;

namespace SoundSmuggler.EnvironmentArt.Editor
{
    public sealed class ZH01ModelPostprocessor : AssetPostprocessor
    {
        public override uint GetVersion(){return 148;}
        void OnPostprocessModel(GameObject model)
        {
            // Baked hall meshes carry authored normals and UVs outside the baseline frame table.
            if (assetPath.StartsWith("Assets/Art/Environments/ZhouChapter01/SourceModels/HallInteriors/", System.StringComparison.Ordinal) && assetPath.Substring("Assets/Art/Environments/ZhouChapter01/SourceModels/HallInteriors/".Length).Contains("/")) return;
            if(!assetPath.StartsWith("Assets/Art/Environments/ZhouChapter01/SourceModels/")||!System.IO.File.Exists("Assets/Art/Environments/ZhouChapter01/SourceMetadata/source_object_frames.bytes"))return;
            var correction=ZH01EnvironmentImporter.Calibrate(model);var seen=new HashSet<int>();
            foreach(var filter in model.GetComponentsInChildren<MeshFilter>(true))
            {
                var mesh=filter.sharedMesh;if(!mesh||!seen.Add(mesh.GetInstanceID()))continue;
                ZH01OriginalObjectFrames.Inject(mesh,filter.transform,correction*filter.transform.localToWorldMatrix);
            }
            Debug.Log("ZH01_NATIVE_MODEL_SOURCE_NORMALS "+assetPath+" prototypes="+seen.Count);
        }
        void OnPreprocessModel()
        {
            if (!assetPath.StartsWith("Assets/Art/Environments/ZhouChapter01/SourceModels/")) return;
            var m = (ModelImporter)assetImporter;
            m.importAnimation = false;
            m.importCameras = false;
            m.importLights = false;
            m.isReadable = true; // Editor batching needs the original geometry.
            m.meshCompression = ModelImporterMeshCompression.Off;
            m.importNormals = ModelImporterNormals.Import;
            m.importTangents = ModelImporterTangents.CalculateMikk;
            m.materialImportMode = ModelImporterMaterialImportMode.ImportStandard;
            m.globalScale = 1;
            m.useFileScale = true;
            m.preserveHierarchy = true;
            m.addCollider = false;
        }
    }
}
