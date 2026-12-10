using System;
using System.Collections.Generic;
using UnityEngine;
namespace SoundSmuggler {
 public static class ArchiveBindings {
  [Serializable] public sealed class Binding {public string action;public KeyCode key;}
  public static readonly string[] Actions={"forward","back","left","right","sprint","jump","interact","sample","active1","active2","attack","switch","map","inventory","view","route","rhythm","strength"};
  public static readonly string[] Names={"前进","后退","左移","右移","奔跑","跳跃","交互/录音","采样/发送","主动技能一","主动技能二","攻击","切换武器","地图","背包","视角切换","切换线路","调整节奏","调整强度"};
  static readonly KeyCode[] Defaults={KeyCode.W,KeyCode.S,KeyCode.A,KeyCode.D,KeyCode.LeftShift,KeyCode.Space,KeyCode.E,KeyCode.Q,KeyCode.F,KeyCode.R,KeyCode.Mouse0,KeyCode.T,KeyCode.M,KeyCode.I,KeyCode.V,KeyCode.B,KeyCode.Z,KeyCode.X};
  static ArchiveV20Progression.Settings Live=>ArchiveFrontEnd.Instance?ArchiveFrontEnd.Instance.LiveOptions:ArchiveV20Progression.ForSession(true).Options;
  public static KeyCode Key(ArchiveV20Progression.Settings o,string id){int n=Array.IndexOf(Actions,id);if(n<0)return KeyCode.None;var b=o.bindings?.Find(x=>x.action==id);return b==null?Defaults[n]:b.key;}
  public static bool Down(string id)=>Input.GetKeyDown(Key(Live,id));
  public static bool Held(string id)=>Input.GetKey(Key(Live,id));
  public static Vector2 Movement=>new Vector2((Held("right")?1:0)-(Held("left")?1:0),(Held("forward")?1:0)-(Held("back")?1:0));
  public static string Label(string id)=>Label(Key(Live,id));
  public static string Instruction(string text){
   if(string.IsNullOrEmpty(text))return text;
   string[] actions={"interact","sample","map","rhythm","strength","route"};
   string[] tokens={"E","Q","M","Z","X","B"};
   for(int i=0;i<tokens.Length;i++)text=text.Replace(tokens[i]+" ",Label(actions[i])+" ").Replace(tokens[i]+"采样",Label(actions[i])+"采样").Replace(tokens[i]+"发送",Label(actions[i])+"发送");
   return text;
  }
  public static string Label(KeyCode key)=>key==KeyCode.Mouse0?"鼠标左键":key==KeyCode.Mouse1?"鼠标右键":key==KeyCode.Mouse2?"鼠标中键":key==KeyCode.LeftShift?"Shift":key==KeyCode.Space?"Space":key.ToString();
  public static bool Allowed(KeyCode k)=>(k>=KeyCode.A&&k<=KeyCode.Z)||k==KeyCode.Space||k==KeyCode.LeftShift||k==KeyCode.RightShift||k==KeyCode.Mouse0||k==KeyCode.Mouse1||k==KeyCode.Mouse2;
  public static bool Assign(ArchiveV20Progression.Settings o,string id,KeyCode key,out string error){
   error="";if(Array.IndexOf(Actions,id)<0||!Allowed(key)){error="仅支持字母、Shift、Space 和鼠标键；Esc、Tab、1–3 保留";return false;}
   foreach(var a in Actions)if(a!=id&&Key(o,a)==key){error="按键已用于："+Names[Array.IndexOf(Actions,a)];return false;}
   if(o.bindings==null)o.bindings=new List<Binding>();var b=o.bindings.Find(x=>x.action==id);if(b==null)o.bindings.Add(new Binding{action=id,key=key});else b.key=key;return true;
  }
  public static bool Validate(ArchiveV20Progression.Settings o){
   foreach(var v in new[]{o.masterVolume,o.ambienceVolume,o.soundVolume,o.uiVolume})if(float.IsNaN(v)||v<0||v>1)return false;
   if(float.IsNaN(o.brightness)||o.brightness<.7f||o.brightness>1.4f||float.IsNaN(o.mouseSensitivity)||o.mouseSensitivity<.5f||o.mouseSensitivity>2||float.IsNaN(o.fieldOfView)||o.fieldOfView<60||o.fieldOfView>100)return false;
   if(!(o.width==1280&&o.height==720||o.width==1600&&o.height==900||o.width==1920&&o.height==1080)||!(o.frameLimit==30||o.frameLimit==60||o.frameLimit==120))return false;
   var keys=new HashSet<KeyCode>();var ids=new HashSet<string>();if(o.bindings!=null)foreach(var b in o.bindings)if(b==null||Array.IndexOf(Actions,b.action)<0||!ids.Add(b.action)||!Allowed(b.key))return false;
   foreach(var a in Actions)if(!keys.Add(Key(o,a)))return false;return true;
  }
 }
}
