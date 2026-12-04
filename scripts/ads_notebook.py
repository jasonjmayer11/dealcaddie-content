"""Static "For people who…" ads in the notebook style (graph paper, ink doodles, highlighter) with real app screens.

python3 scripts/ads_notebook.py OUTDIR [feed|story]
Writes N-slug-feed.png (1080x1350) or N-slug-story.png (1080x1920).
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.environ.get("AD_SRC", "/tmp/claude-0/ads/src")
HAND = os.path.join(ROOT, "fonts", "PatrickHand-Regular.woff")
IN = "/usr/share/fonts/opentype/inter/"
F_BLACK, F_XB, F_BOLD, F_SEMI, F_MED = IN + "InterDisplay-Black.otf", IN + "InterDisplay-ExtraBold.otf", IN + "Inter-Bold.otf", IN + "Inter-SemiBold.otf", IN + "Inter-Medium.otf"
PAPER = (247, 243, 233); GRID = (214, 221, 228); INK = (30, 30, 34); WOOD = (226, 205, 176); WOOD2 = (214, 190, 158)
FOREST = (26, 92, 53); TURF = (39, 165, 82); GOLD = (201, 168, 76); MARK = (255, 214, 92); RED = (222, 64, 52); CREAM = (250, 247, 240)
K = 2
_fc = {}
def font(p, s):
    if (p, s) not in _fc: _fc[(p, s)] = ImageFont.truetype(p, s)
    return _fc[(p, s)]

# ------------------------------------------------------------------ wobbly ink pen (same look as the notebook videos)
def rr_pts(x0, y0, x1, y1, r):
    pts = []
    for (cx, cy, a0) in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for i in range(7): a = math.radians(a0 + i * 15); pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    out = []
    for i, p in enumerate(pts):
        q = pts[(i + 1) % len(pts)]; out.append(p); L = math.hypot(q[0] - p[0], q[1] - p[1]); n = int(L // 60)
        for j in range(1, n + 1): out.append((p[0] + (q[0] - p[0]) * j / (n + 1), p[1] + (q[1] - p[1]) * j / (n + 1)))
    return out

class Pen:
    def __init__(self, w, h, seed=1):
        self.w, self.h = w, h; self.im = Image.new("RGBA", (w * K, h * K), (0, 0, 0, 0)); self.g = ImageDraw.Draw(self.im); self.rng = np.random.RandomState(seed)
    def _w(self, pts, a): return [(x * K + self.rng.uniform(-a, a) * K, y * K + self.rng.uniform(-a, a) * K) for x, y in pts]
    def shape(self, pts, fill=None, outline=INK, width=6, amp=1.6, closed=True):
        p = self._w(pts, amp)
        if fill is not None: self.g.polygon(p, fill=tuple(fill) + (255,))
        if outline is not None and width:
            q = p + [p[0]] if closed else p; self.g.line(q, fill=outline, width=int(width * K), joint="curve"); r = width * K / 2
            for x, y in (q[0], q[-1]): self.g.ellipse([x - r, y - r, x + r, y + r], fill=outline)
    def rect(self, x0, y0, x1, y1, r=18, **kw): self.shape(rr_pts(x0, y0, x1, y1, r), **kw)
    def line(self, pts, width=6, color=INK, amp=1.2): self.shape(pts, None, color, width, amp, closed=False)
    def text(self, s, x, y, size, color=INK, anchor="mm", path=None): self.g.text((x * K, y * K), s, font=font(path or HAND, int(size * K)), fill=color, anchor=anchor)
    def done(self): return self.im.resize((self.w, self.h), Image.LANCZOS)

def place(base, layer, cx, cy, rot=0):
    if rot: layer = layer.rotate(rot, resample=Image.BICUBIC, expand=True)
    base.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))

def shadow(base, layer, cx, cy, off=(10, 16), blur=18, a=70, rot=0):
    if rot: layer = layer.rotate(rot, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", layer.size, (40, 30, 20, 0)); sh.putalpha(layer.getchannel("A").point(lambda v: v * a // 255))
    pad = blur * 3; can = Image.new("RGBA", (layer.width + pad * 2, layer.height + pad * 2), (0, 0, 0, 0)); can.alpha_composite(sh, (pad, pad))
    can = can.filter(ImageFilter.GaussianBlur(blur)); base.alpha_composite(can, (int(cx - layer.width / 2 - pad + off[0]), int(cy - layer.height / 2 - pad + off[1])))
    base.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))

# ------------------------------------------------------------------ pieces
def background(W, H, desk):
    bg = Image.new("RGBA", (W, H), PAPER + (255,)); g = ImageDraw.Draw(bg)
    for x in range(0, W, 54): g.line([(x, 0), (x, desk)], fill=GRID, width=2)
    for y in range(0, desk, 54): g.line([(0, y), (W, y)], fill=GRID, width=2)
    g.rectangle([0, desk, W, H], fill=WOOD); rng = np.random.RandomState(3)
    for i in range(int((H - desk) / 15)):
        y = desk + 18 + i * 15 + rng.randint(-4, 4); x0 = rng.randint(-200, 300); g.line([(x0, y), (x0 + rng.randint(300, 900), y)], fill=WOOD2, width=rng.randint(3, 7))
    g.line([(0, desk), (W, desk)], fill=INK, width=6)
    return bg

def device(name, tw):
    p = name if os.path.isabs(name) else (os.path.join(ROOT, "assets", "showcase", name + ".png") if os.path.exists(os.path.join(ROOT, "assets", "showcase", name + ".png")) else os.path.join(SRC, name))
    im = Image.open(p).convert("RGBA"); im = im.resize((tw, int(im.height * tw / im.width)), Image.LANCZOS)
    if im.getpixel((2, 2))[3] == 255:                                    # opaque mockup: give it rounded corners
        m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=int(tw * .12), fill=255); im.putalpha(m)
    pad = 12; can = Image.new("RGBA", (tw + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    al = Image.new("L", can.size, 0); al.paste(im.getchannel("A"), (pad, pad)); ring = al.filter(ImageFilter.MaxFilter(11))
    ink = Image.new("RGBA", can.size, INK + (255,)); ink.putalpha(ring); can.alpha_composite(ink); can.alpha_composite(im, (pad, pad))
    return can

def wrap(text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if f.getlength(t.replace("*", "")) <= maxw: cur = t
        else: lines.append(cur); cur = w
    return lines + [cur]

def marked_text(im, text, x, y, f, color, maxw, lh, align="left", mark=MARK):
    """*word* gets a highlighter swipe. Returns the bottom y."""
    g = ImageDraw.Draw(im); sp = f.getlength(" ")
    for line in wrap(text, f, maxw):
        words = line.split(); tw = sum(f.getlength(w.replace("*", "")) for w in words) + sp * (len(words) - 1)
        cx = x if align == "left" else x - tw / 2
        asc, desc = f.getmetrics(); xs = []; run = None
        for w in words:                                          # one swipe per run of marked words
            ww = f.getlength(w.replace("*", ""))
            if w.startswith("*"): run = [run[0] if run else cx, cx + ww]
            elif run: xs.append(run); run = None
            cx += ww + sp
        if run: xs.append(run)
        for a, b in xs: g.rounded_rectangle([a - 8, y + asc * .30, b + 8, y + asc * 1.06], radius=6, fill=mark)
        cx = x if align == "left" else x - tw / 2
        for w in words:
            clean = w.replace("*", ""); g.text((cx, y), clean, font=f, fill=color); cx += f.getlength(clean) + sp
        y += lh
    return y

def for_card(im, text, y, W):
    f = font(F_BOLD, 42); lines = wrap(text, f, W - 200); h = 44 + 54 * len(lines)
    p = Pen(W - 80, h + 16, 7); p.rect(8, 8, W - 88, h + 8, r=22, fill=(255, 255, 255), width=5); place(im, p.done(), W / 2, y + h / 2 + 8)
    g = ImageDraw.Draw(im)
    for i, l in enumerate(lines): g.text((W / 2, y + 30 + 54 * i + 22), l, font=f, fill=INK, anchor="mm")
    return y + h + 16

def burst(text, s=1.0, rot=-12):
    w = h = int(300 * s); p = Pen(w, h, 5); n = 14
    pts = [(w / 2 + math.cos(2 * math.pi * i / (2 * n)) * (130 * s if i % 2 == 0 else 100 * s), h / 2 + math.sin(2 * math.pi * i / (2 * n)) * (130 * s if i % 2 == 0 else 100 * s)) for i in range(2 * n)]
    p.shape(pts, fill=MARK, width=6); ls = text.split("\n")
    for i, l in enumerate(ls): p.text(l, w / 2, h / 2 + (i - (len(ls) - 1) / 2) * 52 * s, 58 * s, RED)
    return p.done().rotate(rot, resample=Image.BICUBIC, expand=True)

def note(text, w=300, h=230, color=(255, 236, 140), fs=48, ink=INK, rot=-4):
    p = Pen(w, h, len(text)); p.shape([(16, 22), (w - 12, 14), (w - 18, h - 16), (20, h - 10)], fill=color, width=5)
    p.rect(w / 2 - 50, 4, w / 2 + 50, 40, r=4, fill=(236, 236, 228), width=3); ls = text.split("\n")
    for i, l in enumerate(ls): p.text(l, w / 2, h / 2 + (i - (len(ls) - 1) / 2) * fs * 1.1 + 8, fs, ink)
    return p.done().rotate(rot, resample=Image.BICUBIC, expand=True)

def stamp(text, w=460, color=RED, rot=10, fs=84):
    h = int(fs * 1.75); p = Pen(w, h, 11); p.rect(10, 10, w - 10, h - 10, r=18, outline=color, width=10); p.rect(26, 26, w - 26, h - 26, r=10, outline=color, width=4)
    p.text(text, w / 2, h / 2 + 2, fs, color); return p.done().rotate(rot, resample=Image.BICUBIC, expand=True)

def answer_card(big, small, w=430, color=FOREST, rot=0, seed=1):
    h = 170; p = Pen(w, h, seed); p.rect(8, 8, w - 8, h - 8, r=22, fill=(255, 255, 255), width=5)
    im = p.done(); g = ImageDraw.Draw(im)
    g.text((34, 30), big, font=font(F_BLACK, 66), fill=color); g.text((36, 112), small, font=font(F_SEMI, 28), fill=(90, 90, 96))
    return im.rotate(rot, resample=Image.BICUBIC, expand=True)

def notif(icon, title, body, w=860):
    h = 170; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.rounded_rectangle([0, 0, w - 1, h - 1], radius=40, fill=(255, 255, 255, 246), outline=(30, 30, 34, 255), width=4)
    g.rounded_rectangle([28, 42, 112, 126], radius=20, fill=(255, 255, 255), outline=(210, 210, 214), width=2); im.alpha_composite(icon.resize((84, 84), Image.LANCZOS), (28, 42))
    g.text((134, 30), "DealCaddie", font=font(F_SEMI, 26), fill=(110, 110, 116)); g.text((w - 34, 30), "now", font=font(F_MED, 26), fill=(130, 130, 136), anchor="ra")
    g.text((134, 66), title, font=font(F_BOLD, 34), fill=INK); g.text((134, 112), body, font=font(F_MED, 32), fill=(60, 60, 66))
    return im

def bubble(text, me, maxw=560, fs=38):
    f = font(F_MED, fs); lines = wrap(text, f, maxw - 64); tw = max(f.getlength(l) for l in lines); w = int(tw + 64); h = int(30 + len(lines) * fs * 1.28 + 26)
    im = Image.new("RGBA", (w + 20, h), (0, 0, 0, 0)); g = ImageDraw.Draw(im); col = (10, 132, 255) if me else (233, 233, 235)
    g.rounded_rectangle([10, 0, w + 10, h - 1], radius=40, fill=col)
    for i, l in enumerate(lines): g.text((42, 26 + i * fs * 1.28), l, font=f, fill=(255, 255, 255) if me else INK)
    return im

def footer(im, W, y):
    icon = Image.open(os.path.join(SRC, "app-icon.png")).convert("RGBA").resize((88, 88), Image.LANCZOS)
    g = ImageDraw.Draw(im); f = font(F_XB, 46); tw = 88 + 18 + f.getlength("DealCaddie"); x = (W - tw) / 2
    g.rounded_rectangle([x - 3, y - 3, x + 91, y + 91], radius=22, fill=INK); g.rounded_rectangle([x, y, x + 88, y + 88], radius=20, fill=(255, 255, 255)); im.alpha_composite(icon, (int(x), int(y)))
    g.text((x + 106, y + 44), "Deal", font=f, fill=FOREST, anchor="lm"); g.text((x + 106 + f.getlength("Deal"), y + 44), "Caddie", font=f, fill=TURF, anchor="lm")

def arrow(im, pts, width=7, color=INK, head=26):
    p = Pen(im.width, im.height, 9); p.line(pts, width=width, color=color, amp=.8)
    (x0, y0), (x1, y1) = pts[-2], pts[-1]; a = math.atan2(y1 - y0, x1 - x0)
    for s in (1, -1): p.line([(x1, y1), (x1 - head * math.cos(a + s * .5), y1 - head * math.sin(a + s * .5))], width=width, color=color, amp=.3)
    im.alpha_composite(p.done())

# ------------------------------------------------------------------ the five ads
ICON = lambda: Image.open(os.path.join(SRC, "app-icon.png")).convert("RGBA")
ADS = [
 ("1-investors-time", "For investors who don't want to spend 10 minutes on every listing.", "Paste any listing. *Know* in *10* *seconds.*"),
 ("2-investors-deals", "For investors who want deals to come to them.", "Set your budget and area. *DealCaddie* *finds* *the* *deals.*"),
 ("3-first-rental", "For anyone buying their first rental.", "Paste a Zillow link. *See* *if* *it* *pays* *you.*"),
 ("4-agents-clients", "For agents with investor clients.", "Paste a listing. *Text* *your* *client* *the* *numbers.*"),
 ("5-agents-10pm", "For agents who don't want to run numbers at 10pm.", "DealCaddie *finds* *your* *clients'* *deals* and runs the numbers."),
]

def visual(i, im, W, top, bot):
    """Draw ad i's visual inside the band [top, bot]."""
    mid = (top + bot) / 2; H_ = bot - top; pw = int(H_ * .92 / 2.1)            # phone width that fits the band
    if i == 0:                                                  # 10-minute spreadsheet vs 10-second verdict
        ph = device("analysis", pw); shadow(im, ph, W * .70, mid, rot=-3)
        sh = sheet_doodle(); shadow(im, sh, W * .25, top + 245, rot=4)
        place(im, stamp("10 MIN", 300, RED, 12, 70), W * .25, top + 260)
        place(im, burst("10\nSEC", .9), W * .9, top + 60)
        shadow(im, answer_card("+$325/mo", "cash flow, in 10 sec", 400, TURF, rot=-2, seed=3), W * .25, bot - 120, blur=10, a=50)
        arrow(im, [(W * .25, top + 470), (W * .27, top + 500), (W * .25, bot - 215)])
    elif i == 1:                                                # deals come to you: explainer left, full cash-flow map right
        ph = device("deals", pw); shadow(im, ph, W * .76, mid, rot=3)
        pill = Pen(540, 92, 4); pill.rect(6, 6, 534, 86, r=42, fill=(255, 255, 255), width=5); pill.text("Downtown Denver · 2+ beds", 270, 46, 38); pl = pill.done()
        shadow(im, pl, W * .3, top + 55, blur=10, a=50)
        cards = [("$750K", "your budget and area"), ("+$200/mo", "your cash flow target"), ("+$ / −$", "cash flow on every pin")]
        gap = (H_ - 150) / 3
        for j, (b_, s_) in enumerate(cards):
            shadow(im, answer_card(b_, s_, 470, TURF if j else FOREST, rot=(-2, 1.5, -1)[j], seed=j + 8), W * .28, top + 150 + gap * j + gap / 2, blur=10, a=50)
        arrow(im, [(W * .52, top + 150 + gap * 2.5), (W * .56, top + 150 + gap * 2.35), (W * .6, top + 150 + gap * 2.05)])
        place(im, burst("DAILY", .8, 10), W * .93, top + 40)
    elif i == 2:                                                # first rental: Zillow link → 3 plain answers
        ph = device("analysis", pw); shadow(im, ph, W * .76, mid, rot=3)
        pill = Pen(540, 92, 4); pill.rect(6, 6, 534, 86, r=42, fill=(255, 255, 255), width=5); pill.text("zillow.com/homedetails/…", 270, 46, 40); pl = pill.done()
        shadow(im, pl, W * .3, top + 55, blur=10, a=50)
        cards = [("$3,630", "what it will rent for"), ("+$325", "your profit each month"), ("$332K", "the most you should offer")]
        gap = (H_ - 150) / 3
        for j, (b_, s_) in enumerate(cards):
            shadow(im, answer_card(b_, s_, 470, TURF if j == 1 else FOREST, rot=(-2, 1.5, -1)[j], seed=j + 5), W * .28, top + 150 + gap * j + gap / 2, blur=10, a=50)
    elif i == 3:                                                # agent texts client the branded report
        ph = device("share.jpg", pw); shadow(im, ph, W * .74, mid, rot=3)
        b1 = bubble("Saw 5795 Biscay on Zillow. Does it cash-flow?", False, 520); shadow(im, b1, W * .3, top + 90, blur=8, a=40)
        b2 = bubble("Ran the numbers: 7.5, a BUY at $440K. Report attached.", True, 520); shadow(im, b2, W * .32, top + 270, blur=8, a=40)
        b3 = bubble("That was fast. Can we see it Saturday?", False, 520); shadow(im, b3, W * .3, top + 445, blur=8, a=40)
        place(im, note("your name on\nevery report", 330, 210, fs=42, rot=-5, color=(190, 226, 250)), W * .22, bot - 120)
    elif i == 4:                                                # agent off the clock, deals found overnight
        ph = device("portal-new.webp", pw); shadow(im, ph, W * .72, mid, rot=-3)
        mn = Image.new("L", (360, 360), 0); d = ImageDraw.Draw(mn); d.ellipse([20, 20, 340, 340], fill=255); d.ellipse([110, -10, 400, 300], fill=0)
        moon = Image.new("RGBA", (360, 360), MARK + (255,)); moon.putalpha(mn); moon = moon.resize((170, 170), Image.LANCZOS)
        place(im, moon, W * .14, top + 90)
        ck = Pen(380, 140, 4); ck.rect(6, 6, 374, 134, r=26, fill=(36, 36, 40), width=5); ck.text("10:02 PM", 190, 72, 70, MARK); shadow(im, ck.done(), W * .3, top + 260, blur=10, a=50, rot=-3)
        place(im, note("Priya's deals,\nfound overnight", 400, 250, fs=46, rot=-5), W * .28, mid + 140)

def sheet_doodle():
    w, h = 400, 430; p = Pen(w, h, 2); p.rect(10, 10, w - 10, h - 10, r=14, fill=(255, 255, 255)); p.rect(10, 10, w - 10, 90, r=14, fill=(196, 232, 200))
    for c in (150, 275): p.line([(c, 90), (c, h - 10)], width=3, color=(150, 160, 170), amp=.6)
    for r in range(1, 6): p.line([(10, 90 + r * 62), (w - 10, 90 + r * 62)], width=3, color=(150, 160, 170), amp=.6)
    for r, row in enumerate([("Rent", "?"), ("Taxes", "?"), ("Ins.", "?"), ("CapEx", "?"), ("CF", "#REF!")]):
        p.text(row[0], 30, 90 + r * 62 + 31, 34, anchor="lm"); p.text(row[1], w - 30, 90 + r * 62 + 31, 34, RED if row[1].startswith("#") else (200, 120, 30), anchor="rm")
    p.text("my spreadsheet", w / 2, 50, 36); return p.done()

def build(i, kind, out):
    slug, for_line, headline = ADS[i]
    W, H = (1080, 1350) if kind == "feed" else (1080, 1920)
    top0 = 40 if kind == "feed" else 260; desk = H - (170 if kind == "feed" else 470)
    im = background(W, H, desk)
    y = for_card(im, for_line, top0, W)
    y = marked_text(im, headline, W / 2, y + 22, font(F_BLACK, 84 if kind == "feed" else 92), FOREST, W - 120, 100 if kind == "feed" else 108, align="center")
    visual(i, im, W, y + 10, desk + (40 if kind == "feed" else 60))
    footer(im, W, desk + (42 if kind == "feed" else 56))
    im.convert("RGB").save(os.path.join(out, f"{slug}-{kind}.png"))

if __name__ == "__main__":
    out, kind = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "feed"
    os.makedirs(out, exist_ok=True)
    for i in range(len(ADS)): build(i, kind, out)
