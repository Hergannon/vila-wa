#!/usr/bin/env python3
"""Gera as camadas de personagem (Wokas) para o WorkAdventure, em estilo chibi/anime.

Formato exigido: PNG 96x128 por camada = 3 colunas (quadros) x 4 linhas (baixo, esquerda, direita, cima),
cada quadro com 32x32. Camadas: body, eyes, hair, clothes, hat, accessory.

Uso: python3 build_wokas.py <pasta_de_saida>
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "wokas")
T = 32
O = (58, 44, 60, 255)                      # contorno
DIRS = ["down", "left", "right", "up"]     # ordem das linhas na folha

def clamp(v): return max(0, min(255, int(v)))
def sh(c, d): return tuple(clamp(x + d) for x in c[:3]) + (255,)
def new(): return Image.new("RGBA", (T, T), (0, 0, 0, 0))
def clear(im, box):
    x0, y0, x1, y1 = box
    for y in range(max(0, y0), min(T, y1 + 1)):
        for x in range(max(0, x0), min(T, x1 + 1)): im.putpixel((x, y), (0, 0, 0, 0))

SWING = {0: (1, -1), 1: (0, 0), 2: (-1, 1)}   # (lado esquerdo, lado direito) por quadro

def sheet(draw):
    """draw(direcao, quadro) -> imagem 32x32, só para down/left/up; 'right' é o espelho de 'left'."""
    s = Image.new("RGBA", (3 * T, 4 * T), (0, 0, 0, 0))
    for row, d in enumerate(DIRS):
        for f in range(3):
            im = ImageOps.mirror(draw("left", f)) if d == "right" else draw(d, f)
            s.paste(im, (f * T, row * T))
    return s

# ------------------------------------------------------------------ corpo
def body(skin):
    skin = skin + (255,); under = (244, 244, 248, 255)
    def draw(d, f):
        im = new(); dr = ImageDraw.Draw(im); a, b = SWING[f]
        if d in ("down", "up"):
            dr.rectangle([12, 25, 14, 29 + a], fill=skin, outline=O); dr.rectangle([17, 25, 19, 29 + b], fill=skin, outline=O)
            dr.rectangle([9, 18 + b, 11, 23 + b], fill=skin, outline=O); dr.rectangle([20, 18 + a, 22, 23 + a], fill=skin, outline=O)
            dr.rectangle([11, 18, 20, 25], fill=under, outline=O)
        else:
            if f == 1: dr.rectangle([14, 25, 17, 29], fill=skin, outline=O)
            else:
                fx, bx = (12, 17) if f == 0 else (17, 12)
                dr.rectangle([bx, 25, bx + 2, 28], fill=sh(skin, -18), outline=O); dr.rectangle([fx, 25, fx + 2, 29], fill=skin, outline=O)
            dr.rectangle([12, 18, 19, 25], fill=under, outline=O)
            ax = 15 + {0: 2, 1: 0, 2: -2}[f]
            dr.rectangle([ax, 18, ax + 2, 23], fill=skin, outline=O)
        dr.ellipse([8, 3, 23, 18], fill=skin, outline=O)
        if d == "down":
            for x in (10, 21): dr.point((x, 14), fill=(255, 170, 170, 255))      # bochechas
            dr.line([(15, 15), (16, 15)], fill=sh(skin, -70))                    # boca
        elif d == "left":
            dr.point((10, 14), fill=(255, 170, 170, 255)); dr.point((10, 15), fill=sh(skin, -70))
        return im
    return sheet(draw)

# ------------------------------------------------------------------ olhos (grandes, com brilho)
def eyes(color):
    c = color + (255,)
    def one(dr, x):
        dr.line([(x, 9), (x + 2, 9)], fill=O)                       # cílio
        dr.rectangle([x, 10, x + 2, 12], fill=c); dr.line([(x, 13), (x + 2, 13)], fill=sh(c, 60))
        dr.rectangle([x + 1, 11, x + 1, 12], fill=sh(c, -70))        # pupila
        dr.point((x, 10), fill=(255, 255, 255, 255))                 # brilho
    def draw(d, f):
        im = new(); dr = ImageDraw.Draw(im)
        if d == "down": one(dr, 10); one(dr, 19)
        elif d == "left": one(dr, 10)
        return im
    return sheet(draw)

# ------------------------------------------------------------------ cabelo
def hair(style, color):
    c = color + (255,); dk = sh(c, -46); lt = sh(c, 52)
    def cap(im, d):
        dr = ImageDraw.Draw(im)
        dr.ellipse([7, 1, 24, 19], fill=c, outline=O)
        if d == "down":
            clear(im, (10, 9, 21, 19)); clear(im, (7, 15, 24, 19))
            for x0 in (10, 13, 16, 19):                                   # franja em pontas
                dr.polygon([(x0, 8), (x0 + 3, 8), (x0 + 1, 11)], fill=c); dr.point((x0 + 1, 11), fill=dk)
            dr.line([(9, 9), (9, 14)], fill=c); dr.line([(22, 9), (22, 14)], fill=c)
        elif d == "left":
            clear(im, (7, 9, 15, 19)); clear(im, (7, 17, 24, 19))
            for x0 in (9, 12): dr.polygon([(x0, 8), (x0 + 3, 8), (x0 + 1, 11)], fill=c)
            dr.rectangle([16, 9, 23, 16], fill=c); dr.line([(24, 9), (24, 15)], fill=O); dr.line([(16, 17), (23, 17)], fill=O)
        else:
            clear(im, (7, 18, 24, 19)); dr.line([(10, 18), (21, 18)], fill=O)
        dr.arc([10, 3, 21, 12], 200, 320, fill=lt); dr.line([(12, 5), (17, 5)], fill=lt)   # brilho
    def draw(d, f):
        im = new(); dr = ImageDraw.Draw(im)
        # partes de trás/laterais primeiro, depois a "touca" por cima
        if style == "longo":
            if d == "down": dr.rectangle([6, 9, 9, 24], fill=c, outline=O); dr.rectangle([22, 9, 25, 24], fill=c, outline=O)
            elif d == "up": dr.rounded_rectangle([7, 8, 24, 26], 3, fill=c, outline=O); dr.line([(12, 14), (12, 24)], fill=dk); dr.line([(19, 14), (19, 24)], fill=dk)
            else: dr.rounded_rectangle([16, 8, 24, 26], 3, fill=c, outline=O); dr.line([(20, 14), (20, 24)], fill=dk)
        elif style == "chiquinhas":
            if d in ("down", "up"):
                for x0 in (2, 24): dr.ellipse([x0, 7, x0 + 5, 21], fill=c, outline=O); dr.line([(x0 + 2, 10), (x0 + 2, 16)], fill=lt)
                for x0 in (6, 24): dr.rectangle([x0, 8, x0 + 1, 10], fill=(240, 80, 110, 255))     # laços
            else: dr.ellipse([22, 7, 28, 22], fill=c, outline=O); dr.line([(25, 10), (25, 17)], fill=lt); dr.rectangle([22, 8, 23, 10], fill=(240, 80, 110, 255))
        elif style == "rabo":
            if d == "down": dr.ellipse([13, -1, 18, 4], fill=c, outline=O)
            elif d == "up": dr.rounded_rectangle([13, 10, 18, 25], 2, fill=c, outline=O); dr.line([(15, 13), (15, 23)], fill=lt)
            else: dr.ellipse([22, 5, 28, 21], fill=c, outline=O); dr.line([(25, 9), (25, 17)], fill=lt)
        elif style == "espetado":
            pts = [(6, 7), (4, 1), (10, 3), (11, -2), (15, 2), (19, -2), (21, 3), (27, 1), (25, 7)] if d != "left" else [(8, 6), (7, 0), (12, 2), (15, -2), (19, 2), (25, 0), (24, 5), (29, 8), (24, 9)]
            dr.polygon(pts, fill=c, outline=O)
        cap(im, d)
        if style == "rabo" and d == "up": dr.rectangle([13, 11, 18, 12], fill=(240, 80, 110, 255))
        return im
    return sheet(draw)

def bald():
    """Careca: sem cabelo, só um brilho discreto no topo da cabeça (funciona com qualquer tom de pele)."""
    shine = (255, 255, 255, 110)
    def draw(d, f):
        im = new(); dr = ImageDraw.Draw(im)
        if d == "left": dr.line([(11, 5), (14, 5)], fill=shine); dr.point((10, 6), fill=shine)
        else: dr.line([(12, 5), (15, 5)], fill=shine); dr.point((11, 6), fill=shine)
        return im
    return sheet(draw)

# ------------------------------------------------------------------ roupas por classe
CLASSES = {
    #  nome        principal        calça/saia       detalhe          bota           túnica longa
    "cavaleiro": ((168, 180, 204), (104, 116, 148), (236, 196, 84), (88, 76, 84), False),
    "mago":      ((122, 84, 190),  (96, 62, 160),   (246, 208, 96), (70, 52, 96), True),
    "arqueiro":  ((92, 160, 96),   (150, 108, 72),  (236, 220, 170), (104, 72, 48), False),
    "clerigo":   ((246, 244, 236), (224, 220, 208), (236, 196, 84), (150, 120, 80), True),
    "ladino":    ((84, 84, 100),   (60, 60, 74),    (220, 70, 80),  (44, 44, 54), False),
    "bardo":     ((214, 84, 96),   (232, 206, 150), (246, 228, 150), (120, 80, 52), False),
}
def clothes(name):
    main, low, trim, boot, robe = [c + (255,) if isinstance(c, tuple) else c for c in CLASSES[name]]
    def draw(d, f):
        im = new(); dr = ImageDraw.Draw(im); a, b = SWING[f]
        if d in ("down", "up"):
            if robe:
                sway = {0: -1, 1: 0, 2: 1}[f]
                dr.polygon([(11, 18), (20, 18), (22 + sway, 29), (9 + sway, 29)], fill=main, outline=O)
                dr.line([(10 + sway, 28), (21 + sway, 28)], fill=trim)
                dr.rectangle([12, 29 + a, 14, 30 + a], fill=boot); dr.rectangle([17, 29 + b, 19, 30 + b], fill=boot)
            else:
                for x0, o in ((12, a), (17, b)):
                    dr.rectangle([x0, 25, x0 + 2, 29 + o], fill=low, outline=O); dr.rectangle([x0, 28 + o, x0 + 2, 29 + o], fill=boot)
                dr.rectangle([11, 18, 20, 25], fill=main, outline=O); dr.line([(12, 24), (19, 24)], fill=trim)
            dr.rectangle([9, 18 + b, 11, 21 + b], fill=main, outline=O); dr.rectangle([20, 18 + a, 22, 21 + a], fill=main, outline=O)
            dr.line([(12, 19), (19, 19)], fill=sh(main, 26))
            if d == "down":
                if name == "cavaleiro":
                    dr.rectangle([8, 17 + b, 11, 19 + b], fill=sh(main, 34), outline=O); dr.rectangle([20, 17 + a, 23, 19 + a], fill=sh(main, 34), outline=O)
                    dr.line([(15, 20), (16, 20)], fill=trim); dr.line([(15, 21), (16, 21)], fill=trim)
                elif name == "mago": dr.rectangle([15, 21, 16, 22], fill=trim); dr.line([(12, 24), (19, 24)], fill=trim)
                elif name == "arqueiro": dr.line([(12, 19), (19, 24)], fill=(104, 72, 48, 255))
                elif name == "clerigo": dr.line([(15, 19), (15, 27)], fill=trim); dr.line([(16, 19), (16, 27)], fill=trim)
                elif name == "ladino": dr.rectangle([12, 18, 19, 19], fill=trim); dr.rectangle([18, 20, 19, 22], fill=trim)
                elif name == "bardo":
                    for y in (20, 22): dr.point((15, y), fill=trim)
                    dr.line([(13, 18), (15, 20)], fill=trim); dr.line([(18, 18), (16, 20)], fill=trim)
            elif name == "ladino": dr.rectangle([12, 18, 19, 19], fill=trim)
        else:
            if robe:
                sway = {0: -1, 1: 0, 2: 1}[f]
                dr.polygon([(12, 18), (19, 18), (21 + sway, 29), (11 + sway, 29)], fill=main, outline=O); dr.line([(12 + sway, 28), (20 + sway, 28)], fill=trim)
                dr.rectangle([13, 29, 16, 30], fill=boot)
            else:
                if f == 1: dr.rectangle([14, 25, 17, 29], fill=low, outline=O); dr.rectangle([13, 28, 17, 29], fill=boot)
                else:
                    fx, bx = (12, 17) if f == 0 else (17, 12)
                    dr.rectangle([bx, 25, bx + 2, 28], fill=sh(low, -20), outline=O); dr.rectangle([bx, 27, bx + 2, 28], fill=boot)
                    dr.rectangle([fx, 25, fx + 2, 29], fill=low, outline=O); dr.rectangle([fx - 1, 28, fx + 2, 29], fill=boot)
                dr.rectangle([12, 18, 19, 25], fill=main, outline=O); dr.line([(13, 24), (18, 24)], fill=trim)
            ax = 15 + {0: 2, 1: 0, 2: -2}[f]
            dr.rectangle([ax, 18, ax + 2, 21], fill=sh(main, 16), outline=O)
            if name == "ladino": dr.rectangle([12, 18, 19, 19], fill=trim)
            if name == "cavaleiro": dr.rectangle([ax - 1, 17, ax + 3, 19], fill=sh(main, 34), outline=O)
        return im
    return sheet(draw)

# ------------------------------------------------------------------ chapéus
def hat(name):
    def draw(d, f):
        im = new(); dr = ImageDraw.Draw(im)
        if name == "elmo":
            st = (176, 188, 212, 255)
            dr.ellipse([7, 0, 24, 18], fill=st, outline=O)
            if d == "down": clear(im, (10, 10, 21, 19)); clear(im, (7, 15, 24, 19)); dr.line([(10, 9), (21, 9)], fill=O); dr.rectangle([15, 9, 16, 13], fill=st, outline=O)
            elif d == "left": clear(im, (7, 10, 14, 19)); clear(im, (7, 16, 24, 19)); dr.line([(8, 9), (14, 9)], fill=O)
            else: clear(im, (7, 16, 24, 19)); dr.line([(9, 15), (22, 15)], fill=O)
            dr.arc([10, 2, 21, 12], 200, 320, fill=(232, 238, 250, 255))
            dr.polygon([(14, 2), (17, 2), (19, -3), (12, -3)] if d != "left" else [(14, 1), (22, -3), (26, 3), (18, 3)], fill=(220, 70, 80, 255), outline=O)
        elif name == "chapeu-mago":
            pu = (122, 84, 190, 255)
            tip = [(8, 8), (23, 8), (20, -3), (24, -6), (14, -2)] if d != "left" else [(8, 8), (23, 8), (22, -2), (28, -4), (15, -3)]
            dr.polygon(tip, fill=pu, outline=O); dr.ellipse([3, 5, 28, 11], fill=pu, outline=O)
            dr.line([(9, 6), (22, 6)], fill=(246, 208, 96, 255)); dr.rectangle([15, 5, 16, 7], fill=(255, 240, 170, 255))
        elif name == "capuz":
            g = (72, 140, 88, 255)
            dr.ellipse([6, 0, 25, 20], fill=g, outline=O)
            if d == "down": dr.ellipse([9, 6, 22, 19], fill=(0, 0, 0, 0), outline=O); clear(im, (10, 7, 21, 18)); clear(im, (11, 19, 20, 20))
            elif d == "left": clear(im, (6, 8, 14, 20)); dr.line([(15, 8), (15, 19)], fill=O)
            dr.arc([9, 2, 22, 12], 200, 320, fill=sh(g, 40))
        elif name == "tiara":
            go = (246, 208, 96, 255)
            if d == "down": dr.rectangle([9, 6, 22, 7], fill=go, outline=O); dr.polygon([(14, 6), (17, 6), (15.5, 2)], fill=go, outline=O); dr.point((15, 5), fill=(96, 200, 236, 255)); dr.point((16, 5), fill=(96, 200, 236, 255))
            elif d == "left": dr.rectangle([8, 6, 22, 7], fill=go, outline=O); dr.polygon([(8, 6), (11, 6), (9, 2)], fill=go, outline=O)
            else: dr.rectangle([9, 6, 22, 7], fill=go, outline=O)
        elif name == "bandana":
            rd = (220, 70, 80, 255)
            dr.rectangle([8, 5, 23, 7], fill=rd, outline=O)
            if d == "up": dr.polygon([(15, 8), (12, 13), (16, 11), (19, 13), (17, 8)], fill=rd, outline=O)
            elif d == "left": dr.polygon([(23, 6), (28, 9), (25, 9), (27, 13), (22, 8)], fill=rd, outline=O)
            else: dr.polygon([(22, 6), (26, 8), (24, 11)], fill=rd, outline=O)
        elif name == "chapeu-bardo":
            gr = (72, 150, 120, 255)
            dr.ellipse([5, -1, 24, 8], fill=gr, outline=O); dr.line([(8, 7), (23, 7)], fill=sh(gr, -40))
            fe = [(22, 3), (29, -3), (27, 4)] if d != "left" else [(20, 2), (28, -3), (27, 5)]
            dr.polygon(fe, fill=(250, 240, 220, 255), outline=O)
        return im
    return sheet(draw)

# ------------------------------------------------------------------ acessórios
def accessory(name):
    def draw(d, f):
        im = new(); dr = ImageDraw.Draw(im); a, b = SWING[f]
        steel = (214, 222, 238, 255); gold = (246, 208, 96, 255); wood = (150, 104, 74, 255)
        if name == "espada":
            if d == "down": dr.rectangle([24, 9 + a, 25, 21 + a], fill=steel, outline=O); dr.rectangle([22, 21 + a, 27, 22 + a], fill=gold, outline=O); dr.rectangle([24, 23 + a, 25, 25 + a], fill=wood)
            elif d == "up": dr.line([(10, 12), (22, 26)], fill=O, width=3); dr.line([(10, 12), (21, 25)], fill=steel); dr.rectangle([20, 24, 23, 27], fill=gold, outline=O)
            else:
                ax = 15 + {0: 2, 1: 0, 2: -2}[f]
                dr.polygon([(ax, 22), (ax - 10, 14), (ax - 9, 13), (ax + 1, 21)], fill=steel, outline=O); dr.rectangle([ax - 1, 21, ax + 2, 23], fill=gold, outline=O)
        elif name == "cajado":
            x = 25 if d != "left" else 9
            y0 = 5 + (a if d != "left" else 0)
            dr.rectangle([x, y0 + 4, x + 1, 29], fill=wood, outline=O); dr.ellipse([x - 2, y0 - 1, x + 3, y0 + 4], fill=(104, 220, 240, 255), outline=O); dr.point((x - 1, y0), fill=(255, 255, 255, 255))
        elif name == "arco":
            if d == "left": dr.arc([18, 8, 30, 28], 270, 90, fill=wood, width=2); dr.line([(24, 8), (24, 28)], fill=(240, 240, 240, 255))
            else:
                dr.arc([0, 9, 12, 29], 90, 270, fill=wood, width=2); dr.line([(6, 9), (6, 29)], fill=(240, 240, 240, 255))
                if d == "up": dr.rectangle([19, 12, 23, 24], fill=wood, outline=O); dr.line([(20, 11), (22, 11)], fill=(240, 240, 240, 255))   # aljava
        elif name == "escudo":
            bl = (72, 110, 190, 255)
            if d == "down": dr.ellipse([3, 17 + b, 12, 27 + b], fill=bl, outline=O); dr.ellipse([6, 20 + b, 9, 24 + b], fill=gold)
            elif d == "up": dr.ellipse([19, 17 + a, 28, 27 + a], fill=bl, outline=O)
            else: dr.ellipse([8, 16, 18, 27], fill=bl, outline=O); dr.ellipse([11, 19, 15, 24], fill=gold)
        elif name == "capa":
            rd = (200, 60, 76, 255); sway = {0: -1, 1: 0, 2: 1}[f]
            if d == "down":
                dr.polygon([(9, 18), (11, 18), (9 + sway, 28), (7 + sway, 28)], fill=rd, outline=O); dr.polygon([(20, 18), (22, 18), (24 + sway, 28), (22 + sway, 28)], fill=rd, outline=O)
                dr.rectangle([14, 17, 17, 18], fill=gold, outline=O)
            elif d == "up": dr.polygon([(10, 17), (21, 17), (24 + sway, 28), (7 + sway, 28)], fill=rd, outline=O); dr.line([(15, 19), (15 + sway, 27)], fill=sh(rd, -40))
            else: dr.polygon([(17, 17), (20, 17), (25 + sway, 28), (19 + sway, 28)], fill=rd, outline=O)
        return im
    return sheet(draw)

# ------------------------------------------------------------------ catálogo
SKINS = {"clara": (255, 224, 196), "pessego": (246, 200, 160), "morena": (206, 150, 108), "escura": (140, 92, 64)}
EYES = {"castanho": (120, 76, 50), "azul": (70, 130, 220), "verde": (64, 168, 104), "violeta": (150, 96, 210), "ambar": (224, 150, 40), "vermelho": (210, 60, 70)}
HAIR_STYLES = ["curto", "longo", "chiquinhas", "rabo", "espetado"]
HAIR_COLORS = {"preto": (52, 48, 64), "castanho": (128, 82, 52), "loiro": (246, 212, 110), "ruivo": (226, 104, 60),
               "azul": (92, 150, 232), "rosa": (246, 150, 190), "prata": (214, 220, 236)}
HATS = ["elmo", "chapeu-mago", "capuz", "tiara", "bandana", "chapeu-bardo"]
ACCESSORIES = ["espada", "cajado", "arco", "escudo", "capa"]

layers = {"body": {}, "eyes": {}, "hair": {}, "clothes": {}, "hat": {}, "accessory": {}}
for n, c in SKINS.items(): layers["body"][f"pele-{n}"] = body(c)
for n, c in EYES.items(): layers["eyes"][f"olhos-{n}"] = eyes(c)
for s in HAIR_STYLES:
    for n, c in HAIR_COLORS.items(): layers["hair"][f"cabelo-{s}-{n}"] = hair(s, c)
layers["hair"]["cabelo-careca"] = bald()
for n in CLASSES: layers["clothes"][f"roupa-{n}"] = clothes(n)
for n in HATS: layers["hat"][n] = hat(n)
for n in ACCESSORIES: layers["accessory"][n] = accessory(n)

total = 0
for layer, items in layers.items():
    (OUT / layer).mkdir(parents=True, exist_ok=True)
    for n, im in items.items():
        assert im.size == (96, 128)
        im.save(OUT / layer / f"{n}.png"); total += 1

# ------------------------------------------------------------------ prévia (não é para subir)
def compose(parts):
    s = Image.new("RGBA", (96, 128), (0, 0, 0, 0))
    for layer, n in parts:
        if n: s.alpha_composite(layers[layer][n])
    return s
EXAMPLES = [
    ("Cavaleiro", [("accessory", "capa"), ("body", "pele-pessego"), ("eyes", "olhos-azul"), ("hair", "cabelo-espetado-loiro"), ("clothes", "roupa-cavaleiro"), ("hat", None), ("accessory", "espada")]),
    ("Maga",      [("body", "pele-clara"), ("eyes", "olhos-violeta"), ("hair", "cabelo-longo-rosa"), ("clothes", "roupa-mago"), ("hat", "chapeu-mago"), ("accessory", "cajado")]),
    ("Arqueira",  [("body", "pele-morena"), ("eyes", "olhos-verde"), ("hair", "cabelo-rabo-castanho"), ("clothes", "roupa-arqueiro"), ("hat", None), ("accessory", "arco")]),
    ("Clériga",   [("body", "pele-clara"), ("eyes", "olhos-ambar"), ("hair", "cabelo-chiquinhas-prata"), ("clothes", "roupa-clerigo"), ("hat", "tiara"), ("accessory", None)]),
    ("Ladino",    [("body", "pele-escura"), ("eyes", "olhos-vermelho"), ("hair", "cabelo-curto-preto"), ("clothes", "roupa-ladino"), ("hat", "bandana"), ("accessory", None)]),
    ("Bardo",     [("body", "pele-pessego"), ("eyes", "olhos-castanho"), ("hair", "cabelo-curto-ruivo"), ("clothes", "roupa-bardo"), ("hat", "chapeu-bardo"), ("accessory", None)]),
    ("Guarda",    [("body", "pele-morena"), ("eyes", "olhos-castanho"), ("hair", "cabelo-curto-castanho"), ("clothes", "roupa-cavaleiro"), ("hat", "elmo"), ("accessory", "escudo")]),
    ("Batedora",  [("body", "pele-clara"), ("eyes", "olhos-azul"), ("hair", "cabelo-longo-azul"), ("clothes", "roupa-arqueiro"), ("hat", "capuz"), ("accessory", None)]),
]
S = 4
prev = Image.new("RGBA", (len(EXAMPLES) * 4 * T // 2 * S + 0, 0 + 2 * T * S + (len(HAIR_STYLES)) * T * S + 24), (132, 204, 104, 255))
pw = max(len(EXAMPLES) * T * S, len(HAIR_COLORS) * T * S)
prev = Image.new("RGBA", (pw, 4 * T * S + len(HAIR_STYLES) * T * S), (132, 204, 104, 255))
for i, (_, parts) in enumerate(EXAMPLES):
    s = compose(parts)
    for row in range(4):                                   # quadro parado (coluna do meio) nas 4 direções
        fr = s.crop((T, row * T, 2 * T, (row + 1) * T)).resize((T * S, T * S), Image.NEAREST)
        prev.alpha_composite(fr, (i * T * S, row * T * S))
for r, st in enumerate(HAIR_STYLES):                       # grade de cabelos: estilo x cor
    for cidx, col in enumerate(HAIR_COLORS):
        s = compose([("body", "pele-clara"), ("eyes", "olhos-azul"), ("hair", f"cabelo-{st}-{col}"), ("clothes", "roupa-bardo")])
        fr = s.crop((T, 0, 2 * T, T)).resize((T * S, T * S), Image.NEAREST)
        prev.alpha_composite(fr, (cidx * T * S, (4 + r) * T * S))
for r, skin in enumerate(SKINS):                             # careca nos 4 tons de pele (última coluna)
    s = compose([("body", f"pele-{skin}"), ("eyes", "olhos-castanho"), ("hair", "cabelo-careca"), ("clothes", "roupa-ladino")])
    fr = s.crop((T, 0, 2 * T, T)).resize((T * S, T * S), Image.NEAREST)
    prev.alpha_composite(fr, (len(HAIR_COLORS) * T * S, (4 + r) * T * S))
prev.convert("RGB").save(OUT / "_previa.png")
# animação de caminhada de um exemplo, para conferir os 3 quadros
walk = compose(EXAMPLES[0][1]).resize((96 * S, 128 * S), Image.NEAREST)
bg = Image.new("RGBA", walk.size, (132, 204, 104, 255)); bg.alpha_composite(walk); bg.convert("RGB").save(OUT / "_previa-caminhada.png")
print(f"ok: {total} camadas em {OUT}/ ({', '.join(f'{k}: {len(v)}' for k, v in layers.items())})")
