"""PixVerse V7 from images, a video and audio it follows. Needs LOOPLING_API_KEY and the requests package.

Up to 40 references: 30 images, 5 videos and 5 audio files, each a public http(s) URL.
Each reference clip or sound runs 3-30 s; videos 30 s in all, audio 30 s in all. Audio needs an image or a video beside it.
A reference video's seconds bill at the clip's rate; images and audio add nothing.
The files here are ones we host (two images, a 4-second clip and its sound): put your own links in their place.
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
        "prompt": "The hot-air balloon in the first image drifts along the sea cliff in the second, with the camera move of the clip and the burner and gulls of the recording",
        "reference_image_urls": [
            "https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/balloon.webp",
            "https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/sea-cliff.webp",
        ],
        "reference_video_urls": ["https://raw.githubusercontent.com/loopling-ai/muse-video-2-api/main/assets/muse-video-2-balloon-sea-cliff.mp4"],
        "reference_audio_urls": ["https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/burner-and-gulls.mp3"],
        "aspect_ratio": "16:9",
        "resolution": "480p",
        "duration": 5,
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

with open("balloon.mp4", "wb") as f:
    f.write(requests.get(gen["video"]["url"]).content)
