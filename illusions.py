"""Draws illusion cards (question + answer), overlays, title cards and thumbnails with Pillow only."""
import math
import random

from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps

W, H = 1280, 720
BG = (255, 255, 255)
INK = (28, 32, 48)
ORANGE = (240, 130, 30)
GREEN = (24, 140, 70)
RED = (215, 40, 40)
GRAY = (150, 150, 160)

_FONTS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
]


def font(size):
    for p in _FONTS:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            pass
    try:
        return ImageFont.load_default(size)
    except TypeError:
        return ImageFont.load_default()


def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def center_text(d, text, y, f, fill, w=W):
    tw = d.textlength(text, font=f)
    d.text(((w - tw) / 2, y), text, font=f, fill=fill)


def dashed_v(d, x, y0, y1, color, width=4, dash=14):
    y = y0
    while y < y1:
        d.line([(x, y), (x, min(y + dash, y1))], fill=color, width=width)
        y += dash * 2


# ------------------------------------------------------------ params
def new_params(kind, rng):
    p = {}
    if kind == "ebbinghaus":
        p["big_left"] = rng.random() < 0.5
    elif kind == "muller_lyer":
        p["arrow_top"] = rng.random() < 0.5
    elif kind == "count_cats":
        p["cats"] = rng.randint(6, 13)
        p["dogs"] = rng.randint(8, 13)
        p["seed"] = rng.randint(1, 10 ** 6)
        p["count"] = p["cats"]
    elif kind == "spot_diff":
        p["px"] = rng.randint(70, 480)
        p["py"] = rng.randint(50, 250)
        h = "left" if p["px"] < 200 else ("right" if p["px"] > 330 else "center")
        v = "top" if p["py"] < 113 else ("bottom" if p["py"] > 190 else "middle")
        p["pos"] = f"{v} {h}" if h != "center" or v != "middle" else "center"
        if h == "center" and v != "middle":
            p["pos"] = v
        if v == "middle" and h != "center":
            p["pos"] = h
    return p


# ------------------------------------------------------------ drawers
def _ebbinghaus(img, d, reveal, p):
    r, cy = 40, 410
    for cx, big in ((360, p["big_left"]), (920, not p["big_left"])):
        n, fr, dist = (6, 55, r + 55 + 16) if big else (8, 14, r + 14 + 20)
        for i in range(n):
            a = 2 * math.pi * i / n
            x, y = cx + dist * math.cos(a), cy + dist * math.sin(a)
            d.ellipse([x - fr, y - fr, x + fr, y + fr], fill=GRAY)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ORANGE)
        if reveal:
            d.ellipse([cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8], outline=GREEN, width=6)
    if reveal:
        center_text(d, "=", cy - 50, font(100), GREEN)


def _fins(d, x, y, direction, style):
    dx = 28 * direction
    tip = x - dx if style == "arrow" else x + dx
    for dy in (-28, 28):
        d.line([(x, y), (tip, y + dy)], fill=INK, width=6)


def _muller(img, d, reveal, p):
    x0, x1 = 430, 850
    for y, style in ((330, "arrow" if p["arrow_top"] else "tail"), (520, "tail" if p["arrow_top"] else "arrow")):
        d.line([(x0, y), (x1, y)], fill=INK, width=6)
        _fins(d, x0, y, -1, style)
        _fins(d, x1, y, 1, style)
    if reveal:
        dashed_v(d, x0, 250, 590, RED)
        dashed_v(d, x1, 250, 590, RED)


def _cafe(img, d, reveal, p):
    tile, rows, y0 = 64, 7, 190
    for r in range(rows):
        off = (r % 2) * 32
        for i in range(-3, W // tile + 3):
            x = i * tile + off
            d.rectangle([x, y0 + r * tile, x + tile, y0 + (r + 1) * tile], fill=(15, 15, 15) if i % 2 == 0 else (255, 255, 255))
    for r in range(rows + 1):
        y = y0 + r * tile
        d.line([(0, y), (W, y)], fill=(135, 135, 135), width=4)
        if reveal and 0 < r < rows:
            d.line([(40, y), (W - 40, y)], fill=RED, width=4)


def _hermann(img, d, reveal, p):
    s, g, cols, rows = 90, 24, 9, 4
    x0 = (W - (cols * s + (cols - 1) * g)) // 2
    y0 = 190
    for c in range(cols):
        for r in range(rows):
            x, y = x0 + c * (s + g), y0 + r * (s + g)
            d.rectangle([x, y, x + s, y + s], fill=(15, 15, 15))
    if reveal:
        for c in range(1, cols):
            for r in range(1, rows):
                cx = x0 + c * (s + g) - g / 2
                cy = y0 + r * (s + g) - g / 2
                d.ellipse([cx - 19, cy - 19, cx + 19, cy + 19], outline=GREEN, width=4)


def _vert_horiz(img, d, reveal, p):
    L, ybase, cx = 340, 560, 640
    d.line([(cx - L // 2, ybase), (cx + L // 2, ybase)], fill=INK, width=14)
    d.line([(cx, ybase), (cx, ybase - L)], fill=INK, width=14)
    if reveal:
        f = font(30)
        xb = cx + 90
        d.line([(xb, ybase - L), (xb, ybase)], fill=RED, width=4)
        for y in (ybase - L, ybase):
            d.line([(xb - 14, y), (xb + 14, y)], fill=RED, width=4)
        yb = ybase + 40
        d.line([(cx - L // 2, yb), (cx + L // 2, yb)], fill=RED, width=4)
        for x in (cx - L // 2, cx + L // 2):
            d.line([(x, yb - 14), (x, yb + 14)], fill=RED, width=4)
        d.text((xb + 24, ybase - L // 2 - 18), "same", font=f, fill=RED)


def _ponzo(img, d, reveal, p):
    d.line([(340, 690), (620, 180)], fill=GRAY, width=7)
    d.line([(940, 690), (660, 180)], fill=GRAY, width=7)
    for y in (300, 520):
        d.line([(560, y), (720, y)], fill=ORANGE, width=16)
    if reveal:
        dashed_v(d, 560, 270, 550, RED)
        dashed_v(d, 720, 270, 550, RED)


def _contrast(img, d, reveal, p):
    gray = (128, 128, 128)
    d.rectangle([120, 200, 620, 620], fill=(25, 25, 25))
    d.rectangle([660, 200, 1160, 620], fill=(235, 235, 235))
    if reveal:
        d.rectangle([295, 385, 985, 435], fill=gray)
    for cx in (370, 910):
        d.rectangle([cx - 75, 335, cx + 75, 485], fill=gray)


def _zollner(img, d, reveal, p):
    ys = [260, 360, 460, 560]
    for idx, y in enumerate(ys):
        if reveal:
            d.line([(200, y), (1080, y)], fill=GREEN, width=10)
            continue
        d.line([(200, y), (1080, y)], fill=INK, width=8)
        sign = 1 if idx % 2 == 0 else -1
        for x in range(214, 1076, 36):
            d.line([(x - 14 * sign, y - 24), (x + 14 * sign, y + 24)], fill=INK, width=4)


def _draw_cat(d, x, y, s=28):
    c = (240, 150, 60)
    for sg in (-1, 1):
        d.polygon([(x + sg * s * 1.0, y - s * 0.2), (x + sg * s * 0.9, y - s * 1.6), (x + sg * s * 0.15, y - s * 0.9)], fill=c)
    d.ellipse([x - s, y - s, x + s, y + s], fill=c)
    for sg in (-1, 1):
        d.ellipse([x + sg * s * 0.4 - 4, y - s * 0.2 - 4, x + sg * s * 0.4 + 4, y - s * 0.2 + 4], fill=INK)
        d.line([(x + sg * s * 0.3, y + s * 0.25), (x + sg * s * 1.3, y + s * 0.1)], fill=INK, width=2)
        d.line([(x + sg * s * 0.3, y + s * 0.35), (x + sg * s * 1.3, y + s * 0.5)], fill=INK, width=2)
    d.polygon([(x - 5, y + 4), (x + 5, y + 4), (x, y + 11)], fill=(200, 80, 90))


def _draw_dog(d, x, y, s=28):
    c = (150, 100, 60)
    for sg in (-1, 1):
        d.ellipse([x + sg * s * 1.0 - s * 0.35, y - s * 0.7, x + sg * s * 1.0 + s * 0.35, y + s * 0.9], fill=(105, 70, 40))
    d.ellipse([x - s, y - s, x + s, y + s], fill=c)
    for sg in (-1, 1):
        d.ellipse([x + sg * s * 0.4 - 4, y - s * 0.25 - 4, x + sg * s * 0.4 + 4, y - s * 0.25 + 4], fill=INK)
    d.ellipse([x - 10, y + 2, x + 10, y + 16], fill=INK)


def _count(img, d, reveal, p):
    rr = random.Random(p["seed"])
    pts = []
    total = p["cats"] + p["dogs"]
    tries = 0
    while len(pts) < total and tries < 20000:
        tries += 1
        x, y = rr.randint(90, 1190), rr.randint(215, 610)
        if all((x - a) ** 2 + (y - b) ** 2 > 84 ** 2 for a, b in pts):
            pts.append((x, y))
    rr.shuffle(pts)
    cats = pts[: p["cats"]]
    for i, (x, y) in enumerate(pts):
        (_draw_cat if i < p["cats"] else _draw_dog)(d, x, y)
    if reveal:
        f = font(26)
        for i, (x, y) in enumerate(cats, 1):
            d.ellipse([x - 44, y - 44, x + 44, y + 44], outline=GREEN, width=5)
            d.text((x + 28, y - 62), str(i), font=f, fill=GREEN)


def _panel(base, size=(600, 338)):
    return ImageOps.fit(Image.open(base).convert("RGB"), size, method=Image.LANCZOS)


def _spot(img, d, reveal, p):
    left = _panel(p["base"])
    right = left.copy()
    px, py, s = p["px"], p["py"], 64
    patch = right.crop((px, py, px + s, py + s))
    inv = ImageOps.invert(patch)
    right.paste(Image.blend(patch, inv, 0.65), (px, py))
    img.paste(left, (30, 215))
    img.paste(right, (650, 215))
    if reveal:
        for ox in (30, 650):
            cx, cy = ox + px + s // 2, 215 + py + s // 2
            d.ellipse([cx - 52, cy - 52, cx + 52, cy + 52], outline=RED, width=6)


DRAWERS = {
    "ebbinghaus": _ebbinghaus, "muller_lyer": _muller, "cafe_wall": _cafe, "hermann": _hermann,
    "vert_horiz": _vert_horiz, "ponzo": _ponzo, "simul_contrast": _contrast, "zollner": _zollner,
    "count_cats": _count, "spot_diff": _spot,
}


def make_card(kind, n, params, card_text, label, reveal, out_path):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    DRAWERS[kind](img, d, reveal, params)
    d.rectangle([0, 0, W, 70], fill=INK)
    d.text((40, 10), f"ILLUSION #{n}", font=font(42), fill=(255, 214, 10))
    center_text(d, card_text, 100, font(44), INK)
    if reveal:
        d.rectangle([0, H - 80, W, H], fill=GREEN)
        center_text(d, label, H - 68, font(52), (255, 255, 255))
    img.save(out_path)


# ------------------------------------------------------------ overlays & thumbnails
def stroke_text(d, xy, text, f, fill, stroke=6):
    d.text(xy, text, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))


def make_overlay(out_path, caption=None, subscribe=False, title=None):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if caption:
        f = font(36)
        tw = int(d.textlength(caption, font=f))
        d.rounded_rectangle([40, H - 100, 40 + tw + 50, H - 40], radius=14, fill=(0, 0, 0, 170))
        d.text((65, H - 92), caption, font=f, fill=(255, 255, 255, 255))
    if subscribe:
        d.rounded_rectangle([W - 330, H - 100, W - 40, H - 40], radius=14, fill=(215, 30, 30, 235))
        d.text((W - 305, H - 92), "SUBSCRIBE", font=font(38), fill=(255, 255, 255, 255))
    if title:
        f = font(68)
        lines = wrap(d, title, f, W - 160)
        y = 110
        for ln in lines:
            tw = d.textlength(ln, font=f)
            stroke_text(d, ((W - tw) / 2, y), ln, f, (255, 214, 10, 255))
            y += 85
    img.save(out_path)


def make_thumbnail(frame_path, text, out_path):
    base = ImageOps.fit(Image.open(frame_path).convert("RGB"), (W, H), method=Image.LANCZOS)
    base = ImageEnhance.Brightness(base).enhance(0.75)
    base = ImageEnhance.Contrast(base).enhance(1.25)
    d = ImageDraw.Draw(base)
    f = font(150)
    lines = wrap(d, text, f, W - 100)
    while len(lines) > 2:
        f = font(f.size - 15)
        lines = wrap(d, text, f, W - 100)
    y = 70
    for ln in lines:
        tw = d.textlength(ln, font=f)
        stroke_text(d, ((W - tw) / 2, y), ln, f, (255, 225, 20), stroke=10)
        y += int(f.size * 1.1)
    f2 = font(60)
    tag = "CATS & DOGS ILLUSIONS"
    tw = d.textlength(tag, font=f2)
    d.rounded_rectangle([(W - tw) / 2 - 24, H - 130, (W + tw) / 2 + 24, H - 40], radius=18, fill=(215, 30, 30))
    d.text(((W - tw) / 2, H - 122), tag, font=f2, fill=(255, 255, 255))
    base.save(out_path, quality=92)
