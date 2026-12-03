"""Hand-drawn notebook style for explainer videos (style: "sketch").

Graph-paper page on a desk, wobbly ink outlines that gently "boil", chapter tabs up top, a caption card with
marker-highlighted key words, and doodle objects (listing, spreadsheet, chat window, clock, checklist, phone with
real app screens) that pop in on the spoken word. Everything is drawn in code; real product screens come from
assets/showcase.
"""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

PAPER = (247, 243, 233); GRID = (212, 220, 228); INKC = (30, 30, 34); WOOD = (226, 205, 176); WOOD2 = (214, 190, 158)
MARK = (255, 214, 92); REDC = (222, 64, 52); GREENC = (34, 150, 74); BLUEC = (178, 214, 240); CREAM = (255, 252, 244)
GOLDC = (201, 168, 76); FOREST = (12, 74, 42)
DESK = 1450
YOFF = -50
STAGE_TOP = 565                                            # nothing may tuck under the caption card                                                 # stage lifted 50px so nothing important sits in the platform caption area
K = 2                                                         # supersample


def make(ctx):
    W, H = ctx["W"], ctx["H"]; M = ctx["M"]; since = ctx["since"]; place = ctx["place"]; ROOT = ctx["ROOT"]
    ease_out, ease_in_out = ctx["ease_out"], ctx["ease_in_out"]; F_HEAD, F_SEMI = ctx["F_HEAD"], ctx["F_SEMI"]
    LEADIN = ctx["LEADIN"]; scenes = ctx["scenes"]
    SK = M["sketch"]; HAND = os.path.join(ROOT, "fonts", "PatrickHand-Regular.woff")
    _fc = {}
    SCL = [1.0]

    def font(path, size):
        if (path, size) not in _fc: _fc[(path, size)] = ImageFont.truetype(path, size)
        return _fc[(path, size)]

    def S(k):                                                 # seconds since event k (None if not yet / no key)
        return None if k is None else since(k, ctx["now"])

    # ---------------------------------------------------------------- background (static)
    bg = Image.new("RGBA", (W, H), PAPER + (255,)); g = ImageDraw.Draw(bg)
    for x in range(0, W, 54): g.line([(x, 0), (x, DESK)], fill=GRID, width=2)
    for y in range(0, DESK, 54): g.line([(0, y), (W, y)], fill=GRID, width=2)
    g.rectangle([0, DESK, W, H], fill=WOOD)
    rng = np.random.RandomState(3)
    for i in range(46):
        y = DESK + 18 + i * 15 + rng.randint(-4, 4); x0 = rng.randint(-200, 300); x1 = x0 + rng.randint(300, 900)
        g.line([(x0, y), (x1, y)], fill=WOOD2, width=rng.randint(3, 7))
    g.line([(0, DESK), (W, DESK)], fill=INKC, width=6)
    vig = Image.new("L", (W, H), 0); ImageDraw.Draw(vig).rectangle([0, 0, W, H], fill=0)
    shade = Image.new("RGBA", (W, H), (60, 50, 40, 0)); a = np.zeros((H, W), np.uint8)
    yy, xx = np.mgrid[0:H, 0:W]; d = np.sqrt(((xx - W / 2) / (W * .75)) ** 2 + ((yy - H / 2) / (H * .7)) ** 2)
    a[:] = np.clip((d - .55) * 160, 0, 70).astype(np.uint8); shade.putalpha(Image.fromarray(a)); bg.alpha_composite(shade)
    BGI = bg

    # ---------------------------------------------------------------- pen: wobbly ink on a supersampled canvas
    class Pen:
        def __init__(self, w, h, seed):
            self.w, self.h = w, h; self.im = Image.new("RGBA", (w * K, h * K), (0, 0, 0, 0)); self.g = ImageDraw.Draw(self.im)
            self.rng = np.random.RandomState(seed % (2 ** 31))

        def _w(self, pts, amp):
            return [(x * K + self.rng.uniform(-amp, amp) * K, y * K + self.rng.uniform(-amp, amp) * K) for x, y in pts]

        def shape(self, pts, fill=None, outline=INKC, width=6, amp=1.6, closed=True):
            p = self._w(pts, amp)
            if fill is not None: self.g.polygon(p, fill=fill + ((255,) if len(fill) == 3 else ()))
            if outline is not None and width:
                q = p + [p[0]] if closed else p
                self.g.line(q, fill=outline, width=int(width * K), joint="curve")
                r = width * K / 2
                for x, y in (q[0], q[-1]): self.g.ellipse([x - r, y - r, x + r, y + r], fill=outline)

        def rect(self, x0, y0, x1, y1, r=18, **kw): self.shape(rr_pts(x0, y0, x1, y1, r), **kw)
        def ell(self, cx, cy, rx, ry, **kw): self.shape(ell_pts(cx, cy, rx, ry), **kw)
        def line(self, pts, width=6, color=INKC, amp=1.2): self.shape(pts, None, color, width, amp, closed=False)

        def text(self, s, x, y, size, color=INKC, anchor="mm", path=None):
            self.g.text((x * K, y * K), s, font=font(path or HAND, int(size * K)), fill=color, anchor=anchor)

        def face(self, cx, cy, s, mood="happy", blink=False):
            for dx in (-.32, .32):
                ex = cx + dx * s
                if blink: self.line([(ex - s * .07, cy), (ex + s * .07, cy)], width=s * .05, amp=.3)
                else: self.g.ellipse([(ex - s * .07) * K, (cy - s * .09) * K, (ex + s * .07) * K, (cy + s * .09) * K], fill=INKC)
            my = cy + s * .28
            if mood == "happy": self.shape(arc_pts(cx, my - s * .1, s * .2, s * .14, 20, 160), None, INKC, s * .05, .3, False)
            elif mood == "worried":
                self.shape(arc_pts(cx, my + s * .06, s * .17, s * .1, 200, 340), None, INKC, s * .05, .3, False)
                self.g.ellipse([(cx + s * .5) * K, (cy - s * .25) * K, (cx + s * .62) * K, (cy - s * .05) * K], fill=BLUEC + (255,), outline=INKC, width=int(3 * K))
            else: self.line([(cx - s * .15, my), (cx + s * .15, my)], width=s * .05, amp=.3)

        def done(self): return self.im.resize((max(1, int(self.w * SCL[0])), max(1, int(self.h * SCL[0]))), Image.LANCZOS)     # drawn once at final size: stays sharp

    def rr_pts(x0, y0, x1, y1, r):
        pts = []
        for (cx, cy, a0) in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
            for i in range(7):
                a = math.radians(a0 + i * 15); pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
            # straight runs get extra points so they wobble like a hand line
        out = []
        for i, p in enumerate(pts):
            q = pts[(i + 1) % len(pts)]; out.append(p)
            L = math.hypot(q[0] - p[0], q[1] - p[1]); n = int(L // 60)
            for j in range(1, n + 1): out.append((p[0] + (q[0] - p[0]) * j / (n + 1), p[1] + (q[1] - p[1]) * j / (n + 1)))
        return out

    def ell_pts(cx, cy, rx, ry, n=36): return [(cx + math.cos(2 * math.pi * i / n) * rx, cy + math.sin(2 * math.pi * i / n) * ry) for i in range(n)]
    def arc_pts(cx, cy, rx, ry, a0, a1, n=12): return [(cx + math.cos(math.radians(a0 + (a1 - a0) * i / n)) * rx, cy + math.sin(math.radians(a0 + (a1 - a0) * i / n)) * ry) for i in range(n + 1)]

    def boil(now, base): return base * 977 + int(now * 7)

    def pop_k(s_, dur=0.45):
        if s_ is None: return 0.0, 0.0
        u = min(1.0, s_ / dur); a = min(1.0, s_ / 0.15)
        return a, 1 + 0.18 * math.sin(u * math.pi) * (1 - u) + (1 - ease_out(u)) * -0.35

    def check(p, x, y, s, color=GREENC): p.line([(x - s * .45, y), (x - s * .1, y + s * .4), (x + s * .5, y - s * .45)], width=s * .16, color=color, amp=.6)
    def cross(p, x, y, s, color=REDC):
        p.line([(x - s * .4, y - s * .4), (x + s * .4, y + s * .4)], width=s * .15, color=color, amp=.6)
        p.line([(x + s * .4, y - s * .4), (x - s * .4, y + s * .4)], width=s * .15, color=color, amp=.6)

    def house_doodle(p, x, y, s):
        p.rect(x - s * .4, y - s * .1, x + s * .4, y + s * .5, r=6, fill=(250, 236, 214), width=5)
        p.shape([(x - s * .52, y - s * .06), (x, y - s * .5), (x + s * .52, y - s * .06)], fill=(46, 120, 74), width=5)
        p.rect(x - s * .08, y + s * .18, x + s * .08, y + s * .5, r=4, fill=GOLDC, width=4)
        for dx in (-.26, .26): p.rect(x + dx * s - s * .08, y + s * .02, x + dx * s + s * .08, y + s * .16, r=3, fill=BLUEC, width=4)

    shots = {}
    def shot(name, w, h):
        if (name, w, h) not in shots:
            im = Image.open(os.path.join(ROOT, "assets", "showcase", name + ".png")).convert("RGBA")
            sw, sh = im.size; cut = int(sh * .0)                     # keep the whole screen
            shots[(name, w, h)] = im.resize((w, int(sh * w / sw)), Image.LANCZOS).crop((0, 0, w, h))
        return shots[(name, w, h)]

    # ---------------------------------------------------------------- objects (each returns an RGBA sprite, origin = centre)
    def o_listing(it, now):
        w, h = 520, 640; p = Pen(w, h, boil(now, 1)); blink = (now % 3.3) < .12
        p.rect(10, 10, w - 10, h - 10, r=26, fill=CREAM)
        p.line([(10, 70), (w - 10, 70)], width=5)
        for i, c in enumerate(((240, 110, 100), (245, 200, 90), (120, 200, 120))): p.ell(46 + i * 36, 40, 11, 11, fill=c, width=3)
        p.text(it.get("title", "LISTING"), w / 2 + 40, 40, 34)
        house_doodle(p, w / 2, 210, 230)
        for i, r in enumerate(it["rows"]):
            y = 400 + i * 58; s_ = S(r.get("on"))
            if s_ is None: continue
            n = max(1, int(len(r["label"]) * min(1, s_ / 0.35))); p.text(r["label"][:n], 60, y, 42, anchor="lm")
            if s_ > 0.25:
                if r.get("mark") == "check": check(p, w - 80, y, 44)
                elif r.get("mark") == "none": pass
                else: p.text("?", w - 80, y - 2, 64 * min(1, (s_ - .25) / .2 + .3), REDC)
        return p.done()

    def o_sheet(it, now):
        w, h = 560, 600; p = Pen(w, h, boil(now, 2)); err = S(it.get("error"))
        p.rect(10, 10, w - 10, h - 10, r=14, fill=(255, 255, 255))
        p.rect(10, 10, w - 10, 120, r=14, fill=(196, 232, 200))
        p.face(w / 2, 62, 90, "worried" if err is not None else "happy", (now % 2.9) < .12)
        cx_ = 290; rh = 70; top = 120
        p.line([(cx_, top), (cx_, h - 10)], width=3, color=(150, 160, 170), amp=.6)
        for r_ in range(1, 7): p.line([(10, top + r_ * rh), (w - 10, top + r_ * rh)], width=3, color=(150, 160, 170), amp=.6)
        for i, row in enumerate(it.get("rows", [])):
            s_ = S(row.get("on")); y = top + i * rh + rh / 2
            if s_ is None: continue
            p.text(row["label"], 34, y, 40, anchor="lm")
            v = row["value"]; n = max(1, int(len(v) * min(1, (s_ - .1) / .35))) if s_ > .1 else 0
            if n: p.text(v[:n], w - 34, y, 42, REDC if v.startswith("#") else ((200, 120, 30) if row.get("guess") else INKC), anchor="rm")
        if err is not None:
            p.rect(w * .14, 470, w * .86, 556, r=14, fill=REDC, width=5)
            p.text("FORMULA BROKE", w / 2, 512, 46, (255, 255, 255))
        if it.get("note"): p.text(it["note"], 30, 30, 28, (70, 100, 80), anchor="lm")              # e.g. "example numbers"
        out = p.done()
        if err is not None and err < 0.6: out = out.rotate(math.sin(err * 40) * 3 * (1 - err / .6), resample=Image.BICUBIC, expand=False)
        return out

    def o_chat(it, now):
        w, h = 760, 720; p = Pen(w, h, boil(now, 3))
        p.rect(10, 10, w - 10, h - 10, r=30, fill=CREAM)
        p.line([(10, 100), (w - 10, 100)], width=5)
        p.rect(36, 28, 104, 82, r=16, fill=(210, 222, 240), width=4); p.face(70, 52, 50, "happy", (now % 3.1) < .12)
        p.text("AI CHAT", 130, 56, 40, anchor="lm")
        y = 140; g_ = S(it.get("guess"))
        for b in it["bubbles"]:
            s_ = S(b["on"])
            if s_ is None: continue
            bw = min(560, 40 + 19 * len(b["text"])); user = b["side"] == "user"
            x0 = w - 40 - bw if user else 40
            p.rect(x0, y, x0 + bw, y + 92, r=30, fill=(214, 236, 255) if user else (255, 255, 255), width=5)
            txt = b["text"][:max(1, int(len(b["text"]) * min(1, s_ / 0.45)))]
            p.text(txt, x0 + 28, y + 46, 40, anchor="lm"); y += 120
        if g_ is not None:
            p.rect(w - 300, h - 140, w - 40, h - 46, r=20, fill=(255, 236, 200), width=5)
            p.text("RENT = ???", w - 170, h - 93, 44, REDC)
        return p.done()

    def o_clock(it, now):
        w = h = 360; p = Pen(w, h, boil(now, 4)); s_ = S(it.get("on")) or 0
        p.ell(w / 2, h / 2 + 14, 150, 150, fill=(255, 255, 255), width=7)
        for side in (-1, 1): p.ell(w / 2 + side * 110, 44, 36, 26, fill=REDC, width=5)
        for i in range(12):
            a = i * math.pi / 6; p.line([(w / 2 + math.sin(a) * 124, h / 2 + 14 - math.cos(a) * 124), (w / 2 + math.sin(a) * 138, h / 2 + 14 - math.cos(a) * 138)], width=5, amp=.3)
        am = s_ * 7; ah = s_ * .7
        p.line([(w / 2, h / 2 + 14), (w / 2 + math.sin(am) * 110, h / 2 + 14 - math.cos(am) * 110)], width=8, amp=.3)
        p.line([(w / 2, h / 2 + 14), (w / 2 + math.sin(ah) * 70, h / 2 + 14 - math.cos(ah) * 70)], width=10, amp=.3)
        p.face(w / 2, h / 2 + 60, 80, "worried", (now % 2.7) < .12)
        out = p.done()
        return out.rotate(math.sin(now * 30) * 2.5, resample=Image.BICUBIC)            # rattling alarm clock

    def o_checklist(it, now):
        w, h = 480, 220 + 100 * len(it["rows"]); p = Pen(w, h, boil(now, 5))
        p.rect(10, 30, w - 10, h - 10, r=14, fill=(255, 250, 200))
        for i in range(6): p.ell(60 + i * 72, 30, 12, 18, fill=(200, 200, 200), width=4)
        p.text(it.get("title", ""), w / 2, 110, 56)
        for i, r in enumerate(it["rows"]):
            y = 210 + i * 100; s_ = S(r["on"])
            p.rect(40, y - 30, 100, y + 30, r=8, fill=(255, 255, 255), width=5)
            if s_ is None: continue
            p.text(r["label"], 128, y, 42, anchor="lm")
            if s_ > .2:
                if it.get("mark") == "q": p.text("?", 70, y - 2, 64, (214, 120, 30))
                else: cross(p, 70, y, 56)
        return p.done()

    _dev = {}
    def device(name, tw):
        if (name, tw) not in _dev:
            im = Image.open(os.path.join(ROOT, "assets", "showcase", name + ".png")).convert("RGBA")
            im = im.resize((tw, int(im.height * tw / im.width)), Image.LANCZOS)
            pad = 12; can = Image.new("RGBA", (tw + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
            al = Image.new("L", can.size, 0); al.paste(im.getchannel("A"), (pad, pad)); ring = al.filter(ImageFilter.MaxFilter(11))
            ink = Image.new("RGBA", can.size, INKC + (255,)); ink.putalpha(ring); can.alpha_composite(ink); can.alpha_composite(im, (pad, pad))
            _dev[(name, tw)] = can
        return _dev[(name, tw)]

    def o_phone(it, now):
        tw = int(430 * SCL[0]); cur = None; prev = None
        for sc in it["screens"]:
            s_ = S(sc["on"])
            if s_ is not None: prev, cur = cur, (sc, s_)
        out = device(cur[0]["img"], tw).copy()
        if prev and cur[1] < .3:
            k = ease_in_out(cur[1] / .3); pv = device(prev[0]["img"], tw)
            if pv.size != out.size: pv = pv.resize(out.size, Image.LANCZOS)        # screenshots can differ in shape
            out = Image.blend(pv, out, k)
        w, h = out.size; sp = S(it.get("sparkle"))
        if sp is not None and sp < 1.6:
            g = ImageDraw.Draw(out); a = int(255 * max(0, 1 - sp / 1.6))
            for j, (ox, oy) in enumerate(((.25, .2), (.78, .14), (.85, .36))):
                r = 30 * (1 + .3 * math.sin(sp * 9 + j)); x, y = w * ox, h * oy
                g.polygon([(x, y - r), (x + r * .25, y - r * .25), (x + r, y), (x + r * .25, y + r * .25), (x, y + r), (x - r * .25, y + r * .25), (x - r, y), (x - r * .25, y - r * .25)], fill=MARK + (a,), outline=INKC)
        return out

    def o_burst(it, now):
        w = h = 300; p = Pen(w, h, boil(now, 7)); n = 14
        pts = [(w / 2 + math.cos(2 * math.pi * i / (2 * n)) * (130 if i % 2 == 0 else 100), h / 2 + math.sin(2 * math.pi * i / (2 * n)) * (130 if i % 2 == 0 else 100)) for i in range(2 * n)]
        p.shape(pts, fill=MARK, width=6)
        lines = it["text"].split("\n")
        for i, l in enumerate(lines): p.text(l, w / 2, h / 2 + (i - (len(lines) - 1) / 2) * 52, 58, REDC)
        return p.done().rotate(-12, resample=Image.BICUBIC)

    def o_addressbar(it, now):
        w, h = it.get("w") or 420, 110; p = Pen(w, h, boil(now, 8)); s_ = S(it.get("on")) or 0
        p.rect(8, 8, w - 8, h - 8, r=50, fill=(255, 255, 255), width=6)
        p.ell(56, h / 2, 20, 20, outline=INKC, width=5); p.line([(70, h / 2 + 14), (84, h / 2 + 28)], width=6)
        t = it["text"][:max(1, int(len(it["text"]) * min(1, s_ / .5)))]
        p.text(t + ("|" if (now * 2) % 1 < .5 and s_ < 1 else ""), 108, h / 2, 46, anchor="lm")
        return p.done()

    def o_qmark(it, now):
        w, h = 220, 300; p = Pen(w, h, boil(now, 9))
        p.text("?", w / 2, h / 2 - 10, 300, REDC); out = p.done()
        return out.rotate(math.sin(now * 5) * 8, resample=Image.BICUBIC)

    def o_note(it, now):                                                     # sticky note with handwritten lines
        w, h = it.get("w", 340), it.get("h", 300); p = Pen(w, h, boil(now, 10 + len(it.get("text", ""))))
        col = tuple(it.get("color", (255, 236, 140)))
        p.shape([(16, 22), (w - 12, 14), (w - 18, h - 16), (20, h - 10)], fill=col, width=5)
        p.rect(w / 2 - 50, 4, w / 2 + 50, 40, r=4, fill=(236, 236, 228), width=3)          # tape
        lines = it.get("text", "").split("\n"); fs = it.get("fs", 50)
        for i, l in enumerate(lines): p.text(l, w / 2, h / 2 + (i - (len(lines) - 1) / 2) * fs * 1.1 + 8, fs, tuple(it.get("ink", INKC)))
        return p.done().rotate(it.get("rot", -4), resample=Image.BICUBIC, expand=True)

    def o_stamp(it, now):                                                    # slams in with a shake
        w, h = it.get("w", 460), 150; p = Pen(w, h, boil(now, 11)); c = tuple(it.get("color", REDC))
        p.rect(10, 10, w - 10, h - 10, r=18, fill=None, outline=c, width=10); p.rect(26, 26, w - 26, h - 26, r=10, fill=None, outline=c, width=4)
        p.text(it["text"], w / 2, h / 2 + 2, 84, c)
        return p.done().rotate(it.get("rot", 10), resample=Image.BICUBIC, expand=True)

    def o_feed(it, now):                                                     # sketchy phone, endless listings scrolling by
        w, h = 400, 760; p = Pen(w, h, boil(now, 12)); s_ = S(it.get("on")) if it.get("on") else now
        p.rect(10, 10, w - 10, h - 10, r=50, fill=(250, 250, 250), width=7)
        p.text(it.get("clock", "11:48 PM"), w / 2, 56, 38)
        off = (s_ * it.get("speed", 260)) % 200
        for i in range(-1, 5):
            y = 100 + i * 200 - off
            if y < 60 or y > h - 200: continue
            p.rect(36, y, w - 36, y + 176, r=16, fill=(255, 255, 255), width=4)
            house_doodle(p, 110, y + 80, 100)
            p.line([(190, y + 60), (w - 60, y + 60)], width=10, color=(200, 200, 200), amp=.4)
            p.line([(190, y + 100), (w - 110, y + 100)], width=10, color=(220, 220, 220), amp=.4)
        p.rect(10, 10, w - 10, 92, r=50, fill=(250, 250, 250), outline=None, width=0)
        p.text(it.get("clock", "11:48 PM"), w / 2, 56, 38)
        return p.done()

    def o_tabs(it, now):                                                     # browser with too many tabs, flicking between them
        w, h = 760, 560; p = Pen(w, h, boil(now, 13)); s_ = S(it.get("on")) if it.get("on") else now; n = it.get("n", 7)
        p.rect(10, 60, w - 10, h - 10, r=20, fill=CREAM)
        act = int(s_ * 3) % n
        for i in range(n):
            x0 = 20 + i * (w - 40) / n; x1 = x0 + (w - 40) / n + 6
            p.rect(x0, 14, x1, 70, r=12, fill=(255, 255, 255) if i == act else (220, 216, 206), width=4)
            p.text("Deal " + str(i + 1), (x0 + x1) / 2, 42, 26 if n > 5 else 32)
        house_doodle(p, 190, 260, 220 - (act % 3) * 20)
        for j in range(4): p.line([(340, 190 + j * 60), (w - 60 - (act * 37 + j * 53) % 160, 190 + j * 60)], width=12, color=(200, 200, 200), amp=.5)
        return p.done()

    OBJ = {"note": o_note, "stamp": o_stamp, "feed": o_feed, "tabs": o_tabs, "qmark": o_qmark, "listing": o_listing, "sheet": o_sheet, "chat": o_chat, "clock": o_clock, "checklist": o_checklist,
           "phone": o_phone, "burst": o_burst, "addressbar": o_addressbar}

    def scrap(im, it, now):
        s_ = S(it["on"])
        if s_ is None: return
        for i in range(4):
            u = (s_ - i * .16) / .6
            if not 0 < u < 1: continue
            e = ease_in_out(u); x = it["from"][0] + (it["to"][0] - it["from"][0]) * e; y = it["from"][1] + (it["to"][1] - it["from"][1]) * e - 160 * 4 * e * (1 - e) + YOFF
            p = Pen(90, 70, i * 13 + int(now * 7)); p.rect(6, 6, 84, 64, r=8, fill=(255, 255, 255), width=4); p.text(it.get("text", "$"), 45, 35, 40)
            place(im, p.done().rotate((i * 40 + u * 200) % 60 - 30, expand=True, resample=Image.BICUBIC), x, y - 35, min(1, u * 5, (1 - u) * 5))

    def flow(im, it, now, fade):
        s_ = S(it["on"]); st = S(it.get("stamp")); vals = it["values"]; x0, x1 = it["from"][0], it["to"][0]
        for i, v in enumerate(vals):
            u = (s_ - i * it.get("gap", .42)) / 1.5
            if not 0 < u < 1: continue
            lane = it["from"][1] + (i % 3) * 120 + YOFF; ty = it["to"][1] + YOFF
            e = ease_in_out(min(1, u / .8)); x = x0 + (x1 - x0) * e; y = lane + (ty - lane) * e
            sc = 1.4 * (1 - .55 * max(0, (u - .7) / .3)); a = fade * min(1, u * 6) * (1 - max(0, (u - .85) / .15))
            p = Pen(190, 170, i * 31 + int(now * 7)); p.rect(8, 8, 182, 118, r=14, fill=(255, 255, 255), width=4); house_doodle(p, 95, 58, 80)
            if st is not None and u > .35:
                good = v.startswith("+"); p.rect(20, 112, 170, 162, r=20, fill=(GREENC if good else REDC), width=4)
                p.text(v + "/mo", 95, 136, 34, (255, 255, 255))
            spr = p.done()
            if sc != 1: spr = spr.resize((max(1, int(spr.width * sc)), max(1, int(spr.height * sc))), Image.LANCZOS)
            place(im, spr, x, y - spr.height / 2, a)

    # ---------------------------------------------------------------- header: title + chapter tabs
    def header(im, now, tab):
        g = ImageDraw.Draw(im); t = SK.get("title", "")
        tabs = SK["tabs"]; tw, gap = 170, 10; x0 = (W - (len(tabs) * tw + (len(tabs) - 1) * gap)) / 2      # below TikTok's top tabs
        f2 = font(F_SEMI, 27)
        for i, name in enumerate(tabs):
            x = x0 + i * (tw + gap); on = i == tab
            g.rounded_rectangle([x, 248, x + tw, 302], radius=12, fill=(GOLDC if on else (238, 234, 224)), outline=(INKC if on else (190, 186, 176)), width=4 if on else 2)
            g.text((x + tw / 2, 275), name, font=f2, fill=(INKC if on else (130, 130, 134)), anchor="mm")

    def caption_card(im, units, now):
        f = font(F_HEAD, 58); sp = 16; rows, cur, ws = [], [], 0
        for u in units:
            wd = f.getlength(u["show"])
            if cur and ws + sp + wd > 860: rows.append(cur); cur, ws = [], 0
            cur.append((u, wd)); ws += (sp if len(cur) > 1 else 0) + wd
        if cur: rows.append(cur)
        pages = [rows[i:i + 2] for i in range(0, len(rows), 2)]; page = pages[0]
        for pg in pages:
            if pg[0][0][0]["t0"] - LEADIN <= now: page = pg
        lh = 76; ch = 60 + lh * len(page); y0 = 322
        p = Pen(960, ch + 20, int(now * 7)); p.rect(8, 8, 952, ch + 8, r=26, fill=(255, 255, 255), width=5); place(im, p.done(), W / 2, y0)
        g = ImageDraw.Draw(im)
        for r, row in enumerate(page):
            x = (W - sum(wd for _, wd in row) - sp * (len(row) - 1)) / 2; y = y0 + 38 + r * lh
            for u, wd in row:
                s_ = now - (u["t0"] - LEADIN)
                if units is scenes[0]["_units"][0] and now < units[0]["t0"]: s_ = 9.0          # first frame = thumbnail: opening line already highlighted
                if u["accent"] and s_ >= 0:                                                    # whole phrase is readable; the marker lands on the spoken word
                    k = ease_out(min(1, s_ / .18)); g.rectangle([x - 6, y + 10, x - 6 + (wd + 12) * k, y + 62], fill=MARK)
                g.text((x, y), u["show"], font=f, fill=INKC)
                x += wd + sp

    # ---------------------------------------------------------------- the frame
    def frame(now):
        ctx["now"] = now
        im = BGI.copy()
        si = 0
        for i, sc in enumerate(scenes):
            if now >= sc["_t0"] - .05: si = i
        sc = scenes[si]
        header(im, now, sc.get("tab", 0))
        for it in SK["items"]:
            on, off = S(it.get("on")), S(it.get("off"))
            if it.get("on") and on is None: continue
            if it["kind"] == "scraps":
                if off is None: scrap(im, it, now)
                continue
            if it["kind"] == "flow":
                if off is None or off < .3: flow(im, it, now, 1 if off is None else 1 - off / .3)
                continue
            fade = 1.0
            if off is not None:
                if off > .3: continue
                fade = 1 - off / .3
            a, sc_ = (1.0, 1.0) if not it.get("on") else pop_k(on)
            x, y, s = it["x"], it["y"] + YOFF, it.get("s", 1.0)
            for mv in it.get("moves", []):
                m_ = S(mv["on"])
                if m_ is None: break
                k = ease_in_out(min(1, m_ / .6)); ty_ = mv["y"] + YOFF if "y" in mv else y; x, y, s = x + (mv.get("x", x) - x) * k, y + (ty_ - y) * k, s + (mv.get("s", s) - s) * k
            SCL[0] = s; spr = OBJ[it["kind"]](it, now); SCL[0] = 1.0
            sh = Image.new("RGBA", (spr.width, 28), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([spr.width * .1, 0, spr.width * .9, 27], fill=(60, 40, 20, 60))
            if y - spr.height / 2 < STAGE_TOP and it["kind"] != "flow": y = STAGE_TOP + spr.height / 2
            if y + spr.height / 2 > DESK - 60: place(im, sh.filter(ImageFilter.GaussianBlur(6)), x, y + spr.height / 2 - 18, a * fade)
            place(im, spr, x, y - spr.height * sc_ / 2, a * fade, sc_)
        cu = None
        for units in sc["_units"]:
            if units and units[0]["t0"] - LEADIN <= now: cu = units
        if cu is None and si == 0 and sc["_units"]: cu = sc["_units"][0]
        if cu is None and si > 0:
            prev = scenes[si - 1]["_units"]; cu = prev[-1] if prev else None
        if cu: caption_card(im, cu, now)
        return im

    return frame
