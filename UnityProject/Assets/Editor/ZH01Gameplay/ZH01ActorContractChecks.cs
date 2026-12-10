using System;
using System.IO;
using System.Collections.Generic;
using UnityEditor;
using UnityEditor.Animations;
using UnityEngine;

namespace SoundSmuggler.EditorTools
{
    // Import/contract validation only. Does not claim visual animation or collision acceptance.
    public static class ZH01ActorContractChecks
    {
        static readonly List<string> results=new List<string>();
        static void Check(bool ok,string message)
        {
            results.Add((ok?"PASS ":"FAIL ")+message);
            if(!ok)throw new Exception(message);
        }
        static Animator Validate(string path,bool human)
        {
            var prefab=AssetDatabase.LoadAssetAtPath<GameObject>(path);Check(prefab,"prefab exists: "+path);
            var animator=prefab.GetComponentInChildren<Animator>(true);
            Check(animator&&animator.avatar&&animator.avatar.isValid&&animator.avatar.isHuman==human,"expected valid avatar: "+prefab.name);
            var controller=animator.runtimeAnimatorController as AnimatorController;
            Check(controller,"editable actor controller: "+prefab.name);
            bool state=false;foreach(var parameter in controller.parameters)if(parameter.name=="State"&&parameter.type==AnimatorControllerParameterType.Int)state=true;
            Check(state,"integer State parameter: "+prefab.name);
            return animator;
        }
        static AnimationClip Clip(Animator animator,string state)
        {
            var controller=(AnimatorController)animator.runtimeAnimatorController;
            foreach(var entry in controller.layers[0].stateMachine.states)if(entry.state.name==state)return entry.state.motion as AnimationClip;
            return null;
        }
        public static void Run()
        {
            results.Clear();string report=Path.GetFullPath("../ZH01_Gameplay_Checks");Directory.CreateDirectory(report);
            try
            {
                var player=Validate("Assets/Actors/Generated/PCF02/PCF02.prefab",true);
                Validate("Assets/Actors/Generated/E01_NPC02/E01_NPC02.prefab",true);
                Validate("Assets/Actors/Generated/E01_NPC03/E01_NPC03.prefab",true);
                var pole=Validate("Assets/ActorSkills/GeneratedSpecific_v02/E01_NPC01_PoleThrust_Tech.prefab",false);
                Validate("Assets/ActorSkills/GeneratedSpecific_v02/PCF02_FirstPersonRecorder_Tech.prefab",false);
                var attack=Clip(player,"AttackPlaceholder");var hit=Clip(player,"Hit");
                Check(attack&&Mathf.Abs(attack.length-53f/24)<.002f&&!attack.isLooping,"player sampled attack length/non-loop contract");
                Check(hit&&Mathf.Abs(hit.length-31f/24)<.002f&&!hit.isLooping,"player sampled hit length/non-loop contract");
                var thrust=Clip(pole,"PoleThrust");Check(thrust&&Mathf.Abs(thrust.length-1.4f)<.02f,"pole thrust duration contract");
                var polePrefab=AssetDatabase.LoadAssetAtPath<GameObject>("Assets/ActorSkills/GeneratedSpecific_v02/E01_NPC01_PoleThrust_Tech.prefab");
                var signal=polePrefab.GetComponentInChildren<ActorSkills.SkillAnimationSignals>(true);
                Check(signal,"pole authored signal component exists");
                Check(signal.animator==pole,"pole signal references the validated animator (actual="+(signal.animator?signal.animator.name:"null")+")");
                Check(signal.stateName=="PoleThrust"&&Mathf.Abs(signal.impact-.48f)<.001f,"pole authored impact state/phase contract");
                Debug.Log("ZH01_ACTOR_CONTRACT_CHECKS_PASS "+results.Count);
            }
            finally
            {
                results.Add("SCOPE imported asset contracts, not real-time animation/hit acceptance");
                File.WriteAllLines(Path.Combine(report,"actor_contract_checks.txt"),results);
            }
        }
    }
}
