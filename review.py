"""Rule-based review (no AI key needed). Score out of 10, pass mark is 8."""
import re
import time
from collections import Counter

import requests

PASS_MARK = 8
LT_URL = "https://api.languagetool.org/v2/check"


def narration(script):
    parts = [script["intro"]]
    for ch in script["chapters"]:
        parts += [ch["q"], ch["a"], ch["fact"]]
    parts.append(script["outro"])
    return parts


def estimate_seconds(script):
    words = sum(len(p.split()) for p in narration(script))
    return words / 2.6 + len(script["chapters"]) * 9 + 20


def grammar_issues(text):
    """Returns number of grammar/spelling issues from the free LanguageTool API, or None if unavailable."""
    chunks, cur = [], ""
    for sentence in re.split(r"(?<=[.!?])\s+", text):
        if len(cur) + len(sentence) > 9000:
            chunks.append(cur)
            cur = ""
        cur += sentence + " "
    if cur.strip():
        chunks.append(cur)
    total = 0
    try:
        for c in chunks:
            r = requests.post(LT_URL, data={"text": c, "language": "en-US"}, timeout=40)
            r.raise_for_status()
            for m in r.json().get("matches", []):
                if m.get("rule", {}).get("issueType") in ("grammar", "misspelling"):
                    total += 1
            time.sleep(3.5)
    except Exception as e:
        print("LanguageTool unavailable, grammar check skipped:", str(e)[:100])
        return None
    return total


def review(script, test=False, check_grammar=True, min_seconds=1800):
    notes, score = [], 10.0
    parts = narration(script)
    text = " ".join(parts)
    words = len(text.split())
    est = estimate_seconds(script)

    if not test and est < min_seconds:
        score -= 3
        notes.append(f"Too short: about {est / 60:.1f} min (need {min_seconds / 60:.0f}+)")
    if len(script["chapters"]) < 2:
        score -= 3
        notes.append("Too few chapters")

    first = " ".join(script["intro"].split()[:30]).lower()
    if "you" not in first and "your" not in first:
        score -= 2
        notes.append("Intro has no direct hook to the viewer")

    sentences = [s.strip().lower() for s in re.split(r"(?<=[.!?])\s+", text) if len(s.split()) > 7]
    dup = sum(c - 1 for c in Counter(sentences).values() if c > 1)
    if dup > 4:
        score -= 2
        notes.append(f"{dup} repeated sentences")

    toks = re.findall(r"[a-z']+", text.lower())
    grams = Counter(" ".join(toks[i:i + 8]) for i in range(len(toks) - 8))
    rep = sum(1 for g, c in grams.items() if c > 3)
    if rep > 12:
        score -= 1.5
        notes.append(f"Too many repeated phrases ({rep})")

    reminders = text.lower().count("subscribe")
    if not test and reminders < 3:
        score -= 1
        notes.append("Fewer than 3 subscribe reminders")

    for i, ch in enumerate(script["chapters"], 1):
        if len(ch["fact"].split()) < 25:
            score -= 0.5
            notes.append(f"Chapter {i}: fact is very short")

    gi = None
    if check_grammar:
        gi = grammar_issues(text)
        if gi is not None:
            per1000 = gi / max(1, words) * 1000
            if per1000 > 8:
                score -= 2
                notes.append(f"Grammar/spelling issues: {gi} ({per1000:.1f} per 1000 words)")
            elif per1000 > 4:
                score -= 1
                notes.append(f"Some grammar/spelling issues: {gi}")
    notes.append(f"words={words}, est_minutes={est / 60:.1f}, grammar_issues={gi}")
    return max(0.0, round(score, 1)), notes
