#!/usr/bin/env python3
"""Post an approved photo carousel via Upload-Post /api/upload_photos.

Usage: python3 scripts/post_carousel.py <slides_dir> <tag> <caption_file>
Slides: <slides_dir>/*-NN-feed.png (4:5, Instagram / Facebook / Threads / LinkedIn / X)
        <slides_dir>/*-NN-story.png (9:16, TikTok photo mode, with music)
Env: UPLOAD_POST_API_KEY, UPLOAD_POST_USER, POST_PLATFORMS, SCHEDULE_AT (ISO-8601 UTC, optional)
Each platform group is its own request (different images / idempotency keys).
"""
import glob, json, os, re, sys
import requests

d, tag, cap_file = sys.argv[1], sys.argv[2], sys.argv[3]
caption = open(cap_file, encoding="utf-8").read().strip()
key = os.environ["UPLOAD_POST_API_KEY"]; user = os.environ.get("UPLOAD_POST_USER") or "dealcaddie"
platforms = [p.strip() for p in (os.environ.get("POST_PLATFORMS") or "instagram,facebook,tiktok").split(",") if p.strip()]
sched = (os.environ.get("SCHEDULE_AT") or "").strip()
feed = sorted(glob.glob(os.path.join(d, "*-feed.png"))); story = sorted(glob.glob(os.path.join(d, "*-story.png")))
_cp = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "social-copy", tag + ".json")
copy = json.load(open(_cp, encoding="utf-8")) if os.path.exists(_cp) else {}
for p in ("x", "threads", "linkedin"):
    if p in platforms and not copy.get(p): sys.exit(f"no {p} copy for {tag}: add social-copy/{tag}.json")

def tracked(text, source):
    url = f"https://www.dealcaddie.ai/?utm_source={source}&utm_medium=carousel&utm_campaign=carousels&utm_content={tag}"
    out, n = re.subn(r"(?<![\w/.#@])dealcaddie\.ai(?![\w/])", url, text, count=1)
    return out if n else text
def disc(text, limit, short=False):
    if user != "dealcaddie" or "not financial" in text.lower(): return text
    for dd in (["Not financial advice."] if short else ["Education only. Not financial, tax or legal advice.", "Not financial advice."]):
        t = text.rstrip() + "\n\n" + dd
        if len(t) <= limit: return t
    return text
caption = disc(caption, 2200)
first = caption.split("\n")[0][:90]

def send(plats, imgs, extra):
    idem = f"{tag}-{'-'.join(sorted(plats))}"
    fields = [("user", user)] + [("platform[]", p) for p in plats] + [("title", first), ("request_id", idem)] + extra
    if sched: fields.append(("scheduled_date", sched))
    files = [("photos[]", (os.path.basename(f), open(f, "rb"), "image/png")) for f in imgs]
    print(f"posting {len(imgs)} slides to {plats}" + (f" at {sched}" if sched else ""))
    if os.environ.get("DRY_RUN"):
        for k, v in fields: print(f"  {k}: {str(v)[:80]!r}")
        return
    r = requests.post("https://api.upload-post.com/api/upload_photos", headers={"Authorization": f"Apikey {key}", "Idempotency-Key": idem},
                      data=fields, files=files, timeout=300)
    print("HTTP", r.status_code); 
    try: body = r.json(); print(json.dumps(body, indent=2)[:3000])
    except ValueError: body = {}; print(r.text[:3000])
    if r.status_code >= 400 or body.get("success") is False: sys.exit("Upload-Post rejected the post")

main = [p for p in platforms if p in ("instagram", "facebook")]
if main:
    send(main, feed, [("instagram_description", caption[:2200]), ("facebook_title", tracked(caption, "facebook"))])
if "tiktok" in platforms:
    send(["tiktok"], story, [("tiktok_title", first[:90]), ("tiktok_description", caption[:4000]), ("auto_add_music", "true"),
                             ("photo_cover_index", "0"), ("brand_organic_toggle", "true"), ("privacy_level", "PUBLIC_TO_EVERYONE")])
if "x" in platforms:      # X shows 4 images per tweet: the cover and the app plug, one post
    send(["x"], [feed[0], feed[-1]], [("x_title", disc(copy["x"], 280, True)[:280]), ("x_long_text_as_post", "true")])
rest = [p for p in platforms if p in ("threads", "linkedin")]
if rest:
    ex = []
    if "threads" in rest: ex += [("threads_title", disc(tracked(copy["threads"], "threads"), 500)[:500]), ("threads_topic_tag", "Real Estate Investing")]
    if "linkedin" in rest: ex += [("linkedin_description", disc(tracked(copy["linkedin"], "linkedin"), 3000)[:3000]), ("visibility", "PUBLIC")]
    send(rest, feed, ex)
