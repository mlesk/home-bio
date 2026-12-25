#!/usr/bin/env python3
"""House biography toolkit. Python 3.8+, standard library only.

  python3 house.py init <folder> --address "12 Elm St" --place "Galena, Illinois"
  python3 house.py queries <folder>      search strings for this house, by year range
  python3 house.py check <folder>        find broken links, gaps and unsupported claims
  python3 house.py build <folder>        write report.html and the research/ files

<folder>/house.json is the single source of truth. Everything build writes is
generated from it, so edit house.json and rebuild instead of editing outputs.
"""
import argparse, base64, csv, datetime, html, json, mimetypes, re, sys
from pathlib import Path
from urllib.parse import quote_plus

ASSETS = Path(__file__).resolve().parent.parent / "assets"
CONFIDENCE = {"documented", "probable", "possible", "unverified"}
LINKS = {"proven", "inferred", "gap"}
SEEN = {"image", "transcript", "cited"}
SOURCE_TYPES = {"deed", "census", "map", "permit", "newspaper", "directory", "tax",
                "probate", "vital", "photo", "report", "book", "oral", "other"}
MATERIALS = {"brick", "frame", "stone", "concrete", "metal", "adobe", "unknown"}
CATEGORIES = {"people", "ownership", "building", "news", "neighborhood"}
SECTIONS = ["sources", "people", "ownership", "building", "households", "events",
            "chapters", "conflicts", "questions", "search_log"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]
DATE = re.compile(r"^([~<>]?)(\d{4})(?:-(\d\d)(?:-(\d\d))?)?$")
CITE = re.compile(r"\[(S\d+(?:\s*,\s*S\d+)*)\]")
PERSON = re.compile(r"\[\[([\w-]+)(?:\|([^\]]+))?\]\]")


# ---------------------------------------------------------------- dates

def parse(d):
    """Return (qualifier, year, month, day), or None when the date is malformed."""
    m = DATE.match(d) if isinstance(d, str) else None
    if not m:
        return None
    q, y, mo, da = m.group(1), int(m.group(2)), int(m.group(3) or 0), int(m.group(4) or 0)
    try:
        datetime.date(y, mo or 1, da or 1)
    except ValueError:
        return None
    return q, y, mo, da


def year(d):
    p = parse(d)
    return p[1] if p else None


def earliest(d):
    _, y, m, da = parse(d)
    return y, m or 1, da or 1


def latest(d):
    _, y, m, da = parse(d)
    return y, m or 12, da or 31


def show(d):
    p = parse(d)
    if not p:
        return "date unknown" if not d else str(d)
    q, y, m, da = p
    s = f"{MONTHS[m-1]} {da}, {y}" if da else f"{MONTHS[m-1]} {y}" if m else str(y)
    return {"~": "about ", "<": "by ", ">": "after "}.get(q, "") + s


def span(a, b, open_end="end not known"):
    if b and b[0] == "<":
        return f"{show(a)} until {show(b[1:])} at the latest"
    if a and a[0] == ">":
        return f"some time {show(a)} until {show(b) if b else open_end}"
    return f"{show(a)} to {show(b) if b else open_end}"


# ---------------------------------------------------------------- loading

def load(folder):
    path = Path(folder) / "house.json"
    if not path.exists():
        sys.exit(f"No house.json in {folder}. Start with: house.py init {folder} --address ...")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        sys.exit(f"house.json is not valid JSON: line {e.lineno}, column {e.colno}: {e.msg}")
    for s in SECTIONS:
        data.setdefault(s, [])
    data.setdefault("house", {})
    return data


def strings(node, path=""):
    if isinstance(node, str):
        yield path, node
    elif isinstance(node, dict):
        for k, v in node.items():
            yield from strings(v, f"{path}.{k}" if path else k)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from strings(v, f"{path}[{i}]")


# ---------------------------------------------------------------- check

def check(data, folder):
    """Errors make the report wrong or unsafe to share. Warnings need a judgement."""
    errors, warnings = [], []
    err, warn = errors.append, warnings.append
    h = data["house"]
    this_year = datetime.date.today().year

    for f in ("address", "place", "as_of"):
        if not h.get(f):
            err(f"house.{f} is missing")

    ids = {}
    for sec in ("sources", "people", "ownership", "events", "building", "households", "chapters"):
        for i, it in enumerate(data[sec]):
            k = it.get("id")
            if not k:
                err(f"{sec}[{i}] has no id")
            elif not re.fullmatch(r"[\w-]+", str(k)):
                err(f"{sec}[{i}]: id '{k}' may only use letters, digits, - and _")
            elif k in ids:
                err(f"id {k} is used twice ({ids[k]} and {sec})")
            else:
                ids[k] = sec
    source_ids = {s.get("id") for s in data["sources"]}
    people = {p.get("id"): p for p in data["people"]}

    # Every date must parse, wherever it is.
    for sec in ["house"] + SECTIONS:
        for path, v in strings(data[sec], sec):
            if re.search(r"\.(from|to|date|born|died|as_of|accessed)$", path) and v and ".relations[" not in path and not parse(v):
                err(f"{path}: '{v}' is not a date. Use 1851-06-05, 1851-06, 1851, ~1851, <1829 or >1916")
    if errors and any("is not a date" in e for e in errors):
        return errors, warnings  # later checks need real dates

    # References must resolve.
    used = set()
    def refs(owner, where, required=True):
        got = owner.get("sources") or []
        if required and not got:
            err(f"{where}: no source. Cite one, or move the claim to questions")
        for s in got:
            used.add(s)
            if s not in source_ids:
                err(f"{where}: source {s} does not exist")

    def level(it, where):
        if it.get("confidence") not in CONFIDENCE:
            err(f"{where}: confidence must be one of {', '.join(sorted(CONFIDENCE))}")

    for path, v in strings(data):
        for m in CITE.finditer(v):
            for s in re.split(r"\s*,\s*", m.group(1)):
                used.add(s)
                if s not in source_ids:
                    err(f"{path}: cites {s}, which does not exist")
        for m in PERSON.finditer(v):
            if m.group(1) not in people:
                err(f"{path}: links to person '{m.group(1)}', who does not exist")

    for s in data["sources"]:
        w = f"source {s.get('id')}"
        if s.get("type") not in SOURCE_TYPES:
            err(f"{w}: type must be one of {', '.join(sorted(SOURCE_TYPES))}")
        if not s.get("citation"):
            err(f"{w}: no citation")
        if s.get("seen") not in SEEN:
            err(f"{w}: seen must be image, transcript or cited")
        if s.get("seen") == "cited":
            if s.get("cited_in") not in source_ids:
                err(f"{w}: seen is 'cited', so cited_in must name the source that quotes it")
            else:
                used.add(s["cited_in"])
        if s.get("url") and not re.match(r"https?://", s["url"]):
            err(f"{w}: url must start with http:// or https://")
        if s.get("image"):
            p = (Path(folder) / s["image"]).resolve()
            if not p.is_file():
                err(f"{w}: image {s['image']} not found")
            elif Path(folder).resolve() not in p.parents:
                err(f"{w}: image must be inside the project folder")
            elif p.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp", ".gif"}:
                err(f"{w}: image must be JPG, PNG, WebP or GIF")
            if not s.get("rights"):
                warn(f"{w}: image has no rights note. Say why it may be reproduced")

    # People: evidence, plausibility, privacy.
    for p in data["people"]:
        w = f"person {p.get('id')} ({p.get('name')})"
        if not p.get("name"):
            err(f"{w}: no name")
        refs(p, w)
        b, d = p.get("born"), p.get("died")
        if b and d and earliest(b) > latest(d):
            err(f"{w}: born after death")
        if b and d and year(d) - year(b) > 105:
            warn(f"{w}: lived {year(d)-year(b)} years. Are these two people merged?")
        for st in p.get("stays", []):
            sw = f"{w} stay {st.get('from')}"
            refs(st, sw)
            level(st, sw)
            if not st.get("from"):
                err(f"{sw}: no from date")
                continue
            if st.get("to") and earliest(st["from"]) > latest(st["to"]):
                err(f"{sw}: ends before it starts")
            if b and latest(st["from"]) < earliest(b):
                err(f"{sw}: starts before birth")
            if d and st.get("to") and earliest(st["to"]) > latest(d):
                err(f"{sw}: ends after death")
        if not p.get("living") and not d and not p.get("deceased_basis"):
            recent = [year(st["from"]) for st in p.get("stays", []) if st.get("from")]
            recent += [year(o["from"]) for o in data["ownership"] if o.get("from")
                       and (p.get("id") in o.get("people", []) or p.get("name") in o.get("owners", []))]
            if (b and year(b) > this_year - 110) or (not b and recent and max(recent) > this_year - 90):
                err(f"{w}: may be living. Set living: true, or add died or deceased_basis")

    for p in data["people"]:
        if p.get("living") and p.get("name"):
            called = [n.lower() for n in [p["name"], *p.get("aka", [])]]
            link = re.compile(rf'"{re.escape(p["id"])}"|\[\[{re.escape(p["id"])}[\]|]')
            for sec in ["house"] + SECTIONS:
                for i, it in enumerate(data[sec] if isinstance(data[sec], list) else [data[sec]]):
                    if it is not p and any(n in v.lower() for _, v in strings(it) for n in called):
                        err(f"{sec}[{i}]: names {p['name']}, who is living. Reword it ('a later owner')")
                    if it is not p and link.search(json.dumps(it)):
                        err(f"{sec}[{i}]: links to {p['id']}, who is living and is left out of the report")

    # Ownership: each tenure must meet the next one, or say that it does not.
    own = data["ownership"]
    for i, o in enumerate(own):
        w = f"ownership {o.get('id')}"
        refs(o, w, required=o.get("link") != "gap")
        if o.get("link") not in LINKS:
            err(f"{w}: link must be proven, inferred or gap (how it joins the owner before)")
        if o.get("link") != "gap":
            level(o, w)
        if not o.get("owners"):
            err(f"{w}: owners is empty")
        if not o.get("from"):
            err(f"{w}: no from date")
            continue
        if o.get("link") == "proven" and not o.get("reference"):
            err(f"{w}: link is proven but there is no deed reference (book, page or document number)")
        if o.get("link") == "inferred" and not o.get("note"):
            warn(f"{w}: link is inferred. Add a note that says from what")
        for pid in o.get("people", []):
            if pid not in people:
                err(f"{w}: person {pid} does not exist")
        if (o.get("link") != "gap" and not o.get("people") and not o.get("not_living")
                and not re.fullmatch(r"(an?|the)?\s*(private|present|current) owners?", " ".join(o.get("owners") or []).lower())
                and year(o.get("to") or h.get("as_of") or str(this_year)) > this_year - 40):
            warn(f"{w}: recent owner '{'; '.join(o.get('owners') or [])}'. If this is a living person, write "
                 "'A private owner'. If not (a company, or someone who has died), add not_living: true")
        if i and own[i-1].get("from"):
            prev = own[i-1]
            if earliest(o["from"]) < earliest(prev["from"]):
                err(f"{w}: out of order. Sort ownership oldest first")
            if not prev.get("to"):
                err(f"ownership {prev.get('id')}: needs a to date, because {o.get('id')} follows it")
            elif latest(prev["to"]) < earliest(o["from"]):
                err(f"{w}: nobody owns the house from {show(prev['to'])} to {show(o['from'])}. "
                    "Add an entry with link: gap")
            elif earliest(prev["to"]) > latest(o["from"]):
                warn(f"{w}: overlaps {prev.get('id')}. Explain it in a note, or fix a date")

    for e in data["events"]:
        w = f"event {e.get('id')}"
        refs(e, w)
        level(e, w)
        if not e.get("date"):
            err(f"{w}: no date")
        if e.get("category") not in CATEGORIES:
            err(f"{w}: category must be one of {', '.join(sorted(CATEGORIES))}")
        for pid in e.get("people", []):
            if pid not in people:
                err(f"{w}: person {pid} does not exist")
    for b in data["building"]:
        w = f"building {b.get('id')}"
        refs(b, w)
        if not b.get("from"):
            err(f"{w}: no from date")
        for sh in (b.get("plan") or {}).get("shapes", []):
            if sh.get("material") not in MATERIALS:
                err(f"{w}: plan material must be one of {', '.join(sorted(MATERIALS))}")
            if not all(isinstance(sh.get(k), (int, float)) for k in "xywh"):
                err(f"{w}: each plan shape needs numbers for x, y, w and h")
    for hh in data["households"]:
        w = f"household {hh.get('id')}"
        refs(hh, w)
        if not hh.get("date"):
            err(f"{w}: no date")
        for m in hh.get("members", []):
            pid = m.get("person")
            if pid and pid not in people:
                err(f"{w}: person {pid} does not exist")
            if pid in people and hh.get("date") and people[pid].get("born") and isinstance(m.get("age"), int):
                off = abs(year(hh["date"]) - year(people[pid]["born"]) - m["age"])
                if off > 3:
                    warn(f"{w}: {m.get('name')} is {m['age']}, which is {off} years from the birth date. Same person?")
    for c in data["chapters"]:
        w = f"chapter {c.get('id')}"
        if not c.get("from"):
            err(f"{w}: no from date")
        paras = re.split(r"\n\s*\n", c.get("text", ""))
        for n, para in enumerate(paras, 1):
            # A quotation may be cited in the paragraph that leads into it, or the other way round.
            near = para + (paras[n-2] if para.startswith(">") and n > 1 else "") + (
                paras[n] if n < len(paras) and paras[n].startswith(">") else "")
            if para.strip() and not CITE.search(near):
                warn(f"{w}: paragraph {n} cites nothing")
    for i, c in enumerate(data["conflicts"]):
        if len(c.get("versions", [])) < 2:
            err(f"conflicts[{i}]: needs two or more versions")
        if not c.get("finding"):
            err(f"conflicts[{i}]: no finding. Say which version the report uses and why")
        for v in c.get("versions", []):
            refs(v, f"conflicts[{i}] version")
    for i, q in enumerate(data["questions"]):
        if not q.get("next_step"):
            warn(f"questions[{i}]: no next_step. Say which record, at which office")
    for s in sorted(source_ids - used - {None}):
        warn(f"source {s} is never cited")
    if not data["search_log"]:
        warn("search_log is empty. Record searches as you go, including the ones that found nothing")
    if not data["questions"]:
        warn("questions is empty. A finished house history nearly always has open questions")
    return errors, warnings


# ---------------------------------------------------------------- build

def public(data):
    """Copy of the data that is safe to put in the report: living people are left out."""
    out = json.loads(json.dumps(data))
    hidden = [p for p in out["people"] if p.get("living")]
    out["people"] = [p for p in out["people"] if not p.get("living")]
    out["withheld"] = len(hidden)
    return out


def plain(text, sources=True):
    text = PERSON.sub(lambda m: m.group(2) or m.group(1), text or "")
    return text if sources else CITE.sub("", text)


def build(data, folder):
    folder = Path(folder)
    out = public(data)
    names = {p["id"]: p["name"] for p in out["people"]}
    total = 0
    for s in out["sources"]:
        if s.get("image"):
            raw = (folder / s["image"]).read_bytes()
            total += len(raw)
            mime = mimetypes.guess_type(s["image"])[0] or "image/jpeg"
            s["image_data"] = f"data:{mime};base64,{base64.b64encode(raw).decode()}"
    fonts = "".join(
        f"@font-face{{font-family:'{fam}';font-style:{style};font-weight:{w};font-display:swap;"
        f"src:url(data:font/woff2;base64,{base64.b64encode((ASSETS/'fonts'/f).read_bytes()).decode()}) format('woff2')}}\n"
        for fam, style, w, f in [
            ("Besley", "normal", "400 900", "besley-latin-wght-normal.woff2"),
            ("Libre Franklin", "normal", "100 900", "libre-franklin-latin-wght-normal.woff2"),
            ("Libre Franklin", "italic", "100 900", "libre-franklin-latin-wght-italic.woff2")])
    page = (ASSETS / "report-template.html").read_text(encoding="utf-8")
    # "<" is escaped so that no text in the data can close the script element.
    blob = json.dumps(out, ensure_ascii=False).replace("<", "\\u003c")
    title = out["house"].get("name") or out["house"]["address"]
    for mark, value in (("/*FONTS*/", fonts), ("__TITLE__", html.escape(title)), ("__DATA__", blob)):
        if page.count(mark) != 1:
            sys.exit(f"Template is damaged: expected {mark} once")
        page = page.replace(mark, value)
    report = folder / "report.html"
    report.write_text(page, encoding="utf-8")
    if total > 12_000_000:
        print(f"Note: images add {total/1e6:.0f} MB. Resize scans to about 1600 px wide to keep the page quick.")
    write_research(out, folder / "research", names)
    return report


def table(head, rows):
    cell = lambda v: str(v if v not in (None, "") else "-").replace("|", "\\|").replace("\n", " ")
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
                     + ["| " + " | ".join(cell(c) for c in r) + " |" for r in rows]) + "\n"


def write_research(d, folder, names):
    folder.mkdir(exist_ok=True)
    h = d["house"]
    top = lambda t: f"# {t}\n\n{h.get('address')}, {h.get('place')}. Covers events up to {show(h.get('as_of'))}.\n\n"
    src = lambda it: ", ".join(it.get("sources") or [])

    bio = top(h.get("name") or h["address"]) + plain(h.get("summary", "")) + "\n"
    for c in d["chapters"]:
        text = PERSON.sub(lambda m: m.group(2) or names.get(m.group(1), m.group(1)), c.get("text", ""))
        bio += f"\n## {c['title']}\n\n*{span(c['from'], c.get('to'), 'now')}*\n\n{text}\n"
    bio += "\n## Sources\n\n" + "\n".join(f"- **{s['id']}** {s['citation']}" for s in d["sources"]) + "\n"
    (folder / "1-biography.md").write_text(bio, encoding="utf-8")

    (folder / "2-chain-of-title.md").write_text(top("Chain of title") + table(
        ["From", "To", "Owner", "Got it from", "Instrument", "Reference", "Price", "Link", "Sources", "Note"],
        [[show(o["from"]), show(o["to"]) if o.get("to") else "latest known", "; ".join(o["owners"]), o.get("grantor"),
          o.get("instrument"), o.get("reference"), o.get("price"), o.get("link"), src(o), plain(o.get("note"))]
         for o in d["ownership"]]), encoding="utf-8")

    ppl = top("People")
    if d.get("withheld"):
        ppl += f"{d['withheld']} living or possibly living person(s) left out for privacy.\n\n"
    ppl += table(["Name", "Born", "Died", "Here", "As", "Confidence", "Sources"],
        [[p["name"], show(p["born"]) if p.get("born") else None, show(p["died"]) if p.get("died") else None,
          "; ".join(span(s["from"], s.get("to")) for s in p.get("stays", [])) or "not shown to live here",
          "; ".join(s.get("role", "") for s in p.get("stays", [])) or p.get("role"),
          "; ".join(s["confidence"] for s in p.get("stays", [])), src(p)] for p in d["people"]])
    for hh in d["households"]:
        ppl += f"\n## {hh['title']}\n\n" + table(
            ["Name", "Relation", "Age", "Birthplace", "Occupation", "Note"],
            [[m.get(k) for k in ("name", "relation", "age", "birthplace", "occupation", "note")] for m in hh["members"]])
        ppl += f"\nSources: {src(hh)}. {plain(hh.get('note'))}\n"
    (folder / "3-people-and-households.md").write_text(ppl, encoding="utf-8")

    rows = [(e["date"], e["title"], plain(e.get("text")), e["confidence"], src(e)) for e in d["events"]]
    rows += [(b["from"], b["title"], plain(b.get("text")), "", src(b)) for b in d["building"]]
    rows.sort(key=lambda r: earliest(r[0]))
    (folder / "4-timeline.md").write_text(top("Timeline") + table(
        ["Date", "What happened", "Detail", "Confidence", "Sources"], [[show(r[0]), *r[1:]] for r in rows]), encoding="utf-8")

    q = top("Conflicts and open questions") + "## Where the records disagree\n"
    for c in d["conflicts"]:
        q += f"\n### {c['question']}\n\n" + "".join(f"- {plain(v['claim'])} ({src(v)})\n" for v in c["versions"])
        q += f"\n**Finding:** {plain(c['finding'])}\n"
    q += "\n## Still to find\n"
    for x in d["questions"]:
        q += f"\n- **{x['question']}** {plain(x.get('why'))} *Next step:* {x.get('next_step', '-')}"
    (folder / "5-conflicts-and-open-questions.md").write_text(q + "\n", encoding="utf-8")

    def sheet(name, cols, rows):
        with open(folder / name, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(cols)
            for r in rows:
                # A leading = + - or @ would run as a formula in a spreadsheet.
                w.writerow([("'" + v if isinstance(v, str) and v[:1] in "=+-@" else v)
                            for v in (r.get(c, "") for c in cols)])
    sheet("6-source-register.csv", ["id", "type", "title", "date", "citation", "repository", "url",
          "accessed", "seen", "cited_in", "rights", "notes"], d["sources"])
    sheet("7-search-log.csv", ["date", "where", "query", "result", "note"], d["search_log"])


# ---------------------------------------------------------------- queries

ABBR = {"Street": "St", "Avenue": "Ave", "Road": "Rd", "Boulevard": "Blvd", "Place": "Pl",
        "Court": "Ct", "Drive": "Dr", "Lane": "La", "Terrace": "Ter", "Square": "Sq"}


def variants(address):
    """Forms that old newspapers and directories use for a street address."""
    a = address.split(",")[0].strip()
    out = [a]
    for full, ab in ABBR.items():
        if re.search(rf"\b{full}\b", a):
            out.append(re.sub(rf"\b{full}\b", ab, a))
            bare = re.sub(rf"\s*\b{full}\b.*$", "", a)
            out.append(bare)
    return list(dict.fromkeys(out))


def queries(data):
    h = data["house"]
    end = year(h.get("as_of")) or datetime.date.today().year
    starts = [year(o["from"]) for o in data["ownership"] if o.get("from")]
    first = min(starts) if starts else 1836
    lines = [f"# Searches for {h['address']}, {h['place']}\n",
             "Tick these off in search_log, including the ones that find nothing.\n"]
    addrs = [(h["address"], None, None)] + [(a["address"], a.get("from"), a.get("to")) for a in h.get("former_addresses", [])]
    state = h.get("place", "").split(",")[-1].strip().lower()

    def loc(phrase, a, b):
        return ("https://www.loc.gov/collections/chronicling-america/?dl=page&ops=PHRASE&searchType=advanced"
                f"&qs={quote_plus(phrase)}&start_date={a}-01-01&end_date={b}-12-31"
                + (f"&location_state={quote_plus(state)}" if state else ""))
    lines.append("\n## The address, in newspapers and directories\n")
    for a, f, t in addrs:
        lo, hi = max(first, year(f) or first), min(end, year(t) or end, 1963)
        lines.append(f"\n**{a}**, {lo} to {hi}\n")
        for v in variants(a):
            lines.append(f'- `"{v}"` [Chronicling America]({loc(v, lo, hi)})')
    lines.append("\n## The people, five years either side of their time here\n")
    named = {p["id"]: p["name"] for p in data["people"]}
    for p in data["people"]:
        if p.get("living"):
            continue
        name, aka, stays = p["name"], p.get("aka", []), p.get("stays", [])
        wed = [named.get(r["to"], "") for r in p.get("relations", []) if re.match(r"(wife|widow)", r.get("type", ""))]
        ys = [year(s[k]) for s in stays for k in ("from", "to") if s.get(k)]
        if not ys:
            continue
        lo, hi = min(ys) - 5, min(max(ys) + 5, end)
        parts = re.sub(r"[\[\]]", "", name).split()
        forms = [" ".join(parts)] + aka
        if len(parts) > 1:
            forms += [f"{parts[0][0]}. {parts[-1]}"]
        forms += [f"Mrs. {w}" for w in wed if w]
        lines.append(f"- {lo} to {hi}: " + ", ".join(f'`"{x}"`' for x in dict.fromkeys(forms))
                     + (f" [Chronicling America]({loc(forms[0], lo, min(hi, 1963))})" if lo <= 1963 else ""))
    lines.append("\n## Census years the house could appear in\n")
    built = year(h.get("built", "")) or first
    fed = [y for y in range(1850, 1960, 10) if built <= y + 1 and y <= end]
    lines.append("- United States: " + ", ".join(str(y) + (" (nearly all burned)" if y == 1890 else "") for y in fed))
    lines.append("- Before 1880 no street address was written, so match by neighbours, ward and visit order.")
    lines.append("- Check whether the state took its own census in the years between.")
    gaps = [o for o in data["ownership"] if o.get("link") == "gap"]
    if gaps:
        lines.append("\n## Deed gaps to close\n")
        for o in gaps:
            lines.append(f"- {span(o['from'], o.get('to'), 'now')}: search the grantee index for the next known owner, "
                         "then the grantor index for the last known owner. Try probate and tax sales too.")
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- commands

def init(folder, address, place):
    folder = Path(folder)
    target = folder / "house.json"
    if target.exists():
        sys.exit(f"{target} already exists. Not overwriting it.")
    (folder / "evidence").mkdir(parents=True, exist_ok=True)
    data = {"house": {"name": address, "address": address, "place": place, "tagline": "", "built": "",
                      "parcel": "", "legal_description": "", "summary": "", "former_addresses": [],
                      "as_of": datetime.date.today().isoformat()}}
    data.update({s: [] for s in SECTIONS})
    target.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Created {target}. Put scans and photos in {folder/'evidence'}.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for c in ("init", "queries", "check", "build"):
        p = sub.add_parser(c)
        p.add_argument("folder")
        if c == "init":
            p.add_argument("--address", required=True)
            p.add_argument("--place", required=True, help='"City, State"')
        if c == "build":
            p.add_argument("--draft", action="store_true", help="build with errors, except privacy errors")
    a = ap.parse_args()
    if a.cmd == "init":
        return init(a.folder, a.address, a.place)
    data = load(a.folder)
    if a.cmd == "queries":
        out = Path(a.folder) / "searches.md"
        out.write_text(queries(data), encoding="utf-8")
        return print(f"Wrote {out}")
    errors, warnings = check(data, a.folder)
    for e in errors:
        print("ERROR  ", e)
    for w in warnings:
        print("warning", w)
    print(f"{len(errors)} errors, {len(warnings)} warnings")
    if a.cmd == "check":
        sys.exit(1 if errors else 0)
    blocking = [e for e in errors if "living" in e] if a.draft else errors
    if blocking:
        sys.exit("Not built. Fix the errors above" + ("." if a.draft else ", or use --draft to preview."))
    print(f"Wrote {build(data, a.folder)} and {Path(a.folder)/'research'}")
    if any(p.get("living") for p in data["people"]):
        print("Share only report.html and research/. house.json and evidence/ may name living people.")


if __name__ == "__main__":
    main()
