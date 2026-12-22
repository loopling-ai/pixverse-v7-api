#!/bin/bash
# Needs LOOPLING_API_KEY, curl and jq.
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
