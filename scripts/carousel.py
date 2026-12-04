"""Educational photo carousels (IG / FB / LinkedIn carousel, TikTok photo mode) in the notebook style.

python3 scripts/carousel.py carousels/<name>.json OUTDIR [feed|story]
Slides: 1080x1350 (feed) or 1080x1920 (story / TikTok photo mode). Last slide is the app plug.
"""
import json, os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ads_notebook as A

ROOT = A.ROOT

def badges(h=86):
    d = os.path.join(ROOT, "assets", "badges")
    out = []
    for n in ("app-store-badge@hi.png", "google-play-badge@hi.png"):
        b = Image.open(os.path.join(d, n)).convert("RGBA"); out.append(b.resize((int(b.width * h / b.height), h), Image.LANCZOS))
    return out

def num_badge(n, s=150):
    p = A.Pen(s, s, n); p.shape(A.rr_pts(10, 10, s - 10, s - 10, s / 2 - 12), fill=A.MARK, width=6); im = p.done()
    ImageDraw.Draw(im).text((s / 2, s / 2 + 2), str(n), font=A.font(A.F_BLACK, int(s * .55)), fill=A.FOREST, anchor="mm"); return im

def formula_card(lines, w=900, fs=48):
    h = 60 + len(lines) * int(fs * 1.25); p = A.Pen(w, h, len(lines[0])); p.rect(8, 8, w - 8, h - 8, r=24, fill=(255, 255, 255), width=5)
    for i, l in enumerate(lines): p.text(l, w / 2, 30 + int(fs * 1.25) * i + fs * .7, fs)
    return p.done()

def page_chip(im, W, i, n, y):
    g = ImageDraw.Draw(im); t = f"{i}/{n}"; f = A.font(A.F_SEMI, 30); tw = f.getlength(t)
    g.rounded_rectangle([W - 70 - tw - 28, y, W - 70, y + 52], radius=26, fill=(255, 255, 255), outline=A.INK, width=3)
    g.text((W - 70 - tw / 2 - 14, y + 26), t, font=f, fill=A.INK, anchor="mm")

def slide(S, M, i, n, kind):
    W, H = (1080, 1350) if kind == "feed" else (1080, 1920)
    top = 60 if kind == "feed" else 270; desk = H - (150 if kind == "feed" else 470)
    im = A.background(W, H, desk); t = S.get("type", "tip")
    page_chip(im, W, i, n, top)
    g = ImageDraw.Draw(im)
    if t == "cover":
        g.text((70, top + 26), M["series"], font=A.font(A.F_BOLD, 34), fill=(110, 110, 116), anchor="lm")
        y = A.marked_text(im, S["title"], W / 2, top + 110, A.font(A.F_BLACK, 104), A.FOREST, W - 110, 118, align="center")
        y = A.marked_text(im, S["sub"], W / 2, y + 20, A.font(A.F_SEMI, 46), A.INK, W - 160, 58, align="center")
        if S.get("phone"):
            ph = A.device(S["phone"], int((desk - y - 40) * .9 / 2.1)); A.shadow(im, ph, W * .7, (y + desk) / 2 + 20, rot=4)
        A.place(im, A.note(S.get("note", "save this\nfor later"), 340, 240, fs=46, rot=-6), W * .25, (y + desk) / 2 - 40)
        A.place(im, A.burst("SWIPE\n→", .9, -10), W * .22, desk - 90)
    elif t == "tip":                                             # content drawn on its own layer, then centred in the page
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gl = ImageDraw.Draw(L)
        A.place(L, num_badge(S["n"], 170), 160, 85)
        y = A.marked_text(L, S["title"], 270, 25, A.font(A.F_BLACK, 84), A.FOREST, W - 340, 96)
        y = max(y, 180) + 20
        y = A.marked_text(L, S["body"], 70, y, A.font(A.F_MED, 50), A.INK, W - 140, 64) + 40
        fc = formula_card(S["formula"], 940, 58); A.shadow(L, fc, W / 2, y + fc.height / 2, blur=10, a=45); y += fc.height + 50
        if S.get("example"):
            big, small = S["example"]
            ac = A.answer_card(big, small, 600, A.TURF if big.startswith("+") else A.FOREST, rot=-2, seed=S["n"])
            ac = ac.resize((int(ac.width * 1.25), int(ac.height * 1.25)), Image.LANCZOS)
            A.shadow(L, ac, W * .38, y + ac.height / 2, blur=10, a=45)
            if S.get("verdict"): A.place(L, A.stamp(S["verdict"][0], 380, A.RED if S["verdict"][1] == "red" else A.TURF, 9, 56), W * .73, y + ac.height / 2)
            y += ac.height + 10
            gl.text((W - 70, y + 20), "Example: a real DealCaddie analysis (8.3 BUY)", font=A.font(A.F_MED, 28), fill=(110, 110, 116), anchor="ra"); y += 60
        bt, bb = top + 70, desk - 20; oy = int(bt + max(0, (bb - bt - y) / 2))
        im.alpha_composite(L.crop((0, 0, W, H - oy)), (0, oy))
    elif t == "cta":
        y = A.marked_text(im, S["title"], W / 2, top + 90, A.font(A.F_BLACK, 84), A.FOREST, W - 120, 98, align="center")
        y = A.marked_text(im, S["sub"], W / 2, y + 10, A.font(A.F_SEMI, 44), A.INK, W - 160, 56, align="center") + 20
        bh = 86; band_bot = desk - bh - 60
        ph = A.device(S["phone"], int((band_bot - y) * .95 / 2.1)); A.shadow(im, ph, W * .68, (y + band_bot) / 2, rot=3)
        A.place(im, A.note(S["offer"], 400, 300, fs=50, rot=-5), W * .25, (y + band_bot) / 2 - 20)
        b1, b2 = badges(bh); gap = 24; x = (W - b1.width - b2.width - gap) / 2; yb = desk - bh - 30
        im.alpha_composite(b1, (int(x), int(yb))); im.alpha_composite(b2, (int(x + b1.width + gap), int(yb)))
    A.footer(im, W, desk + (30 if kind == "feed" else 56))
    return im.convert("RGB")

if __name__ == "__main__":
    M = json.load(open(sys.argv[1])); out = sys.argv[2]; kind = sys.argv[3] if len(sys.argv) > 3 else "feed"
    os.makedirs(out, exist_ok=True); n = len(M["slides"])
    for i, S in enumerate(M["slides"], 1):
        slide(S, M, i, n, kind).save(os.path.join(out, f"{M['slug']}-{i:02d}-{kind}.png"))
