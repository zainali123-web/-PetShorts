"""Optional Mistral polishing. If anything fails the original text is returned, so the pipeline never stops."""
import os
import re
import time

import requests

URL = "https://api.mistral.ai/v1/chat/completions"
MODEL = "mistral-small-latest"
MIN_GAP = 32  # free plan: about 2 requests per minute
_last = [0.0]

SYSTEM = (
    "You are a script editor for a family friendly YouTube channel about cats and dogs. "
    "Rewrite the narration paragraph in a warm, lively, conversational US English voice. "
    "Keep every fact and every number exactly the same and do not add new facts. "
    "Keep roughly the same length. Output only the rewritten paragraph as plain text, "
    "with no markdown, no quotation marks, no emojis and no line breaks."
)
NUMS = set("two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen eighteen "
           "twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million".split())


def _tokens(t):
    return set(re.findall(r"[a-z]+|\d+", t.lower()))


def available():
    return bool(os.getenv("MISTRAL_API_KEY"))


def polish(text):
    key = os.getenv("MISTRAL_API_KEY")
    if not key:
        return text
    for attempt in range(2):
        wait = MIN_GAP - (time.time() - _last[0])
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()
        try:
            r = requests.post(
                URL,
                headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                json={"model": MODEL, "temperature": 0.7, "max_tokens": 400,
                      "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": text}]},
                timeout=60,
            )
            if r.status_code == 429:
                print("Mistral rate limit, waiting 60s")
                time.sleep(60)
                continue
            r.raise_for_status()
            out = r.json()["choices"][0]["message"]["content"].strip().strip('"')
            out = re.sub(r"\s+", " ", out)
            ratio = len(out) / max(1, len(text))
            if not (0.75 <= ratio <= 1.6) or any(c in out for c in "*#`_") or len(out) < 40:
                print("Mistral output rejected (shape)")
                return text
            need = (_tokens(text) & NUMS) | set(re.findall(r"\d+", text))
            if not need <= _tokens(out):
                print("Mistral output rejected (numbers changed)")
                return text
            return out
        except Exception as e:
            print("Mistral error:", str(e)[:120])
            time.sleep(5)
    return text
