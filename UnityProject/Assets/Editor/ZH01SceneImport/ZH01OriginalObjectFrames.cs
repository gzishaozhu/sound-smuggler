using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using UnityEngine;
namespace SoundSmuggler.EnvironmentArt.Editor
{
    public static class ZH01OriginalObjectFrames
    {
        static Dictionary<string,Matrix4x4> originals;
        static Matrix4x4 fallback;
        public static Mesh Prepare(Mesh native,Transform source,Matrix4x4 calibratedWorld)
        {
            if(!native.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.TexCoord3))throw new Exception("Original normals missing from native model; reimport source FBX first: "+source.name+" vertices="+native.vertexCount+" normals="+native.normals.Length);
            return native;
        }
        public static void Inject(Mesh native,Transform source,Matrix4x4 calibratedWorld)
        {
            if(originals==null)
            {
                originals=new Dictionary<string,Matrix4x4>();
                using(var reader=new BinaryReader(File.OpenRead("Assets/Art/Environments/ZhouChapter01/SourceMetadata/source_object_frames.bytes")))
                {
                    if(Encoding.ASCII.GetString(reader.ReadBytes(8))!="ZH01OBJ1")throw new Exception("Invalid source object frame header");
                    uint count=reader.ReadUInt32();for(int i=0;i<count;i++){string name=Encoding.UTF8.GetString(reader.ReadBytes(reader.ReadUInt16()));var matrix=new Matrix4x4();for(int r=0;r<4;r++)for(int c=0;c<4;c++)matrix[r,c]=reader.ReadSingle();originals[name]=matrix;}
                }
            }
            var swap=Matrix4x4.identity;swap[1,1]=0;swap[2,2]=0;swap[1,2]=1;swap[2,1]=1;
            Matrix4x4 nativeToOriginal;
            if(originals.TryGetValue(source.name,out var original))
            {
                nativeToOriginal=original.inverse*swap*calibratedWorld;
                if(fallback==Matrix4x4.zero)fallback=nativeToOriginal;
            }
            else
            {
                if(fallback==Matrix4x4.zero)throw new Exception("No direct source object frame available for native coordinate calibration");
                nativeToOriginal=fallback;
            }
            var normalMatrix=nativeToOriginal.inverse.transpose;var normals=native.normals;var local=new List<Vector3>(normals.Length);
            foreach(var n in normals)local.Add(normalMatrix.MultiplyVector(n).normalized);
            native.SetUVs(3,local);
        }
        public static void Flush(){}
    }
}
