using UnityEngine;
namespace SoundSmuggler
{
    public static class ZH01VerticalMotion
    {
        public static float Resolve(float velocity,CollisionFlags collision)
        {
            if((collision&CollisionFlags.Above)!=0&&velocity>0)return 0;
            if((collision&CollisionFlags.Below)!=0&&velocity<0)return -2;
            return velocity;
        }
    }
}
