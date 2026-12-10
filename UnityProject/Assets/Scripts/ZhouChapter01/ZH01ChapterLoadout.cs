using System;
using UnityEngine;

namespace SoundSmuggler
{
    public static class ZH01ChapterLoadout
    {
        static bool Supported(string id) { return id == "pulse" || id == "decoy"; }
        public static bool TryResolve(string requestedJson,out string effectiveJson,out ArchiveResolvedStats stats,out bool trial,out string error)
        {
            effectiveJson=null;stats=default(ArchiveResolvedStats);trial=false;error="";
            try
            {
                var requested=JsonUtility.FromJson<ArchiveLoadoutSnapshot>(requestedJson);
                ArchiveResolvedStats validated;
                if(!ArchiveLoadoutResolver.TryBuild(requested,out validated,out error))return false;
                // Parse a separate copy: the requested snapshot and shared ledger stay untouched.
                var effective=JsonUtility.FromJson<ArchiveLoadoutSnapshot>(JsonUtility.ToJson(requested));
                trial=!Supported(effective.activeOne)||!Supported(effective.activeTwo);
                if(!Supported(effective.activeOne))effective.activeOne=effective.activeTwo=="decoy"?"pulse":"decoy";
                if(!Supported(effective.activeTwo))effective.activeTwo=effective.activeOne=="pulse"?"decoy":"pulse";
                if(!ArchiveLoadoutResolver.TryBuild(effective,out stats,out error))return false;
                effectiveJson=JsonUtility.ToJson(effective);return true;
            }
            catch(Exception e){error="出发配装快照无法读取："+e.Message;return false;}
        }
    }
}
