using System;
using System.IO;
using UnityEditor;
using UnityEngine;

namespace SoundSmuggler.EnvironmentArt.Editor
{
    public static class ZH01BlenderColorAssets
    {
        const string Root = "Assets/Art/Environments/ZhouChapter01";
        [Serializable] class Patch { public float[] linear_rgb, blender_display_rgb; }
        [Serializable] class Metadata { public Patch[] tests; }
        static float Shaper(float value, float lo, float hi) { return Mathf.Clamp01((Mathf.Log(Mathf.Max(value, Mathf.Pow(2, lo)), 2) - lo) / (hi - lo)); }
        static Color Lookup(Color[] v, int n, Vector3 q)
        {
            Vector3 p = q * (n - 1); int x = Mathf.Min(n - 2, Mathf.FloorToInt(p.x)), y = Mathf.Min(n - 2, Mathf.FloorToInt(p.y)), z = Mathf.Min(n - 2, Mathf.FloorToInt(p.z));
            float u = p.x - x, w = p.y - y, t = p.z - z;
            Func<int,int,int,Color> get = (a,b,c) => v[a + b * n + c * n * n];
            return Color.Lerp(Color.Lerp(Color.Lerp(get(x,y,z),get(x+1,y,z),u),Color.Lerp(get(x,y+1,z),get(x+1,y+1,z),u),w),Color.Lerp(Color.Lerp(get(x,y,z+1),get(x+1,y,z+1),u),Color.Lerp(get(x,y+1,z+1),get(x+1,y+1,z+1),u),w),t);
        }
        public static Texture3D BuildAndCheck()
        {
            string source = Root + "/SourceMetadata/ColorManagement/AgX_MediumHigh_Exposure03_65.bytes";
            Color[] colors; int size; float lo, hi;
            using (var reader = new BinaryReader(File.OpenRead(source)))
            {
                if (System.Text.Encoding.ASCII.GetString(reader.ReadBytes(8)) != "ZH01LUT1") throw new Exception("Invalid actual Blender LUT header.");
                size = reader.ReadInt32(); lo = reader.ReadSingle(); hi = reader.ReadSingle(); colors = new Color[size * size * size];
                for (int i = 0; i < colors.Length; i++) colors[i] = new Color(reader.ReadSingle(), reader.ReadSingle(), reader.ReadSingle(), 1);
                if (reader.BaseStream.Position != reader.BaseStream.Length) throw new Exception("Unexpected LUT trailing bytes.");
            }
            var metadata = JsonUtility.FromJson<Metadata>(File.ReadAllText(Root + "/SourceMetadata/ColorManagement/AgX_transfer_metadata.json")); float maxError = 0;
            foreach (var p in metadata.tests)
            {
                var actual = Lookup(colors, size, new Vector3(Shaper(p.linear_rgb[0],lo,hi), Shaper(p.linear_rgb[1],lo,hi), Shaper(p.linear_rgb[2],lo,hi)));
                maxError = Mathf.Max(maxError, Mathf.Abs(actual.r-p.blender_display_rgb[0]), Mathf.Abs(actual.g-p.blender_display_rgb[1]), Mathf.Abs(actual.b-p.blender_display_rgb[2]));
            }
            if (maxError > .035f) throw new Exception("Blender transfer LUT interpolation mismatch: " + maxError);
            string path = Root + "/Generated/ZH01_ActualBlenderAgX.asset";
            var lut = AssetDatabase.LoadAssetAtPath<Texture3D>(path);
            if (!lut) { lut = new Texture3D(size,size,size,TextureFormat.RGBAHalf,false); AssetDatabase.CreateAsset(lut,path); }
            lut.name = "Actual Blender AgX MediumHigh exposure0.3"; lut.wrapMode = TextureWrapMode.Clamp; lut.filterMode = FilterMode.Trilinear; lut.SetPixels(colors); lut.Apply(false,false); EditorUtility.SetDirty(lut);
            Directory.CreateDirectory(Root + "/Reports"); File.WriteAllText(Root + "/Reports/ColorTransferCheck.txt", "Actual Blender output reference patches="+metadata.tests.Length+"; maximum RGB interpolation error="+maxError+". Tests the display transfer only, not Unity lighting or whole scene.");
            Debug.Log("ZH01_ACTUAL_BLENDER_LUT_CHECK_PASS maxError="+maxError); return lut;
        }
    }
}
