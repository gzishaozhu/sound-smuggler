using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;

public static class ArchiveAnimationAudit
{
    public static void Build()
    {
        var lines=new List<string>{"# 角色动画资源审计","", "实际导入片段；名称存在不代表动作质量已验收。",""};
        foreach(var id in new[]{"Player","Listener","Hound","Calibrator"})
        {
            string path="Assets/Resources/ArchiveActors/"+id+".fbx";
            var prefab=AssetDatabase.LoadAssetAtPath<GameObject>(path);
            if(!prefab)throw new Exception("Missing actor: "+id);
            lines.Add("## "+id);
            int count=0;
            foreach(var asset in AssetDatabase.LoadAllAssetsAtPath(path))
            {
                var clip=asset as AnimationClip;
                if(!clip||clip.name.StartsWith("__preview__"))continue;
                lines.Add("- "+clip.name+" | "+clip.length.ToString("F2")+" 秒 | "+clip.frameRate+" fps");
                count++;
            }
            if(count==0)lines.Add("- 没有可用动画片段，必须制作。");
            lines.Add("");
            Debug.Log("ANIMATION_AUDIT "+id+" clips="+count);
        }
        Directory.CreateDirectory("Builds/AnimationAudit");
        File.WriteAllLines("Builds/AnimationAudit/角色动画资源审计.md",lines);
        ArchiveRiskBatchValidation.Build();
    }
}
