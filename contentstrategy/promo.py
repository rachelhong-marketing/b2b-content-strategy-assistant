"""Promote a content asset: a brief and a check for the email, ad and social copy that gets a finished piece read.

Like the other formats, the Python tool writes no copy. `promote` reads a finished asset (a blog post, case study or guide) and gives the
writer (you, or an AI assistant working in your voice) the facts that may be used, a promotion sequence, and every copy slot with its
limit, all left as [MISSING]. `promo-check` then checks the filled copy file: character limits, brand words, and above all that every
number and every quotation comes from the asset itself, so a promotion never claims more than the piece delivers."""
import csv
import re
from pathlib import Path

from .aeo import LINK, QWORD, notes_stripped, parse, sections, wc
from .formats import NUM, _lint
from .util import has_phrase

ROOT = Path(__file__).resolve().parent.parent
LIMITS_FILE = ROOT / "rules" / "promo-limits.csv"
CHANNELS = ("email", "linkedin-ad", "google-search", "meta-ad", "social")
DEFAULT_CHANNELS = ("email", "linkedin-ad", "google-search", "social")
COPY_COLS = ["channel", "variant", "field", "text"]
FAKE_URGENCY = ["last chance", "don't miss", "dont miss", "act now", "limited time", "hurry", "before it's too late", "ends soon"]
CLICKBAIT = ["you won't believe", "you wont believe", "secret", "shocking", "this one trick", "what they don't want you to know"]
OVERCLAIM = ["guarantee", "guaranteed", "proven to", "100%", "always works", "never fails"]
QUOTED = re.compile(r"[\"“]([^\"”]{20,})[\"”]")


def load_limits(path=LIMITS_FILE):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return {(r["channel"], r["field"]): r for r in csv.DictReader(fh)}


def asset_kind(fm, body):
    if fm.get("customer") or "the results" in {s[1].lower() for s in sections(body) if s[0] == 2}:
        return "case study"
    if len([s for s in sections(body) if s[0] == 2 and s[1].lower().startswith("chapter")]) >= 3:
        return "guide"
    return "article"


def facts(text):
    fm, body = parse(text)
    body = notes_stripped(body)
    secs = sections(body)
    h1 = next((h for lvl, h, _ in secs if lvl == 1), "")
    title = fm.get("title") or h1
    first = next((p for lvl, h, ps in secs if lvl == 1 for p in ps[:1]), "")
    if not first:
        first = next((ps[0] for _, _, ps in secs if ps), "")
    heads = [h for lvl, h, _ in secs if lvl == 2 and not re.search(r"(?i)\bfaq|frequently asked|checklist|what to do next\b", h)]
    figs = []
    flat = re.sub(r"\s+", " ", re.sub(r"(?m)^\|.*$", " ", body))
    for s in re.split(r"(?<=[.!?])\s+", flat):
        bare = re.sub(r"https?://\S+|\b(19|20)\d\d\b", " ", s)
        if NUM.search(bare) and 20 <= len(s) <= 300 and not s.startswith("#"):
            figs.append(s.strip())
    if fm.get("original_angle"):
        figs.insert(0, fm["original_angle"])
    return {"fm": fm, "title": title.strip(), "summary": first.strip(), "headings": heads[:6], "figures": figs[:8],
            "links": sorted({u.rstrip(".,;") for u in LINK.findall(body)}), "kind": asset_kind(fm, body), "words": wc(body), "stage": fm.get("funnel_stage", "[MISSING]")}


CTA_BY = {"article": "Read the article", "guide": "Get the guide", "case study": "Read the story"}
PLAN = [
    ("Publish day", "email", "Announcement to subscribers and the target list"),
    ("Publish day", "social", "Organic post from a named person, not the company page only"),
    ("Days 1 to 14", "linkedin-ad", "Sponsored content to the campaign audience, 2 or 3 variants to test"),
    ("Days 1 to 14", "google-search", "Only if the keyword export shows search demand for the question the asset answers"),
    ("Day 7", "email", "Reminder to people who did not open, with a different subject line"),
    ("Day 14", "social", "A second post that leads with one number or finding from the asset"),
]


def build_brief(asset_text, brand, channels=DEFAULT_CHANNELS, url=None, as_of=""):
    a = facts(asset_text)
    fm = a["fm"]
    limits = load_limits()
    camp = brand.get("campaign") or {}
    L = ["---", f"asset: {a['title']}", f"asset_type: {a['kind']}", f"funnel_stage: {a['stage']}", f"audience: {fm.get('audience') or camp.get('audience') or '[MISSING]'}",
         f"campaign: {fm.get('campaign') or camp.get('name') or '[MISSING]'}", f"link: {url or '[MISSING: the page address, with tracking parameters]'}",
         f"channels: {', '.join(channels)}", "---", "",
         f"# Promotion brief: {a['title']}", "",
         "## What the reader gets", "",
         f"- {'An' if a['kind'][0] in 'aeiou' else 'A'} {a['kind']} of about {a['words']} words that answers: {a['title']}",
         f"- The short answer: {a['summary'][:300]}",
         f"- Gated or free: {fm.get('gated') or '[MISSING: is a form required to read it?]'}", f"- Suggested call to action: {CTA_BY[a['kind']]}", ""]
    if a["headings"]:
        L += ["Sections the reader will find (use these to say what is inside):", ""] + [f"- {h}" for h in a["headings"]] + [""]
    L += ["## Facts you may use", "", "Copy may use only what is below or in the asset itself. Do not round, add or imply anything else.", ""]
    L += [f"- {s}" for s in a["figures"]] or ["- No numbers in the asset. Promote the question and the answer, not a statistic."]
    L += [f"- Source link in the asset: {u}" for u in a["links"][:3]]
    L += ["", "## Promotion sequence", "", "| When | Channel | What it is |", "|---|---|---|"]
    L += [f"| {w} [CONFIRM date] | {ch} | {what} |" for w, ch, what in PLAN if ch in channels]
    L += ["", "## Copy slots", "", f"Fill the copy file `promo-copy.csv` (columns: {', '.join(COPY_COLS)}). Each row is one piece of text. Limits come from `rules/promo-limits.csv`.", ""]
    L += ["| Channel | Field | Limit | How many |", "|---|---|---|---|"]
    for ch in channels:
        for (c, f), r in limits.items():
            if c == ch:
                cnt = f"{r['min_count']} to {r['max_count']}" if r["max_count"] != r["min_count"] else r["min_count"]
                L.append(f"| {ch} | {f} | {r['max_chars']} characters ({r['limit_type']}) | {cnt} |")
    L += ["", "## Rules for the copy", "",
          "- Lead with the reader's question or problem, not the company.",
          "- One call to action per piece, and the same words on the button and in the ad.",
          "- Use only the facts above. Every number and every quotation must be in the asset.",
          f"- Words to avoid: {', '.join(brand.get('avoid_words', [])) or 'none set'}.",
          "- No false urgency (\"last chance\", \"act now\") and no clickbait. The asset has no deadline unless you add one.",
          f"- Voice: {brand.get('voice') or '[MISSING]'}",
          "- Tracking: use the paid media planner's link builder so each channel and variant has its own tracking link.", "",
          "---", "", "## Writer's notes (delete before sending)", "", f"Prepared as of {as_of}. Run `promo-check` on the filled copy file before anything goes out. Each piece still needs a person's review.", ""]
    return "\n".join(L)


def copy_template(channels=DEFAULT_CHANNELS):
    limits = load_limits()
    rows = []
    for ch in channels:
        for (c, f), r in limits.items():
            if c == ch:
                for v in range(1, (int(r["min_count"] or 1)) + 1):
                    rows.append({"channel": ch, "variant": str(v), "field": f, "text": "[MISSING]"})
    return rows


def write_copy(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COPY_COLS)
        w.writeheader()
        w.writerows(rows)


def read_copy(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(fh)]


def check_copy(rows, asset_text, brand, limits=None):
    limits = limits or load_limits()
    res = []
    f = lambda m: res.append(("FAIL", m))
    w = lambda m: res.append(("WARN", m))
    asset = asset_text
    asset_nums = {n.replace(",", "") for n in NUM.findall(asset)}
    asset_flat = re.sub(r"\s+", " ", asset).lower()
    counts, seen = {}, {}
    for r in rows:
        ch, fld, txt = r.get("channel", ""), r.get("field", ""), r.get("text", "")
        where = f"{ch} {fld} {r.get('variant', '')}".strip()
        lim = limits.get((ch, fld))
        if not lim:
            f(f"{where}: no limit is defined for this channel and field (see rules/promo-limits.csv)")
            continue
        counts[(ch, fld)] = counts.get((ch, fld), 0) + 1
        if not txt or "[MISSING" in txt:
            f(f"{where}: still empty or [MISSING]")
            continue
        n = len(txt)
        if n > int(lim["max_chars"]):
            (f if lim["limit_type"] == "hard" else w)(f"{where}: {n} characters, limit {lim['max_chars']}")
        for num in NUM.findall(txt):
            if num.replace(",", "") not in asset_nums:
                f(f"{where}: the figure '{num}' is not in the asset")
        for q in QUOTED.findall(txt):
            if re.sub(r"\s+", " ", q).lower().strip(" .,") not in asset_flat:
                f(f"{where}: the quotation \"{q[:40]}...\" is not in the asset")
        low = txt.lower()
        for p in FAKE_URGENCY:
            if p in low:
                w(f"{where}: '{p}' is false urgency unless the asset has a real deadline")
        for p in CLICKBAIT:
            if p in low:
                w(f"{where}: '{p}' reads as clickbait")
        hit = next((p for p in OVERCLAIM if p in low), None)
        if hit:
            f(f"{where}: '{hit}' promises more than an asset can prove")
        if fld == "subject" and (txt.isupper() or txt.count("!") > 1):
            w(f"{where}: all capitals or several exclamation marks hurt delivery")
        key = (ch, fld, low)
        if key in seen:
            w(f"{where}: same text as variant {seen[key]}; variants should differ")
        seen.setdefault(key, r.get("variant", ""))
        if fld == "body" and ch == "email" and not LINK.search(txt) and "{link}" not in txt and "[link]" not in low:
            w(f"{where}: no link or [link] placeholder in the body")
    for (ch, fld), lim in limits.items():
        if any(r.get("channel") == ch for r in rows):
            c = counts.get((ch, fld), 0)
            if lim["min_count"] and c < int(lim["min_count"]):
                (f if lim["limit_type"] == "hard" else w)(f"{ch} {fld}: {c} written, at least {lim['min_count']} needed")
            if lim["max_count"] and c > int(lim["max_count"]):
                w(f"{ch} {fld}: {c} written, most platforms use at most {lim['max_count']}")
    defined = set(re.findall(r"\(([A-Z]{2,6})\)", asset_text))
    b2 = dict(brand, known_acronyms=list(brand.get("known_acronyms", [])) + sorted(defined))
    _lint(" ".join(r.get("text", "") for r in rows), b2, res)
    return res
