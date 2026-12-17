"""Daily cat & dog optical-illusion video: script -> review -> voice -> render -> upload (scheduled 3 PM US Eastern)."""
import copy
import json
import os
import random
import shutil
import sys
import time
from datetime import datetime, timedelta, timezone

import content as C
import illusions as I
import llm
import media as M
import review as R
import wiki_facts as W

TEST = os.getenv("TEST_MODE") == "1"
FAKE = os.getenv("FAKE_MEDIA") == "1"
NO_UPLOAD = os.getenv("NO_UPLOAD") == "1"
HIST = "history.json"
WORK = "work"
PUBLISH_HOUR_ET = 15
# ---- video length settings -------------------------------------------------
# With the built-in 36 facts a 12-15 minute video is the honest maximum without heavy repetition.
# When facts_extra.json has 150+ facts, change to CHAPTERS = 24 and MIN_SECONDS = 1850 for 30+ minutes.
CHAPTERS = 14
MIN_SECONDS = 720
TARGET_CHAPTERS = 2 if TEST else CHAPTERS


def log(*a):
    print(*a, flush=True)


# ------------------------------------------------------------------ history
def load_hist():
    try:
        h = json.load(open(HIST, encoding="utf-8"))
    except Exception:
        h = {}
    h.setdefault("runs", 0)
    h.setdefault("fact_last_used", {})
    h.setdefault("titles", [])
    h.setdefault("used_clips", [])
    h.setdefault("uploads", [])
    return h


def save_hist(h):
    h["used_clips"] = h["used_clips"][-800:]
    h["titles"] = h["titles"][-30:]
    h["uploads"] = h["uploads"][-60:]
    json.dump(h, open(HIST, "w", encoding="utf-8"), indent=1)


# ------------------------------------------------------------------ script
def pick_facts(rng, hist, n):
    facts = C.load_facts()
    last = hist["fact_last_used"]
    cats = [f for f in facts if f["s"] == "cat"]
    dogs = [f for f in facts if f["s"] == "dog"]
    for lst in (cats, dogs):
        rng.shuffle(lst)
        lst.sort(key=lambda f: last.get(f["id"], -1))
    out = []
    while len(out) < n and (cats or dogs):
        for lst in ((cats, dogs) if rng.random() < 0.5 else (dogs, cats)):
            if lst and len(out) < n:
                out.append(lst.pop(0))
    return out


def pick_kinds(rng, n):
    kinds = list(C.ILLUSIONS)
    counts = {k: 0 for k in kinds}
    seq = []
    for _ in range(n):
        opts = [k for k in kinds if not seq or k != seq[-1]]
        if len(seq) >= 2:
            opts = [k for k in opts if k != seq[-2]] or opts
        low = min(counts[k] for k in opts)
        k = rng.choice([k for k in opts if counts[k] == low])
        counts[k] += 1
        seq.append(k)
    return seq


class Pick:
    """Chooses from a list without repeating until every item was used once."""
    def __init__(self, rng):
        self.rng, self.left = rng, {}

    def __call__(self, key, items):
        k = (key, id(items))
        if not self.left.get(k):
            self.left[k] = list(items)
            self.rng.shuffle(self.left[k])
        return self.left[k].pop()


def make_chapter(rng, n, kind, fact, pick, final=False):
    ill = C.ILLUSIONS[kind]
    params = I.new_params(kind, rng)
    fill = {k: params.get(k, "") for k in ("count", "pos")}
    lead = "This is the final illusion." if final else pick('leads', C.LEADS).format(n=n)
    q = f"{lead} {pick(kind + 'q', ill['q'])} {pick('cl', C.COUNT_LEADS)}"
    a = f"{pick('rev', C.REVEALS)} {pick(kind + 'a', ill['a']).format(**fill)} {pick(kind + 'e', ill['e'])}"
    fact_txt = f"{pick('fl' + fact['s'], C.FACT_LEADS[fact['s']])} {fact['x']}"
    return {"n": n, "kind": kind, "params": params, "q": q, "a": a, "fact_id": fact["id"], "subject": fact["s"],
            "fact_title": fact["t"], "src": fact.get("src", ""), "fact": fact_txt, "remind": False, "transition": pick("tr", C.TRANSITIONS),
            "label": ill["label"].format(**fill), "card": ill["card"]}


def build_script(rng, hist):
    n = TARGET_CHAPTERS
    while True:
        facts = pick_facts(rng, hist, n)
        kinds = pick_kinds(rng, len(facts))
        pick = Pick(rng)
        chapters = [make_chapter(rng, i + 1, k, f, pick, final=(i == len(facts) - 1)) for i, (k, f) in enumerate(zip(kinds, facts))]
        for i, ch in enumerate(chapters):
            ch["remind"] = (i + 1) % 4 == 3 and i + 1 < len(chapters)
            if ch["remind"]:
                ch["fact"] += " " + pick("rem", C.REMINDERS)
            if i + 1 == len(chapters) // 2 + 1:
                ch["fact"] += " " + pick("eng", C.ENGAGE)
            if i < len(chapters) - 1:
                nxt = chapters[i + 1]["card"]
                tpl = C.NEXT_FINAL if i == len(chapters) - 2 else pick("next", C.NEXT_UP)
                ch["fact"] += " " + tpl.format(c=nxt)
        script = {"chapters": chapters, "intro": rng.choice(C.INTROS).format(n=len(chapters)),
                  "outro": rng.choice(C.OUTROS)}
        if TEST or R.estimate_seconds(script) >= MIN_SECONDS or n >= 30 or len(chapters) < n:
            return script
        n += 1


def make_meta(rng, hist, script, chapter_times):
    n = len(script["chapters"])
    pool = [t for t in C.TITLES if t.format(n=n) not in hist["titles"]] or C.TITLES
    title = rng.choice(pool).format(n=n)
    lines = ["0:00 Intro"]
    for ch, t in zip(script["chapters"], chapter_times):
        lines.append(f"{int(t // 60)}:{int(t % 60):02d} Illusion #{ch['n']}: {C.ILLUSIONS[ch['kind']]['name']}")
    desc = (f"{n} optical illusions with cats and dogs! Test your eyes and your brain, then enjoy fun facts about "
            f"cats and dogs between every round.\n\nIn this video:\n" + "\n".join(lines) +
            "\n\nCan you beat the illusions? Tell us your score in the comments!\n\n"
            "If you enjoy brain teasers and cute pets, subscribe for new videos.\n\n"
            "Stock footage: Pexels (pexels.com). Narration uses a synthetic (computer-generated) voice. "
            f"The illusion graphics are created by the channel."
            + ("\nBreed information adapted from Wikipedia (CC BY-SA 4.0): https://en.wikipedia.org" if any(c.get("src") == "wiki" for c in script["chapters"]) else "")
            + f"\n\n{C.HASHTAGS}")
    if TEST:
        title = "[TEST] " + title
    return title, desc


def next_publish_utc():
    from zoneinfo import ZoneInfo
    et = ZoneInfo("America/New_York")
    now = datetime.now(et)
    t = now.replace(hour=PUBLISH_HOUR_ET, minute=0, second=0, microsecond=0)
    if t < now + timedelta(hours=1.5):
        t += timedelta(days=1)
    return t.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z"), t


# ------------------------------------------------------------------ render
def render(script, hist, rng):
    shutil.rmtree(WORK, ignore_errors=True)
    os.makedirs(WORK)
    voice = random.Random(int(time.time()) // 86400).choice(M.VOICES)
    log("Voice:", voice)
    used = set(hist["used_clips"])
    new_used = []
    segs, times, t = [], [], 0.0
    countdown = M.make_countdown(WORK, voice)
    thumb_frame = None

    def get_clips(subject, n, prefix):
        q = rng.choice(C.CAT_QUERIES if subject == "cat" else C.DOG_QUERIES)
        got = M.fetch_clips(q, n, used | set(new_used), rng, WORK, prefix)
        new_used.extend(g[0] for g in got)
        return [g[1] for g in got]

    def add(path, dur):
        nonlocal t
        segs.append(path)
        t += dur

    # intro
    ia = os.path.join(WORK, "intro.mp3")
    M.tts(script["intro"], ia, voice)
    clips = get_clips(rng.choice(["cat", "dog"]), 2, "intro")
    thumb_frame = os.path.join(WORK, "thumb_frame.jpg")
    M.extract_frame(clips[0], thumb_frame)
    ov = os.path.join(WORK, "ov_intro.png")
    I.make_overlay(ov, title="Cat & Dog Optical Illusions")
    add(os.path.join(WORK, "s_intro.mp4"), M.seg_clips(clips, ia, os.path.join(WORK, "s_intro.mp4"), ov))

    for ch in script["chapters"]:
        n = ch["n"]
        log(f"Chapter {n}/{len(script['chapters'])}: {ch['kind']} + {ch['fact_title']}")
        times.append(t)
        # fact clips first (spot-the-difference needs a frame)
        clips = get_clips(ch["subject"], 2, f"c{n}")
        if ch["kind"] == "spot_diff":
            base = os.path.join(WORK, f"base{n}.jpg")
            M.extract_frame(clips[0], base)
            ch["params"]["base"] = base
        qa, aa, fa = (os.path.join(WORK, f"{k}{n}.mp3") for k in ("q", "a", "f"))
        M.tts(ch["q"], os.path.join(WORK, f"qraw{n}.mp3"), voice)
        M.concat_audio([os.path.join(WORK, f"qraw{n}.mp3"), countdown], qa)
        M.tts(ch["a"], aa, voice)
        M.tts(ch["fact"], fa, voice)
        for reveal, aud, name in ((False, qa, "q"), (True, aa, "a")):
            png = os.path.join(WORK, f"{name}{n}.png")
            I.make_card(ch["kind"], n, ch["params"], ch["card"], ch["label"], reveal, png)
            out = os.path.join(WORK, f"s{n}{name}.mp4")
            add(out, M.seg_image(png, aud, out))
        ov = os.path.join(WORK, f"ov{n}.png")
        I.make_overlay(ov, caption=f"{ch['subject'].title()} fact: {ch['fact_title']}", subscribe=ch["remind"])
        out = os.path.join(WORK, f"s{n}f.mp4")
        add(out, M.seg_clips(clips, fa, out, ov))
        for f in os.listdir(WORK):  # free disk space as we go
            if f.startswith(f"c{n}_") or f.startswith(f"qraw{n}"):
                os.remove(os.path.join(WORK, f))

    # outro
    oa = os.path.join(WORK, "outro.mp3")
    M.tts(script["outro"], oa, voice)
    clips = get_clips(rng.choice(["cat", "dog"]), 2, "outro")
    ov = os.path.join(WORK, "ov_outro.png")
    I.make_overlay(ov, subscribe=True, title="Thanks for watching!")
    add(os.path.join(WORK, "s_outro.mp4"), M.seg_clips(clips, oa, os.path.join(WORK, "s_outro.mp4"), ov))

    final = os.path.join(WORK, "final.mp4")
    M.join_segments(segs, final, WORK)
    return final, t, times, thumb_frame, new_used


# ------------------------------------------------------------------ main
def write_summary(lines):
    p = os.getenv("GITHUB_STEP_SUMMARY")
    if p:
        with open(p, "a", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")


def main():
    log("TEST MODE" if TEST else "FULL RUN")
    rng = random.Random()
    hist = load_hist()
    summary = ["## Daily video report"]
    if not FAKE:
        try:
            added, total_online = W.refresh()
            log(f"Wikipedia facts: {added} new, {total_online} in bank")
        except Exception as e:
            log("Wikipedia refresh skipped:", str(e)[:120])
    n_facts = len(C.load_facts())
    log(f"Fact bank size: {n_facts}")
    summary.append(f"- Fact bank: {n_facts} facts")

    if not TEST:
        slot_iso, slot_dt = next_publish_utc()
        if any(u.get("publishAt") == slot_iso for u in hist["uploads"]):
            msg = f"A video is already scheduled for {slot_dt:%Y-%m-%d %H:%M %Z}. Skipping to avoid a duplicate."
            log(msg)
            write_summary(summary + ["- " + msg])
            return

    script, passed = None, False
    for attempt in range(1, 4):
        cand = build_script(rng, hist)
        score, notes = R.review(cand, test=TEST, check_grammar=False, min_seconds=MIN_SECONDS)
        log(f"Review attempt {attempt}: score {score}  {notes}")
        if score < R.PASS_MARK:
            continue
        final_cand = copy.deepcopy(cand)
        if llm.available():
            log("Polishing with Mistral (about 30 s per chapter on the free plan)...")
            for ch in final_cand["chapters"]:
                ch["fact"] = llm.polish(ch["fact"])
        score2, notes2 = R.review(final_cand, test=TEST, check_grammar=True, min_seconds=MIN_SECONDS)
        log(f"Final review: score {score2}  {notes2}")
        if score2 >= R.PASS_MARK:
            script, passed = final_cand, True
            break
        score3, notes3 = R.review(cand, test=TEST, check_grammar=True, min_seconds=MIN_SECONDS)
        log(f"Template-only review: score {score3}  {notes3}")
        if score3 >= R.PASS_MARK:
            script, passed = cand, True
            break
    if not passed:
        summary += ["**Script failed review 3 times. Nothing was uploaded.**"]
        write_summary(summary)
        log("Script failed review. Not uploading.")
        sys.exit(1)

    final, total, times, thumb_frame, new_used = render(script, hist, rng)
    log(f"Rendered {total / 60:.1f} minutes")
    if not TEST and total < MIN_SECONDS * 0.9:
        log("WARNING: video is shorter than planned")
        summary.append(f"- Warning: video is {total / 60:.1f} min (planned at least {MIN_SECONDS / 60:.0f})")

    title, desc = make_meta(rng, hist, script, times)
    thumb = os.path.join(WORK, "thumbnail.jpg")
    I.make_thumbnail(thumb_frame, rng.choice(C.THUMB_TEXTS), thumb)
    publish_iso, publish_dt = (None, None) if TEST else next_publish_utc()

    vid = None
    if NO_UPLOAD:
        log("NO_UPLOAD set, skipping upload")
        shutil.copy(final, "final_preview.mp4")
    else:
        import youtube_up as Y
        vid = Y.upload(final, title, desc, C.TAGS, publish_iso, thumb)

    summary += [f"- Title: {title}", f"- Length: {total / 60:.1f} min, chapters: {len(script['chapters'])}",
                f"- Video: https://youtu.be/{vid}" if vid else "- Not uploaded",
                f"- Scheduled for: {publish_dt:%Y-%m-%d %H:%M %Z}" if publish_dt else "- Test upload: private, not scheduled"]

    if not TEST:
        hist["runs"] += 1
        for ch in script["chapters"]:
            hist["fact_last_used"][ch["fact_id"]] = hist["runs"]
        hist["titles"].append(title)
        hist["used_clips"].extend(new_used)
        hist["uploads"].append({"id": vid, "title": title, "publishAt": publish_iso})
        save_hist(hist)

    if vid and not FAKE:
        import youtube_up as Y
        ch_stats, rows = Y.recent_stats()
        if rows:
            summary += ["", "### Latest videos", "| Title | Status | Views | Likes |", "|---|---|---|---|"]
            for r in rows:
                st = r["privacy"] + (f" (goes live {r['publishAt']})" if r["publishAt"] else "")
                summary.append(f"| [{r['title']}](https://youtu.be/{r['id']}) | {st} | {r['views']} | {r['likes']} |")
        if ch_stats:
            summary.append(f"\nChannel: {ch_stats.get('subscriberCount', '?')} subscribers, {ch_stats.get('viewCount', '?')} total views")
    write_summary(summary)

    shutil.rmtree(WORK, ignore_errors=True)  # delete script, voice, clips, video
    log("Done.")


if __name__ == "__main__":
    main()
