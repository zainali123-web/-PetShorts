"""Grows the fact bank automatically from Wikipedia breed articles (free, no key).

Every run fetches up to MAX_NEW new articles, cleans the first sentences into a narration-friendly fact and saves
them in facts_online.json (committed back to the repo, so nothing is fetched twice).
Add your own topics in wiki_titles_extra.txt, one per line:   cat|Title of the Wikipedia article
                                                                  dog|Title of the Wikipedia article
Wikipedia text is CC BY-SA 4.0, so the video description credits Wikipedia.
"""
import json
import os
import re
import time
from urllib.parse import quote

import requests

CACHE = "facts_online.json"
EXTRA = "wiki_titles_extra.txt"
MAX_NEW = 60
UA = {"User-Agent": "PetShortsIllusionBot/1.0 (educational YouTube channel; GitHub Actions)"}
BLOCK = re.compile(r"\b(kill|attack|died|death|fatal|aggressiv|banned|illegal|war|slaughter|meat|fight|abuse|sexual)", re.I)

CATS = """Abyssinian cat|American Bobtail|American Curl|American Shorthair|American Wirehair|Balinese cat|Bengal cat|Birman|Bombay cat|British Shorthair|Burmese cat|Chartreux|Colorpoint Shorthair|Cornish Rex|Cymric cat|Devon Rex|Egyptian Mau|Exotic Shorthair|Havana Brown|Himalayan cat|Japanese Bobtail|Javanese cat|Khao Manee|Korat|Kurilian Bobtail|LaPerm|Maine Coon|Manx cat|Munchkin cat|Nebelung|Norwegian Forest cat|Ocicat|Oriental Shorthair|Persian cat|Peterbald|Pixie-bob|Ragamuffin cat|Ragdoll|Russian Blue|Savannah cat|Scottish Fold|Selkirk Rex|Siamese cat|Siberian cat|Singapura cat|Snowshoe cat|Somali cat|Sphynx cat|Tonkinese cat|Toyger|Turkish Angora|Turkish Van|Tabby cat|Calico cat|Tortoiseshell cat|Black cat|Domestic short-haired cat|Cat senses|Cat anatomy""".split("|")
DOGS = """Affenpinscher|Afghan Hound|Airedale Terrier|Akita (dog)|Alaskan Malamute|American Eskimo Dog|American Staffordshire Terrier|Anatolian Shepherd Dog|Australian Cattle Dog|Australian Shepherd|Azawakh|Basenji|Basset Hound|Beagle|Bearded Collie|Belgian Malinois|Bernese Mountain Dog|Bichon Frise|Bloodhound|Border Collie|Border Terrier|Borzoi|Boston Terrier|Boxer (dog)|Brittany (dog)|Brussels Griffon|Bull Terrier|Bulldog|Bullmastiff|Cairn Terrier|Canaan Dog|Cane Corso|Cardigan Welsh Corgi|Carolina Dog|Cavalier King Charles Spaniel|Chesapeake Bay Retriever|Chihuahua (dog)|Chinese Crested Dog|Chow Chow|Cocker Spaniel|Collie|Dachshund|Dalmatian (dog)|Doberman Pinscher|Dogo Argentino|English Setter|English Springer Spaniel|Finnish Spitz|French Bulldog|German Shepherd|German Shorthaired Pointer|Giant Schnauzer|Golden Retriever|Gordon Setter|Great Dane|Great Pyrenees|Greyhound|Havanese dog|Ibizan Hound|Icelandic Sheepdog|Irish Setter|Irish Wolfhound|Italian Greyhound|Jack Russell Terrier|Japanese Chin|Keeshond|Komondor|Kuvasz|Labrador Retriever|Lagotto Romagnolo|Leonberger|Lhasa Apso|Maltese dog|Mastiff|Miniature Pinscher|Miniature Schnauzer|Newfoundland (dog)|Norfolk Terrier|Norwegian Elkhound|Nova Scotia Duck Tolling Retriever|Old English Sheepdog|Otterhound|Papillon (dog)|Pekingese|Pembroke Welsh Corgi|Pharaoh Hound|Pomeranian (dog)|Poodle|Portuguese Water Dog|Pug|Puli (dog)|Rat Terrier|Rhodesian Ridgeback|Rottweiler|Saint Bernard (dog)|Saluki|Samoyed (dog)|Schipperke|Scottish Terrier|Shar Pei|Shetland Sheepdog|Shiba Inu|Shih Tzu|Siberian Husky|Silky Terrier|Sloughi|Soft-coated Wheaten Terrier|Spinone Italiano|Staffordshire Bull Terrier|Swedish Vallhund|Thai Ridgeback|Tibetan Mastiff|Tibetan Spaniel|Tibetan Terrier|Vizsla|Weimaraner|West Highland White Terrier|Whippet|Wire Fox Terrier|Xoloitzcuintli|Yorkshire Terrier|Sled dog|Service dog|Therapy dog|Search and rescue dog""".split("|")


def all_titles():
    out = [("cat", t) for t in CATS] + [("dog", t) for t in DOGS]
    if os.path.exists(EXTRA):
        for line in open(EXTRA, encoding="utf-8"):
            if "|" in line:
                s, t = line.strip().split("|", 1)
                if s.strip().lower() in ("cat", "dog") and t.strip():
                    out.append((s.strip().lower(), t.strip()))
    return out


def clean(text):
    text = re.sub(r"\[[^\]]*\]", "", text)
    text = re.sub(r"\s*\([^)]*\)", "", text)
    return re.sub(r"\s+", " ", text).strip()


def make_fact(extract):
    sents = re.split(r"(?<=[.!?])\s+(?=[A-Z])", clean(extract))
    out, total = [], 0
    for s in sents:
        first = s.split()[0].lower() if s.split() else ""
        if BLOCK.search(s) or len(s) < 25 or (len(first) > 4 and first.endswith(("ed", "ing"))):
            continue
        if out and total + len(s) > 380:
            break
        out.append(s)
        total += len(s) + 1
        if total >= 200 or len(out) >= 3:
            break
    fact = " ".join(out)
    return fact if len(fact) >= 110 else None


def fetch(title):
    url = "https://en.wikipedia.org/api/rest_v1/page/summary/" + quote(title.replace(" ", "_"), safe="()")
    for attempt in range(3):
        try:
            r = requests.get(url, headers=UA, timeout=20)
            if r.status_code == 404:
                return None
            if r.status_code == 429:
                time.sleep(10 * (attempt + 1))
                continue
            r.raise_for_status()
            d = r.json()
            if d.get("type") != "standard":
                return None
            return d.get("extract", "")
        except Exception:
            time.sleep(2)
    return None


def load_cache():
    try:
        c = json.load(open(CACHE, encoding="utf-8"))
    except Exception:
        c = {}
    c.setdefault("done", [])
    c.setdefault("facts", [])
    return c


def refresh(max_new=MAX_NEW):
    cache = load_cache()
    done = set(cache["done"])
    added = tried = 0
    for subject, title in all_titles():
        key = f"{subject}|{title}"
        if key in done:
            continue
        if tried >= max_new:
            break
        tried += 1
        done.add(key)
        extract = fetch(title)
        fact = make_fact(extract) if extract else None
        if fact:
            name = re.sub(r"\s*\(.*\)", "", title)
            cache["facts"].append({"s": subject, "t": f"Meet the {name}", "x": fact, "src": "wiki"})
            added += 1
        time.sleep(0.25)
    cache["done"] = sorted(done)
    json.dump(cache, open(CACHE, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    return added, len(cache["facts"])
