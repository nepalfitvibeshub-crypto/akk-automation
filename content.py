"""Gemini-based research + writing + fact-review for AKK posts.

Needs GEMINI_API_KEY (free key from Google AI Studio). Uses Google Search grounding so the model
checks what is trending now and verifies facts instead of writing from memory.
"""
import json
import os
import re
import requests

MODEL = os.environ.get("GEMINI_MODEL", "").strip()
BASE = "https://generativelanguage.googleapis.com/v1beta"
URL = BASE + "/models/{m}:generateContent"
_resolved = {"model": MODEL}


def _version(name):
    m = re.search(r"gemini-(\d+(?:\.\d+)?)", name)
    return float(m.group(1)) if m else 0.0


def candidates():
    """Flash models this key can use, newest stable first (or only the pinned GEMINI_MODEL)."""
    if MODEL:
        return [MODEL]
    r = requests.get(BASE + "/models", params={"key": os.environ["GEMINI_API_KEY"], "pageSize": 200}, timeout=60)
    r.raise_for_status()
    names = []
    for m in r.json().get("models", []):
        n = m["name"].split("/", 1)[-1]
        if "generateContent" not in m.get("supportedGenerationMethods", []):
            continue
        low = n.lower()
        if "flash" not in low or any(x in low for x in ("image", "tts", "live", "audio", "thinking", "robotics", "embedding", "8b")):
            continue
        names.append(n)
    if not names:
        raise RuntimeError("No Gemini Flash model available for this key")
    stable = [n for n in names if not any(x in n.lower() for x in ("preview", "exp"))]
    pool = stable or names
    # prefer non-lite first, newest first; lite models have the most generous free quota so keep them as fallback
    pool.sort(key=lambda n: ("lite" in n.lower(), _version(n), "latest" in n), reverse=True)
    return pool


STATE = {"cands": None, "grounded": True}


BRAND_RULES = """
You write for ABUL KALAM KINETIX, a fitness education page for Hindi-speaking audiences in
India, Nepal, Pakistan and nearby (Bangladesh, Gulf diaspora).
LANGUAGE: Hindi spoken, written in ENGLISH (Roman) letters = Hinglish. Use simple common words that
both Hindi and Urdu speakers understand. Exercise and gym terms stay in English.
VALUE: every post must solve a real problem or give something worth saving/sending to a friend.
SCIENCE: only evidence-based, established fitness/nutrition guidance. Never invent studies, numbers,
statistics or quotes. If something is uncertain write "evidence suggest karta hai" instead of a flat
claim. No guaranteed results, no extreme diets, no steroids, no body shaming, no fake promises.
PEOPLE: never put invented quotes in a real person's mouth. About legends/athletes use only facts you
verified with search, in your own words, and keep it short.
NEUTRAL: no religion/politics/India-Pakistan rivalry. Foods must be commonly available (anda, dal,
chana, soya chunks, paneer, chicken, dahi). Say 'kam budget' instead of one currency.
"""

SLOT_SPECS = {
    "motivation": """
Create ONE motivation post: 2-3 very short lines (max 5 words and ~26 characters each) that make an ordinary person feel
alive and ready to act. The last line is the punch line. Rotate angles: legend's discipline (verified
fact, own words), diet discipline, consistency on bad days, starting with a normal body, slow progress,
work/study + fitness balance. Do NOT reuse a recent topic.
Return JSON: {"topic": str, "tag": "ONE WORD", "lines": [str,str,(str)], "sub": "one supporting line",
 "cta": "SAVE KARO", "sources": [urls or []]}""",
    "practical": """
Create ONE practical infographic that answers a real question (beginner gym plan, cheap protein, fat-loss
rules, sleep/recovery, myths vs facts, progressive overload, gym mistakes...). Check numbers by search.
Pick layout: "checklist" (items: [{"h","d"}], 4-5 items), "myth_fact" (items: [{"myth","fact"}], 3-4),
or "big_numbers" (items: [{"h": short number like '20g', "d": what it is}], 4-5).
Return JSON: {"topic": str, "layout": "...", "title": "<=6 words", "hook": "one line", "items": [...],
 "takeaway": "one line", "sources": [urls]}""",
    "guide3d": """
Create ONE 3D exercise carousel for ONE muscle group: the 3 best evidence-based exercises for it
(different movement patterns, mostly accessible with common gym equipment). For each exercise give
realistic sets/reps/rest, primary and secondary muscles, 3 short good-form cues and 3 short bad-form
errors. Add 3-5 common mistakes for the muscle overall.
Return JSON: {"topic": str, "muscle": str, "title": "<=5 words hook", "subtitle": str,
 "exercises": [{"name","sets","reps","rest","primary":[],"secondary":[],"good":[],"bad":[],
   "image_prompt": "prompt for an AI image: stylised dark anatomical 3D figure, no text, no logos, no
   masks, side/front view, target muscle highlighted, correct movement"}],
 "mistakes": [str], "cta_line": str, "sources": [urls]}""",
}

CAPTION_SPEC = """
Also add to the same JSON these keys:
"title": SEO-friendly post title (Hinglish/English mixed),
"caption_ig": informative Instagram caption (use plain-sentence long-tail keywords naturally, end with a
  genuine question or save/share prompt; max ~900 chars),
"caption_fb": Facebook Page version (slightly longer, conversational),
"keywords": [6-10 long-tail search phrases],
"hashtags": [max 5 relevant hashtags, no spam].
Return ONLY valid JSON, no markdown fences, no commentary."""


def _post(model, body):
    return requests.post(URL.format(m=model), params={"key": os.environ["GEMINI_API_KEY"]}, json=body, timeout=180)


def _call(prompt, search=True, temperature=0.8):
    body = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": temperature}}
    # Search grounding has no free quota on current Gemini models; enable only with GEMINI_USE_SEARCH=1.
    if search and os.environ.get("GEMINI_USE_SEARCH") != "1":
        search = False
        STATE["grounded"] = False
    if STATE["cands"] is None:
        STATE["cands"] = candidates()
        print("Gemini candidates:", STATE["cands"][:6])
    last = None
    for use_search in ([True, False] if search else [False]):
        b = dict(body)
        if use_search:
            b["tools"] = [{"google_search": {}}]
        for model in list(STATE["cands"]):
            r = _post(model, b)
            if r.status_code in (404, 429, 503, 500):
                last = f"{model}: {r.status_code} {r.text[:200]}"
                print("skip model:", last.replace("\n", " ")[:200])
                continue
            if r.status_code >= 400:
                last = f"{model}: {r.status_code} {r.text[:300]}"
                if use_search and r.status_code in (400, 403):
                    break  # search grounding not allowed here: try without
                raise RuntimeError("Gemini API " + last)
            if search and not use_search:
                STATE["grounded"] = False
                print("WARNING: web search unavailable, post will be held for review")
            print("Gemini model used:", model, "| search:", use_search)
            parts = r.json()["candidates"][0]["content"]["parts"]
            return "".join(p.get("text", "") for p in parts)
    raise RuntimeError("Gemini: all models failed. Last: " + str(last))


def _json(text):
    text = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.M).strip()
    start, end = text.find("{"), text.rfind("}")
    return json.loads(text[start:end + 1])


def recent_summary(history, slot, n=25):
    rows = [h for h in history if h.get("slot") == slot][-n:]
    allr = history[-12:]
    return {
        "same_slot_recent_topics": [r.get("topic") for r in rows],
        "all_recent_headlines": [r.get("headline") for r in allr],
    }


def make_post(slot, history, today):
    prompt = (BRAND_RULES + "\nTODAY: " + today + "\nSTEP 1: Using search, check what Hindi-speaking fitness audiences "
              "in India/Nepal/Pakistan are asking about or what is trending right now in fitness/nutrition, and pick "
              "a topic that fits the brand and is scientifically sound. Trend is a hint, not an excuse for hype.\n"
              "AVOID repeating: " + json.dumps(recent_summary(history, slot), ensure_ascii=False)
              + "\nSTEP 2: " + SLOT_SPECS[slot] + CAPTION_SPEC)
    return _json(_call(prompt))


def review(slot, post):
    prompt = (BRAND_RULES + "\nYou are a strict fitness-science fact checker and editor. Check this post JSON: "
              "verify every exercise name, set/rep/rest range, nutrition number and any claim about a person "
              "using search. Fix errors, soften uncertain claims, fix Hinglish spelling, remove anything unsafe.\n"
              "Return JSON: {\"ok\": true/false, \"issues\": [str], \"post\": <corrected full post JSON in the "
              "same shape>}. ok=false only if the topic itself is unsafe or unverifiable.\nPOST:\n"
              + json.dumps(post, ensure_ascii=False))
    out = _json(_call(prompt, temperature=0.2))
    return bool(out.get("ok")), out.get("issues", []), out.get("post", post)
