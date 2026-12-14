"""Publish images to Instagram (professional account) and a Facebook Page via the Meta Graph API.

Env: META_ACCESS_TOKEN (long-lived Page access token), IG_USER_ID, FB_PAGE_ID.
Images must be on a public URL when Meta fetches them (we use the raw.githubusercontent.com URL of
the committed files, so the GitHub repo must be public).
"""
import os
import time
import requests

GRAPH = "https://graph.facebook.com/v21.0"


def _tok():
    return os.environ["META_ACCESS_TOKEN"]


def _wait_url(url, tries=24):
    for _ in range(tries):
        try:
            if requests.head(url, timeout=15, allow_redirects=True).status_code == 200:
                return
        except requests.RequestException:
            pass
        time.sleep(5)
    raise RuntimeError("image URL not reachable: " + url)


def _check(r):
    if r.status_code >= 400:
        raise RuntimeError(f"Meta API error {r.status_code}: {r.text}")
    return r.json()


def _wait_container(cid, tries=30):
    for _ in range(tries):
        s = requests.get(f"{GRAPH}/{cid}", params={"fields": "status_code", "access_token": _tok()}, timeout=30).json()
        if s.get("status_code") == "FINISHED":
            return
        if s.get("status_code") == "ERROR":
            raise RuntimeError("container error: " + str(s))
        time.sleep(4)
    raise RuntimeError("container not ready in time")


def publish_instagram(urls, caption):
    ig = os.environ["IG_USER_ID"]
    for u in urls:
        _wait_url(u)
    if len(urls) == 1:
        c = _check(requests.post(f"{GRAPH}/{ig}/media", data={"image_url": urls[0], "caption": caption, "access_token": _tok()}, timeout=60))["id"]
    else:
        kids = []
        for u in urls[:10]:
            k = _check(requests.post(f"{GRAPH}/{ig}/media", data={"image_url": u, "is_carousel_item": "true", "access_token": _tok()}, timeout=60))["id"]
            kids.append(k)
        for k in kids:
            _wait_container(k)
        c = _check(requests.post(f"{GRAPH}/{ig}/media", data={"media_type": "CAROUSEL", "children": ",".join(kids), "caption": caption, "access_token": _tok()}, timeout=60))["id"]
    _wait_container(c)
    res = _check(requests.post(f"{GRAPH}/{ig}/media_publish", data={"creation_id": c, "access_token": _tok()}, timeout=60))
    print("Instagram published:", res)


def publish_facebook(urls, caption):
    page = os.environ["FB_PAGE_ID"]
    if len(urls) == 1:
        res = _check(requests.post(f"{GRAPH}/{page}/photos", data={"url": urls[0], "caption": caption, "access_token": _tok()}, timeout=60))
    else:
        ids = []
        for u in urls[:10]:
            pid = _check(requests.post(f"{GRAPH}/{page}/photos", data={"url": u, "published": "false", "access_token": _tok()}, timeout=60))["id"]
            ids.append(pid)
        data = {"message": caption, "access_token": _tok()}
        for i, pid in enumerate(ids):
            data[f"attached_media[{i}]"] = '{"media_fbid":"%s"}' % pid
        res = _check(requests.post(f"{GRAPH}/{page}/feed", data=data, timeout=60))
    print("Facebook published:", res)
