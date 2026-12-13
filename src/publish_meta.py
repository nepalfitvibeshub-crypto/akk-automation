import os, sys, time
from pathlib import Path
import requests

PAGE_ID = os.environ.get("META_PAGE_ID", "").strip()
PAGE_TOKEN = os.environ.get("META_PAGE_ACCESS_TOKEN", "").strip()
IG_ID = os.environ.get("META_IG_USER_ID", "").strip()
VERSION = os.environ.get("META_GRAPH_VERSION", "v23.0").strip() or "v23.0"
GRAPH = f"https://graph.facebook.com/{VERSION}"

missing = [k for k,v in {
    "META_PAGE_ID": PAGE_ID,
    "META_PAGE_ACCESS_TOKEN": PAGE_TOKEN,
    "META_IG_USER_ID": IG_ID,
}.items() if not v]
if missing:
    sys.exit("Missing GitHub Actions secrets: " + ", ".join(missing) + ". Add them in repository Settings > Secrets and variables > Actions.")

caption = Path("output/latest.txt").read_text(encoding="utf-8").strip()
# The repository is public; this stable raw URL is updated by the workflow before publishing.
image_url = "https://raw.githubusercontent.com/nepalfitvibeshub-crypto/akk-automation/main/archive/latest.png"

def post(path, data):
    response = requests.post(f"{GRAPH}/{path}", data=data, timeout=60)
    try:
        payload = response.json()
    except Exception:
        response.raise_for_status()
        raise
    if not response.ok or "error" in payload:
        raise RuntimeError(f"Meta API error for {path}: {payload}")
    return payload

# Facebook Page photo post
fb = post(f"{PAGE_ID}/photos", {
    "url": image_url,
    "caption": caption,
    "access_token": PAGE_TOKEN,
})
print("Facebook Page post published:", fb.get("post_id") or fb.get("id"))

# Instagram: create media container, then publish it.
ig_container = post(f"{IG_ID}/media", {
    "image_url": image_url,
    "caption": caption,
    "access_token": PAGE_TOKEN,
})
creation_id = ig_container.get("id")
if not creation_id:
    raise RuntimeError(f"Instagram container ID missing: {ig_container}")
# Give Meta time to fetch/process the public image.
for attempt in range(6):
    time.sleep(10)
    status = requests.get(f"{GRAPH}/{creation_id}", params={
        "fields": "status_code",
        "access_token": PAGE_TOKEN,
    }, timeout=30)
    status.raise_for_status()
    state = status.json().get("status_code")
    if state == "FINISHED":
        break
    if state in ("ERROR", "EXPIRED"):
        raise RuntimeError(f"Instagram media processing failed: {status.json()}")
else:
    raise RuntimeError("Instagram media processing did not finish in time.")
ig = post(f"{IG_ID}/media_publish", {
    "creation_id": creation_id,
    "access_token": PAGE_TOKEN,
})
print("Instagram post published:", ig.get("id"))
