#!/usr/bin/env python3
"""Prove that every example parses and runs as pasted: the files in the repository and the code blocks in its Markdown.

    python3 scripts/check_examples.py [--offline] [README.md ...]

Nothing here calls the API or needs a key. It checks that
  - every tracked *.py compiles, every *.mjs passes `node --check`, every *.sh passes `bash -n`
    (and `shellcheck` at warning level, when it is installed);
  - every fenced block in the Markdown files does too: python, bash / sh, javascript / js and json;
  - no example names a placeholder link (example.com and the like): an example is a file under `examples/` or
    `example_workflows/`, or a fenced block in the Markdown files;
  - every link an example names answers 200, and a link that ends in an image, video or audio extension
    is that kind of file by its first bytes. Links into the API itself (`/v1/...`) and the MCP server (`/mcp`) need a sign-in and are not fetched.
    `--offline` skips the fetching and keeps the rest;
  - every request body an example sends to `POST /v1/video/generations` is one its model takes (`MODELS` below): the
    fields, the resolution, the ratio, the seconds, the frames and the references. Every file under `examples/` sends
    one. A body is a Python dict literal, the object inside a JavaScript `JSON.stringify({...})`, or a shell `-d '{...}'`.

Standard library only. Exits non-zero and names each block, file or link that fails.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

FENCE = re.compile(r"^```([A-Za-z0-9_+-]*)[ \t]*\n(.*?)^```[ \t]*$", re.S | re.M)
SKIP_DIRS = {".git", "node_modules", ".venv", "__pycache__"}
EXAMPLE_DIRS = {"examples", "example_workflows"}
EXAMPLE_SUFFIXES = (".py", ".mjs", ".js", ".sh", ".json")
URL = re.compile(r"""https?://[^\s"'`<>\\)\]|]+""")
PLACEHOLDER_HOST = re.compile(
    r"(^|\.)(example\.(com|org|net)|example|test|invalid|localhost)$|^127\.|^0\.0\.0\.0$|your[-_]?(domain|site|host|bucket|cdn)"
)
USER_AGENT = "loopling-examples-check/1.0 (+https://github.com/loopling-ai)"
IMAGE, VIDEO, AUDIO = "an image", "a video", "an audio file"
KIND_OF = {
    ".jpg": IMAGE, ".jpeg": IMAGE, ".png": IMAGE, ".webp": IMAGE, ".gif": IMAGE, ".bmp": IMAGE,
    ".mp4": VIDEO, ".mov": VIDEO, ".m4v": VIDEO, ".webm": VIDEO,
    ".mp3": AUDIO, ".wav": AUDIO, ".m4a": AUDIO, ".aac": AUDIO, ".ogg": AUDIO, ".flac": AUDIO,
}


def tracked(suffix: str) -> list[str]:
    found = []
    for root, dirs, files in os.walk("."):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        found += [os.path.join(root, f) for f in files if f.endswith(suffix)]
    return sorted(found)


def run(cmd: list[str]) -> str:
    """'' when the command passes, else what it printed."""
    done = subprocess.run(cmd, capture_output=True, text=True)
    return "" if done.returncode == 0 else (done.stderr or done.stdout).strip()


def check_python(source: str, name: str) -> str:
    try:
        compile(source, name, "exec")
    except SyntaxError as err:
        return f"line {err.lineno}: {err.msg}"
    return ""


def check_with(tool: list[str], source: str, suffix: str) -> str:
    with tempfile.NamedTemporaryFile("w", suffix=suffix, delete=False, encoding="utf-8") as f:
        f.write(source)
    try:
        return run([*tool, f.name]).replace(f.name, "block")
    finally:
        os.unlink(f.name)


def check_block(lang: str, source: str, name: str) -> str | None:
    """'' when it parses, the reason when it does not, None when the language is not checked."""
    if lang in ("python", "py"):
        return check_python(source, name)
    if lang in ("bash", "sh", "shell"):
        return check_with(["bash", "-n"], source, ".sh")
    if lang in ("javascript", "js", "mjs"):
        return check_with(["node", "--check"], source, ".mjs")
    if lang == "json":
        try:
            json.loads(source)
        except ValueError as err:
            return str(err)
        return ""
    return None


def links_in(source: str) -> list[str]:
    """Every http(s) link in a piece of example code, without the punctuation that ends a sentence around it."""
    found = []
    for raw in URL.findall(source):
        link = raw.rstrip(".,;:")
        if any(mark in link for mark in ("$", "{", "}", "\u2026")):  # a template, filled in at run time
            continue
        if link not in found:
            found.append(link)
    return found


def is_placeholder(link: str) -> bool:
    return bool(PLACEHOLDER_HOST.search(urllib.parse.urlsplit(link).hostname or ""))


def is_api_call(link: str) -> bool:
    parts = urllib.parse.urlsplit(link)
    return parts.path in ("/v1", "/mcp") or parts.path.startswith("/v1/")


def kind_of_bytes(head: bytes) -> str:
    """What a file is by how it starts; '' when it is none of the kinds an example links."""
    if head[:3] == b"\xff\xd8\xff" or head[:8] == b"\x89PNG\r\n\x1a\n" or head[:6] in (b"GIF87a", b"GIF89a") or head[:2] == b"BM":
        return IMAGE
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return IMAGE
    if head[:4] == b"RIFF" and head[8:12] == b"WAVE":
        return AUDIO
    if head[4:8] == b"ftyp":
        return AUDIO if head[8:11] == b"M4A" else VIDEO
    if head[:4] == b"\x1a\x45\xdf\xa3":
        return VIDEO
    if head[:3] == b"ID3" or head[:4] in (b"OggS", b"fLaC") or (len(head) > 1 and head[0] == 0xFF and head[1] & 0xE0 == 0xE0):
        return AUDIO
    return ""


def fetch(link: str) -> str:
    """'' when the link answers 200 with the kind of file its name says, else the reason."""
    wanted = KIND_OF.get(os.path.splitext(urllib.parse.urlsplit(link).path)[1].lower(), "")
    why = ""
    for attempt in range(3):
        if attempt:
            time.sleep(2 * attempt)
        request = urllib.request.Request(link, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
        try:
            with urllib.request.urlopen(request, timeout=30) as answer:
                if answer.status != 200:
                    why = f"answers {answer.status}"
                    continue
                head = answer.read(64)
        except urllib.error.HTTPError as err:
            why = f"answers {err.code}"
            if err.code in (400, 401, 403, 404, 410):
                return why
            continue
        except (OSError, ValueError) as err:
            why = f"cannot be read ({err})"
            continue
        if wanted and kind_of_bytes(head) != wanted:
            return f"is not {wanted} by its first bytes"
        return ""
    return why


def example_files() -> list[str]:
    found = []
    for root, dirs, files in os.walk("."):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        if EXAMPLE_DIRS & set(root.split(os.sep)):
            found += [os.path.join(root, f) for f in files if f.endswith(EXAMPLE_SUFFIXES)]
    return sorted(found)


# ------------------------------------------------------------------ request bodies
# What POST /v1/video/generations takes from each model, as GET /v1/models states it (`constraints`). A body that breaks
# one would answer 400 before anything is charged.

RATIOS_PIXVERSE = ("21:9", "16:9", "3:2", "4:3", "1:1", "3:4", "2:3", "9:16")
RATIOS_KLING = ("21:9", "16:9", "1:1", "9:16")
MODELS = {
    "pixverse-v7": {
        "resolutions": ("480p", "720p", "1080p", "2k"), "ratios": RATIOS_PIXVERSE, "seconds": (4, 60), "prompt": 20_000,
        "last_frame": False, "references": {"reference_image_urls": 30, "reference_video_urls": 5, "reference_audio_urls": 5}, "total": 40,
    },
    "kling-4.0": {
        "resolutions": ("720p", "1080p"), "ratios": RATIOS_KLING, "seconds": (4, 30), "prompt": 11_000,
        "last_frame": True, "references": {"reference_image_urls": 10, "reference_video_urls": 5, "reference_audio_urls": 0}, "total": 15,
    },
}
FIELDS = {"model", "prompt", "aspect_ratio", "resolution", "duration", "generate_audio", "seed", "first_frame_url", "last_frame_url",
          "reference_image_urls", "reference_video_urls", "reference_audio_urls", "webhook_url", "metadata"}


def bodies_in_python(source: str) -> list[dict]:
    """Every dict literal with a `model` key whose values are all constants."""
    import ast

    try:
        tree = ast.parse(source)
    except SyntaxError:
        return []
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Dict) and any(isinstance(k, ast.Constant) and k.value == "model" for k in node.keys):
            try:
                found.append(ast.literal_eval(node))
            except ValueError:
                found.append({"model": "?", "_unreadable": True})
    return found


def bodies_in_shell(source: str) -> list[dict]:
    """Every JSON object a curl call sends with -d '...'."""
    found = []
    for raw in re.findall(r"(?:-d|--data(?:-raw)?)\s+'(\{.*?\})'", source, re.S):
        try:
            body = json.loads(raw)
        except ValueError:
            body = {"model": "?", "_unreadable": True}
        if "model" in body:
            found.append(body)
    return found


def js_object_to_json(text: str) -> str:
    """A plain JavaScript object literal (bare keys, single quotes, trailing commas) as JSON."""
    out, i = [], 0
    while i < len(text):
        ch = text[i]
        if ch == "'":
            j = i + 1
            buf = []
            while text[j] != "'":
                if text[j] == "\\":
                    buf.append(text[j + 1])
                    j += 2
                    continue
                buf.append(text[j])
                j += 1
            out.append(json.dumps("".join(buf)))
            i = j + 1
            continue
        if ch == '"':
            j = i + 1
            while text[j] != '"':
                j += 2 if text[j] == "\\" else 1
            out.append(text[i:j + 1])
            i = j + 1
            continue
        out.append(ch)
        i += 1
    joined = "".join(out)
    joined = re.sub(r"([{,]\s*)([A-Za-z_$][\w$]*)\s*:", r'\1"\2":', joined)
    return re.sub(r",(\s*[}\]])", r"\1", joined)


def bodies_in_js(source: str) -> list[dict]:
    """Every object literal inside JSON.stringify(...)."""
    found = []
    for start in [m.end() - 1 for m in re.finditer(r"JSON\.stringify\(\s*\{", source)]:
        depth, j = 0, start
        while j < len(source):
            depth += {"{": 1, "}": -1}.get(source[j], 0)
            if depth == 0:
                break
            j += 1
        try:
            body = json.loads(js_object_to_json(source[start:j + 1]))
        except (ValueError, IndexError):
            body = {"model": "?", "_unreadable": True}
        if "model" in body:
            found.append(body)
    return found


def bodies_in(lang: str, source: str) -> list[dict]:
    if lang in ("python", "py", ".py"):
        return bodies_in_python(source)
    if lang in ("bash", "sh", "shell", ".sh"):
        return bodies_in_shell(source)
    if lang in ("javascript", "js", "mjs", ".mjs", ".js"):
        return bodies_in_js(source)
    return []


def body_errors(body: dict) -> list[str]:
    """What the API would refuse in one body, by the rules above; [] when it takes it."""
    if body.get("_unreadable"):
        return ["the request body cannot be read as a literal"]
    model = MODELS.get(body.get("model"))
    if model is None:
        return [f"model must be one of {', '.join(MODELS)}, not {body.get('model')!r}"]
    errors = [f"unknown field: {key}" for key in body if key not in FIELDS]
    prompt = body.get("prompt")
    if not isinstance(prompt, str) or not prompt.strip() or len(prompt) > model["prompt"]:
        errors.append(f"prompt must be 1–{model['prompt']:,} characters")
    if body.get("resolution", "720p") not in model["resolutions"]:
        errors.append(f"resolution must be one of {', '.join(model['resolutions'])}, not {body.get('resolution')!r}")
    seconds, (shortest, longest) = body.get("duration", 5), model["seconds"]
    if not isinstance(seconds, int) or isinstance(seconds, bool) or not shortest <= seconds <= longest:
        errors.append(f"duration must be a whole number from {shortest} to {longest}, not {seconds!r}")
    if not isinstance(body.get("generate_audio", True), bool):
        errors.append("generate_audio must be true or false")
    first, last = body.get("first_frame_url"), body.get("last_frame_url")
    # An example always names its ratio beside a frame: the frame is cut to it.
    if body.get("aspect_ratio", None if first else "16:9") not in model["ratios"]:
        errors.append(f"aspect_ratio must be one of {', '.join(model['ratios'])}, not {body.get('aspect_ratio')!r}")
    if last and not model["last_frame"]:
        errors.append("the model takes no last_frame_url")
    if last and not first:
        errors.append("last_frame_url needs first_frame_url")
    counts = {}
    for field, most in model["references"].items():
        listed = body.get(field, [])
        counts[field] = len(listed) if isinstance(listed, list) else -1
        if not 0 <= counts[field] <= most:
            errors.append(f"{field} takes a list of at most {most}")
    if sum(counts.values()) > model["total"]:
        errors.append(f"at most {model['total']} references in all")
    if first and any(counts.values()):
        errors.append("a first frame and references cannot go together")
    if counts["reference_audio_urls"] and not counts["reference_image_urls"] and not counts["reference_video_urls"]:
        errors.append("reference audio needs a reference image or video beside it")
    links = [u for u in (first, last) if u] + [u for field in model["references"] for u in body.get(field, []) if isinstance(body.get(field), list)]
    errors += [f"{u!r} is not a public http(s) link" for u in links if not isinstance(u, str) or not re.match(r"https?://[^/\s]+/\S+$", u)]
    return errors


def check_bodies(argv: list[str]) -> tuple[list[str], int]:
    """Every request body in the example files and the Markdown blocks, by the API's rules; every example file sends one."""
    failures, checked = [], 0
    places: list[tuple[str, str, str]] = []  # (where, language, source)
    for path in example_files():
        with open(path, encoding="utf-8") as f:
            places.append((path, os.path.splitext(path)[1], f.read()))
    for path in argv or ["README.md"]:
        with open(path, encoding="utf-8") as f:
            text = f.read()
        for match in FENCE.finditer(text):
            places.append((f"{path}:{text.count(chr(10), 0, match.start()) + 1}", match.group(1).lower(), match.group(2)))
    for where, lang, source in places:
        bodies = bodies_in(lang, source)
        if not bodies and where.startswith(f".{os.sep}examples{os.sep}"):
            failures.append(f"{where}: sends no request body")
        for body in bodies:
            checked += 1
            failures += [f"{where}: {why}" for why in body_errors(body)]
    return failures, checked


def main(argv: list[str]) -> int:
    offline = "--offline" in argv
    argv = [a for a in argv if a != "--offline"]
    failures: list[str] = []
    checked = 0
    links: dict[str, list[str]] = {}  # link -> where an example names it

    for path in tracked(".py"):
        with open(path, encoding="utf-8") as f:
            why = check_python(f.read(), path)
        checked += 1
        if why:
            failures.append(f"{path}: {why}")
    for path in tracked(".mjs"):
        why = run(["node", "--check", path])
        checked += 1
        if why:
            failures.append(f"{path}: {why}")
    for path in tracked(".sh"):
        why = run(["bash", "-n", path])
        if not why and shutil.which("shellcheck"):
            why = run(["shellcheck", "--severity=warning", path])
        checked += 1
        if why:
            failures.append(f"{path}: {why}")
    for path in tracked(".json"):
        with open(path, encoding="utf-8") as f:
            try:
                json.load(f)
            except ValueError as err:
                failures.append(f"{path}: {err}")
        checked += 1

    for path in example_files():
        with open(path, encoding="utf-8") as f:
            for link in links_in(f.read()):
                links.setdefault(link, []).append(path)

    for path in argv or ["README.md"]:
        with open(path, encoding="utf-8") as f:
            text = f.read()
        for n, match in enumerate(FENCE.finditer(text), 1):
            lang, source = match.group(1).lower(), match.group(2)
            line = text.count("\n", 0, match.start()) + 1
            for link in links_in(source):
                links.setdefault(link, []).append(f"{path}:{line}")
            why = check_block(lang, source, f"{path}:{line}")
            if why is None:
                continue
            checked += 1
            if why:
                failures.append(f"{path}:{line} ({lang} block {n}): {why}")

    link_failures: list[str] = []
    fetched = 0
    for link, places in links.items():
        if is_placeholder(link):
            link_failures.append(f"{link} is a placeholder, so the example cannot run as pasted ({', '.join(places)})")
        elif not offline and not is_api_call(link):
            fetched += 1
            why = fetch(link)
            if why:
                link_failures.append(f"{link} {why} ({', '.join(places)})")

    body_failures, bodies = check_bodies(argv)

    for failure in failures:
        print(f"DOES NOT PARSE  {failure}", file=sys.stderr)
    for failure in link_failures:
        print(f"BAD LINK  {failure}", file=sys.stderr)
    for failure in body_failures:
        print(f"BAD REQUEST  {failure}", file=sys.stderr)
    print(f"{checked} files and blocks checked, {len(failures)} failed")
    print(f"{len(links)} links in examples, {fetched} fetched, {len(link_failures)} failed" + (" (offline: none fetched)" if offline else ""))
    print(f"{bodies} request bodies checked, {len(body_failures)} failed")
    return 1 if failures or link_failures or body_failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
