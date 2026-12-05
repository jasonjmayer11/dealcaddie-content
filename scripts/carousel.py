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

# ------------------------------------------------------------------ doodle visuals for the problem slides
def v_sheet(o):
    w, h = 860, 620; p = A.Pen(w, h, 61); p.rect(10, 10, w - 10, h - 10, r=18, fill=(255, 255, 255)); p.rect(10, 10, w - 10, 96, r=18, fill=(196, 232, 200))
    p.text(o.get("title", "rental_analysis_FINAL_v7.xlsx"), w / 2, 54, 40)
    cols = [10, 330, 600, w - 10]
    for c in cols[1:-1]: p.line([(c, 96), (c, h - 10)], width=3, color=(150, 160, 170), amp=.5)
    rows = o.get("rows", [["Price", "$465,000", "listing"], ["Rent", "$2,400?", "guess"], ["Taxes", "$310?", "Google"], ["Insurance", "???", ""], ["Repairs", "$150?", "guess"], ["Cash flow", "#REF!", ""]])
    rh = (h - 110) / len(rows)
    for r, row in enumerate(rows):
        y = 96 + r * rh; p.line([(10, y), (w - 10, y)], width=3, color=(150, 160, 170), amp=.5)
        p.text(row[0], 36, y + rh / 2, 40, anchor="lm")
        col = A.RED if row[1].startswith("#") or "?" in row[1] else A.INK
        p.text(row[1], cols[2] - 24, y + rh / 2, 42, col, anchor="rm"); p.text(row[2], cols[2] + 24, y + rh / 2, 34, (130, 130, 136), anchor="lm")
    return p.done()

def v_listing(o):
    w, h = 760, 720; p = A.Pen(w, h, 62); p.rect(10, 10, w - 10, h - 10, r=30, fill=(255, 255, 255)); im = p.done()
    ph = Image.open(os.path.join(A.SRC, "house-photo.jpg")).convert("RGBA"); ph = ph.resize((w - 60, int(ph.height * (w - 60) / ph.width)), Image.LANCZOS)
    m = Image.new("L", ph.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, ph.width - 1, ph.height - 1], radius=22, fill=255); ph.putalpha(m); im.alpha_composite(ph, (30, 30))
    g = ImageDraw.Draw(im); y = 50 + ph.height
    g.text((40, y), o.get("price", "$465,000"), font=A.font(A.F_BLACK, 70), fill=A.INK)
    g.text((40, y + 86), o.get("meta", "3 bd · 2 ba · 1,780 sqft"), font=A.font(A.F_MED, 34), fill=(110, 110, 116))
    for k, lab in enumerate(o.get("missing", ["Rent?", "Cash flow?"])):
        x = 40 + k * 330; g.rounded_rectangle([x, y + 150, x + 300, y + 220], radius=35, fill=(253, 236, 234), outline=A.RED, width=3)
        g.text((x + 150, y + 185), lab, font=A.font(A.F_BOLD, 36), fill=A.RED, anchor="mm")
    return im

def v_inbox(o):
    w, h = 860, 700; p = A.Pen(w, h, 63); p.rect(10, 10, w - 10, h - 10, r=30, fill=(255, 255, 255)); p.rect(10, 10, w - 10, 100, r=30, fill=(236, 238, 242))
    p.text(o.get("title", "Inbox"), 50, 56, 44, anchor="lm"); im = p.done(); g = ImageDraw.Draw(im)
    items = o.get("items"); rh = (h - 120) / len(items)
    for k, (frm, subj) in enumerate(items):
        y = 110 + k * rh; g.ellipse([40, y + rh / 2 - 12, 64, y + rh / 2 + 12], fill=(10, 132, 255))
        g.text((90, y + rh / 2 - 22), frm, font=A.font(A.F_BOLD, 34), fill=A.INK, anchor="lm"); g.text((90, y + rh / 2 + 24), subj, font=A.font(A.F_MED, 30), fill=(100, 100, 106), anchor="lm")
        g.line([(40, y + rh), (w - 40, y + rh)], fill=(230, 230, 234), width=2)
    return im

def v_clock(o):
    w = h = 520; p = A.Pen(w, h, 64); cx, cy = w / 2, h / 2 + 20
    for side in (-1, 1): p.shape([(cx + side * 150 + 50 * __import__("math").cos(a), 70 + 40 * __import__("math").sin(a)) for a in [i * .4 for i in range(16)]], fill=A.RED, width=5)
    p.shape([(cx + 200 * __import__("math").cos(a), cy + 200 * __import__("math").sin(a)) for a in [i * .2 for i in range(32)]], fill=(255, 255, 255), width=8)
    p.line([(cx, cy), (cx - 6, cy - 130)], width=12); p.line([(cx, cy), (cx + 110, cy - 20)], width=9)
    p.text(o.get("time", "10:02 PM"), cx, cy + 110, 56, A.RED); return p.done()

def v_feed(o):
    w, h = 470, 820; p = A.Pen(w, h, 65); p.rect(10, 10, w - 10, h - 10, r=60, fill=(250, 250, 250), width=7); im = p.done()
    ph = Image.open(os.path.join(A.SRC, "house-photo.jpg")).convert("RGBA"); g = ImageDraw.Draw(im)
    g.text((w / 2, 60), o.get("clock", "11:48 PM"), font=A.font(A.F_BOLD, 34), fill=A.INK, anchor="mm")
    for k in range(3):
        y = 110 + k * 230; t = ph.resize((170, 120), Image.LANCZOS); im.alpha_composite(t, (40, int(y)))
        g.text((230, y + 20), ["$465,000", "$389,900", "$512,000"][k], font=A.font(A.F_BLACK, 40), fill=A.INK)
        g.text((230, y + 74), "cash flow?", font=A.font(A.F_BOLD, 30), fill=A.RED)
    return im

def v_chats(o):
    w, h = 860, 760; p = A.Pen(w, h, 66); p.rect(10, 10, w - 10, h - 10, r=30, fill=(255, 255, 255)); p.rect(10, 10, 300, h - 10, r=30, fill=(244, 243, 239))
    p.text("AI chats", 160, 60, 42); im = p.done(); g = ImageDraw.Draw(im)
    chats = o.get("chats"); rh = (h - 120) / len(chats)
    for k, c in enumerate(chats):
        y = 100 + k * rh
        if k == 0: g.rounded_rectangle([24, y + 4, 290, y + rh - 4], radius=14, fill=(226, 236, 228))
        g.text((40, y + rh / 2), c, font=A.font(A.F_MED, 26), fill=A.INK, anchor="lm")
    for k, (side, t) in enumerate(o.get("msgs")):
        f = A.font(A.F_MED, 28); lines = A.wrap(t, f, 400); bw = max(f.getlength(l) for l in lines) + 40; bh = 24 + 36 * len(lines)
        y = 110 + k * 150; x = w - 40 - bw if side == "me" else 330
        g.rounded_rectangle([x, y, x + bw, y + bh], radius=22, fill=(10, 132, 255) if side == "me" else (236, 236, 238))
        for j, l in enumerate(lines): g.text((x + 20, y + 14 + 36 * j), l, font=f, fill=(255, 255, 255) if side == "me" else A.INK)
    return im

VIS = {"chats": v_chats, "sheet": v_sheet, "listing": v_listing, "inbox": v_inbox, "clock": v_clock, "feed": v_feed}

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
        if S.get("phone"):
            ph = A.device(S["phone"], int((desk - top - 110) * .9 / 2.1)); A.shadow(im, ph, W * .76, (top + 110 + desk) / 2, rot=4)
        fs = 84; cw = W * .44
        while fs > 52 and (any(A.font(A.F_BLACK, fs).getlength(w.replace("*", "")) > cw for w in S["title"].split()) or len(A.wrap(S["title"], A.font(A.F_BLACK, fs), cw)) > 6): fs -= 4
        y = A.marked_text(im, S["title"], 70, top + 110, A.font(A.F_BLACK, fs), A.FOREST, cw, int(fs * 1.15))
        y = A.marked_text(im, S["sub"], 70, y + 16, A.font(A.F_SEMI, 36), A.INK, cw, 48)
        A.place(im, A.note(S.get("note", "save this\nfor later"), 330, 230, fs=44, rot=-6), W * .24, max(y + 170, desk - 330))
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
    elif t == "screen":                                          # headline + phone on the right + explainer cards on the left
        hs = 82
        while hs > 62 and len(A.wrap(S["title"], A.font(A.F_BLACK, hs), W - 120)) > 2: hs -= 2
        y = A.marked_text(im, S["title"], W / 2, top + 80, A.font(A.F_BLACK, hs), A.FOREST, W - 120, int(hs * 1.18), align="center")
        if S.get("body"): y = A.marked_text(im, S["body"], W / 2, y + 6, A.font(A.F_MED, 40), A.INK, W - 140, 52, align="center")
        y += 30; bot = desk - 10; H_ = bot - y
        left = S.get("side") == "left"; px, cx = (W * .27, W * (.68 if kind == "story" else .73)) if left else (W * .74, W * .28)
        cwid = 420 if kind == "story" else 470
        ph = A.device(S["phone"], int(H_ * .94 / 2.1)); A.shadow(im, ph, px, (y + bot) / 2, rot=-3 if left else 3)
        pts = S.get("points", []); gap = (H_ - (240 if S.get("note") else 0)) / max(1, len(pts))
        for j, (big, small) in enumerate(pts):
            ac = A.answer_card(big, small, cwid, A.TURF if big.startswith("+") else A.FOREST, rot=(-2, 1.5, -1)[j % 3], seed=j + i * 3)
            A.shadow(im, ac, cx, y + gap * j + gap / 2, blur=10, a=45)
        if S.get("note"): A.place(im, A.note(S["note"], 330, 210, fs=42, rot=5 if left else -5), cx, bot - 110)
    elif t == "chat":                                            # a text thread that tells the story
        y = A.marked_text(im, S["title"], W / 2, top + 80, A.font(A.F_BLACK, 76), A.FOREST, W - 120, 90, align="center") + 50
        for side, text in S["bubbles"]:
            b_ = A.bubble(text, side == "me", 760, 44); x = W - 70 - b_.width / 2 if side == "me" else 70 + b_.width / 2
            A.shadow(im, b_, x, y + b_.height / 2, blur=8, a=40); y += b_.height + 34
        if S.get("note"): A.place(im, A.note(S["note"], 380, 220, fs=44, rot=-5), W * .27, desk - 150)
    elif t == "problem":                                         # the challenge: headline, plain explanation, one card + a sticky note
        y = A.marked_text(im, S["title"], W / 2, top + 100, A.font(A.F_BLACK, 80), A.FOREST, W - 130, 94, align="center")
        y = A.marked_text(im, S["body"], W / 2, y + 16, A.font(A.F_MED, 44), A.INK, W - 170, 58, align="center") + 60
        cards = S.get("cards", []); mid_ = (y + desk) / 2
        if S.get("visual"):
            v = VIS[S["visual"]["kind"]](S["visual"]); room = desk - y - 30
            if v.height > room: v = v.resize((int(v.width * room / v.height), int(room)), Image.LANCZOS)
            A.shadow(im, v, W * S["visual"].get("x", .45), y + v.height / 2 + 10, blur=12, a=50, rot=S["visual"].get("rot", -2))
        elif len(cards) == 1:
            ac = A.answer_card(cards[0][0], cards[0][1], 620, A.RED if cards[0][0].startswith(("−", "-")) else A.FOREST, rot=-2, seed=i)
            ac = ac.resize((int(ac.width * 1.2), int(ac.height * 1.2)), Image.LANCZOS); A.shadow(im, ac, W * .4, mid_ - 40, blur=10, a=45)
        else:
            gap = (desk - y - 40) / max(1, len(cards))
            for j, (big, small) in enumerate(cards):
                A.shadow(im, A.answer_card(big, small, 520, A.RED if big.startswith(("−", "-")) else A.FOREST, rot=(-2, 1.5, -1)[j % 3], seed=j + i), W * (.36 if j % 2 == 0 else .44), y + gap * j + gap / 2, blur=10, a=45)
        if S.get("note"): A.place(im, A.note(S["note"], 340, 230, fs=44, rot=6, color=tuple(S.get("note_color", (255, 236, 140)))), W * S.get("note_x", .8), desk - S.get("note_up", 150))
    elif t == "stat":                                            # one giant number that stops the scroll
        y = A.marked_text(im, S["kicker"], W / 2, top + 110, A.font(A.F_BOLD, 50), A.INK, W - 160, 62, align="center") + 30
        f = A.font(A.F_BLACK, 250)
        while f.getlength(S["big"]) > W - 140: f = A.font(A.F_BLACK, f.size - 10)
        p = A.Pen(W - 120, f.size + 120, 21); p.rect(8, 8, W - 128, f.size + 112, r=40, fill=(255, 255, 255), width=6); A.shadow(im, p.done(), W / 2, y + (f.size + 120) / 2, blur=12, a=45)
        g.text((W / 2, y + (f.size + 120) / 2), S["big"], font=f, fill=A.RED if S.get("bad") else A.TURF, anchor="mm")
        y += f.size + 170
        y = A.marked_text(im, S["sub"], W / 2, y, A.font(A.F_BLACK, 64), A.FOREST, W - 140, 76, align="center")
        if S.get("stamp"): A.place(im, A.stamp(S["stamp"], 470, A.RED if S.get("bad") else A.TURF, -8, 62), W / 2, min(desk - 120, y + 110))
    elif t == "versus":                                          # old way vs DealCaddie, side by side
        y = A.marked_text(im, S["title"], W / 2, top + 90, A.font(A.F_BLACK, 76), A.FOREST, W - 120, 90, align="center") + 40
        cw = (W - 180) / 2; rows = max(len(S["old"]), len(S["new"])); rh = min(150, (desk - y - 150) / rows)
        for side, (items, head, col, x0) in enumerate(((S["old"], S.get("old_head", "The old way"), A.RED, 70), (S["new"], S.get("new_head", "With DealCaddie"), A.TURF, 110 + cw))):
            p = A.Pen(int(cw), int(rh * rows + 130), 30 + side); p.rect(6, 6, cw - 6, rh * rows + 124, r=28, fill=(255, 255, 255) if side else (252, 246, 236), width=5)
            p.text(head, cw / 2, 60, 48, col)
            for k, it in enumerate(items):
                yy = 130 + rh * k + rh / 2
                (A.cross if False else None)
                if side: p.line([(44, yy), (60, yy + 16), (86, yy - 16)], width=8, color=A.TURF, amp=.4)
                else: p.line([(46, yy - 14), (78, yy + 14)], width=8, color=A.RED, amp=.4); p.line([(78, yy - 14), (46, yy + 14)], width=8, color=A.RED, amp=.4)
            card = p.done(); A.shadow(im, card, x0 + cw / 2, y + card.height / 2, blur=10, a=40, rot=(-1.5 if side == 0 else 1.5))
            for k, it in enumerate(items):
                A.marked_text(im, it, x0 + 120, y + 130 + rh * k + rh / 2 - 34, A.font(A.F_SEMI, 38), A.INK, cw - 150, 46)
    elif t == "notify":                                          # lock screen full of DealCaddie alerts
        y = A.marked_text(im, S["title"], W / 2, top + 90, A.font(A.F_BLACK, 76), A.FOREST, W - 120, 90, align="center") + 20
        ph = A.Pen(700, desk - y - 20, 41); ph.rect(8, 8, 692, desk - y - 28, r=80, fill=(24, 40, 32), width=8); scr = ph.done(); A.shadow(im, scr, W / 2, y + scr.height / 2, blur=14, a=60)
        g.text((W / 2, y + 120), S.get("clock", "7:12"), font=A.font(A.F_BLACK, 130), fill=(255, 255, 255), anchor="mm")
        g.text((W / 2, y + 210), S.get("date", "Saturday, December 6"), font=A.font(A.F_SEMI, 34), fill=(210, 222, 214), anchor="mm")
        ic = Image.open(os.path.join(A.SRC, "app-icon.png")).convert("RGBA"); yy = y + 290
        for k, (ti, bo) in enumerate(S["alerts"]):
            nt = A.notif(ic, ti, bo, 880); A.shadow(im, nt, W / 2, yy + nt.height / 2, blur=12, a=60); yy += nt.height + 24
    elif t == "zoom":                                            # phone with a magnified callout of one detail
        y = A.marked_text(im, S["title"], W / 2, top + 90, A.font(A.F_BLACK, 76), A.FOREST, W - 120, 90, align="center")
        if S.get("body"): y = A.marked_text(im, S["body"], W / 2, y + 4, A.font(A.F_MED, 40), A.INK, W - 140, 52, align="center")
        y += 30; ph = A.device(S["phone"], int((desk - y) * .95 / 2.1)); px = W * .3; py = (y + desk) / 2; A.shadow(im, ph, px, py, rot=-3)
        src = Image.open(A.device.__globals__["os"].path.join(ROOT, "assets", "showcase", S["phone"] + ".png") if os.path.exists(os.path.join(ROOT, "assets", "showcase", S["phone"] + ".png")) else os.path.join(A.SRC, S["phone"])).convert("RGBA")
        x0, y0, x1, y1 = [int(v * (src.width if k % 2 == 0 else src.height)) for k, v in enumerate(S["crop"])]
        crop = src.crop((x0, y0, x1, y1)); zw = 520; crop = crop.resize((zw, int(crop.height * zw / crop.width)), Image.LANCZOS)
        m = Image.new("L", crop.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, crop.width - 1, crop.height - 1], radius=30, fill=255); crop.putalpha(m)
        fr = Image.new("RGBA", (crop.width + 24, crop.height + 24), (0, 0, 0, 0)); ImageDraw.Draw(fr).rounded_rectangle([0, 0, fr.width - 1, fr.height - 1], radius=40, fill=A.INK); fr.alpha_composite(crop, (12, 12))
        zx, zy = W * .7, py - 60; A.shadow(im, fr, zx, zy, rot=2)
        sx = px - ph.width / 2 + ph.width * (S["crop"][0] + S["crop"][2]) / 2; sy = py - ph.height / 2 + ph.height * (S["crop"][1] + S["crop"][3]) / 2
        A.arrow(im, [(sx + 40, sy), (zx - fr.width / 2 - 60, (sy + zy) / 2), (zx - fr.width / 2 - 10, zy)])
        if S.get("label"): A.place(im, A.note(S["label"], 400, 200, fs=42, rot=-4), zx, zy + fr.height / 2 + 120)
    elif t == "pins":                                            # doodled map with cash flow pins
        y = A.marked_text(im, S["title"], W / 2, top + 90, A.font(A.F_BLACK, 76), A.FOREST, W - 120, 90, align="center") + 30
        mh = desk - y - 30; p = A.Pen(W - 120, int(mh), 51); p.rect(8, 8, W - 128, mh - 8, r=36, fill=(232, 240, 228), width=6)
        for k in range(5): p.line([(30, 80 + k * mh / 5), (W - 150, 40 + k * mh / 5 + (k % 2) * 60)], width=14, color=(255, 255, 255), amp=3)
        for k in range(4): p.line([(120 + k * 230, 20), (60 + k * 260, mh - 20)], width=12, color=(255, 255, 255), amp=3)
        p.shape([(W * .55, mh * .15), (W * .75, mh * .35), (W * .62, mh * .6), (W * .4, mh * .45)], fill=(205, 226, 240), outline=None, width=0)
        A.shadow(im, p.done(), W / 2, y + mh / 2, blur=10, a=40)
        for k, (lab, px_, py_) in enumerate(S["pins"]):
            good = lab.startswith("+"); f = A.font(A.F_BLACK, 46); tw = f.getlength(lab) + 50; c = A.TURF if good else A.RED
            pin = Image.new("RGBA", (int(tw) + 10, 110), (0, 0, 0, 0)); gp = ImageDraw.Draw(pin)
            gp.rounded_rectangle([5, 5, tw + 5, 75], radius=36, fill=c, outline=A.INK, width=4); gp.polygon([(tw / 2 - 12, 74), (tw / 2 + 18, 74), (tw / 2 + 3, 104)], fill=c, outline=A.INK)
            gp.text((tw / 2 + 5, 40), lab, font=f, fill=(255, 255, 255), anchor="mm"); A.shadow(im, pin, 60 + px_ * (W - 120), y + py_ * mh, blur=6, a=50)
        if S.get("note"): A.place(im, A.note(S["note"], 360, 210, fs=42, rot=4), W * .76, desk - 140)
    elif t == "cta":
        y = A.marked_text(im, S["title"], W / 2, top + 90, A.font(A.F_BLACK, 84), A.FOREST, W - 120, 98, align="center")
        y = A.marked_text(im, S["sub"], W / 2, y + 10, A.font(A.F_SEMI, 44), A.INK, W - 160, 56, align="center") + 20
        bh = 86; band_bot = desk - bh - 50
        ph = A.device(S["phone"], int((band_bot - y) * .97 / 2.1)); A.shadow(im, ph, W * .7, (y + band_bot) / 2, rot=3)
        A.place(im, A.note(S["offer"], 380, 290, fs=50, rot=-5), W * .26, (y + band_bot) / 2 - 20)
        b1, b2 = badges(bh); gap = 24; x = (W - b1.width - b2.width - gap) / 2; yb = desk - bh - 30
        im.alpha_composite(b1, (int(x), int(yb))); im.alpha_composite(b2, (int(x + b1.width + gap), int(yb)))
    A.footer(im, W, desk + (30 if kind == "feed" else 56))
    return im.convert("RGB")

if __name__ == "__main__":
    M = json.load(open(sys.argv[1])); out = sys.argv[2]; kind = sys.argv[3] if len(sys.argv) > 3 else "feed"
    style = sys.argv[4] if len(sys.argv) > 4 else M.get("style", "notebook")
    render = slide
    if style == "premium":
        import carousel_premium as P; render = P.slide
    os.makedirs(out, exist_ok=True); n = len(M["slides"])
    for i, S in enumerate(M["slides"], 1):
        render(S, M, i, n, kind).save(os.path.join(out, f"{M['slug']}-{i:02d}-{kind}.png"))
