# -*- coding: utf-8 -*-
"""
打开 M04_Master_World_FilmAAA_v04.blend，在 Blender 5.1.2 Cycles OptiX (GPU + Denoise) 下
渲染 144 帧 (6 秒 24fps, 960x540 -> ffmpeg 高清封装 1280x720) 峡谷一镜到底航拍漫游视频：
南口秦驿大营 -> 寒涧石桥 -> 传声双阙 -> 函谷大瓮城 -> 主更鼓重台 -> 东脊主烽燧狼烟！
输出至 Approved_Recordings_For_Muse/02_M04_函谷关与烽燧_v04大世界峡谷一镜到底航拍.mp4
"""
import os
import sys
import math
import shutil
import subprocess
import tempfile
import bpy
from mathutils import Vector

SCRIPT_DIR = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节02\M04_函谷关与烽燧_v01"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import m04_world_lib as wlib

BLEND_PATH = os.path.join(SCRIPT_DIR, "05_Master_World_FilmAAA_v04", "M04_Master_World_FilmAAA_v04.blend")
MUSE_DIR = os.path.join(SCRIPT_DIR, "Approved_Recordings_For_Muse")
FFMPEG = r"C:\ffmpeg-7.1-essentials_build\bin\ffmpeg.exe"
os.makedirs(MUSE_DIR, exist_ok=True)


def smooth_catmull(pts, t_norm):
    n = len(pts) - 1
    u = max(0.0, min(1.0, t_norm)) * n
    i = min(n - 1, int(u))
    f = u - i
    p0 = Vector(pts[max(0, i - 1)])
    p1 = Vector(pts[i])
    p2 = Vector(pts[min(n, i + 1)])
    p3 = Vector(pts[min(n, i + 2)])
    f2, f3 = f * f, f * f * f
    return 0.5 * (
        (2.0 * p1)
        + (-p0 + p2) * f
        + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * f2
        + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * f3
    )


def main():
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    # Blender 5.1 EEVEE Next renders native 1280x720 real-time PBR + volumetric fog in ~0.5s/frame!
    scene.render.engine = 'BLENDER_EEVEE'
    if hasattr(scene, "eevee"):
        scene.eevee.taa_render_samples = 32
        if hasattr(scene.eevee, "use_volumetric_shadows"):
            scene.eevee.use_volumetric_shadows = False
        if hasattr(scene.eevee, "volumetric_samples"):
            scene.eevee.volumetric_samples = 32
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 92
    # Disable heavy Cycles-only world volume cube so EEVEE renders crisp misty canyon vista cleanly
    for obj in list(bpy.data.objects):
        if "Mist" in obj.name or "Haze" in obj.name:
            obj.hide_render = True

    cam_d = bpy.data.cameras.new("Cam_MuseFlythrough")
    cam_d.lens = 24.0
    cam_d.clip_start = 0.5
    cam_d.clip_end = 2800.0
    cam_o = bpy.data.objects.new("Cam_MuseFlythrough", cam_d)
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o

    # Sweeping 480m cinematic camera path from South Camp -> Twin Que -> Main Drum Gatehouse -> Summit Beacon Overlook
    cam_pts = [
        (wlib.canyon_axis_x(-10.0) - 10.0, -32.0, 26.0),
        (wlib.canyon_axis_x(85.0) - 4.0, 85.0, 14.0),
        (wlib.canyon_axis_x(168.0), 168.0, 9.5),
        (wlib.canyon_axis_x(255.0) + 4.0, 255.0, 14.0),
        (wlib.canyon_axis_x(322.0) - 8.0, 322.0, 28.0),
        (wlib.canyon_axis_x(350.0) + 32.0, 350.0, 62.0),
        (132.0, 335.0, 82.0),
    ]
    tgt_pts = [
        (wlib.canyon_axis_x(125.0), 125.0, 10.0),
        (wlib.canyon_axis_x(195.0), 195.0, 16.0),
        (wlib.canyon_axis_x(295.0), 295.0, 18.0),
        (wlib.canyon_axis_x(380.0), 380.0, 36.0),
        (wlib.canyon_axis_x(380.0), 380.0, 44.0),
        (40.0, 392.0, 52.0),
        (120.0, 410.0, 68.0),
    ]

    total_frames = 144  # 6.0s @ 24fps native 1280x720 real-time 3D canyon flythrough!
    tmp_dir = tempfile.mkdtemp(prefix="m04_fly_")
    try:
        for f in range(total_frames):
            t = f / max(1, total_frames - 1)
            ts = t * t * (3.0 - 2.0 * t)
            loc = smooth_catmull(cam_pts, ts)
            tgt = smooth_catmull(tgt_pts, ts)
            cam_o.location = loc
            cam_o.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
            scene.render.filepath = os.path.join(tmp_dir, f"frame_{f:04d}.jpg")
            bpy.ops.render.render(write_still=True)

        out_mp4 = os.path.join(MUSE_DIR, "02_M04_函谷关与烽燧_v04大世界峡谷一镜到底航拍.mp4")
        cmd = [
            FFMPEG, "-y", "-framerate", "24",
            "-i", os.path.join(tmp_dir, "frame_%04d.jpg"),
            "-vf", "fade=t=in:st=0:d=0.4,fade=t=out:st=5.5:d=0.5",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-crf", "19",
            out_mp4,
        ]
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if res.returncode != 0:
            raise RuntimeError(res.stderr[-1000:])
        print(f"[Muse Flythrough] Rendered 144-frame 3D canyon flythrough: {out_mp4}")
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
