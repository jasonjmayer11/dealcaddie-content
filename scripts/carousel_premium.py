"""Premium carousel style: deep forest green, gold accents, serif headlines, real app screens.
Same content files as the notebook style (carousels/*.json); *marked* words turn gold.
"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import ads_notebook as A

ROOT = A.ROOT
SERIF = os.path.join(ROOT, "fonts", "Fraunces-Bold.woff")
CREAM = (247, 241, 226); GOLD = (217, 182, 92); GOLD_D = (176, 142, 62); MUTE = (200, 214, 204); RED = (240, 120, 104); GREEN = (122, 214, 150)
TOP, BOT = (10, 44, 27), (24, 84, 50)
_bg = {}

def background(W, H):
    if (W, H) in _bg: return _bg[(W, H)].copy()
    y = np.linspace(0, 1, H)[:, None]; base = (np.array(TOP) * (1 - y) + np.array(BOT) * y)[:, None, :].repeat(W, 1)
    yy, xx = np.mgrid[0:H, 0:W]; glow = np.exp(-(((xx - W * .7) / (W * .55)) ** 2 + ((yy - H * .55) / (H * .45)) ** 2))
    img = base + glow[..., None] * np.array([18, 40, 22]) + np.random.RandomState(4).normal(0, 3.2, (H, W, 1))
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA"); g = ImageDraw.Draw(im)
    for x in range(-H, W, 140): g.line([(x, H), (x + H, 0)], fill=(255, 255, 255, 6), width=1)
    _bg[(W, H)] = im; return im.copy()

def gold_text(im, text, x, y, f, maxw, lh, align="left", color=CREAM):
    """*word* renders gold. Returns bottom y."""
    g = ImageDraw.Draw(im); sp = f.getlength(" ")
    for line in A.wrap(text, f, maxw):
        words = line.split(" "); tw = sum(f.getlength(w.replace("*", "")) for w in words) + sp * (len(words) - 1)
        cx = x if align == "left" else x - tw / 2
        for w in words:
            c = w.replace("*", "").replace(" ", " "); g.text((cx, y), c, font=f, fill=GOLD if w.startswith("*") else color)
            cx += f.getlength(w.replace("*", "")) + sp
        y += lh
    return y

def logo_light(h=70):
    lg = Image.open(os.path.join(A.SRC, "dealcaddie-logo.png")).convert("RGBA"); a = np.array(lg).astype(np.int32)
    dark = (a[..., 0] < 70) & (a[..., 1] < 90) & (a[..., 2] < 70) & (a[..., 3] > 0)        # dark-green ink → cream
    a[dark, 0], a[dark, 1], a[dark, 2] = CREAM
    lg = Image.fromarray(a.astype(np.uint8)); return lg.resize((int(lg.width * h / lg.height), h), Image.LANCZOS)

def glow_phone(im, name, cx, cy, h):
    ph = A.device(name, int(h / 2.1)); ph = ph.resize((int(ph.width * h / ph.height), h), Image.LANCZOS)
    sh = Image.new("RGBA", (ph.width + 160, ph.height + 160), (0, 0, 0, 0)); m = Image.new("L", sh.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([80, 100, 80 + ph.width, 100 + ph.height], radius=70, fill=170); sh.putalpha(m.filter(ImageFilter.GaussianBlur(34)))
    im.alpha_composite(sh, (int(cx - sh.width / 2), int(cy - sh.height / 2)))
    im.alpha_composite(ph, (int(cx - ph.width / 2), int(cy - ph.height / 2)))

def stat(im, big, small, x, y, w=440, color=GOLD):
    g = ImageDraw.Draw(im); f = A.font(SERIF, 88)
    while f.getlength(big) > w and f.size > 50: f = A.font(SERIF, f.size - 4)
    g.text((x, y), big, font=f, fill=GREEN if big.startswith("+") else color)
    g.text((x + 2, y + f.size + 14), small.upper(), font=A.font(A.F_SEMI, 25), fill=MUTE)
    g.line([(x, y + f.size + 62), (x + w, y + f.size + 62)], fill=(255, 255, 255, 40), width=2)
    return y + f.size + 90

def pill(im, text, x, y, fill=GOLD, ink=(18, 40, 26), fs=34, center=True):
    g = ImageDraw.Draw(im); f = A.font(A.F_BOLD, fs); w = f.getlength(text) + 64; h = fs + 34
    x0 = x - w / 2 if center else x
    g.rounded_rectangle([x0, y, x0 + w, y + h], radius=h / 2, fill=fill); g.text((x0 + w / 2, y + h / 2), text, font=f, fill=ink, anchor="mm")
    return y + h

def outline_pill(im, text, x, y, color, fs=30):
    g = ImageDraw.Draw(im); f = A.font(A.F_BOLD, fs); w = f.getlength(text) + 50; h = fs + 26
    g.rounded_rectangle([x, y, x + w, y + h], radius=h / 2, outline=color, width=3); g.text((x + w / 2, y + h / 2), text, font=f, fill=color, anchor="mm")

def slide(S, M, i, n, kind):
    W, H = (1080, 1350) if kind == "feed" else (1080, 1920)
    top = 70 if kind == "feed" else 280; bot = H - (130 if kind == "feed" else 470)
    im = background(W, H); g = ImageDraw.Draw(im); t = S.get("type", "tip")
    g.text((80, top), "DEALCADDIE  ·  " + M.get("series", "").upper(), font=A.font(A.F_SEMI, 25), fill=GOLD)
    g.text((W - 80, top), f"{i:02d} / {n:02d}", font=A.font(A.F_SEMI, 25), fill=GOLD, anchor="ra")
    g.line([(80, top + 50), (W - 80, top + 50)], fill=(217, 182, 92, 90), width=2)
    y0 = top + 100
    if t == "cover":
        if S.get("phone"): glow_phone(im, S["phone"], W * .76, (y0 + bot) / 2 + 20, int((bot - y0) * .92))
        fs = 92; cw = W * .46
        while fs > 56 and (any(A.font(SERIF, fs).getlength(w.replace("*", "")) > cw for w in S["title"].split()) or len(A.wrap(S["title"], A.font(SERIF, fs), cw)) > 6): fs -= 4
        y = gold_text(im, S["title"], 80, y0 + 30, A.font(SERIF, fs), cw, int(fs * 1.13))
        y = gold_text(im, S["sub"], 80, y + 24, A.font(A.F_MED, 36), W * .46, 48, color=MUTE)
        pill(im, "Swipe  →", 80 + 120, bot - 90, fs=34)
    elif t == "tip":
        g.text((70, y0 - 20), f"{S['n']:02d}", font=A.font(SERIF, 220), fill=(217, 182, 92, 70))
        y = gold_text(im, S["title"], 80, y0 + 200, A.font(SERIF, 86), W - 160, 98)
        y = gold_text(im, S["body"], 80, y + 18, A.font(A.F_MED, 42), W - 170, 58, color=MUTE) + 40
        g.rounded_rectangle([80, y, W - 80, y + 60 + 56 * len(S["formula"])], radius=22, outline=GOLD_D, width=2)
        for k, l in enumerate(S["formula"]): g.text((W / 2, y + 58 + 56 * k), l, font=A.font(A.F_MED, 40), fill=CREAM, anchor="mm")
        y += 100 + 56 * len(S["formula"])
        if S.get("example"):
            yy = stat(im, S["example"][0], S["example"][1], 80, y, 560)
            if S.get("verdict"): outline_pill(im, S["verdict"][0], 680, y + 30, RED if S["verdict"][1] == "red" else GREEN)
            g.text((80, yy - 10), "Example from a real DealCaddie analysis", font=A.font(A.F_MED, 24), fill=(160, 184, 168))
    elif t == "screen":
        y = gold_text(im, S["title"], 80, y0, A.font(SERIF, 78), W - 160, 90)
        if S.get("body"): y = gold_text(im, S["body"], 80, y + 12, A.font(A.F_MED, 38), W - 170, 52, color=MUTE)
        y += 40; glow_phone(im, S["phone"], W * .74, (y + bot) / 2 + 10, int((bot - y) * .96))
        pts = S.get("points", []); gap = (bot - y) / max(1, len(pts))
        for j, (big, small) in enumerate(pts): stat(im, big, small, 80, y + gap * j + gap / 2 - 70, 430)
    elif t == "chat":
        y = gold_text(im, S["title"], 80, y0, A.font(SERIF, 78), W - 160, 90) + 50
        for side, text in S["bubbles"]:
            b_ = A.bubble(text, side == "me", 760, 44); x = W - 80 - b_.width if side == "me" else 80
            im.alpha_composite(b_, (int(x), int(y))); y += b_.height + 30
    elif t == "cta":
        y = gold_text(im, S["title"], W / 2, y0, A.font(SERIF, 90), W - 160, 102, align="center")
        y = gold_text(im, S["sub"], W / 2, y + 10, A.font(A.F_MED, 40), W - 180, 54, align="center", color=MUTE) + 30
        bh = 80; yb = bot - bh - 10
        glow_phone(im, S["phone"], W * .68, (y + yb) / 2 - 10, int((yb - 30 - y) * .97))
        pill(im, S["offer"].replace("\n", " "), W * .27, (y + yb) / 2 - 40, fs=34)
        import carousel as C
        b1, b2 = C.badges(bh); x = (W - b1.width - b2.width - 24) / 2
        im.alpha_composite(b1, (int(x), int(yb))); im.alpha_composite(b2, (int(x + b1.width + 24), int(yb)))
    lg = logo_light(64); im.alpha_composite(lg, (int((W - lg.width) / 2), int(H - (100 if kind == "feed" else 430))))
    return im.convert("RGB")
