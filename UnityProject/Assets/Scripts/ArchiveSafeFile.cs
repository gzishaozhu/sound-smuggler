using System;
using System.IO;
namespace SoundSmuggler {
 public static class ArchiveSafeFile {
  // Recovery must never replace the last good backup with the damaged primary.
  public static void Write(string path,string text,bool recovered=false){
   Directory.CreateDirectory(Path.GetDirectoryName(path));
   string temp=path+".tmp";File.WriteAllText(temp,text);
   if(File.Exists(path)){
    if(recovered){File.Copy(path,path+".damaged-"+Guid.NewGuid().ToString("N"));File.Replace(temp,path,null);}
    else File.Replace(temp,path,path+".bak");
   }else{File.Move(temp,path);if(!File.Exists(path+".bak"))File.Copy(path,path+".bak");}
  }
 }
}
