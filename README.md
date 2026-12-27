# PixVerse V7 API

PixVerse V7 costs <!-- prices:start line model=pixverse-v7 -->$0.0273 a second at 480p, $0.0547 at 720p, $0.1095 at 1080p and $0.2053 at 2K<!-- prices:end -->, pay as you go, sound on or off at the same price. <!-- prices:start below model=pixverse-v7 -->23%<!-- prices:end --> below official pay as you go, <!-- prices:start below model=pixverse-v7 tier=volume_20k -->29%<!-- prices:end --> from $5,000 of top-ups in 30 days. PixVerse's own API price: $0.0356, $0.0711, $0.1422 and $0.2667 (read December 21, 2026).

**Up to 60 seconds in one request. Up to 2K.**
PixVerse V7 by REST API: a prompt, a first frame, or up to 40 images, videos and sounds it follows, in; an MP4 with sound out. One key, three calls.

[In Claude Code, Codex and Cursor](#pixverse-v7-mcp-server-for-claude-code-codex-and-cursor) · [Get a key](https://loopling.ai/developers/keys) · [Model page](https://loopling.ai/developers/models/pixverse-v7) · [Every price](https://loopling.ai/developers/pricing) · [API docs](https://loopling.ai/developers/docs/create-video-generation)

## PixVerse V7 API price per second

<!-- prices:start table models=pixverse-v7 -->
| Model | `model` | 480p | 720p | 1080p | 2K | Length |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| PixVerse V7 | `pixverse-v7` | $0.0273 | $0.0547 | $0.1095 | $0.2053 | 4–60 s |

US dollars per second of video, pay as you go, audio included. From [`/v1/models`](https://loopling.ai/v1/models), read on December 26, 2026.
<!-- prices:end -->

A 5-second clip: <!-- prices:start clip5 model=pixverse-v7 -->$0.14 at 480p, $0.28 at 720p, $0.55 at 1080p and $1.03 at 2K<!-- prices:end -->. A minute, in one clip: <!-- prices:start clip model=pixverse-v7 seconds=60 -->$1.64 at 480p, $3.29 at 720p, $6.57 at 1080p and $12.32 at 2K<!-- prices:end -->.
A reference video adds its seconds at the clip's own rate. A first frame, a reference image or a reference sound adds nothing.

<!-- prices:start volume model=pixverse-v7 -->
| Paid top-ups in the last 30 days | Below list | 480p | 720p | 1080p | 2K |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pay as you go | 23% | $0.0273 | $0.0547 | $0.1095 | $0.2053 |
| From $1,000 | 26% | $0.0263 | $0.0526 | $0.1052 | $0.1973 |
| From $5,000 | 29% | $0.0252 | $0.0504 | $0.1009 | $0.1893 |

PixVerse V7, US dollars per second. Rates by what the account paid in top-ups in the 30 days before each request, applied from the next request and stepping back when the sum falls under a line. From $20,000 a month: custom pricing, quoted in writing by email. From [`/v1/models`](https://loopling.ai/v1/models), read on December 26, 2026.
<!-- prices:end -->

The percentages are measured against PixVerse's own API price for V7: 8, 16, 32 and 60 credits a second at 225 credits a dollar, read December 21, 2026 on [PixVerse's pricing page](https://docs.platform.pixverse.ai/pixverse-api-pricing-2394995m0).

The live list, no key needed:

```bash
curl https://loopling.ai/v1/models
```

## At a glance

| | PixVerse V7 |
| --- | --- |
| `model` | `pixverse-v7` |
| Length | 4–60 s, whole seconds (5 when you leave it out) |
| Resolution | `480p`, `720p`, `1080p` or `2k` (`720p` when you leave it out) |
| Aspect ratio | `21:9`, `16:9`, `3:2`, `4:3`, `1:1`, `3:4`, `2:3`, `9:16`, or `adaptive` with a first frame |
| Starts from | Text, a first frame, or references |
| References | Up to 40: 30 images, 5 videos, 5 audio. A first frame or references, not both |
| Reference clips and sounds | 3–30 s each, 30 s of each in all |
| Images | Up to 20 MB each, 300–6,000 px a side |
| Prompt | Always required, up to <!-- prices:start chars model=pixverse-v7 -->20,000<!-- prices:end --> characters |
| Sound | On, unless you send `generate_audio: false` |

## What it does not take

Each of these answers `400` before anything is charged, with a sentence that says what to send instead.

- **No last frame.** PixVerse doesn't offer one on V7, so `last_frame_url` is refused. Say in the prompt how the clip ends.
- **No first frame beside references.** Choose one, or send the frame as one of `reference_image_urls`.
- **No reference audio on its own.** Send an image or a video with it.
- **No 4K.** `2k` at most.
- **No edit, no extend, no draft.** PixVerse V7 makes new clips only. Seedance 2.6 edits and extends: [seedance-2.6-api](https://github.com/loopling-ai/seedance-2.6-api).
- **No clip without a prompt.** A frame or a reference alone is not enough.

Every model's limits: [Models & pricing](https://loopling.ai/developers/docs/models).

## Quickstart

### PixVerse V7 MCP server for Claude Code, Codex and Cursor

Add our MCP server, sign in with your browser, and ask for a clip in the chat, from words or from your own pictures. You need no API key, only one top-up, from $10.

```bash
claude mcp add --transport http --scope user loopling https://loopling.ai/mcp  # Claude Code
codex mcp add loopling --url https://loopling.ai/mcp  # Codex
```

Cursor, Gemini CLI, Claude's chat, and how to set what each may spend: [video and image generation MCP server](https://github.com/loopling-ai/video-generation-mcp).

### PixVerse V7 from your own code

You need a loopling account with one completed top-up, then a key from [API keys](https://loopling.ai/developers/keys). Set it as `LOOPLING_API_KEY`.

As pasted, each quickstart makes one 5-second clip at 720p: <!-- prices:start cost model=pixverse-v7 resolution=720p seconds=5 -->$0.28<!-- prices:end -->. Send `"resolution": "2k"` and it costs <!-- prices:start cost model=pixverse-v7 resolution=2k seconds=5 -->$1.03<!-- prices:end -->; send `"duration": 60` for the full minute.

### curl

```bash
# 1. Submit and keep the id (jq reads the JSON).
R=$(curl -s https://loopling.ai/v1/video/generations \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "pixverse-v7",
    "prompt": "A paper lantern drifts over a night harbour, the camera low over the water; soft waves and a distant bell.",
    "aspect_ratio": "16:9",
    "resolution": "720p",
    "duration": 5
  }')
ID=$(echo "$R" | jq -r '.id // empty')
[ -n "$ID" ] || echo "$R"

# 2. Poll every 5 seconds while it is queued or running.
s=${ID:+queued}
while [ "$s" = queued ] || [ "$s" = running ]; do
  sleep 5
  s=$(curl -s https://loopling.ai/v1/video/generations/$ID \
    -H "Authorization: Bearer $LOOPLING_API_KEY" | jq -r '.status // .error.message')
done

# 3. Download the MP4, or say how it ended.
[ "$s" = succeeded ] && curl -fL https://loopling.ai/v1/video/generations/$ID/content \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -o lantern.mp4
[ -z "$ID" ] || [ "$s" = succeeded ] || echo "Generation $ID ended: $s"
```

### Python

```python
import os
import time

import requests

API = "https://loopling.ai/v1/video/generations"
HEADERS = {"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"}

# 1. Submit
res = requests.post(
    API,
    headers=HEADERS,
    json={
        "model": "pixverse-v7",
        "prompt": "A paper lantern drifts over a night harbour, the camera low over the water; soft waves and a distant bell.",
        "aspect_ratio": "16:9",
        "resolution": "720p",
        "duration": 5,
    },
)
res.raise_for_status()
generation_id = res.json()["id"]

# 2. Poll
while True:
    poll = requests.get(f"{API}/{generation_id}", headers=HEADERS)
    poll.raise_for_status()
    gen = poll.json()
    if gen["status"] == "succeeded":
        break
    if gen["status"] in ("failed", "cancelled"):
        raise RuntimeError((gen.get("error") or {}).get("message", gen["status"]))
    time.sleep(5)

# 3. Download. The link is valid for 7 days.
with open("lantern.mp4", "wb") as f:
    f.write(requests.get(gen["video"]["url"]).content)
```

### Node

Node 18 or later. No package to install.

```javascript
import fs from 'node:fs'

const API = 'https://loopling.ai/v1/video/generations'
const key = process.env.LOOPLING_API_KEY
if (!key) throw new Error('Set LOOPLING_API_KEY first.')
const headers = { Authorization: `Bearer ${key}` }

// 1. Submit
const res = await fetch(API, {
  method: 'POST',
  headers: { ...headers, 'Content-Type': 'application/json' },
  body: JSON.stringify({
    model: 'pixverse-v7',
    prompt: 'A paper lantern drifts over a night harbour, the camera low over the water; soft waves and a distant bell.',
    aspect_ratio: '16:9',
    resolution: '720p',
    duration: 5,
  }),
})
const generation = await res.json()
if (!res.ok) throw new Error(generation.error?.message ?? `HTTP ${res.status}`)

// 2. Poll
let gen
for (;;) {
  const poll = await fetch(`${API}/${generation.id}`, { headers })
  gen = await poll.json()
  if (!poll.ok) throw new Error(gen.error?.message ?? `HTTP ${poll.status}`)
  if (gen.status === 'succeeded') break
  if (gen.status === 'failed' || gen.status === 'cancelled') throw new Error(gen.error?.message ?? gen.status)
  await new Promise((r) => setTimeout(r, 5000))
}

// 3. Download. The link is valid for 7 days.
const file = await fetch(gen.video.url)
await fs.promises.writeFile('lantern.mp4', Buffer.from(await file.arrayBuffer()))
```

### From a first frame, in Python

Send a public image URL as `first_frame_url`. The clip opens on it. Send `aspect_ratio` too: the frame is cut to that shape, from its centre.

```python
import os

import requests

res = requests.post(
    "https://loopling.ai/v1/video/generations",
    headers={"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"},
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
print(res.json()["id"])  # poll it as in the quickstart
```

As pasted, 4 seconds at 480p: <!-- prices:start cost model=pixverse-v7 resolution=480p seconds=4 -->$0.11<!-- prices:end -->. The frame is a still we host; put your own link in its place.

### From images, a video and a sound, in Python

Images set who and what, a video sets the motion, audio sets the sound. Each is a public `http` or `https` URL. Say in the prompt what each one is.

```python
import os

import requests

res = requests.post(
    "https://loopling.ai/v1/video/generations",
    headers={"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"},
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
print(res.json()["id"])  # poll it as in the quickstart
```

As pasted, 5 seconds at 480p beside a 4-second reference clip, whose seconds bill at the clip's rate: <!-- prices:start cost model=pixverse-v7 resolution=480p seconds=9 -->$0.25<!-- prices:end -->. The two images, the clip and its sound are files we host; put your own links in their place.

## Examples

The same code as files: [`quickstart.sh`](examples/quickstart.sh), [`quickstart.py`](examples/quickstart.py), [`quickstart.mjs`](examples/quickstart.mjs), [`first_frame_to_video.py`](examples/first_frame_to_video.py) and [`references_to_video.py`](examples/references_to_video.py).

## Questions

### What is PixVerse V7?

PixVerse V7 is PixVerse's video model. It turns text, a first frame or up to 40 references into a clip of 4–60 seconds at up to 2K, with sound on or off. On the loopling API, its model id is `pixverse-v7`.

### What does the PixVerse V7 API cost per second?

Pay as you go, PixVerse V7 costs <!-- prices:start line model=pixverse-v7 -->$0.0273 a second at 480p, $0.0547 at 720p, $0.1095 at 1080p and $0.2053 at 2K<!-- prices:end -->, with sound or without. Each clip is billed per delivered second, rounded up to the cent once.

### How much below PixVerse's own price is it?

<!-- prices:start below model=pixverse-v7 -->23%<!-- prices:end --> pay as you go. From $1,000 of top-ups in 30 days, <!-- prices:start below model=pixverse-v7 tier=volume_5k -->26%<!-- prices:end -->; from $5,000, <!-- prices:start below model=pixverse-v7 tier=volume_20k -->29%<!-- prices:end -->. PixVerse's own API price for V7 is $0.0356 a second at 480p, $0.0711 at 720p, $0.1422 at 1080p and $0.2667 at 2K (read December 21, 2026).

### What does a 5-second, 10-second or one-minute PixVerse V7 video cost?

A 5-second clip costs <!-- prices:start clip model=pixverse-v7 seconds=5 -->$0.14 at 480p, $0.28 at 720p, $0.55 at 1080p and $1.03 at 2K<!-- prices:end -->. A 10-second clip costs <!-- prices:start clip model=pixverse-v7 seconds=10 -->$0.28 at 480p, $0.55 at 720p, $1.10 at 1080p and $2.06 at 2K<!-- prices:end -->. One minute, in one clip, costs <!-- prices:start clip model=pixverse-v7 seconds=60 -->$1.64 at 480p, $3.29 at 720p, $6.57 at 1080p and $12.32 at 2K<!-- prices:end -->. Pay as you go.

### What does $10 buy?

About <!-- prices:start buys model=pixverse-v7 usd=10 -->366 seconds at 480p, 182 at 720p, 91 at 1080p or 48 at 2K<!-- prices:end -->. $10 is the smallest top-up.

### How do I get a PixVerse V7 API key?

Sign in at [loopling.ai](https://loopling.ai/developers/keys) with Google or an emailed link, make one top-up, and create a key. No waitlist and no contract. Then send `"model": "pixverse-v7"` to `POST /v1/video/generations`.

### How long can a PixVerse V7 clip be, and at what resolution?

4 to 60 seconds, in whole seconds, in one request, at <!-- prices:start sizes model=pixverse-v7 -->480p, 720p, 1080p and 2K<!-- prices:end -->, in eight fixed aspect ratios from `21:9` to `9:16`, or `adaptive` with a first frame.

### How many references does PixVerse V7 take?

Up to 40 in one request: 30 images, 5 videos and 5 audio files. Each reference clip or sound runs 3–30 s; the videos together 30 s at most, and the audio together 30 s at most. Audio needs an image or a video beside it.

### Can PixVerse V7 start from an image, or end on one?

It starts from one: send it as `first_frame_url`, with a prompt. It takes no last frame, because PixVerse doesn't offer one on V7.

### Can I turn the sound off?

Yes: `"generate_audio": false`. The price is the same.

### Can I call PixVerse V7 from Python or ComfyUI?

Yes. From Python, send `POST /v1/video/generations` with `"model": "pixverse-v7"` and poll the id it returns: the [Python quickstart](#python) above is the whole script, and the [Python guide](https://loopling.ai/developers/docs/python) has more. In ComfyUI, the loopling Video nodes ([comfyui-loopling-video](https://github.com/loopling-ai/comfyui-loopling-video)) list `pixverse-v7` in their model dropdown and run on the same API key.

### Can PixVerse V7 edit or extend a clip?

Not on this API: it makes new clips only. Seedance 2.6 does both, on the same key.

### Is PixVerse V7 on OpenRouter?

It was not in OpenRouter's list of video models on December 25, 2026. Code written for OpenRouter runs here: send the same request to `https://loopling.ai/v1/videos`, with a loopling key and `"model": "pixverse-v7"`. [Step by step](https://github.com/loopling-ai/openai-compatible-video-api/blob/main/docs/openrouter-video-generation-alternative.md).

### Can I keep my Replicate code with PixVerse V7?

Yes. Change the address and the key. The model keeps its name. [From Replicate](https://github.com/loopling-ai/openai-compatible-video-api/blob/main/docs/replicate-alternative-for-video-generation.md)

### Can I call PixVerse V7 with the OpenAI SDK?

Yes. Set the address, the key and the model:

```python
import os

from openai import OpenAI

client = OpenAI(base_url="https://loopling.ai/v1", api_key=os.environ["LOOPLING_API_KEY"])
video = client.videos.create_and_poll(
    model="pixverse-v7",
    prompt="A paper lantern drifting over a night harbour, slow dolly in",
    seconds="8",
    size="1280x720",
)
client.videos.download_content(video.id).write_to_file("lantern.mp4")
```

As pasted: 8 seconds at 720p, <!-- prices:start cost model=pixverse-v7 resolution=720p seconds=8 -->$0.44<!-- prices:end -->.

## What you don't pay for

- A failed generation. It reads `failed` with `ink_charged: 0`.
- A deposit or a processing fee.
- Credit that expires. Yours doesn't.

Clips carry no watermark and are kept until you delete them.

## Same key, other models

<!-- prices:start siblings self=pixverse-v7 -->
| Model | `model` | From, per second | Length | Code |
| --- | --- | ---: | --- | --- |
| Gemini Omni 1.2 Flash | `omni-1.2-flash` | $0.0535 at 720p | 3–15 s | [Model page](https://loopling.ai/developers/models/omni-1.2-flash) |
| Seedance 2.6 | `seedance-2.6` | $0.1945 at 720p | 4–30 s | [seedance-2.6-api](https://github.com/loopling-ai/seedance-2.6-api) |
| Seedance 2.6 Flash | `seedance-2.6-flash` | $0.0384 at 480p | 4–30 s | [seedance-2.6-api](https://github.com/loopling-ai/seedance-2.6-api) |
| Muse Video 2 | `muse-video-2` | $0.0616 at 720p | 4–30 s | [muse-video-2-api](https://github.com/loopling-ai/muse-video-2-api) |
| Kling 4.5 | `kling-4.5` | $0.0377 at 480p | 3–45 s | [kling-4.5-api](https://github.com/loopling-ai/kling-4.5-api) |
| Kling 4.0 | `kling-4.0` | $0.1208 at 720p | 4–30 s | [kling-4.0-api](https://github.com/loopling-ai/kling-4.0-api) |
| Seedance 2.0 Mini | `seedance-2.0-mini` | $0.0270 at 480p | 4–15 s | [seedance-2.0-api](https://github.com/loopling-ai/seedance-2.0-api) |
| HappyWan | `happywan` | $0.0385 at 480p | 2–45 s | [happywan-api](https://github.com/loopling-ai/happywan-api) |
| MAGI-2 | `magi-2` | $0.0616 at 1080p | 4–30 s | [magi-2-api](https://github.com/loopling-ai/magi-2-api) |
| Seedance 2.5 Flash | `seedance-2.5-flash` | $0.0517 at 480p | 4–30 s | [seedance-2.5-api](https://github.com/loopling-ai/seedance-2.5-api) |
| Seedance 2.5 | `seedance-2.5` | $0.0791 at 480p | 4–30 s | [seedance-2.5-api](https://github.com/loopling-ai/seedance-2.5-api) |
| Seedance 2.0 | `seedance-2.0` | $0.0541 at 480p | 4–15 s | [seedance-2.0-api](https://github.com/loopling-ai/seedance-2.0-api) |
| Seedance 2.0 Fast | `seedance-2.0-fast` | $0.0433 at 480p | 4–15 s | [seedance-2.0-api](https://github.com/loopling-ai/seedance-2.0-api) |

All of them as ComfyUI nodes: [comfyui-loopling-video](https://github.com/loopling-ai/comfyui-loopling-video). The finished film from your script or a brief, on the same key: [loopling 1.1](https://github.com/loopling-ai/ai-film-generator-api). From [`/v1/models`](https://loopling.ai/v1/models), read on December 26, 2026.
<!-- prices:end -->

---

loopling is an independent API provider, not affiliated with the models' makers.
