#!/usr/bin/env python3
"""Gera o tileset da vila tecno-medieval (arte própria), o mapa vila.tmj e a prévia vila.png.

Uso: python3 build_map.py <pasta_do_projeto>
Para mudar o layout, edite a seção LAYOUT e rode de novo.
"""
import json, random, sys
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
T = 32
random.seed(7)

# ---------------------------------------------------------------- tileset
def clamp(v): return max(0, min(255, int(v)))
def shade(c, d): return tuple(clamp(x + d) for x in c[:3]) + ((c[3],) if len(c) > 3 else ())

def noise(base, jitter=10, block=2, seed=0):
    r = random.Random(seed)
    im = Image.new("RGBA", (T, T))
    px = im.load()
    for y in range(0, T, block):
        for x in range(0, T, block):
            c = shade(base, r.randint(-jitter, jitter)) + (255,)
            for dy in range(block):
                for dx in range(block):
                    px[x + dx, y + dy] = c
    return im

def blank(): return Image.new("RGBA", (T, T), (0, 0, 0, 0))

GRASS = (96, 158, 72); DIRT = (172, 134, 88); STONE = (128, 126, 130); WOOD = (150, 104, 60)
DARKWOOD = (104, 70, 40); WATER = (72, 132, 204); SAND = (196, 176, 118)

def t_grass(seed, flowers=False, tufts=True):
    im = noise(GRASS, 9, 2, seed); d = ImageDraw.Draw(im); r = random.Random(seed + 99)
    if tufts:
        for _ in range(7):
            x, y = r.randint(1, 29), r.randint(3, 30)
            d.line([(x, y), (x, y - 2)], fill=shade(GRASS, -28)); d.point((x + 1, y - 1), fill=shade(GRASS, 22))
    if flowers:
        for _ in range(4):
            x, y = r.randint(3, 27), r.randint(3, 27); c = r.choice([(240, 220, 90), (235, 235, 240), (220, 110, 130)])
            d.rectangle([x, y, x + 1, y + 1], fill=c)
    return im

def t_dirt(seed):
    im = noise(DIRT, 8, 2, seed); d = ImageDraw.Draw(im); r = random.Random(seed)
    for _ in range(5):
        x, y = r.randint(2, 28), r.randint(2, 28); d.rectangle([x, y, x + 1, y], fill=shade(DIRT, -30))
    return im

def t_cobble(seed):
    im = Image.new("RGBA", (T, T), shade(STONE, -45) + (255,)); d = ImageDraw.Draw(im); r = random.Random(seed)
    for row in range(4):
        off = 0 if row % 2 == 0 else -4
        for col in range(-1, 5):
            x0, y0 = col * 8 + off, row * 8
            c = shade((150, 146, 140), r.randint(-14, 14))
            d.rounded_rectangle([x0 + 1, y0 + 1, x0 + 7, y0 + 7], 2, fill=c)
            d.line([(x0 + 2, y0 + 1), (x0 + 6, y0 + 1)], fill=shade(c, 18))
    return im

def t_wood_floor(seed):
    im = noise(WOOD, 6, 2, seed); d = ImageDraw.Draw(im); r = random.Random(seed)
    for row in range(4):
        y = row * 8
        d.line([(0, y + 7), (31, y + 7)], fill=shade(WOOD, -38))
        d.line([(0, y), (31, y)], fill=shade(WOOD, 12))
        j = (row * 13 + 5) % 32
        d.line([(j, y), (j, y + 7)], fill=shade(WOOD, -38))
        d.point((r.randint(2, 29), y + 3), fill=shade(WOOD, -30))
    return im

def t_stone_floor(seed):
    base = (168, 160, 146); im = noise(base, 6, 2, seed); d = ImageDraw.Draw(im)
    for k in (0, 16):
        d.line([(k, 0), (k, 31)], fill=shade(base, -34)); d.line([(0, k), (31, k)], fill=shade(base, -34))
        d.line([(k + 1, 1), (k + 1, 15 if k == 0 else 31)], fill=shade(base, 14))
    return im

def bricks(d, y0, y1, base, seed):
    r = random.Random(seed); row = 0
    for y in range(y0, y1, 8):
        off = 0 if row % 2 == 0 else -8
        for x in range(off, T, 16):
            c = shade(base, r.randint(-10, 10))
            d.rectangle([x, y, x + 14, min(y + 6, y1 - 1)], fill=c)
            d.line([(x, y), (x + 14, y)], fill=shade(c, 16))
        row += 1

def t_wall_top(seed):
    base = (92, 90, 100); im = Image.new("RGBA", (T, T), shade(base, -30) + (255,)); d = ImageDraw.Draw(im)
    bricks(d, 0, 32, base, seed); return im

def t_wall_face(seed):
    im = Image.new("RGBA", (T, T), (58, 54, 58, 255)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 31, 9], fill=(92, 90, 100)); d.line([(0, 9), (31, 9)], fill=(60, 58, 66))
    d.line([(0, 0), (31, 0)], fill=(112, 110, 120))
    bricks(d, 10, 30, (146, 138, 128), seed)
    d.rectangle([0, 30, 31, 31], fill=(60, 54, 52)); return im

def t_threshold():
    im = t_stone_floor(5); d = ImageDraw.Draw(im); d.rectangle([0, 0, 31, 31], outline=(110, 104, 96)); return im

def t_water(mask, seed):
    """mask: bits N=1, E=2, S=4, W=8 -> lado com margem (vizinho que não é água)."""
    im = noise(WATER, 6, 2, seed); d = ImageDraw.Draw(im); r = random.Random(seed)
    for _ in range(3):
        x, y = r.randint(4, 22), r.randint(6, 26); d.line([(x, y), (x + 5, y)], fill=shade(WATER, 40))
    m = 5
    if mask & 1: d.rectangle([0, 0, 31, m - 1], fill=SAND); d.line([(0, m), (31, m)], fill=shade(WATER, -35))
    if mask & 4: d.rectangle([0, 32 - m, 31, 31], fill=SAND); d.line([(0, 31 - m), (31, 31 - m)], fill=shade(WATER, 30))
    if mask & 8: d.rectangle([0, 0, m - 1, 31], fill=SAND); d.line([(m, 0), (m, 31)], fill=shade(WATER, -35))
    if mask & 2: d.rectangle([32 - m, 0, 31, 31], fill=SAND); d.line([(31 - m, 0), (31 - m, 31)], fill=shade(WATER, -35))
    return im

def blob(d, cx, cy, rx, ry, base, seed):
    r = random.Random(seed)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=shade(base, -30))
    d.ellipse([cx - rx + 1, cy - ry, cx + rx - 1, cy + ry - 2], fill=base)
    for _ in range(14):
        x, y = cx + r.randint(-rx + 3, rx - 3), cy + r.randint(-ry + 2, ry - 4)
        d.rectangle([x, y, x + 1, y + 1], fill=shade(base, r.choice([-18, 20, 28])))

LEAF = (58, 120, 56)
def t_tree_top():
    im = blank(); d = ImageDraw.Draw(im); blob(d, 16, 20, 15, 13, LEAF, 3); return im
def t_tree_trunk():
    im = blank(); d = ImageDraw.Draw(im)
    d.ellipse([6, 24, 26, 31], fill=(40, 70, 40, 110))
    d.rectangle([13, 6, 18, 28], fill=(104, 72, 44)); d.line([(13, 6), (13, 28)], fill=(78, 52, 30)); d.line([(17, 8), (17, 26)], fill=(128, 92, 58))
    blob(d, 16, 2, 15, 8, LEAF, 4); return im
def t_bush():
    im = blank(); d = ImageDraw.Draw(im); d.ellipse([5, 24, 27, 31], fill=(40, 70, 40, 110))
    blob(d, 16, 18, 12, 10, (70, 138, 62), 8); return im

def tabletop(d, box, c=WOOD):
    x0, y0, x1, y1 = box
    d.rectangle([x0, y0 + 3, x1, y1 + 3], fill=shade(c, -60))        # sombra/pés
    d.rectangle(box, fill=c); d.rectangle(box, outline=shade(c, -40))
    for y in range(y0 + 5, y1, 6): d.line([(x0 + 1, y), (x1 - 1, y)], fill=shade(c, -16))
    d.line([(x0 + 1, y0 + 1), (x1 - 1, y0 + 1)], fill=shade(c, 24))

def t_table(part):
    im = blank(); d = ImageDraw.Draw(im)
    box = {"single": [2, 4, 29, 24], "L": [2, 4, 33, 24], "M": [-2, 4, 33, 24], "R": [-2, 4, 29, 24]}[part]
    tabletop(d, box); return im
def t_desk():
    im = t_table("single"); d = ImageDraw.Draw(im)
    d.rectangle([7, 9, 17, 19], fill=(236, 226, 196)); d.line([(9, 12), (15, 12)], fill=(120, 110, 90)); d.line([(9, 15), (14, 15)], fill=(120, 110, 90))
    d.rectangle([22, 9, 24, 15], fill=(240, 236, 220)); d.rectangle([22, 6, 24, 8], fill=(250, 190, 60)); d.point((23, 5), fill=(255, 240, 150))
    return im
def t_stool():
    im = blank(); d = ImageDraw.Draw(im); d.ellipse([9, 13, 23, 27], fill=(60, 40, 24, 120))
    d.ellipse([8, 8, 23, 23], fill=DARKWOOD); d.ellipse([10, 9, 21, 20], fill=(132, 90, 52)); d.arc([10, 9, 21, 20], 200, 320, fill=(160, 114, 70)); return im
def t_barrel():
    im = blank(); d = ImageDraw.Draw(im); d.ellipse([5, 22, 27, 31], fill=(40, 40, 40, 100))
    d.rounded_rectangle([6, 3, 25, 28], 5, fill=(138, 92, 50), outline=(84, 54, 30))
    for x in (11, 16, 21): d.line([(x, 5), (x, 26)], fill=(110, 72, 40))
    for y in (8, 22): d.rectangle([6, y, 25, y + 2], fill=(92, 92, 100))
    d.ellipse([8, 2, 23, 9], fill=(160, 112, 66), outline=(84, 54, 30)); return im
def t_crate():
    im = blank(); d = ImageDraw.Draw(im)
    d.rectangle([4, 6, 27, 29], fill=(160, 118, 70), outline=(92, 62, 34))
    d.line([(4, 6), (27, 29)], fill=(116, 80, 46), width=2); d.line([(27, 6), (4, 29)], fill=(116, 80, 46), width=2)
    d.rectangle([4, 6, 27, 9], fill=(178, 136, 84), outline=(92, 62, 34)); return im
def t_counter():
    im = blank(); d = ImageDraw.Draw(im)
    d.rectangle([0, 6, 31, 31], fill=shade(DARKWOOD, -10)); d.rectangle([0, 2, 31, 16], fill=(168, 120, 70)); d.line([(0, 2), (31, 2)], fill=(196, 150, 96))
    d.line([(0, 16), (31, 16)], fill=(84, 54, 30))
    for x in (8, 24): d.line([(x, 18), (x, 31)], fill=(84, 54, 30))
    return im
def t_counter_mug():
    im = t_counter(); d = ImageDraw.Draw(im)
    d.rectangle([12, 5, 18, 12], fill=(200, 170, 110), outline=(120, 90, 50)); d.rectangle([12, 4, 18, 5], fill=(250, 245, 230)); d.arc([17, 6, 22, 11], 270, 90, fill=(120, 90, 50)); return im
def t_bookshelf():
    im = blank(); d = ImageDraw.Draw(im); r = random.Random(11)
    d.rectangle([1, 1, 30, 31], fill=DARKWOOD, outline=(64, 42, 24))
    for y in (4, 14, 23):
        d.rectangle([3, y, 28, y + 7], fill=(52, 34, 22)); x = 4
        while x < 27:
            w = r.choice([2, 3, 3]); c = r.choice([(170, 60, 50), (60, 100, 160), (70, 130, 80), (200, 170, 80), (130, 80, 140)])
            d.rectangle([x, y + r.choice([0, 1]), x + w - 1, y + 7], fill=c); x += w + 1
    return im
def t_fountain(qx, qy):
    big = Image.new("RGBA", (64, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(big)
    d.ellipse([3, 8, 61, 63], fill=(50, 50, 55, 110))
    d.ellipse([2, 3, 61, 58], fill=(120, 118, 124), outline=(74, 72, 80)); d.ellipse([5, 5, 58, 52], fill=(158, 154, 158))
    d.ellipse([10, 10, 53, 49], fill=shade(WATER, -20)); d.ellipse([12, 11, 51, 46], fill=WATER)
    d.ellipse([25, 21, 38, 34], fill=(140, 138, 144), outline=(74, 72, 80)); d.ellipse([28, 23, 35, 30], fill=shade(WATER, 50))
    for (x, y) in ((17, 20), (43, 24), (22, 38), (40, 39)): d.line([(x, y), (x + 4, y)], fill=shade(WATER, 55))
    return big.crop((qx * 32, qy * 32, qx * 32 + 32, qy * 32 + 32))
def t_rug():
    im = Image.new("RGBA", (T, T), (150, 44, 44, 255)); d = ImageDraw.Draw(im)
    for k in range(0, 32, 8):
        d.polygon([(k + 4, 12), (k + 7, 16), (k + 4, 20), (k + 1, 16)], fill=(206, 164, 72))
    d.line([(0, 3), (31, 3)], fill=(206, 164, 72)); d.line([(0, 28), (31, 28)], fill=(206, 164, 72)); return im
def t_lantern():
    im = blank(); d = ImageDraw.Draw(im); d.ellipse([10, 26, 22, 31], fill=(40, 40, 40, 110))
    d.ellipse([4, 0, 28, 20], fill=(255, 220, 120, 60)); d.rectangle([15, 10, 17, 29], fill=(60, 56, 60))
    d.rectangle([11, 2, 21, 12], fill=(60, 56, 60)); d.rectangle([13, 4, 19, 10], fill=(255, 214, 110)); d.rectangle([15, 6, 17, 9], fill=(255, 248, 200)); return im
def t_dummy():
    im = blank(); d = ImageDraw.Draw(im); d.ellipse([8, 26, 24, 31], fill=(40, 40, 40, 110))
    d.rectangle([15, 12, 17, 30], fill=DARKWOOD); d.rectangle([5, 13, 27, 15], fill=DARKWOOD)
    d.rectangle([10, 10, 22, 22], fill=(206, 184, 120), outline=(140, 116, 66)); d.ellipse([11, 0, 21, 10], fill=(206, 184, 120), outline=(140, 116, 66))
    d.ellipse([13, 13, 19, 19], outline=(180, 50, 50)); d.point((16, 16), fill=(180, 50, 50)); return im
def t_sign():
    im = blank(); d = ImageDraw.Draw(im); d.rectangle([15, 14, 17, 30], fill=DARKWOOD)
    d.rectangle([4, 4, 27, 17], fill=(176, 130, 78), outline=(92, 62, 34))
    for y in (8, 11, 14): d.line([(8, y), (23, y)], fill=(92, 62, 34))
    return im
def t_fence(vertical=False):
    im = blank(); d = ImageDraw.Draw(im)
    if vertical:
        d.rectangle([14, 0, 17, 31], fill=(150, 108, 64)); d.line([(14, 0), (14, 31)], fill=(98, 66, 36))
        for y in (2, 18): d.rectangle([12, y, 19, y + 5], fill=(128, 88, 50), outline=(98, 66, 36))
    else:
        for y in (12, 20): d.rectangle([0, y, 31, y + 2], fill=(150, 108, 64)); d.line([(0, y + 3), (31, y + 3)], fill=(98, 66, 36))
        for x in (3, 19): d.rectangle([x, 6, x + 5, 28], fill=(128, 88, 50), outline=(98, 66, 36))
    return im
def t_fireplace():
    im = blank(); d = ImageDraw.Draw(im); d.rectangle([1, 1, 30, 31], fill=(116, 112, 118), outline=(70, 68, 74))
    bricks(d, 2, 12, (132, 126, 128), 2); d.rectangle([7, 12, 24, 31], fill=(34, 28, 30))
    d.polygon([(10, 31), (13, 20), (16, 26), (19, 17), (22, 31)], fill=(232, 120, 40)); d.polygon([(13, 31), (16, 24), (19, 31)], fill=(255, 220, 90)); return im
def t_hay():
    im = blank(); d = ImageDraw.Draw(im); r = random.Random(5)
    d.rounded_rectangle([3, 8, 28, 29], 3, fill=(214, 184, 96), outline=(150, 122, 54))
    for _ in range(18):
        x, y = r.randint(5, 25), r.randint(10, 27); d.line([(x, y), (x + 2, y)], fill=(170, 140, 66))
    for x in (11, 20): d.line([(x, 8), (x, 29)], fill=(120, 84, 44))
    return im
def t_flowerbed():
    im = t_grass(21, tufts=False); d = ImageDraw.Draw(im); r = random.Random(6)
    for _ in range(12):
        x, y = r.randint(3, 27), r.randint(3, 27); c = r.choice([(232, 80, 90), (245, 215, 80), (240, 240, 245), (190, 120, 220)])
        d.rectangle([x, y, x + 2, y + 2], fill=c); d.point((x + 1, y + 1), fill=(250, 240, 160))
    return im
def t_banner():
    im = blank(); d = ImageDraw.Draw(im); d.rectangle([4, 2, 27, 4], fill=(96, 70, 40))
    d.polygon([(7, 4), (24, 4), (24, 24), (15.5, 29), (7, 24)], fill=(40, 70, 140), outline=(24, 40, 90))
    d.polygon([(15.5, 9), (20, 15), (15.5, 21), (11, 15)], fill=(214, 176, 80)); return im

# ---------------------------------------------------------------- estilo anime
# Paleta sóbria (tecno-medieval), cores chapadas com poucas manchas suaves, contorno escuro
# e acentos em ciano para a tecnologia.
# (As funções abaixo substituem as versões "pixel art" definidas acima.)
GRASS = (104, 146, 100); DIRT = (172, 154, 128); STONE = (128, 134, 150); WOOD = (150, 114, 86)
DARKWOOD = (92, 70, 60); WATER = (70, 146, 172); SAND = (182, 174, 150)
LEAF = (70, 122, 92); SAKURA = (168, 122, 96); OUTL = (44, 42, 56)     # SAKURA = árvore de outono
CYAN = (86, 226, 216); MAGENTA = (196, 112, 226); PANEL = (40, 46, 62)  # acentos de tecnologia

def soft(base, seed, spots=4, d=6):
    im = Image.new("RGBA", (T, T), base + (255,)); dr = ImageDraw.Draw(im); r = random.Random(seed)
    for _ in range(spots):
        x, y, w, h = r.randint(-4, 26), r.randint(-4, 26), r.randint(8, 14), r.randint(5, 9)
        dr.ellipse([x, y, x + w, y + h], fill=shade(base, r.choice([-d, d])))
    return im
def noise(base, jitter=10, block=2, seed=0): return soft(base, seed, 4, max(3, jitter // 3))

def t_grass(seed, flowers=False, tufts=True, petals=False):
    im = soft(GRASS, seed); d = ImageDraw.Draw(im); r = random.Random(seed + 99)
    if tufts:
        for _ in range(4):
            x, y = r.randint(3, 27), r.randint(5, 28)
            d.line([(x, y), (x - 1, y - 2)], fill=shade(GRASS, 20)); d.line([(x, y), (x + 1, y - 2)], fill=shade(GRASS, 20))
    if flowers:
        for _ in range(2):
            x, y = r.randint(4, 25), r.randint(4, 25); c = r.choice([(226, 226, 220), (214, 196, 128), (160, 200, 204)])
            d.rectangle([x, y + 1, x + 2, y + 1], fill=c); d.rectangle([x + 1, y, x + 1, y + 2], fill=c); d.point((x + 1, y + 1), fill=(196, 160, 90))
    if petals:
        for _ in range(7):
            x, y = r.randint(2, 28), r.randint(2, 28); d.rectangle([x, y, x + 1, y], fill=shade(SAKURA, r.choice([0, 20])))
    return im
def t_dirt(seed):
    im = soft(DIRT, seed, 4, 8); d = ImageDraw.Draw(im); r = random.Random(seed)
    for _ in range(3):
        x, y = r.randint(3, 27), r.randint(3, 27); d.ellipse([x, y, x + 2, y + 1], fill=shade(DIRT, 22))
    return im
def t_cobble(seed):
    im = Image.new("RGBA", (T, T), (98, 102, 118, 255)); d = ImageDraw.Draw(im); r = random.Random(seed)
    for row in range(4):
        off = 0 if row % 2 == 0 else -4
        for col in range(-1, 5):
            x0, y0 = col * 8 + off, row * 8
            c = r.choice([(146, 150, 164), (154, 156, 168), (138, 144, 160), (158, 158, 166)])
            d.rounded_rectangle([x0 + 1, y0 + 1, x0 + 7, y0 + 7], 3, fill=c)
            d.line([(x0 + 3, y0 + 2), (x0 + 5, y0 + 2)], fill=(176, 180, 192))
    return im
def t_stone_floor(seed):
    base = (184, 180, 172); im = soft(base, seed, 3, 5); d = ImageDraw.Draw(im)
    for k in (0, 16):
        d.line([(k, 0), (k, 31)], fill=shade(base, -36)); d.line([(0, k), (31, k)], fill=shade(base, -36))
    return im
def t_wall_top(seed):
    roof = (60, 70, 100); im = Image.new("RGBA", (T, T), roof + (255,)); d = ImageDraw.Draw(im)
    for row in range(5):
        y = row * 8 - 2; off = 0 if row % 2 == 0 else -4
        for x in range(off, T, 8):
            d.arc([x, y - 4, x + 8, y + 6], 0, 180, fill=shade(roof, -34))
            d.line([(x + 3, y), (x + 5, y)], fill=shade(roof, 30))
    return im
def t_wall_face(seed):
    plaster = (200, 192, 176); im = Image.new("RGBA", (T, T), plaster + (255,)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 31, 7], fill=(60, 70, 100)); d.line([(0, 0), (31, 0)], fill=(88, 100, 134)); d.line([(0, 8), (31, 8)], fill=OUTL)
    d.rectangle([0, 9, 31, 11], fill=shade(plaster, -26))                      # sombra do beiral
    d.rectangle([0, 9, 2, 31], fill=DARKWOOD); d.rectangle([0, 27, 31, 31], fill=DARKWOOD)
    d.line([(3, 9), (3, 26)], fill=shade(DARKWOOD, -30)); d.line([(0, 26), (31, 26)], fill=shade(DARKWOOD, -30))
    return im
def blob(d, cx, cy, rx, ry, base, seed):
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=base, outline=OUTL)
    d.chord([cx - rx + 1, cy - ry + 1, cx + rx - 1, cy + ry - 1], 20, 160, fill=shade(base, -26))      # sombra embaixo
    d.ellipse([cx - rx + 4, cy - ry + 3, cx - 1, cy - 1], fill=shade(base, 14))                        # brilho
    r = random.Random(seed)
    for _ in range(4):
        x, y = cx + r.randint(-rx + 5, rx - 5), cy + r.randint(-ry + 4, ry - 4); d.rectangle([x, y, x + 1, y], fill=shade(base, 26))
def t_tree_top(c=None):
    im = blank(); d = ImageDraw.Draw(im); blob(d, 16, 20, 15, 12, c or LEAF, 3); return im
def t_tree_trunk(c=None):
    im = blank(); d = ImageDraw.Draw(im)
    d.ellipse([6, 24, 26, 31], fill=(40, 70, 56, 90))
    d.rectangle([13, 6, 18, 28], fill=(112, 84, 70), outline=OUTL); d.line([(16, 8), (16, 26)], fill=(138, 108, 90))
    blob(d, 16, 1, 15, 8, c or LEAF, 4); return im
def t_bush():
    im = blank(); d = ImageDraw.Draw(im); d.ellipse([5, 25, 27, 31], fill=(60, 110, 70, 90))
    blob(d, 16, 18, 12, 9, (88, 140, 100), 8)
    for (x, y) in ((11, 15), (19, 13), (21, 20)): d.rectangle([x, y, x + 1, y + 1], fill=CYAN)
    return im

# ---------------------------------------------------------------- tecnologia (vila de devs)
def glow(d, cx, cy, r, c, a=70): d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c + (a,))
def screen(d, box, seed, accent=None):
    """Monitor escuro com linhas de 'código'."""
    x0, y0, x1, y1 = box; r = random.Random(seed)
    d.rectangle(box, fill=PANEL, outline=OUTL); d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=(18, 30, 40))
    for y in range(y0 + 2, y1 - 1, 2):
        x = x0 + 2 + r.choice([0, 0, 2]); w = r.randint(3, max(3, x1 - x0 - 6))
        d.line([(x, y), (min(x1 - 2, x + w), y)], fill=r.choice([accent or CYAN, CYAN, (130, 220, 150), MAGENTA]))
def t_desk_pc():
    im = t_table("single"); d = ImageDraw.Draw(im)
    screen(d, [7, 3, 24, 14], 3); d.rectangle([14, 15, 17, 16], fill=PANEL)
    d.rectangle([9, 18, 20, 21], fill=(70, 76, 92), outline=OUTL)
    for x in range(10, 20, 2): d.point((x, 19), fill=(150, 156, 170)); d.point((x + 1, 20), fill=(150, 156, 170))
    d.rectangle([23, 18, 26, 21], fill=(200, 196, 188), outline=OUTL); d.point((24, 19), fill=(96, 66, 48))   # caneca de café
    return im
def t_laptop():
    im = blank(); d = ImageDraw.Draw(im)
    screen(d, [9, 6, 22, 14], 9); d.rectangle([8, 15, 23, 19], fill=(96, 102, 118), outline=OUTL); d.line([(11, 17), (20, 17)], fill=(150, 156, 170))
    return im
def t_server():
    im = blank(); d = ImageDraw.Draw(im); r = random.Random(4)
    d.rectangle([2, 0, 29, 31], fill=PANEL, outline=OUTL); d.line([(3, 1), (28, 1)], fill=shade(PANEL, 30))
    for y in range(3, 28, 6):
        d.rectangle([4, y, 27, y + 4], fill=(26, 30, 42), outline=shade(PANEL, 24))
        for x in range(6, 16, 3): d.point((x, y + 2), fill=r.choice([CYAN, (130, 220, 150), (236, 180, 80), (60, 70, 86)]))
        d.line([(19, y + 2), (25, y + 2)], fill=(60, 70, 86))
    return im
def t_wall_screen():
    im = blank(); d = ImageDraw.Draw(im)
    d.rectangle([1, 11, 30, 25], fill=PANEL, outline=OUTL); d.rectangle([2, 12, 29, 24], fill=(18, 30, 40))
    pts = [(4, 21), (9, 18), (13, 20), (18, 15), (23, 17), (27, 13)]
    d.line(pts, fill=CYAN); d.line([(4, 23), (27, 23)], fill=(60, 80, 96))
    for (x, y) in pts[1::2]: d.point((x, y), fill=(230, 255, 250))
    return im
def t_lantern():
    im = blank(); d = ImageDraw.Draw(im); d.ellipse([10, 26, 22, 31], fill=(30, 40, 50, 100))
    glow(d, 16, 8, 11, CYAN, 46); d.rectangle([15, 14, 17, 29], fill=(70, 74, 90), outline=OUTL)
    d.polygon([(16, 1), (21, 8), (16, 15), (11, 8)], fill=CYAN, outline=OUTL); d.line([(14, 7), (16, 4)], fill=(230, 255, 250))
    return im
def t_fountain(qx, qy):
    big = Image.new("RGBA", (64, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(big)
    d.ellipse([3, 8, 61, 63], fill=(30, 40, 50, 100))
    d.ellipse([2, 3, 61, 58], fill=(110, 116, 132), outline=OUTL); d.ellipse([5, 5, 58, 52], fill=(146, 150, 164))
    d.ellipse([10, 10, 53, 49], fill=shade(WATER, -24)); d.ellipse([12, 11, 51, 46], fill=WATER)
    glow(d, 32, 26, 13, CYAN, 80)
    d.polygon([(32, 10), (39, 25), (32, 38), (25, 25)], fill=CYAN, outline=OUTL)            # cristal central
    d.line([(29, 24), (32, 15)], fill=(230, 255, 250)); d.line([(32, 38), (32, 25)], fill=shade(CYAN, -50))
    for (x, y) in ((17, 22), (44, 26), (22, 40), (41, 40)): d.line([(x, y), (x + 4, y)], fill=shade(WATER, 46))
    return big.crop((qx * 32, qy * 32, qx * 32 + 32, qy * 32 + 32))
def t_cobble_circuit(vertical):
    im = t_cobble(7 if vertical else 8); d = ImageDraw.Draw(im)
    box = [14, 0, 17, 31] if vertical else [0, 14, 31, 17]
    d.rectangle(box, fill=(40, 60, 72))
    d.rectangle([15, 0, 16, 31] if vertical else [0, 15, 31, 16], fill=CYAN)
    for k in (6, 22): d.rectangle([14, k, 17, k + 2] if vertical else [k, 14, k + 2, 17], fill=(230, 255, 250))   # nós da trilha
    return im
def t_rug():
    base = (44, 78, 92); im = Image.new("RGBA", (T, T), base + (255,)); d = ImageDraw.Draw(im)
    for k in range(0, 32, 8): d.polygon([(k + 4, 12), (k + 7, 16), (k + 4, 20), (k + 1, 16)], outline=CYAN)
    d.line([(0, 3), (31, 3)], fill=shade(base, 46)); d.line([(0, 28), (31, 28)], fill=shade(base, 46)); return im
def t_counter_coffee():
    im = t_counter(); d = ImageDraw.Draw(im)
    d.rectangle([9, 0, 22, 12], fill=PANEL, outline=OUTL); d.rectangle([12, 6, 19, 11], fill=(18, 22, 30))
    d.point((11, 3), fill=(236, 90, 90)); d.line([(14, 3), (19, 3)], fill=CYAN); d.rectangle([14, 8, 17, 11], fill=(214, 210, 200))
    return im
def t_arcade():
    im = blank(); d = ImageDraw.Draw(im); d.ellipse([4, 26, 28, 31], fill=(30, 40, 50, 100))
    d.rectangle([5, 0, 26, 30], fill=(52, 44, 82), outline=OUTL); d.rectangle([5, 0, 26, 3], fill=MAGENTA, outline=OUTL)
    screen(d, [8, 5, 23, 15], 12, MAGENTA); d.rectangle([7, 17, 24, 21], fill=(70, 62, 104), outline=OUTL)
    d.rectangle([10, 17, 11, 19], fill=(236, 90, 90)); d.point((17, 19), fill=CYAN); d.point((20, 19), fill=(236, 200, 90))
    return im

# nome -> (imagem, colide)
TILES = {}
def add(name, im, collides=False): TILES[name] = (im, collides)

add("blank", blank())
for i in range(3): add(f"grass{i}", t_grass(i))
add("grass_flowers", t_grass(40, flowers=True)); add("grass_petals", t_grass(41, petals=True))
for i in range(2): add(f"dirt{i}", t_dirt(i))
for i in range(2): add(f"cobble{i}", t_cobble(i))
for i in range(2): add(f"wood{i}", t_wood_floor(i))
for i in range(2): add(f"stonefloor{i}", t_stone_floor(i))
add("wall_top", t_wall_top(1), True); add("wall_face", t_wall_face(1), True); add("threshold", t_threshold())
for m in range(16): add(f"water{m}", t_water(m, m), True)
add("tree_top", t_tree_top()); add("tree_trunk", t_tree_trunk(), True)
add("sakura_top", t_tree_top(SAKURA)); add("sakura_trunk", t_tree_trunk(SAKURA), True); add("bush", t_bush(), True)
add("table", t_table("single"), True)
for p in "LMR": add(f"table{p}", t_table(p), True)
add("desk", t_desk(), True); add("stool", t_stool()); add("barrel", t_barrel(), True); add("crate", t_crate(), True)
add("counter", t_counter(), True); add("counter_mug", t_counter_mug(), True); add("bookshelf", t_bookshelf(), True)
for qy in range(2):
    for qx in range(2): add(f"fountain{qx}{qy}", t_fountain(qx, qy), True)
add("rug", t_rug()); add("lantern", t_lantern(), True); add("dummy", t_dummy(), True); add("sign", t_sign(), True)
add("fence_h", t_fence(False), True); add("fence_v", t_fence(True), True); add("fireplace", t_fireplace(), True)
add("hay", t_hay(), True); add("flowerbed", t_flowerbed()); add("banner", t_banner())
add("desk_pc", t_desk_pc(), True); add("laptop", t_laptop()); add("server", t_server(), True); add("wall_screen", t_wall_screen())
add("cobble_cv", t_cobble_circuit(True)); add("cobble_ch", t_cobble_circuit(False))
add("counter_coffee", t_counter_coffee(), True); add("arcade", t_arcade(), True)

NAMES = list(TILES); COLS = 8; ROWS = -(-len(NAMES) // COLS)
GID = {n: i + 1 for i, n in enumerate(NAMES)}   # firstgid = 1
sheet = Image.new("RGBA", (COLS * T, ROWS * T), (0, 0, 0, 0))
for i, n in enumerate(NAMES): sheet.paste(TILES[n][0], ((i % COLS) * T, (i // COLS) * T))
(OUT / "tilesets").mkdir(parents=True, exist_ok=True)
sheet.save(OUT / "tilesets" / "vila_medieval.png")

# ---------------------------------------------------------------- LAYOUT
W, H = 26, 20
LAYERS = ["ground", "ground2", "walls", "furniture", "furniture2", "above"]
L = {n: [[None] * W for _ in range(H)] for n in LAYERS}
reserved = [[False] * W for _ in range(H)]
start = [[False] * W for _ in range(H)]
areas = []
rnd = random.Random(42)

def put(layer, x, y, name):
    if 0 <= x < W and 0 <= y < H: L[layer][y][x] = name; reserved[y][x] = True
def fill(layer, x0, y0, x1, y1, names):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1): put(layer, x, y, rnd.choice(names) if isinstance(names, list) else names)
def area(name, x0, y0, x1, y1, props):
    areas.append({"name": name, "x": x0 * T, "y": y0 * T, "width": (x1 - x0 + 1) * T, "height": (y1 - y0 + 1) * T, "props": props})

# chão base: grama
for y in range(H):
    for x in range(W): L["ground"][y][x] = rnd.choice(["grass0", "grass0", "grass1", "grass2", "grass_flowers"] if rnd.random() < .5 else ["grass0", "grass1", "grass2"])

def building(x0, y0, x1, y1, floor, doors):
    """Paredes no contorno, piso dentro; doors = lista de células do contorno que viram passagem."""
    fill("ground", x0, y0, x1, y1, floor)
    cells = {(x, y) for x in range(x0, x1 + 1) for y in (y0, y1)} | {(x, y) for y in range(y0, y1 + 1) for x in (x0, x1)}
    cells -= set(doors)
    for (x, y) in cells:
        put("walls", x, y, "wall_top" if (x, y + 1) in cells else "wall_face")
    for (x, y) in doors: put("ground", x, y, "threshold")

WOODF = ["wood0", "wood1"]; STONEF = ["stonefloor0", "stonefloor1"]; DIRTS = ["dirt0", "dirt1"]; COB = ["cobble0", "cobble1"]

# praça central com fonte (ponto de entrada)
fill("ground", 9, 9, 16, 12, COB)
for qy in range(2):
    for qx in range(2): put("furniture", 12 + qx, 10 + qy, f"fountain{qx}{qy}")
for (x, y) in ((9, 9), (16, 9)): put("furniture", x, y, "lantern")
for x in range(11, 15): start[12][x] = True
for x in (12, 13):                                   # trilhas de "circuito" saindo da fonte
    for y in (9, 12): put("ground", x, y, "cobble_cv")
for y in (10, 11):
    for x in (9, 10, 11, 14, 15, 16): put("ground", x, y, "cobble_ch")

# caminhos de terra
fill("ground", 12, 8, 13, 8, DIRTS)              # praça -> guilda
fill("ground", 7, 10, 8, 14, DIRTS)              # praça -> salas de reunião
fill("ground", 17, 11, 17, 12, DIRTS)            # praça -> taverna
fill("ground", 12, 13, 13, 14, DIRTS)            # praça -> campo de treino

# GUILDA DOS DEVS (norte): 10 estações de trabalho (conversa por proximidade normal, sem zona silenciosa)
building(6, 1, 19, 7, WOODF, [(12, 7), (13, 7), (6, 4), (19, 4)])   # porta principal + portas laterais para os jardins
for x in (7, 9, 11, 14, 16, 18):
    put("furniture", x, 2, "desk_pc"); put("furniture", x, 3, "stool")
for x in (7, 9, 16, 18):
    put("furniture", x, 5, "desk_pc"); put("furniture", x, 6, "stool")
for x in (12, 13): put("furniture", x, 2, "server")           # racks de servidor no fundo
for x in (9, 10, 15, 16): put("furniture2", x, 1, "wall_screen")
fill("ground2", 12, 4, 13, 6, "rug")

# SALAS DE REUNIÃO (oeste): duas salas de 6 lugares dividindo uma parede (interior: x 2..5, y 9..11 e 13..15)
def meeting(x0, y0, name):
    x1, y1 = x0 + 5, y0 + 4
    building(x0, y0, x1, y1, WOODF, [(x1, y0 + 2)])
    ty = y0 + 2
    put("furniture", x0 + 2, ty, "tableL"); put("furniture", x0 + 3, ty, "tableR")
    for x in (x0 + 2, x0 + 3): put("furniture2", x, ty, "laptop"); put("furniture2", x, y0, "wall_screen")
    for x in (x0 + 2, x0 + 3): put("furniture", x, ty - 1, "stool"); put("furniture", x, ty + 1, "stool")
    put("furniture", x0 + 1, ty, "stool"); put("furniture", x0 + 4, ty, "stool")
    # Sem Jitsi: a sala de reunião nativa do WorkAdventure é criada pelo editor de mapa dentro do
    # próprio WorkAdventure (propriedade "Meeting room" numa área), não por propriedade do Tiled.
meeting(1, 8, "SalaDoConselho")
meeting(1, 12, "SalaDosMapas")

# TAVERNA (leste): convivência
building(18, 8, 24, 16, STONEF, [(18, 11), (18, 12)])
put("furniture", 19, 9, "fireplace")
for x in (22, 23): put("furniture", x, 9, "barrel")
for x in (21, 22): put("furniture", x, 10, "counter_coffee" if x == 21 else "counter_mug")   # x=20 livre: passagem para trás do balcão
put("furniture", 23, 10, "arcade")
for y in (13, 15):
    for x in (20, 22): put("furniture", x, y, "table")
    for x in (19, 21, 23): put("furniture", x, y, "stool")
fill("ground2", 19, 11, 19, 12, "rug")

# CAMPO DE TREINO (sul): cantinho temático do jogo
for x in range(10, 17):
    if x not in (12, 13): put("furniture", x, 14, "fence_h")
    put("furniture", x, 18, "fence_h")
for y in range(15, 18): put("furniture", 10, y, "fence_v"); put("furniture", 16, y, "fence_v")
fill("ground", 11, 15, 15, 17, DIRTS)
for (x, y) in ((11, 15), (15, 15), (13, 17)): put("furniture", x, y, "dummy")
put("furniture", 15, 17, "hay"); put("furniture", 9, 14, "sign")
area("campoDeTreino", 11, 15, 15, 17, {})

# LAGO (sudeste)
pond = {(x, y) for x in range(22, 25) for y in range(17, 19)}   # encostado na borda, sem deixar canto fechado
for (x, y) in pond:
    m = (1 if (x, y - 1) not in pond else 0) | (2 if (x + 1, y) not in pond else 0) | (4 if (x, y + 1) not in pond else 0) | (8 if (x - 1, y) not in pond else 0)
    put("ground", x, y, f"water{m}")

# canteiros em frente à guilda
for x in (8, 9, 10, 15, 16, 17): put("ground2", x, 8, "flowerbed")

# floresta na borda + algumas árvores e arbustos soltos
def tree(x, y, kind="tree"):
    L["furniture"][y][x] = kind + "_trunk"; reserved[y][x] = True
    if y > 0: L["above"][y - 1][x] = kind + "_top"
bk = lambda x, y: "sakura" if (x * 3 + y * 5) % 4 == 0 else "tree"
for x in range(W): tree(x, 0, bk(x, 0)); tree(x, H - 1, bk(x, H - 1))
for y in range(1, H - 1): tree(0, y, bk(0, y)); tree(W - 1, y, bk(W - 1, y))
free = [(x, y) for y in range(2, H - 1) for x in range(1, W - 1)
        if not reserved[y][x] and not reserved[y - 1][x] and L["ground"][y][x].startswith("grass")]
rnd.shuffle(free); placed = []
for (x, y) in free:
    if len(placed) >= 7: break
    if all(abs(x - px) + abs(y - py) > 2 for px, py in placed):
        if rnd.random() < .7: tree(x, y, "sakura")
        else: put("furniture", x, y, "bush")
        placed.append((x, y))

for y in range(1, H - 1):
    for x in range(1, W - 1):
        near = any((L["furniture"][y + dy][x + dx] or "") == "sakura_trunk" for dx in (-1, 0, 1) for dy in (-1, 0, 1))
        if near and L["ground"][y][x].startswith("grass"): L["ground"][y][x] = "grass_petals"

# ---------------------------------------------------------------- validação: tudo alcançável a partir do spawn
solid = [[any(L[n][y][x] and TILES[L[n][y][x]][1] for n in LAYERS) for x in range(W)] for y in range(H)]
sx, sy = next((x, y) for y in range(H) for x in range(W) if start[y][x])
seen = {(sx, sy)}; todo = [(sx, sy)]
while todo:
    x, y = todo.pop()
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        n = (x + dx, y + dy)
        if 0 <= n[0] < W and 0 <= n[1] < H and n not in seen and not solid[n[1]][n[0]]: seen.add(n); todo.append(n)
must = {"guilda": (12, 4), "conselho": (2, 9), "mapas": (2, 13), "taverna": (21, 12), "treino": (13, 16)}
for k, c in must.items(): assert c in seen, f"sem acesso: {k}"
assert all(not solid[y][x] for y in range(H) for x in range(W) if start[y][x]), "spawn bloqueado"
stools = [(x, y) for y in range(H) for x in range(W) if L["furniture"][y][x] == "stool"]
assert all(s in seen for s in stools), "banquinho inalcançável"
isolated = [(x, y) for y in range(H) for x in range(W) if not solid[y][x] and (x, y) not in seen]
assert not isolated, f"cantos andáveis sem saída (alguém pode ficar preso): {isolated}"

# ---------------------------------------------------------------- .tmj
lid = 0
def tl(name, grid):
    global lid; lid += 1
    return {"id": lid, "name": name, "type": "tilelayer", "width": W, "height": H, "x": 0, "y": 0, "opacity": 1, "visible": True,
            "data": [GID[c] if c else 0 for row in grid for c in row]}
def group(name, layers):
    global lid; lid += 1
    return {"id": lid, "name": name, "type": "group", "opacity": 1, "visible": True, "x": 0, "y": 0, "layers": layers}
def prop(k, v):
    return {"name": k, "type": "bool" if isinstance(v, bool) else "float" if isinstance(v, float) else "string", "value": v}

layers = [tl("start", [["blank" if c else None for c in row] for row in start]),
          group("floor", [tl("ground", L["ground"]), tl("ground2", L["ground2"])]),
          group("walls", [tl("walls1", L["walls"])]),
          group("furniture", [tl("furniture1", L["furniture"]), tl("furniture2", L["furniture2"])])]
lid += 1; objs = []
for i, a in enumerate(areas, 1):
    o = {"id": i, "name": a["name"], "type": "area", "rotation": 0, "visible": True,
         "x": a["x"], "y": a["y"], "width": a["width"], "height": a["height"]}
    if a["props"]: o["properties"] = [prop(k, v) for k, v in sorted(a["props"].items())]
    objs.append(o)
layers.append({"id": lid, "name": "floorLayer", "type": "objectgroup", "draworder": "topdown", "opacity": 1, "visible": True, "x": 0, "y": 0, "objects": objs})
layers.append(group("above", [tl("above1", L["above"])]))

tmj = {
    "compressionlevel": -1, "width": W, "height": H, "tilewidth": T, "tileheight": T, "infinite": False,
    "orientation": "orthogonal", "renderorder": "right-down", "type": "map", "version": "1.10", "tiledversion": "1.11.2",
    "nextlayerid": lid + 10, "nextobjectid": len(objs) + 1,
    "properties": [prop("mapCopyright", "Mapa e tileset: arte própria do projeto."),
                   prop("mapDescription", "Vila tecno-medieval compacta: guilda dos devs com 10 estações, duas salas de reunião, taverna e campo de treino."),
                   prop("mapImage", "vila.png"), prop("mapName", "Vila"), prop("script", "src/main.ts")],
    "layers": layers,
    "tilesets": [{"firstgid": 1, "name": "vila_medieval", "image": "tilesets/vila_medieval.png",
                  "imagewidth": COLS * T, "imageheight": ROWS * T, "tilewidth": T, "tileheight": T,
                  "columns": COLS, "tilecount": COLS * ROWS, "margin": 0, "spacing": 0,
                  "properties": [prop("tilesetCopyright", "Arte própria do projeto.")],
                  "tiles": [{"id": i, "properties": [prop("collides", True)]} for i, n in enumerate(NAMES) if TILES[n][1]]}],
}
(OUT / "vila.tmj").write_text(json.dumps(tmj), encoding="utf-8")

# ---------------------------------------------------------------- prévia
img = Image.new("RGBA", (W * T, H * T))
for n in LAYERS:
    for y in range(H):
        for x in range(W):
            if L[n][y][x]: img.alpha_composite(TILES[L[n][y][x]][0], (x * T, y * T))
img.convert("RGB").save(OUT / "vila.png")
print(f"ok: {len(NAMES)} tiles, mapa {W}x{H}, {len(objs)} áreas, {len(stools)} assentos, {sum(map(sum, start))} células de spawn")
