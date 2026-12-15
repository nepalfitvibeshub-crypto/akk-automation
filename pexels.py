"""Optional real photos from Pexels (free licence, no attribution required).

Needs PEXELS_API_KEY (free at https://www.pexels.com/api/). Without it, or on any error, the renderer
uses its own vector icons / art, so a post is never blocked by a missing photo.
"""
import hashlib
import os
import pathlib

import requests

API = "https://api.pexels.com/v1/search"


def fetch(query, out_path, seed, used=(), orientation="portrait", size="large2x"):
    """Download one photo for `query`; return its Pexels id (str) or None."""
    key = os.environ.get("PEXELS_API_KEY")
    if not key or not query:
        return None
    try:
        r = requests.get(API, headers={"Authorization": key},
                         params={"query": query, "per_page": 15, "orientation": orientation}, timeout=30)
        r.raise_for_status()
        photos = [p for p in r.json().get("photos", []) if str(p["id"]) not in set(used)]
        if not photos:
            return None
        n = int(hashlib.md5((seed + query).encode()).hexdigest(), 16) % min(len(photos), 8)
        pick = photos[n]
        img = requests.get(pick["src"].get(size) or pick["src"]["large"], timeout=60)
        img.raise_for_status()
        pathlib.Path(out_path).write_bytes(img.content)
        return str(pick["id"])
    except Exception as exc:  # noqa: BLE001
        print("pexels failed for", repr(query), "->", exc)
        return None
