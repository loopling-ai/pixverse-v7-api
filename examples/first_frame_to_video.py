"""PixVerse V7 from a first frame. Needs LOOPLING_API_KEY and the requests package.

The clip opens on the image at first_frame_url, a public http(s) image, cut to the aspect_ratio you send.
PixVerse V7 takes no last frame, and no references beside a first frame.
The one here is a still we host: put your own link in its place.
"""
import os
import time

import requests

API = "https://loopling.ai/v1/video/generations"
HEADERS = {"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"}

res = requests.post(
    API,
    headers=HEADERS,
    json={
        "model": "pixverse-v7",
        "prompt": "The paper boat drifts across the puddle as rain begins to fall and the neon reflections ripple",
        "first_frame_url": "https://raw.githubusercontent.com/loopling-ai/seedance-2.5-api/main/assets/seedance-2.5-flash-paper-boat.webp",
        "aspect_ratio": "16:9",
        "resolution": "480p",
        "duration": 4,
    },
)
res.raise_for_status()
generation_id = res.json()["id"]
print("Submitted", generation_id)

while True:
    poll = requests.get(f"{API}/{generation_id}", headers=HEADERS)
    if poll.status_code >= 429:  # on a 429 or a 5xx, read again
        time.sleep(5)
        continue
    poll.raise_for_status()
    gen = poll.json()
    if gen["status"] == "succeeded":
        break
    if gen["status"] in ("failed", "cancelled"):
        raise RuntimeError((gen.get("error") or {}).get("message", gen["status"]))
    time.sleep(5)

with open("boat-from-image.mp4", "wb") as f:
    f.write(requests.get(gen["video"]["url"]).content)
