using UnityEngine;

namespace SoundSmuggler
{
 // Derive a display-only matte from the perimeter of the studio image.
 // An isolated region inside armor must not become transparent just because
 // its colors happen to match the backdrop.
 internal static class ArchivePortraitStage
 {
  internal static Texture2D CreateMask(Texture2D source,string portraitId)
  {
   int w=portraitId=="PCF03"?768:384;
   int h=Mathf.RoundToInt(w*(float)source.height/source.width);
   var rt=RenderTexture.GetTemporary(w,h,0,RenderTextureFormat.ARGB32);
   var old=RenderTexture.active;
   var small=new Texture2D(w,h,TextureFormat.RGBA32,false);
   Color32[] pixels;
   try{
    Graphics.Blit(source,rt);RenderTexture.active=rt;
    small.ReadPixels(new Rect(0,0,w,h),0,0,false);
    pixels=small.GetPixels32();
   }finally{RenderTexture.active=old;RenderTexture.ReleaseTemporary(rt);Object.Destroy(small);}
   var difference=new float[pixels.Length];var clear=new bool[pixels.Length];var queue=new int[pixels.Length];
   for(int y=0;y<h;y++){
    int row=y*w;
    Vector3 l=Sample(pixels,row,14),r=Sample(pixels,row,w-23);
    for(int x=0;x<w;x++){
     var c=pixels[row+x];var bg=Vector3.Lerp(l,r,Mathf.InverseLerp(18,w-19,x));
     float dr=c.r-bg.x,dg=c.g-bg.y,db=c.b-bg.z;
     float distance=Mathf.Sqrt((dr*dr+dg*dg+db*db)/3);
     // In the bottom strip a neutral, low-texture darkening is a studio
     // contact shadow. Compare its chroma separately from its brightness.
     float low=Mathf.Clamp01((.105f-y/(float)h)/.062f);
     float signed=(dr+dg+db)/3f,chroma=Mathf.Max(dr,Mathf.Max(dg,db))-Mathf.Min(dr,Mathf.Min(dg,db));
     if(low>0&&signed<0&&chroma<12){
      int i=row+x;
      var left=pixels[row+Mathf.Max(0,x-2)];var right=pixels[row+Mathf.Min(w-1,x+2)];
      var below=pixels[Mathf.Max(0,i-w)];var above=pixels[Mathf.Min(pixels.Length-1,i+w)];
      float edge=Mathf.Max(ChannelEdge(left,right),ChannelEdge(below,above));
      float shadow=low*(1-Mathf.SmoothStep(0,1,Mathf.InverseLerp(5,22,edge)));
      distance=Mathf.Max(0,distance-shadow*29);
     }
     if(portraitId=="PCF03"){
      // Authored holdout for the pale-green fabric that matches the studio
      // sweep, and exclusion for the broad bright patch beside the shoes.
      float u=x/(float)w,v=y/(float)h;
      if(v>.695f&&v<.785f&&u>Mathf.Lerp(.410f,.394f,Mathf.InverseLerp(.695f,.785f,v))&&u<.578f)
       distance=Mathf.Max(42,distance);
     }
     difference[row+x]=distance;
    }
   }
   int head=0,tail=0;
   void Push(int at){
    if(clear[at])return;
    int y=at/w,x=at%w;
    float threshold=13+Mathf.Clamp01(1-y/(h*.11f))*10;
    if(x>3&&x<w-4&&y>2&&y<h-3&&difference[at]>threshold)return;
    clear[at]=true;queue[tail++]=at;
   }
   for(int y=0;y<h;y++){Push(y*w);Push(y*w+w-1);}
   for(int x=0;x<w;x++){Push(x);Push((h-1)*w+x);}
   while(head<tail){
    int i=queue[head++],x=i%w;
    if(x>0)Push(i-1);if(x<w-1)Push(i+1);if(i>=w)Push(i-w);if(i<pixels.Length-w)Push(i+w);
   }
   // The space between the legs (or an arm and the body) can be disconnected
   // from the perimeter by a painted floor shadow. Clear only substantial
   // backdrop-colored pockets, not small highlights or decorations.
   var visited=new bool[pixels.Length];
   for(int i=w;i<pixels.Length-w;i++){
    if(clear[i]||visited[i]||difference[i]>12)continue;
    head=0;tail=0;
    int minY=h,maxY=0;
    void PushPocket(int at){
     if(clear[at]||visited[at]||difference[at]>15)return;
     visited[at]=true;queue[tail++]=at;
    }
    PushPocket(i);
    while(head<tail){
     int at=queue[head++],x=at%w,y=at/w;
     minY=Mathf.Min(minY,y);maxY=Mathf.Max(maxY,y);
     if(x>0)PushPocket(at-1);if(x<w-1)PushPocket(at+1);
     if(y>0)PushPocket(at-w);if(y<h-1)PushPocket(at+w);
    }
    if(tail>pixels.Length*.009f&&maxY-minY>h*.11f)
     for(int j=0;j<tail;j++)clear[queue[j]]=true;
   }
   for(int y=0;y<h;y++)for(int x=0;x<w;x++){
    int i=y*w+x;bool exterior=clear[i];
    int neighbours=0;
    if(x>0&&clear[i-1])neighbours++;if(x<w-1&&clear[i+1])neighbours++;
    if(y>0&&clear[i-w])neighbours++;if(y<h-1&&clear[i+w])neighbours++;
    byte alpha=exterior?(byte)0:neighbours==0?(byte)255:
      (byte)Mathf.Clamp((difference[i]-8)*12+35-neighbours*8,0,255);
    // The pale shoes share the grey studio floor's colour. A threshold alone
    // leaves horizontal slabs or removes the shoes. Clip only the floor zone
    // with an authored shoe/ankle silhouette; retain the original image above.
    if(portraitId=="PCF03"&&y/(float)h<.14f){
     float u=x/(float)w,v=y/(float)h;
     float hold=Mathf.Max(ShoeAlpha(u,v,false),ShoeAlpha(u,v,true));
     alpha=(byte)Mathf.RoundToInt(255*hold);
    }
    if(portraitId=="PC2080_F10")
     alpha=(byte)Mathf.RoundToInt(alpha*Mathf.SmoothStep(0,1,Mathf.InverseLerp(.042f,.045f,y/(float)h)));
    if(portraitId=="PCF10")
     alpha=(byte)Mathf.RoundToInt(alpha*(1-PolygonAlpha(new Vector2(x/(float)w,y/(float)h),RainLegGap)));
    pixels[i]=new Color32(255,255,255,alpha);
   }
   var mask=new Texture2D(w,h,TextureFormat.RGBA32,false,true){name=source.name+" display matte",wrapMode=TextureWrapMode.Clamp};
   mask.SetPixels32(pixels);mask.Apply(false,true);return mask;
  }
  static readonly Vector2[] LeftShoe={new Vector2(.389f,.14f),new Vector2(.432f,.14f),new Vector2(.435f,.105f),new Vector2(.440f,.085f),new Vector2(.446f,.069f),new Vector2(.442f,.060f),new Vector2(.424f,.054f),new Vector2(.405f,.056f),new Vector2(.386f,.062f),new Vector2(.381f,.073f),new Vector2(.385f,.091f),new Vector2(.389f,.105f)};
  static readonly Vector2[] RightShoe={new Vector2(.543f,.14f),new Vector2(.583f,.14f),new Vector2(.583f,.108f),new Vector2(.589f,.090f),new Vector2(.594f,.075f),new Vector2(.593f,.063f),new Vector2(.576f,.055f),new Vector2(.555f,.055f),new Vector2(.535f,.063f),new Vector2(.530f,.073f),new Vector2(.533f,.092f),new Vector2(.539f,.108f)};
  static readonly Vector2[] RainLegGap={new Vector2(.482f,.500f),new Vector2(.473f,.452f),new Vector2(.463f,.400f),new Vector2(.453f,.350f),new Vector2(.449f,.300f),new Vector2(.435f,.220f),new Vector2(.422f,.150f),new Vector2(.424f,.045f),new Vector2(.557f,.045f),new Vector2(.552f,.150f),new Vector2(.536f,.220f),new Vector2(.526f,.300f),new Vector2(.514f,.400f),new Vector2(.505f,.450f),new Vector2(.500f,.500f)};
  static float ShoeAlpha(float u,float v,bool right)
  {
   // Normalized source coordinates, bottom-origin. No texture is overwritten.
   if(v>.137f)return u>(right?.543f:.389f)&&u<(right?.583f:.432f)?1:0;
   return PolygonAlpha(new Vector2(u,v),right?RightShoe:LeftShoe);
  }
  static float PolygonAlpha(Vector2 p,Vector2[] points)
  {
   float u=p.x,v=p.y;bool inside=false;float distance=1;
   for(int i=0,j=points.Length-1;i<points.Length;j=i++){
    var a=points[j];var b=points[i];var d=b-a;
    distance=Mathf.Min(distance,Vector2.Distance(p,a+d*Mathf.Clamp01(Vector2.Dot(p-a,d)/d.sqrMagnitude)));
    if((a.y>v)!=(b.y>v)&&u<(b.x-a.x)*(v-a.y)/(b.y-a.y)+a.x)inside=!inside;
   }
   return Mathf.SmoothStep(0,1,Mathf.Clamp01(.5f+(inside?distance:-distance)*768));
  }
  static float ChannelEdge(Color32 a,Color32 b){return (Mathf.Abs(a.r-b.r)+Mathf.Abs(a.g-b.g)+Mathf.Abs(a.b-b.b))/3f;}
  static Vector3 Sample(Color32[] pixels,int row,int x){
   var sum=Vector3.zero;
   for(int i=0;i<9;i++){var c=pixels[row+x+i];sum+=new Vector3(c.r,c.g,c.b);}
   return sum/9;
  }
 }
}
