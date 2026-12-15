"""AKK pipeline.

  python run.py make <slot> [--mock]   research -> write -> fact-review -> render slides
  python run.py post <slot>            publish the post made today (only if status == ready)

slots: guide3d (8:00 NPT) | practical (15:00 NPT) | motivation (19:00 NPT)
"""
import datetime as dt
import json
import os
import pathlib
import random
import sys

import render

ROOT = pathlib.Path(__file__).parent.resolve()
HISTORY = ROOT / "history.json"
NPT = dt.timezone(dt.timedelta(hours=5, minutes=45))


def today():
    return os.environ.get("AKK_DATE") or dt.datetime.now(NPT).strftime("%Y-%m-%d")


def load_history():
    return json.loads(HISTORY.read_text(encoding="utf-8")) if HISTORY.exists() else []


def pick_style(slot, history, seed):
    """Choose palette/bg/layout that were not used recently (never the same look twice in a row)."""
    rnd = random.Random(seed)
    recent_pal = [h["style"]["palette"] for h in history[-8:] if "style" in h]
    recent_bg = [h["style"]["bg"] for h in history[-4:] if "style" in h]
    recent_lay = [h["style"]["layout"] for h in history if h.get("slot") == slot][-3:]
    pals = [p for p in render.PALETTES if p not in recent_pal] or list(render.PALETTES)
    bgs = [b for b in render.BG_STYLES if b not in recent_bg] or render.BG_STYLES
    lays = {"motivation": render.MOTIVATION_LAYOUTS, "practical": render.GUIDE_LAYOUTS, "guide3d": ["cover"]}[slot]
    lays = [l for l in lays if l not in recent_lay] or lays
    return {"palette": rnd.choice(pals), "bg": rnd.choice(bgs), "layout": rnd.choice(lays)}


MOCK = {
    "motivation": {"topic": "mock", "tag": "CONSISTENCY", "lines": ["Mood nahi hai?", "Koi baat nahi.", "Phir bhi chalo."],
                   "sub": "Motivation shuru karwata hai, discipline jeetata hai. Aaj bas 20 minute.", "cta": "SAVE KARO",
                   "title": "mock", "caption_ig": "mock caption", "caption_fb": "mock", "keywords": [], "hashtags": []},
    "practical": {"topic": "mock", "layout": "checklist", "title": "Gym ka pehla hafta", "hook": "Beginner ke liye 5 simple rules",
                  "items": [{"h": "Hafte me 3 din", "d": "Full body, beech me rest day"},
                            {"h": "Pehle form, phir weight", "d": "Halka weight, sahi movement"},
                            {"h": "Protein har meal me", "d": "Anda, dal, chana, dahi, paneer"},
                            {"h": "7-8 ghante neend", "d": "Muscle recovery me hi banta hai"}],
                  "takeaway": "Chhoti shuruat, lambi consistency.", "title_seo": "x",
                  "caption_ig": "mock", "caption_fb": "mock", "keywords": [], "hashtags": []},
    "guide3d": {"topic": "mock", "muscle": "Triceps", "title": "Triceps chhote kyun?", "subtitle": "3 best exercises, sahi form ke saath",
                "exercises": [
                    {"name": "Overhead Extension", "sets": "3", "reps": "10-12", "rest": "60s", "primary": ["Triceps long head"], "secondary": ["Core"],
                     "good": ["Kohni kaan ke paas", "Poora stretch lo", "Control se upar"], "bad": ["Kohni bahar", "Kamar zyada mudna", "Jhatke se lift"], "image_prompt": "x"},
                    {"name": "Cable Pushdown", "sets": "3", "reps": "10-15", "rest": "60s", "primary": ["Triceps"], "secondary": ["Forearm"],
                     "good": ["Kohni body ke paas", "Neeche squeeze", "Dheere wapas"], "bad": ["Kandhe upar", "Aage jhukna", "Half rep"], "image_prompt": "x"},
                    {"name": "Close Grip Bench Press", "sets": "3", "reps": "8-10", "rest": "90s", "primary": ["Triceps", "Chest"], "secondary": ["Shoulder"],
                     "good": ["Grip kandhe jitni", "Kohni andar", "Bar seene tak"], "bad": ["Bahut sankri grip", "Kamar uthana", "Bar bounce"], "image_prompt": "x"}],
                "mistakes": ["Sirf pushdown karna", "Bahut bhaari weight", "Poora range na lena"], "cta_line": "Kal triceps din me kaam aayega.",
                "caption_ig": "mock", "caption_fb": "mock", "keywords": [], "hashtags": []},
}


def make(slot, mock=False):
    import imagegen
    hist = load_history()
    d = today()
    out = ROOT / "public" / d / slot
    out.mkdir(parents=True, exist_ok=True)
    status, issues = "ready", []
    queued = ROOT / "content" / "queue" / d / f"{slot}.json"
    if mock:
        post = json.loads(json.dumps(MOCK[slot]))
    elif queued.exists():
        # Pre-researched and fact-checked post: no AI call needed.
        post = json.loads(queued.read_text(encoding="utf-8"))
        print("using queued post:", queued.relative_to(ROOT))
    else:
        print("no queued post for", d, slot, "-> AI draft (held for review)")
        import content
        post = content.make_post(slot, hist, d)
        ok, issues, post = content.review(slot, post)
        status = "needs_review"  # an AI draft is never published without a human look
        if not content.STATE["grounded"]:
            status = "needs_review"
            issues = list(issues) + ["Web search quota unavailable: facts and trend were NOT verified online. Check before posting."]
    style = pick_style(slot, hist, seed=d + slot)
    if slot == "practical":
        style["layout"] = post.get("layout", style["layout"]) if post.get("layout") in render.GUIDE_LAYOUTS else style["layout"]

    images = {}
    if slot == "guide3d":
        for key, prompt in [(f"ex{n}", e["image_prompt"]) for n, e in enumerate(post["exercises"][:3], 1)]:
            p = out / f"{key}_art.png"
            if mock or imagegen.generate(prompt, p):
                if p.exists():
                    images[key] = str(p)
        if len(images) < 3 and status == "ready":
            status = "needs_image"

    # Optional real photos (Pexels). Missing key / no result -> vector icons are used instead.
    import pexels
    used = {i for h in hist for i in h.get("photos", [])}
    got = []
    if slot == "practical":
        for n, it in enumerate(post.get("items", [])[:5], 1):
            pid = pexels.fetch(it.get("photo_query"), out / f"item{n}.jpg", d + slot, used | set(got), "square", "medium")
            if pid:
                images[f"item{n}"] = str(out / f"item{n}.jpg"); got.append(pid)
    elif slot == "motivation" and post.get("legend"):
        # Option B: user-supplied photo (content/legends/<slug>.jpg|png). Their rights/AI label -> held for human review.
        slug = re.sub(r"[^a-z0-9]+", "-", post["legend"]["name"].lower()).strip("-")
        for ext in ("jpg", "jpeg", "png"):
            f = ROOT / "content" / "legends" / f"{slug}.{ext}"
            if f.exists():
                images["legend"] = str(f)
                if status == "ready":
                    status = "needs_review"
                    issues = list(issues) + ["User photo used: confirm photo rights / add AI label if AI-made, then post manually."]
                break
    elif slot == "motivation":
        pid = pexels.fetch(post.get("photo_query"), out / "photo.jpg", d + slot, used, "portrait", "large")
        if pid:
            images["photo"] = str(out / "photo.jpg"); got.append(pid)

    htmls = render.build_slides(slot, post, style, images)
    paths = [out / f"slide{n}.png" for n in range(1, len(htmls) + 1)]
    render.render_html_list(htmls, paths)

    meta = {"date": d, "slot": slot, "status": status, "issues": issues, "style": style,
            "slides": [p.name for p in paths], "post": post}
    (out / "post.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    hist.append({"date": d, "slot": slot, "topic": post.get("topic"), "headline": post.get("title") or post.get("lines", [""])[0],
                 "style": style, "status": status, "photos": got})
    HISTORY.write_text(json.dumps(hist[-400:], ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"made {slot}: status={status} palette={style['palette']} layout={style['layout']} slides={len(paths)}")


def post_it(slot):
    import post as poster
    out = ROOT / "public" / today() / slot
    meta = json.loads((out / "post.json").read_text(encoding="utf-8"))
    if meta["status"] != "ready":
        print(f"NOT posting: status={meta['status']} issues={meta.get('issues')}")
        return
    repo = os.environ["GITHUB_REPOSITORY"]
    branch = os.environ.get("GITHUB_REF_NAME", "main")
    base = f"https://raw.githubusercontent.com/{repo}/{branch}/public/{meta['date']}/{slot}/"
    urls = [base + s for s in meta["slides"]]
    p = meta["post"]
    tags = " ".join(h if h.startswith("#") else "#" + h for h in p.get("hashtags", [])[:5])
    ig = (p.get("caption_ig", "") + "\n\n" + tags).strip()
    fb = (p.get("caption_fb", "") + "\n\n" + tags).strip()
    poster.publish_instagram(urls, ig)
    poster.publish_facebook(urls, fb)


if __name__ == "__main__":
    cmd, slot = sys.argv[1], sys.argv[2]
    if cmd == "make":
        make(slot, mock="--mock" in sys.argv)
    elif cmd == "post":
        post_it(slot)
