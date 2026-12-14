"""Optional free image generation for the 3D exercise slides via Cloudflare Workers AI.

Needs CF_ACCOUNT_ID and CF_API_TOKEN (free Cloudflare account). If they are missing, or generation
fails, the slide is left as a placeholder and the post is held back (never published without images).
Free-tier limits change: check Cloudflare's pricing page. Always eyeball the exercise form
before enabling AUTO_POST for 3D posts: AI models often draw wrong anatomy.
"""
import base64
import os
import requests

MODEL = os.environ.get("CF_IMAGE_MODEL", "@cf/black-forest-labs/flux-1-schnell")


def generate(prompt, out_path):
    acc = os.environ.get("CF_ACCOUNT_ID")
    tok = os.environ.get("CF_API_TOKEN")
    if not acc or not tok:
        return False
    try:
        r = requests.post(
            f"https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/{MODEL}",
            headers={"Authorization": f"Bearer {tok}"},
            json={"prompt": prompt, "steps": 4}, timeout=120)
        r.raise_for_status()
        b64 = r.json()["result"]["image"]
        with open(out_path, "wb") as f:
            f.write(base64.b64decode(b64))
        return True
    except Exception as exc:  # noqa: BLE001
        print("imagegen failed:", exc)
        return False
