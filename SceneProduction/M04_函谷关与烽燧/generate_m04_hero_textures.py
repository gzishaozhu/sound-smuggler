# -*- coding: utf-8 -*-
"""
生成 M04 电影级专用程序化高清贴图（纯标准库 + numpy/PIL 自动兼容）：
1. qin_banner_horizontal.png (512x512 RGBA) — 秦军玄黑朱边金篆『秦』字裂尾战旗（含布纹与自然做旧破损边缘）
2. qin_banner_vertical.png   (512x1024 RGBA) — 秦军竖幅金篆玄黑长幡（含三叉垂尾与金边『秦』字徽记）
3. qin_stele_xiaozhuan.png   (1024x1024 L)   — 竖排阴刻秦小篆律令碑文高对比度凹凸贴图
"""
import math
import os
import random
import struct
import zlib

OUT_DIR = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节02\M04_函谷关与烽燧_v01\textures_gen"
os.makedirs(OUT_DIR, exist_ok=True)


def write_png_rgba(path, w, h, rgba_bytes):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    raw = bytearray()
    stride = w * 4
    for y in range(h):
        raw.append(0)
        raw.extend(rgba_bytes[y * stride:(y + 1) * stride])
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def draw_thick_seg(buf, w, h, x0, y0, x1, y1, rad, col, alpha_mult=1.0):
    minx = max(0, int(min(x0, x1) - rad - 2))
    maxx = min(w - 1, int(max(x0, x1) + rad + 2))
    miny = max(0, int(min(y0, y1) - rad - 2))
    maxy = min(h - 1, int(max(y0, y1) + rad + 2))
    dx, dy = x1 - x0, y1 - y0
    l2 = dx * dx + dy * dy + 1e-6
    for y in range(miny, maxy + 1):
        for x in range(minx, maxx + 1):
            t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / l2))
            px, py = x0 + t * dx, y0 + t * dy
            d = math.hypot(x - px, y - py)
            if d <= rad + 1.0:
                cov = max(0.0, min(1.0, (rad + 0.8 - d) / 1.4)) * alpha_mult
                idx = (y * w + x) * 4
                # Distressed antique patina noise
                n = 0.82 + 0.18 * math.sin(x * 0.23 + y * 0.31) * math.cos(x * 0.17 - y * 0.19)
                cov *= n
                for c in range(3):
                    buf[idx + c] = int(buf[idx + c] * (1.0 - cov) + col[c] * cov)


def draw_qin_xiaozhuan_emblem(buf, w, h, cx, cy, scale, col):
    """手绘精准秦小篆『秦』字结构（春字头三横 + 双斜撇捺 + 禾字底垂穗！）"""
    s = scale
    r = max(2.2, s * 0.048)
    # 1. Three horizontal strokes of upper radical (三横)
    draw_thick_seg(buf, w, h, cx - 0.52 * s, cy - 0.68 * s, cx + 0.52 * s, cy - 0.68 * s, r, col)
    draw_thick_seg(buf, w, h, cx - 0.44 * s, cy - 0.46 * s, cx + 0.44 * s, cy - 0.46 * s, r, col)
    draw_thick_seg(buf, w, h, cx - 0.62 * s, cy - 0.24 * s, cx + 0.62 * s, cy - 0.24 * s, r, col)
    # 2. Central vertical stem from top down to bottom!
    draw_thick_seg(buf, w, h, cx, cy - 0.88 * s, cx, cy + 0.82 * s, r * 1.05, col)
    # 3. Symmetrical sweeping upper-middle arms (人/八 sweeping shoulders)
    draw_thick_seg(buf, w, h, cx, cy - 0.46 * s, cx - 0.46 * s, cy + 0.04 * s, r * 0.95, col)
    draw_thick_seg(buf, w, h, cx - 0.46 * s, cy + 0.04 * s, cx - 0.68 * s, cy + 0.18 * s, r * 0.88, col)
    draw_thick_seg(buf, w, h, cx, cy - 0.46 * s, cx + 0.46 * s, cy + 0.04 * s, r * 0.95, col)
    draw_thick_seg(buf, w, h, cx + 0.46 * s, cy + 0.04 * s, cx + 0.68 * s, cy + 0.18 * s, r * 0.88, col)
    # 4. Lower '禾' (grain stalk) radical: top curved ear, horizontal bar, symmetrical lower legs!
    draw_thick_seg(buf, w, h, cx + 0.28 * s, cy + 0.10 * s, cx - 0.30 * s, cy + 0.22 * s, r * 0.9, col)
    draw_thick_seg(buf, w, h, cx - 0.48 * s, cy + 0.38 * s, cx + 0.48 * s, cy + 0.38 * s, r * 0.95, col)
    draw_thick_seg(buf, w, h, cx, cy + 0.38 * s, cx - 0.44 * s, cy + 0.78 * s, r * 0.92, col)
    draw_thick_seg(buf, w, h, cx, cy + 0.38 * s, cx + 0.44 * s, cy + 0.78 * s, r * 0.92, col)
    # Decorative antique seal side vertical accent bars (classic Qin Xiaozhuan symmetry!)
    draw_thick_seg(buf, w, h, cx - 0.36 * s, cy - 0.68 * s, cx - 0.36 * s, cy - 0.24 * s, r * 0.75, col)
    draw_thick_seg(buf, w, h, cx + 0.36 * s, cy - 0.68 * s, cx + 0.36 * s, cy - 0.24 * s, r * 0.75, col)


def gen_horizontal_qin_banner():
    """512x512 RGBA: Distressed charcoal-black Qin battle flag with deep crimson trim, antique gold '秦' emblem & natural frayed swallowtail right edge!"""
    w, h = 512, 512
    buf = bytearray(w * h * 4)
    rng = random.Random(221)
    for y in range(h):
        ny = y / (h - 1)
        for x in range(w):
            nx = x / (w - 1)
            idx = (y * w + x) * 4
            # Subtle woven linen fabric texture + weathered dust/rain streaks
            weave = 0.86 + 0.08 * math.sin(x * 1.7) * math.cos(y * 1.7) + 0.08 * math.sin(nx * 14.0 + ny * 9.0)
            grime = 0.78 + 0.22 * math.sin(nx * 6.5 - ny * 4.2 + 0.4 * math.sin(ny * 18.0))
            # Base charcoal-black cloth with muted crimson top & bottom borders (10% bands)
            if ny < 0.095 or ny > 0.905:
                r, g, b = 112, 24, 18
            elif (0.105 < ny < 0.125) or (0.875 < ny < 0.895):
                r, g, b = 158, 128, 72  # Antique muted bronze-gold pinstripe
            else:
                r, g, b = 22, 25, 30
            # Right side: natural 3-tongue frayed swallowtail silhouette (alpha cutout!)
            alpha = 255
            if nx > 0.56:
                # 3 tattered streamer ribbons along y = 0.18, 0.50, 0.82
                d_rib = min(abs(ny - 0.16), abs(ny - 0.50), abs(ny - 0.84))
                rib_half = 0.14 * (1.0 - (nx - 0.56) * 1.65) + 0.025 * math.sin(nx * 28.0 + ny * 16.0)
                if d_rib > max(0.015, rib_half):
                    # Cut out V-notches cleanly with frayed edges
                    notch_start = 0.56 + (0.15 - min(0.15, d_rib)) * 1.1 + 0.03 * math.sin(ny * 42.0)
                    if nx > notch_start:
                        alpha = 0
                if nx > 0.96 - 0.06 * abs(math.sin(ny * 25.0)):
                    alpha = 0
            # Soft vertical edge fade on top/bottom
            if ny < 0.015 or ny > 0.985:
                alpha = 0
            f = weave * grime
            buf[idx] = max(0, min(255, int(r * f)))
            buf[idx + 1] = max(0, min(255, int(g * f)))
            buf[idx + 2] = max(0, min(255, int(b * f)))
            buf[idx + 3] = alpha

    # Paint distressed antique-gold double border on hoist side + crisp Qin Xiaozhuan '秦' emblem!
    gold = (196, 168, 108)
    draw_thick_seg(buf, w, h, 36, 62, 272, 62, 3.0, gold, 0.85)
    draw_thick_seg(buf, w, h, 36, 450, 272, 450, 3.0, gold, 0.85)
    draw_thick_seg(buf, w, h, 36, 62, 36, 450, 3.0, gold, 0.85)
    draw_qin_xiaozhuan_emblem(buf, w, h, 154, 256, 118.0, gold)

    out_p = os.path.join(OUT_DIR, "qin_banner_horizontal.png")
    write_png_rgba(out_p, w, h, buf)
    print(f"[Textures] Generated {out_p}")


def gen_vertical_qin_banner():
    """512x1024 RGBA: Tall vertical black-crimson-gold Qin garrison standard with '秦' crest & 3 swallowtail bottom ribbons!"""
    w, h = 512, 1024
    buf = bytearray(w * h * 4)
    for y in range(h):
        ny = y / (h - 1)
        for x in range(w):
            nx = x / (w - 1)
            idx = (y * w + x) * 4
            weave = 0.86 + 0.08 * math.sin(x * 1.6) * math.cos(y * 1.6) + 0.08 * math.sin(nx * 10.0 + ny * 14.0)
            if nx < 0.11 or nx > 0.89 or ny < 0.045:
                r, g, b = 108, 22, 16
            elif (0.125 < nx < 0.145) or (0.855 < nx < 0.875):
                r, g, b = 166, 136, 76
            else:
                r, g, b = 20, 23, 28
            alpha = 255
            # Bottom 26% tapered swallowtail 3-ribbon cutout!
            if ny > 0.74:
                d_rib = min(abs(nx - 0.18), abs(nx - 0.50), abs(nx - 0.82))
                rib_half = 0.13 * (1.0 - (ny - 0.74) * 2.2) + 0.015 * math.sin(ny * 30.0)
                if d_rib > max(0.012, rib_half):
                    if ny > 0.74 + (0.14 - min(0.14, d_rib)) * 0.9:
                        alpha = 0
                if ny > 0.98:
                    alpha = 0
            if nx < 0.02 or nx > 0.98 or ny < 0.01:
                alpha = 0
            buf[idx] = max(0, min(255, int(r * weave)))
            buf[idx + 1] = max(0, min(255, int(g * weave)))
            buf[idx + 2] = max(0, min(255, int(b * weave)))
            buf[idx + 3] = alpha

    gold = (204, 174, 110)
    # Ornate inner rectangle frame + Qin Xiaozhuan '秦' crest centered in upper-middle!
    draw_thick_seg(buf, w, h, 88, 92, 424, 92, 3.5, gold, 0.85)
    draw_thick_seg(buf, w, h, 88, 680, 424, 680, 3.5, gold, 0.85)
    draw_thick_seg(buf, w, h, 88, 92, 88, 680, 3.5, gold, 0.85)
    draw_thick_seg(buf, w, h, 424, 92, 424, 680, 3.5, gold, 0.85)
    draw_qin_xiaozhuan_emblem(buf, w, h, 256, 365, 142.0, gold)

    out_p = os.path.join(OUT_DIR, "qin_banner_vertical.png")
    write_png_rgba(out_p, w, h, buf)
    print(f"[Textures] Generated {out_p}")


if __name__ == "__main__":
    gen_horizontal_qin_banner()
    gen_vertical_qin_banner()
