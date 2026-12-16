"""Competitor content scan: read what a person (or Claude, in a visible browser) logged about competitors' public content,
check the log, count it, and build a report. The tool counts and compares. It writes no analysis you did not log.

Standard library only."""
import csv
import re
from collections import Counter
from pathlib import Path

from . import funnel
from .scanrender import to_docx, to_markdown
from .topics import themes_for
from .util import has_phrase, parse_date

OFFER_RULES = Path(__file__).resolve().parent.parent / "rules" / "offer-types.csv"
COLUMNS = ["date_seen", "competitor", "channel", "item_type", "headline", "summary", "url", "format", "offer", "cta", "gated", "theme", "funnel_stage", "notes"]
REQUIRED = ["date_seen", "competitor", "channel", "headline", "url"]
CHANNELS = ["website", "blog", "resource-library", "youtube", "linkedin-organic", "x-organic", "facebook-organic", "instagram-organic",
            "podcast", "webinar", "newsletter", "press-release", "other"]
HEADLINE_MAX = 200
SUMMARY_MAX = 300
HEAVY_ITEMS = 2      # a theme with at least this many competitor items counts as "well covered"
THIN_OWN = 2         # and you have at most this many pieces on it
NOT_COVERED = ("Spend, traffic, rankings and results: no public source has them for another company.",
               "Posts and pages behind a login or a form. Gated items are logged by title and offer only.",
               "Everything they published. The log is what was seen on the day, in the places listed above.",
               "Why they chose a topic. Counts show what they publish, not what works for them.")


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return [{k: (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(fh)]


def load_offer_rules(path=OFFER_RULES):
    rules = []
    with open(path, encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            rules.append((r["offer_type"].strip(), re.compile(r["pattern"].strip(), re.I), r["gated"].strip().lower() == "yes"))
    return rules


def offer_type(row, rules):
    """Returns (offer type, needs a form). Looks at the offer and call to action first, then the headline, then the format."""
    for text in (f"{row.get('offer', '')} {row.get('cta', '')}".strip(), row.get("headline", ""), row.get("format", "")):
        if not text:
            continue
        for name, rx, gated in rules:
            if rx.search(text):
                return name, gated
    return "No offer seen", False


def check(rows, brand=None):
    """Returns (problems, warnings). A problem must be fixed before the report is trusted."""
    problems, warnings = [], []
    if not rows:
        return ["The log has no rows."], warnings
    missing = [c for c in REQUIRED if c not in rows[0]]
    if missing:
        return [f"The log is missing the column(s): {', '.join(missing)}."], warnings
    known = {c["name"].lower() for c in brand["competitors"]} if brand else set()
    seen = set()
    for n, r in enumerate(rows, start=2):
        where = f"Row {n} ({r.get('competitor') or 'no competitor'})"
        for c in REQUIRED:
            if not r.get(c):
                problems.append(f"{where}: '{c}' is empty.")
        if r.get("date_seen") and not parse_date(r["date_seen"]):
            problems.append(f"{where}: date_seen '{r['date_seen']}' is not a date. Use YYYY-MM-DD.")
        if r.get("channel") and r["channel"] not in CHANNELS:
            problems.append(f"{where}: channel '{r['channel']}' is not one of: {', '.join(CHANNELS)}.")
        if r.get("url") and not r["url"].startswith(("http://", "https://")):
            problems.append(f"{where}: url must start with http:// or https://.")
        if len(r.get("headline", "")) > HEADLINE_MAX:
            problems.append(f"{where}: the headline is over {HEADLINE_MAX} characters. Log the short headline only, never the full text.")
        if len(r.get("summary", "")) > SUMMARY_MAX:
            problems.append(f"{where}: the summary is over {SUMMARY_MAX} characters. Write it in your own words and keep it short.")
        if r.get("gated") and r["gated"].lower() not in ("yes", "no"):
            problems.append(f"{where}: gated must be yes, no or blank.")
        if r.get("funnel_stage") and r["funnel_stage"].upper() not in funnel.STAGES:
            problems.append(f"{where}: funnel_stage must be TOFU, MOFU, BOFU or blank.")
        if known and r.get("competitor") and r["competitor"].lower() not in known:
            warnings.append(f"{where}: this competitor is not in the brand profile.")
        key = (r.get("competitor", "").lower(), r.get("url", ""), r.get("headline", "").lower())
        if key in seen:
            warnings.append(f"{where}: looks like a duplicate of an earlier row.")
        seen.add(key)
    return problems, warnings


def best_theme(row, themes):
    """The theme whose trigger phrases appear most. A phrase in the headline counts double. A tie goes to the earlier theme in the brand profile."""
    best, best_score = "other", 0
    for name, t in themes.items():
        score = sum((2 if has_phrase(row["headline"], tr) else 0) + (1 if has_phrase(row.get("summary", ""), tr) else 0) for tr in t["triggers"])
        if score > best_score:
            best, best_score = name, score
    return best


def enrich(rows, brand, funnel_rules, offer_rules):
    """Add the theme, funnel stage, offer type and gated flag. A value the person logged is kept."""
    out = []
    for r in rows:
        r = dict(r)
        text = f"{r['headline']} {r.get('summary', '')}"
        r["theme"] = r.get("theme") or best_theme(r, brand["themes"])
        r["funnel_stage"] = (r.get("funnel_stage") or funnel.classify(text, funnel_rules)[0]).upper()
        r["offer_type"], needs_form = offer_type(r, offer_rules)
        r["gated_flag"] = (r["gated"].lower() == "yes") if r.get("gated") else needs_form
        r["date_seen"] = parse_date(r["date_seen"])
        out.append(r)
    return out


def _top(counter, n=2):
    names = [k for k, _ in counter.most_common() if k != "other"][:n]
    return ", ".join(names) or "none"


def analyze(rows, brand, inventory=None, previous=None):
    """Counts and comparisons only. `rows` must already be enriched."""
    competitors = sorted({r["competitor"] for r in rows}, key=str.lower)
    a = dict(brand=brand["brand"], rows=rows, competitors=competitors, total=len(rows),
             dates=(min(r["date_seen"] for r in rows), max(r["date_seen"] for r in rows)),
             channels=Counter(r["channel"] for r in rows))
    per = {}
    for c in competitors:
        mine = [r for r in rows if r["competitor"] == c]
        per[c] = dict(items=len(mine), channels=Counter(r["channel"] for r in mine), themes=Counter(r["theme"] for r in mine),
                      formats=Counter(r["format"] for r in mine if r.get("format")), offers=Counter(r["offer_type"] for r in mine if r["offer_type"] != "No offer seen"),
                      stages=Counter(r["funnel_stage"] for r in mine), gated=sum(1 for r in mine if r["gated_flag"]))
    a["per"] = per
    a["themes"] = Counter(r["theme"] for r in rows)
    a["formats"] = Counter(r["format"] for r in rows if r.get("format"))
    a["offers"] = Counter(r["offer_type"] for r in rows if r["offer_type"] != "No offer seen")
    a["gated_total"] = sum(1 for r in rows if r["gated_flag"])
    a["stages"] = Counter(r["funnel_stage"] for r in rows)
    own = Counter()
    for it in inventory or []:
        for t in themes_for(it.get("title", ""), brand["themes"]):
            own[t] += 1
    a["own"], a["has_inventory"] = own, bool(inventory)
    a["covered_but_thin"] = [t for t in brand["themes"] if a["themes"][t] >= HEAVY_ITEMS and own[t] <= THIN_OWN] if inventory else []
    a["no_competitor_item"] = [t for t in brand["themes"] if a["themes"][t] == 0]
    if previous is not None:
        old = {(r["competitor"].lower(), r["url"]) for r in previous}
        a["new_items"] = [r for r in rows if (r["competitor"].lower(), r["url"]) not in old]
    else:
        a["new_items"] = None
    return a


def blocks(a, brand):
    b = [("title", "Competitor content scan"),
         ("p", f"{a['brand']}. {a['total']} items from {len(a['competitors'])} competitors, seen {a['dates'][0]} to {a['dates'][1]}. "
               "Public pages only. This report counts what was logged. It does not judge what is working for them."),
         ("h2", "What we looked at"),
         ("table", ["Channel", "Items logged"], [[c, str(n)] for c, n in a["channels"].most_common()]),
         ("h2", "At a glance"),
         ("table", ["Competitor", "Items", "Channels", "Top themes", "Top offers", "Needs a form"],
          [[c, str(p["items"]), _top(p["channels"], 3), _top(p["themes"]), _top(p["offers"]), f"{p['gated']} of {p['items']}"] for c, p in a["per"].items()])]
    theme_names = list(brand["themes"]) + (["other"] if a["themes"].get("other") else [])
    head = ["Theme"] + a["competitors"] + ["All competitors"] + (["Your pieces"] if a["has_inventory"] else [])
    rows = []
    for t in theme_names:
        row = [t] + [str(a["per"][c]["themes"][t]) for c in a["competitors"]] + [str(a["themes"][t])]
        if a["has_inventory"]:
            row.append(str(a["own"][t]) if t in brand["themes"] else "")
        rows.append(row)
    b += [("h2", "What they write about"),
          ("p", "Each item is matched to your brand themes by the trigger phrases in the brand profile. A theme logged by hand is kept as logged."),
          ("table", head, rows)]
    if a["themes"].get("other", 0) * 3 > a["total"]:
        b.append(("note", f"{a['themes']['other']} of {a['total']} items matched none of your themes. Add trigger phrases to the brand profile, or write the theme into the log by hand."))
    if a["formats"]:
        b += [("h2", "How they package it"), ("table", ["Format", "Items"], [[f, str(n)] for f, n in a["formats"].most_common()])]
    b += [("table", ["Offer", "Items"], [[o, str(n)] for o, n in a["offers"].most_common()] or [["No offers seen", "0"]]),
          ("p", f"{a['gated_total']} of {a['total']} items ask for a form before you can read or attend.")]
    b += [("h2", "Where they aim in the funnel"),
          ("table", ["Stage"] + a["competitors"] + ["All"], [[funnel.STAGE_NAMES[s]] + [str(a["per"][c]["stages"][s]) for c in a["competitors"]] + [str(a["stages"][s])] for s in funnel.STAGES])]
    if a["new_items"] is not None:
        b += [("h2", "What is new since the last scan")]
        if a["new_items"]:
            b.append(("table", ["Competitor", "Seen", "Item"], [[r["competitor"], r["date_seen"], [(r["headline"], r["url"])]] for r in a["new_items"]]))
        else:
            b.append(("p", "Nothing new in the log."))
    b.append(("h2", "Where you could stand out"))
    b.append(("note", "Questions for your team to decide. The counts are a prompt, not a recommendation."))
    if a["has_inventory"]:
        b.append(("p", "Competitors cover these themes and you have few pieces on them: " + (", ".join(a["covered_but_thin"]) or "none found") + "."))
    else:
        b.append(("p", "No content inventory was given, so your own coverage was not compared."))
    b.append(("p", "No competitor item was logged on these themes of yours: " + (", ".join(a["no_competitor_item"]) or "none") + ". That can be open space, or a theme buyers do not search for. Check the keyword data in step 3 before you decide."))
    thin_stage = [funnel.STAGE_NAMES[s] for s in funnel.STAGES if a["stages"][s] <= max(1, a["total"] // 10)]
    if thin_stage:
        b.append(("p", "Few competitor items sit at: " + ", ".join(thin_stage) + "."))
    b += [("h2", "What this scan does not tell you"), ("bullets", list(NOT_COVERED)),
          ("h2", "Everything we logged"),
          ("table", ["Competitor", "Seen", "Channel", "Theme", "Item"], [[r["competitor"], r["date_seen"], r["channel"], r["theme"], [(r["headline"], r["url"])]] for r in sorted(a["rows"], key=lambda r: (r["competitor"].lower(), r["date_seen"]))])]
    return b


def build(observations, brand, out, inventory=None, previous=None, offer_rules=None, funnel_rules=None):
    """Read, check, count and write the report. Returns (problems, warnings, written paths)."""
    rows = read(observations)
    problems, warnings = check(rows, brand)
    if problems:
        return problems, warnings, []
    rows = enrich(rows, brand, funnel_rules or funnel.load_rules(), offer_rules or load_offer_rules())
    a = analyze(rows, brand, inventory, previous)
    bl = blocks(a, brand)
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    docx_path, md_path = out.with_suffix(".docx"), out.with_suffix(".md")
    to_docx(bl, str(docx_path))
    md_path.write_text(to_markdown(bl), encoding="utf-8")
    return problems, warnings, [docx_path, md_path]
