#!/usr/bin/env python
"""veille.py - what is working on YouTube Shorts right now, as numbers (no video is downloaded).

    python veille.py "#whatif" "#whatifscience" "@Aumsum" "what if earth" --max-age 90 --top 24 --hooks

Sources: "#tag" = YouTube Shorts page of a hashtag (best), "@name" = a channel's Shorts, anything
else = a search (few Shorts in it). Enriches the most viewed candidates with full metadata (views,
likes, followers, tags, auto-captions), keeps the recent ones, and prints a recipe
summary: duration, speech rate, title patterns, hashtags, first words of the hook.
Saves analyse/veille/<date>_<slug>.json and .md in the repo. TikTok is NOT supported (yt-dlp is
blocked there): use the browser for TikTok.
"""
import argparse, base64, datetime as dt, json, os, re, statistics, sys, time, urllib.error, urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote

import yt_dlp

SORT = {"relevance": 0, "date": 2, "views": 3}
PERIOD = {"any": None, "week": 3, "month": 4, "year": 5}


def repo_root():
    if os.environ.get("UNOCLIPS_REPO"):
        return Path(os.environ["UNOCLIPS_REPO"])
    p = Path(__file__).resolve()
    return p.parents[5] if len(p.parents) > 5 else Path.home() / "clip-pipeline"


def search_url(q, sort, period):
    inner = b"\x18\x01"  # duration: under 4 minutes (Shorts are included in it)
    if PERIOD[period]:
        inner = b"\x08" + bytes([PERIOD[period]]) + inner
    sp = b"\x08" + bytes([SORT[sort]]) + b"\x12" + bytes([len(inner)]) + inner
    return f"https://www.youtube.com/results?search_query={quote(q)}&sp={quote(base64.b64encode(sp).decode(), safe='')}"


def source_url(q, sort, period):
    """'#tag' = YouTube's Shorts page of a hashtag (best source), '@name' = a channel's Shorts, else a search."""
    if q.startswith("#"):
        return f"https://www.youtube.com/hashtag/{quote(q[1:].lower())}/shorts"
    if q.startswith("@"):
        return f"https://www.youtube.com/{quote(q)}/shorts"
    if re.fullmatch(r"UC[\w-]{22}", q):  # channel id, e.g. our own channel UCiqwtYd7L72hpsLVSa9NqIQ
        return f"https://www.youtube.com/channel/{q}/shorts"
    return search_url(q, sort, period)


def search(q, sort, period, n):
    opts = {"extract_flat": True, "quiet": True, "no_warnings": True, "playlistend": n}
    try:
        with yt_dlp.YoutubeDL(opts) as y:
            info = y.extract_info(source_url(q, sort, period), download=False) or {}
    except Exception as ex:
        print(f"[veille] {q}: {str(ex)[:100]}", file=sys.stderr)
        return []
    out = []
    for e in info.get("entries", []) or []:
        url = e.get("url") or ""
        if "/shorts/" in url or (e.get("duration") and e["duration"] <= 61):
            out.append(e)
    return out


def cap_url(info):
    """URL of the English auto-captions (json3), or None (no speech, or no captions generated)."""
    caps = info.get("automatic_captions") or {}
    for lang in ("en", "en-orig", "en-US"):
        for f in caps.get(lang, []):
            if f.get("ext") == "json3":
                return f["url"]
    return None


def fetch_words(url):
    """Return ([(start_seconds, word)], status). status: ok | none | 429 | error.
    YouTube rate-limits caption requests (429): retry with a pause, never fail silently."""
    if not url:
        return [], "none"
    status = "error"
    for wait in (0, 20, 60, 120):  # shortcut: up to 200 s per video on persistent 429, lower --hooks-top if too slow
        time.sleep(wait)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            data = json.load(urllib.request.urlopen(req, timeout=15))
        except urllib.error.HTTPError as e:
            status = str(e.code)
            continue
        except Exception:
            status = "error"
            continue
        words = []
        for ev in data.get("events", []):
            for sg in ev.get("segs", []) or []:
                w = (sg.get("utf8") or "").strip()
                if w:
                    words.append(((ev.get("tStartMs", 0) + sg.get("tOffsetMs", 0)) / 1000, w))
        return words, "ok"
    return [], status


def captions(info):
    return fetch_words(cap_url(info))[0]


def add_speech(r):
    """Fill hook / words / wpm / captions status of an enriched row (sequential, polite)."""
    words, st = fetch_words(r.pop("cap_url", None))
    r["captions"] = st
    if words:
        r["hook"] = " ".join(x for t, x in words if t < 3.0)
        r["words"] = len(words)
        r["wpm"] = round(len(words) / (r["duration"] / 60)) if r.get("duration") else None


def enrich(entry, hooks):
    url = entry.get("url") or entry.get("webpage_url")
    opts = {"quiet": True, "no_warnings": True, "skip_download": True, "logger": None, "noprogress": True}
    try:
        with yt_dlp.YoutubeDL(opts) as y:
            i = y.extract_info(url, download=False)
    except Exception as ex:
        return {"url": url, "error": str(ex)[:120]}
    d = i.get("upload_date")
    age = max((dt.date.today() - dt.datetime.strptime(d, "%Y%m%d").date()).days, 1) if d else None
    v, lk, cm, fol = i.get("view_count") or 0, i.get("like_count"), i.get("comment_count"), i.get("channel_follower_count")
    r = {"id": i["id"], "url": f"https://www.youtube.com/shorts/{i['id']}", "title": i.get("title"),
         "channel": i.get("channel"), "followers": fol, "views": v, "likes": lk, "comments": cm,
         "duration": i.get("duration"), "upload_date": d, "age_days": age,
         "views_per_day": round(v / age) if age else None,
         "outlier": round(v / fol, 2) if fol else None,
         "like_rate": round(100 * lk / v, 2) if lk is not None and v else None,
         "tags": i.get("tags") or [], "description": (i.get("description") or "")[:600]}
    r["cap_url"] = cap_url(i) if hooks else None
    return r


def med(xs):
    xs = [x for x in xs if x is not None]
    return round(statistics.median(xs), 1) if xs else None


def summarise(rows):
    tags = Counter()
    for r in rows:
        txt = f"{r['title']} {r['description']} " + " ".join(r["tags"])
        tags.update({h.lower() for h in re.findall(r"#\w+", txt)})
    titles = [r["title"] or "" for r in rows]
    first = Counter(" ".join(t.lower().split()[:3]) for t in titles)
    return {
        "videos": len(rows), "median_duration_s": med([r["duration"] for r in rows]),
        "median_views": med([r["views"] for r in rows]), "median_wpm": med([r.get("wpm") for r in rows]),
        "median_like_rate_pct": med([r["like_rate"] for r in rows]),
        "title_with_question_pct": round(100 * sum("?" in t for t in titles) / len(titles)),
        "title_with_hashtag_pct": round(100 * sum("#" in t for t in titles) / len(titles)),
        "median_title_len": med([len(t) for t in titles]),
        "top_hashtags": tags.most_common(12), "top_title_openings": first.most_common(5),
    }


def table(rows, key):
    out = ["| vues | vues/jour | x chaîne | durée | mots/min | titre | chaîne |", "|---|---|---|---|---|---|---|"]
    for r in sorted(rows, key=key, reverse=True):
        out.append(f"| {r['views']:,} | {r['views_per_day'] or ''} | {r['outlier'] or ''} | {r['duration']}s | "
                   f"{r.get('wpm', '')} | [{(r['title'] or '')[:70]}]({r['url']}) | {r['channel']} |")
    return "\n".join(out)


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # Windows console is cp1252 by default
    a = argparse.ArgumentParser()
    a.add_argument("queries", nargs="+")
    a.add_argument("--period", choices=PERIOD, default="month")
    a.add_argument("--sort", choices=SORT, default="views")
    a.add_argument("--top", type=int, default=12, help="videos to enrich (full metadata)")
    a.add_argument("--pool", type=int, default=40, help="search results read per query")
    a.add_argument("--max-age", type=int, default=365, help="drop Shorts older than N days")
    a.add_argument("--hooks", action="store_true", help="also read auto-captions (hook, speech rate)")
    a.add_argument("--hooks-top", type=int, default=8, help="read captions for the N most viewed only (rate limit)")
    a.add_argument("--out", default=None)
    a = a.parse_args()

    seen, pool = set(), []
    for q in a.queries:
        for e in search(q, a.sort, a.period, a.pool):
            if e["id"] not in seen:
                seen.add(e["id"])
                pool.append(e)
    pool.sort(key=lambda e: e.get("view_count") or 0, reverse=True)
    with ThreadPoolExecutor(4) as ex:
        rows = [r for r in ex.map(lambda e: enrich(e, a.hooks), pool[:a.top]) if "error" not in r]
    rows = [r for r in rows if r["age_days"] is None or r["age_days"] <= a.max_age]
    if not rows:
        sys.exit("no Shorts found (YouTube blocked or query too narrow)")
    if a.hooks:  # captions one by one, best first (parallel requests get HTTP 429)
        for r in sorted(rows, key=lambda r: -r["views"])[:a.hooks_top]:
            add_speech(r)
    for r in rows:
        r.pop("cap_url", None)

    s = summarise(rows)
    md = [f"# Veille Shorts : {', '.join(a.queries)}",
          f"{dt.date.today()} · Shorts de moins de {a.max_age} jours · {len(pool)} trouvés, {len(rows)} analysés",
          "", "## Plus de vues", table(rows, lambda r: r["views"]),
          "", "## Plus forts pour la taille de la chaîne (vues / abonnés)",
          table([r for r in rows if r["outlier"]], lambda r: r["outlier"]), "",
          "## Recette (médianes)", "```", json.dumps(s, ensure_ascii=False, indent=1), "```"]
    if a.hooks:
        st = Counter(r.get("captions", "non demandé") for r in rows)
        md += ["", "## Début de la voix (3 premières secondes)",
               f"Sous-titres automatiques lus : {dict(st)} (ok = lu, none = pas de voix ou pas de sous-titres, 429 = YouTube a limité : "
               "attendre 2 minutes et relancer, ou utiliser observe.py sur le Short voulu)"]
        md += [f"- {r['views']:,} vues : « {r.get('hook', '?')} »" for r in sorted(rows, key=lambda r: -r["views"])[:a.hooks_top]]
    text = "\n".join(md)
    slug = re.sub(r"[^a-z0-9]+", "-", a.queries[0].lower()).strip("-")[:40]
    out = Path(a.out) if a.out else repo_root() / "analyse" / "veille"
    out.mkdir(parents=True, exist_ok=True)
    base = out / f"{dt.date.today()}_{slug}"
    base.with_suffix(".md").write_text(text, encoding="utf-8")
    base.with_suffix(".json").write_text(json.dumps({"summary": s, "videos": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(text)
    print(f"\nsaved: {base}.md / .json")


if __name__ == "__main__":
    main()
