"""Voice (edge-tts), Pexels downloads and ffmpeg rendering. FAKE_MEDIA=1 is only for offline testing."""
import asyncio
import os
import random
import subprocess
import time

import requests

FAKE = os.getenv("FAKE_MEDIA") == "1"
VOICES = ["en-US-JennyNeural", "en-US-AriaNeural"]
VCODEC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p"]
ACODEC = ["-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2"]
AFMT = "aresample=44100,aformat=channel_layouts=stereo"


def run(cmd):
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if r.returncode != 0:
        raise RuntimeError("Command failed: " + " ".join(cmd[:6]) + "\n" + r.stderr[-1500:])
    return r.stdout


def probe(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).strip())


# ------------------------------------------------------------------ voice
async def _tts(text, path, voice):
    import edge_tts
    await edge_tts.Communicate(text, voice, rate="-2%").save(path)


def tts(text, path, voice):
    if FAKE:
        secs = max(1.0, len(text.split()) / 2.7)
        run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"sine=frequency=220:duration={secs:.2f}", "-c:a", "libmp3lame", path])
        return
    last = None
    for attempt in range(4):
        try:
            asyncio.run(_tts(text, path, voice))
            if os.path.getsize(path) > 1000:
                return
        except Exception as e:
            last = e
        time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"TTS failed: {last}")


def concat_audio(paths, out):
    inputs, fl = [], []
    for i, p in enumerate(paths):
        inputs += ["-i", p]
        fl.append(f"[{i}:a]{AFMT}[a{i}]")
    fc = ";".join(fl) + ";" + "".join(f"[a{i}]" for i in range(len(paths))) + f"concat=n={len(paths)}:v=0:a=1[a]"
    run(["ffmpeg", "-y", *inputs, "-filter_complex", fc, "-map", "[a]", "-c:a", "libmp3lame", out])


def make_countdown(workdir, voice):
    parts = []
    for i, w in enumerate(["Five.", "Four.", "Three.", "Two.", "One."]):
        raw = os.path.join(workdir, f"cd_raw{i}.mp3")
        padded = os.path.join(workdir, f"cd{i}.mp3")
        tts(w, raw, voice)
        run(["ffmpeg", "-y", "-i", raw, "-af", f"{AFMT},apad=whole_dur=1.0", "-t", "1.0", "-c:a", "libmp3lame", padded])
        parts.append(padded)
    out = os.path.join(workdir, "countdown.mp3")
    concat_audio(parts, out)
    return out


# ------------------------------------------------------------------ pexels
def fetch_clips(query, n, used, rng, dest, prefix):
    """Download n landscape clips. Returns list of (id, path)."""
    if FAKE:
        res = []
        for i in range(n):
            vid = 10 ** 6 + rng.randint(0, 10 ** 6)
            path = os.path.join(dest, f"{prefix}_{i}.mp4")
            color = rng.choice(["0x7a5230", "0xd0a060", "0x404040"])
            run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c={color}:s=1280x720:d=6:r=24,noise=alls=20:allf=t",
                 "-c:v", "libx264", "-pix_fmt", "yuv420p", path])
            res.append((vid, path))
        return res
    key = os.environ["PEXELS_API_KEY"]
    got = []
    attempts = 0
    while len(got) < n and attempts < 6:
        attempts += 1
        page = rng.randint(1, 4) if attempts <= 3 else rng.randint(1, 8)
        r = requests.get("https://api.pexels.com/videos/search", headers={"Authorization": key},
                         params={"query": query, "orientation": "landscape", "per_page": 40, "page": page}, timeout=30)
        if r.status_code == 429:
            time.sleep(20)
            continue
        r.raise_for_status()
        vids = [v for v in r.json().get("videos", []) if v["id"] not in used and 5 <= v.get("duration", 0) <= 45
                and v["id"] not in [g[0] for g in got]]
        rng.shuffle(vids)
        for v in vids:
            files = [f for f in v.get("video_files", []) if f.get("file_type") == "video/mp4" and (f.get("width") or 0) >= 900]
            if not files:
                continue
            f = min(files, key=lambda x: abs((x.get("width") or 0) - 1280))
            path = os.path.join(dest, f"{prefix}_{len(got)}.mp4")
            try:
                with requests.get(f["link"], stream=True, timeout=90) as dl:
                    dl.raise_for_status()
                    with open(path, "wb") as fh:
                        for chunk in dl.iter_content(1 << 20):
                            fh.write(chunk)
                got.append((v["id"], path))
            except Exception as e:
                print("download failed:", str(e)[:100])
                continue
            if len(got) >= n:
                break
    if len(got) < n:
        raise RuntimeError(f"Could not get {n} clips for '{query}'")
    return got


def extract_frame(clip, out):
    run(["ffmpeg", "-y", "-ss", "0.5", "-i", clip, "-frames:v", "1", "-q:v", "2", out])


# ------------------------------------------------------------------ segments
def seg_image(img, audio, out, tail=0.6):
    dur = probe(audio) + tail
    fc = ("[0:v]scale=1280:720,format=yuv420p,fps=24[v];"
          f"[1:a]{AFMT},apad=pad_dur={tail}[a]")
    run(["ffmpeg", "-y", "-loop", "1", "-framerate", "24", "-i", img, "-i", audio, "-filter_complex", fc,
         "-map", "[v]", "-map", "[a]", "-t", f"{dur:.2f}", *VCODEC, "-tune", "stillimage", *ACODEC, out])
    return probe(out)


def seg_clips(clips, audio, out, overlay=None, tail=0.6):
    dur = probe(audio) + tail
    per = dur / len(clips) + 0.05
    inputs, fl = [], []
    for i, c in enumerate(clips):
        inputs += ["-stream_loop", "-1", "-t", f"{per:.2f}", "-i", c]
        fl.append(f"[{i}:v]scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,setsar=1,fps=24,format=yuv420p[v{i}]")
    n = len(clips)
    inputs += ["-i", audio]
    cat = "".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[vc]"
    if overlay:
        inputs += ["-i", overlay]
        ov = f"[vc][{n + 1}:v]overlay=0:0:format=auto,format=yuv420p[v]"
    else:
        ov = "[vc]null[v]"
    fc = ";".join(fl + [cat, ov, f"[{n}:a]{AFMT},apad=pad_dur={tail}[a]"])
    run(["ffmpeg", "-y", *inputs, "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-t", f"{dur:.2f}",
         *VCODEC, *ACODEC, out])
    return probe(out)


def join_segments(paths, out, workdir):
    lst = os.path.join(workdir, "list.txt")
    with open(lst, "w") as fh:
        for p in paths:
            fh.write("file '" + os.path.abspath(p).replace("'", "'\\''") + "'\n")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", out])
