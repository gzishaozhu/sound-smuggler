using System;
using System.Collections.Generic;
using System.IO;
using System.Text.RegularExpressions;
using UnityEngine;
using UnityEngine.UI;

namespace SoundSmuggler {
public sealed partial class ArchiveFrontEnd {
 static readonly string[] AtlasAngles={"front","left","right","back"};
 static readonly string[] AtlasAngleLabels={"正面","左侧","右侧","背面"};
 static readonly Regex AtlasGuardId=new Regex(@"^E0[1-9]_NPC0[1-9]$");
 static readonly Regex AtlasWeaponId=new Regex(@"^PC[A-Z0-9_]+_WP0[12]$");
 static readonly Regex AtlasRoleId=new Regex(@"^(PC2080_[FM][0-9]{2}|PCF(?:_X)?[0-9]{2})$");
 readonly Dictionary<string,Texture2D> atlasTextures=new Dictionary<string,Texture2D>();
 readonly LinkedList<string> atlasRecency=new LinkedList<string>();
 readonly Dictionary<string,Rect> atlasBounds=new Dictionary<string,Rect>();
 static string AtlasWeaponKey(string catalogId){
  if(string.IsNullOrEmpty(catalogId))return null;
  int slash=catalogId.IndexOf('/');
  if(slash<1||slash+3>=catalogId.Length||catalogId[slash+3]!='_')return null;
  int sep=catalogId.LastIndexOf('_',slash-1);
  return sep>0?catalogId.Substring(0,sep)+"_WP"+catalogId.Substring(slash+1,2):null;
 }
 string AtlasFile(string id,string angle){
  return Path.Combine(Application.streamingAssetsPath,"ArchiveAtlasViews",id+"_"+angle+".png");
 }
 Texture2D AtlasView(string id,string angle){
  if(string.IsNullOrEmpty(id)||(!AtlasGuardId.IsMatch(id)&&!AtlasWeaponId.IsMatch(id)&&!AtlasRoleId.IsMatch(id))||Array.IndexOf(AtlasAngles,angle)<0)return null;
  string key=id+"_"+angle;
  if(atlasTextures.TryGetValue(key,out var existing)){
   atlasRecency.Remove(key);atlasRecency.AddLast(key);return existing;
  }
  string file=AtlasFile(id,angle);
  try{
   if(!File.Exists(file)||new FileInfo(file).Length>8*1024*1024)return null;
   var texture=new Texture2D(2,2,TextureFormat.RGBA32,false);
   if(!texture.LoadImage(File.ReadAllBytes(file),false)){Destroy(texture);return null;}
   // Ignore low-alpha edge speckle from the source cutout, but keep a safety margin.
   if(!atlasBounds.ContainsKey(key))atlasBounds[key]=AtlasVisibleRect(texture);
   texture.Apply(false,true);
   texture.name=key;texture.wrapMode=TextureWrapMode.Clamp;
   atlasTextures.Add(key,texture);atlasRecency.AddLast(key);
   // One page uses at most 13 of these textures, plus its inspection view.
   while(atlasRecency.Count>24){
    string old=atlasRecency.First.Value;atlasRecency.RemoveFirst();
    Destroy(atlasTextures[old]);atlasTextures.Remove(old);
   }
   return texture;
  }catch(IOException e){Debug.LogWarning("Archive reference unavailable: "+key+" "+e.Message);return null;}
 }
 static Rect AtlasVisibleRect(Texture2D texture){
  int w=texture.width,h=texture.height;
  var pixels=texture.GetPixels32();
  int left=w,right=-1,bottom=h,top=-1;
  for(int y=0;y<h;y+=2)for(int x=0;x<w;x+=2){
   if(pixels[y*w+x].a<80)continue;
   if(x<left)left=x;if(x>right)right=x;
   if(y<bottom)bottom=y;if(y>top)top=y;
  }
  if(right<left||top<bottom)return new Rect(0,0,1,1);
  int pad=Mathf.Max(4,Mathf.RoundToInt(Mathf.Max(right-left,top-bottom)*.028f));
  return UnityEngine.Rect.MinMaxRect(Mathf.Max(0,left-pad)/(float)w,Mathf.Max(0,bottom-pad)/(float)h,
   Mathf.Min(w,right+pad+1)/(float)w,Mathf.Min(h,top+pad+1)/(float)h);
 }
 void FaithfulWeaponView(SixEntry entry,string id,int angle){
  var texture=AtlasView(id,AtlasAngles[angle]);
  if(!texture)return;
  OpenDetailCard(CR(351,155,970,632),"武器库 / "+entry.kind,entry.name);
  var studio=SixTexture("ArchiveSixPages/bestiaryStageClean_v1");
  Rect stage=CR(390,294,892,292);
  if(studio)ApprovedArt(craftModal,"武器展示台",studio,stage,CR(792,184,283,454));
  else Panel(craftModal,stage.x,stage.y,stage.width,stage.height,new Color(.12f,.074f,.045f)).raycastTarget=false;
  GuardFit(craftModal,"武器角度大图",texture,CR(420,311,832,253));
  DetailText("当前武器视角","当前视角："+AtlasAngleLabels[angle],CR(393,724,360,40),19,DetailJade,true);
  for(int i=0;i<AtlasAngles.Length;i++){
   int n=i;
   Rect button=CR(393+i*225,605,211,104);
   var frame=ApprovedArt(craftModal,"武器角度_"+AtlasAngles[i],ApprovedTexture("Profile",true),button,CR(1116,716,263,66),true,false,20,true);
   if(i==angle)frame.color=new Color(1f,.91f,.69f);
   SetupApprovedButton(frame,()=>FaithfulWeaponView(entry,id,n));
   var preview=AtlasView(id,AtlasAngles[i]);
   if(preview)GuardFit(craftModal,"武器视角缩略_"+AtlasAngles[i],preview,CR(button.x+18,button.y+8,175,56));
   DetailText("武器视角文字"+i,AtlasAngleLabels[i],CR(button.x,button.y+65,211,24),17,craftGold,i==angle,TextAnchor.MiddleCenter);
  }
 }
}
}
