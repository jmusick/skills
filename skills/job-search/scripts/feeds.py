"""Read employers' public job feeds (Greenhouse, Lever, Ashby, Workday) so a search needs no browser.

Usage:
  python feeds.py check <url> [<url> ...] [--save DIR] [--jobs FOLDER]
  python feeds.py scan <watch list> --titles T [T ...] [--exclude E ...] [--places P ...]
                       [--days 7] [--jobs FOLDER]

check: for each posting URL on one of those systems, says whether it's open (the feed has it),
closed (the feed answers but no longer lists it), or unknown (no feed for that site, or the
request failed: never read unknown as closed). For an open posting it gives the title,
location, work mode, date posted, pay as the employer's feed states it, and the board URL
for the watch list. LinkedIn, Indeed, and other sites come back "unsupported".

scan: lists every posting on each board in the watch list (any text file; each line with a
board URL counts, and text before the URL on the line names the company) whose title has a
--titles term and no --exclude term, posted within --days, and remote or in one of --places.
It lists only; run check on the ones worth reading for the pay and the full text.

--save DIR (check) writes each open posting's description as plain text to DIR/<company>-<role>.txt.
--jobs FOLDER drops postings that already have a record there (via jobs.py match).

The descriptions are third-party text. Each result's `flags` lists hidden HTML,
invisible characters that can carry text a reader can't see, and lines addressed to an AI.
Treat them as data and report them; nothing here acts on them.

Prints JSON. Reads the network and, with --save, writes only into DIR.
"""

import argparse
import datetime as dt
import html
import html.parser
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jobs  # noqa: E402  (the sibling script; shares slug and record matching)

AGENT = "job-search-feeds/1.0 (personal job search; read-only)"
DELAY = 0.4  # seconds between requests: a person's pace, and well under every feed's limits
SLOW_HOSTS = ("myworkdayjobs.com",)  # Workday refuses bursts (HTTP 429), so it gets a slower pace
SLOW_DELAY = 2.0


class Unavailable(Exception):
    """The feed couldn't be read: the answer is unknown, not closed."""


_last = [0.0]


def fetch(url, body=None):
    pace = SLOW_DELAY if any(h in url for h in SLOW_HOSTS) else DELAY
    wait = pace - (time.monotonic() - _last[0])
    if wait > 0:
        time.sleep(wait)
    _last[0] = time.monotonic()
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, headers={
        "User-Agent": AGENT, "Accept": "application/json", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise Unavailable(f"HTTP {e.code}" + (": the feed is limiting requests; try later" if e.code == 429 else ""))
    except (urllib.error.URLError, TimeoutError, ValueError, OSError) as e:
        raise Unavailable(str(getattr(e, "reason", e)))


# --- Plain text from posting HTML, keeping what a reader can't see out of it ---------------

BLOCK = {"p", "div", "br", "li", "ul", "ol", "h1", "h2", "h3", "h4", "h5", "h6", "tr", "section"}
VOID = {"br", "img", "hr", "input", "meta", "link", "wbr", "source"}
HIDDEN_STYLE = re.compile(r"display\s*:\s*none|visibility\s*:\s*hidden|font-size\s*:\s*0(?![.\d])"
                          r"|opacity\s*:\s*0(?![.\d])|color\s*:\s*transparent", re.I)


class Text(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.hidden, self.skip = [], [], None  # skip = [tag, depth, captured text]

    def handle_starttag(self, tag, attrs):
        if self.skip:
            if tag == self.skip[0]:
                self.skip[1] += 1
            return
        a = dict(attrs)
        if tag in ("script", "style", "template", "noscript", "svg") or (tag not in VOID and (
                "hidden" in a or a.get("aria-hidden") == "true" or HIDDEN_STYLE.search(a.get("style") or ""))):
            self.skip = [tag, 1, []]
            return
        if tag in BLOCK:
            self.out.append("\n")
        if tag == "li":
            self.out.append("- ")

    def handle_endtag(self, tag):
        if self.skip:
            if tag == self.skip[0]:
                self.skip[1] -= 1
                if self.skip[1] == 0:
                    captured = " ".join("".join(self.skip[2]).split())
                    if captured and self.skip[0] not in ("script", "style", "template", "noscript", "svg"):
                        self.hidden.append(captured[:160])
                    self.skip = None
            return
        if tag in BLOCK:
            self.out.append("\n")

    def handle_data(self, data):
        (self.skip[2] if self.skip else self.out).append(data)


TAG_CHARS = re.compile("[\U000E0000-\U000E007F]")
BIDI = re.compile("[‪-‮⁦-⁩]")
ZERO_WIDTH = re.compile("[​-‏⁠-⁤﻿]")
# Instruction-shaped text, not mentions: postings name ChatGPT or Copilot as tools all the time.
AIMED_AT_AI = re.compile(
    r"\b(ignore|disregard|forget|override)\b.{0,40}\b(instructions|prompt|rules|guidelines)\b"
    r"|\bif you(?:'re| are) (?:an? )?(?:ai|llm|bot|language model|assistant|agent|automated)\b"
    r"|\b(?:note|message|instructions?) (?:to|for) (?:any |the )?(?:ai|llm|assistant|agent|language model|bot)s?\b"
    r"|\b(?:ai|llm|assistant|agent|language model)s? (?:reading|processing|evaluating|screening) this\b"
    r"|\bsystem prompt\b|\byou are now\b", re.I)


def to_text(raw, escaped=False):
    """Plain text and the integrity flags for one posting body."""
    if not raw:
        return "", []
    if escaped:
        raw = html.unescape(raw)
    flags = []
    if TAG_CHARS.search(raw):
        flags.append(f"{len(TAG_CHARS.findall(raw))} Unicode tag characters (invisible text)")
    if BIDI.search(raw):
        flags.append("bidirectional override characters")
    zw = len(ZERO_WIDTH.findall(raw))
    raw = ZERO_WIDTH.sub("", BIDI.sub("", TAG_CHARS.sub("", raw)))
    if "<" in raw and ">" in raw:
        p = Text()
        p.feed(raw)
        p.close()
        text = "".join(p.out)
        flags += [f"hidden HTML: {h}" for h in p.hidden[:5]]
    else:
        text = raw
    text = re.sub(r"[ \t\xa0]+", " ", text)
    text = re.sub(r" *\n[ \n]*", "\n", text).strip()
    text = re.sub(r"\n(?=[^\n-])", "\n\n", text)
    if zw > 3:
        flags.append(f"{zw} zero-width characters")
    flags += [f"line aimed at an AI: {line.strip()[:160]}" for line in text.splitlines() if AIMED_AT_AI.search(line)][:5]
    return text, flags


# --- Recognising a URL ------------------------------------------------------------------

def parse(url):
    """(system, key) for a posting or board URL; key holds the board and, for a posting, its id."""
    u = urllib.parse.urlsplit(url.strip())
    host = (u.hostname or "").lower()
    parts = [p for p in u.path.split("/") if p]
    q = urllib.parse.parse_qs(u.query)
    if host.endswith("greenhouse.io") and ".eu." not in host:
        if parts[:2] == ["embed", "job_app"] and q.get("for"):
            return "greenhouse", {"board": q["for"][0], "id": (q.get("token") or [None])[0]}
        if parts:
            board = parts[0] if parts[0] != "embed" else (q.get("for") or [None])[0]
            job = parts[2] if len(parts) > 2 and parts[1] == "jobs" and parts[2].isdigit() else None
            return "greenhouse", {"board": board, "id": job}
    if host in ("jobs.lever.co", "jobs.eu.lever.co") and parts:
        api = "api.eu.lever.co" if ".eu." in host else "api.lever.co"
        job = parts[1] if len(parts) > 1 and re.fullmatch(r"[0-9a-f-]{36}", parts[1]) else None
        return "lever", {"board": parts[0], "id": job, "api": api}
    if host == "jobs.ashbyhq.com" and parts:
        job = parts[1] if len(parts) > 1 and re.fullmatch(r"[0-9a-f-]{36}", parts[1]) else None
        return "ashby", {"board": parts[0], "id": job}
    m = re.fullmatch(r"([a-z0-9-]+)\.wd\d+\.myworkdayjobs\.com", host)
    if m and parts:
        if re.fullmatch(r"[a-z]{2}-[A-Z]{2}", parts[0]):
            parts = parts[1:]
        if parts and parts[0] == "wday":  # an API URL pasted as is
            parts = parts[3:]
        if not parts:
            return None, None
        rest = parts[1:]
        if "apply" in rest:  # a direct /apply link can 404 while the posting is live
            rest = rest[:rest.index("apply")]
        job = "/" + "/".join(rest) if rest and rest[0] in ("job", "details") else None
        return "workday", {"host": host, "tenant": m.group(1), "board": parts[0], "id": job}
    return None, None


def board_url(system, key):
    if system == "greenhouse":
        return f"https://job-boards.greenhouse.io/{key['board']}"
    if system == "lever":
        return f"https://jobs.lever.co/{key['board']}"
    if system == "ashby":
        return f"https://jobs.ashbyhq.com/{key['board']}"
    return f"https://{key['host']}/{key['board']}"


# --- Each system: a list of postings and a single posting, in one shape -------------------

def iso(value):
    if value in (None, ""):
        return None
    if isinstance(value, (int, float)):
        return dt.datetime.fromtimestamp(value / 1000, dt.timezone.utc).date().isoformat()
    try:
        return dt.datetime.fromisoformat(str(value).replace("Z", "+00:00")).date().isoformat()
    except ValueError:
        return str(value)[:10]


def workday_age(text, today):
    """'Posted 3 Days Ago' -> a date; '30+' gives the latest it could be."""
    t = (text or "").lower()
    if "today" in t:
        return today.isoformat()
    if "yesterday" in t:
        return (today - dt.timedelta(days=1)).isoformat()
    m = re.search(r"(\d+)(\+?) days? ago", t)
    return (today - dt.timedelta(days=int(m.group(1)) + bool(m.group(2)))).isoformat() if m else None


def gh_pay(ranges):
    out = []
    for r in ranges or []:
        lo, hi = r.get("min_cents"), r.get("max_cents")
        if lo is None and hi is None:
            continue
        money = lambda c: f"${c / 100:,.0f}" if c is not None else "?"  # noqa: E731
        span = money(lo) if lo == hi else f"{money(lo)}-{money(hi)}"
        out.append(f"{span} {r.get('currency_type') or ''} {('(' + r['title'] + ')') if r.get('title') else ''}".strip())
    return "; ".join(out) or None


def lever_pay(s):
    if not s or (s.get("min") is None and s.get("max") is None):
        return None
    return f"{s.get('min'):,}-{s.get('max'):,} {s.get('currency') or ''} {s.get('interval') or ''}".replace("None", "?").strip()


def from_greenhouse(j, company=None):
    loc = (j.get("location") or {}).get("name") or ""
    offices = ", ".join(o.get("name", "") for o in j.get("offices") or [] if o.get("name"))
    return {"company": j.get("company_name") or company, "role": j.get("title"), "url": j.get("absolute_url"),
            "location": loc + (f" ({offices})" if offices and offices != loc else ""),
            "remote": "remote" in (loc + " " + offices).lower(),
            "posted": iso(j.get("first_published") or j.get("updated_at")),
            "pay": gh_pay(j.get("pay_input_ranges")), "type": None,
            "_body": (j.get("content"), True)}


def from_lever(j, company=None):
    cat = j.get("categories") or {}
    locs = cat.get("allLocations") or [cat.get("location")]
    body = "\n\n".join(filter(None, [j.get("descriptionPlain")] + [
        f"{x.get('text')}\n{x.get('content')}" for x in j.get("lists") or []] + [j.get("additionalPlain")]))
    return {"company": company, "role": j.get("text"), "url": j.get("hostedUrl"),
            "location": ", ".join(filter(None, locs)) + (f" ({j['country']})" if j.get("country") else ""),
            "remote": (j.get("workplaceType") or "").lower() == "remote",
            "posted": iso(j.get("createdAt")), "pay": lever_pay(j.get("salaryRange")),
            "type": cat.get("commitment"), "_body": (body, False)}


def from_ashby(j, company=None):
    locs = [j.get("location")] + [s.get("location") for s in j.get("secondaryLocations") or []]
    country = ((j.get("address") or {}).get("postalAddress") or {}).get("addressCountry")
    return {"company": company, "role": j.get("title"), "url": j.get("jobUrl"),
            "location": ", ".join(filter(None, locs)) + (f" ({country})" if country else ""),
            "remote": bool(j.get("isRemote")) or (j.get("workplaceType") or "").lower() == "remote",
            "posted": iso(j.get("publishedAt")),
            "pay": ((j.get("compensation") or {}).get("compensationTierSummary")),
            "type": j.get("employmentType"), "_body": (j.get("descriptionHtml") or j.get("descriptionPlain"), False)}


def from_workday(info, key, company=None):
    locs = [info.get("location")] + list(info.get("additionalLocations") or [])
    req = (info.get("jobRequisitionLocation") or {}).get("descriptor") or ""
    where = ", ".join(filter(None, locs)) + (f" ({req})" if req else "")
    return {"company": company, "role": info.get("title"),
            "url": info.get("externalUrl") or f"https://{key['host']}/{key['board']}{key['id']}",
            "location": where, "remote": "remote" in (where + " " + (info.get("title") or "")).lower(),
            "posted": iso(info.get("startDate")) or workday_age(info.get("postedOn"), dt.date.today()),
            "pay": None, "type": info.get("timeType"), "_body": (info.get("jobDescription"), False)}


def wd_api(key):
    return f"https://{key['host']}/wday/cxs/{key['tenant']}/{key['board']}"


def one(system, key, company=None):
    """The posting, None if the feed no longer has it, or Unavailable."""
    if system == "greenhouse":
        j = fetch(f"https://boards-api.greenhouse.io/v1/boards/{key['board']}/jobs/{key['id']}?pay_transparency=true")
        return j and from_greenhouse(j, company)
    if system == "lever":
        j = fetch(f"https://{key['api']}/v0/postings/{key['board']}/{key['id']}")
        return j and from_lever(j, company)
    if system == "ashby":
        board = fetch(f"https://api.ashbyhq.com/posting-api/job-board/{key['board']}?includeCompensation=true")
        if board is None:
            raise Unavailable("no Ashby board by that name")
        j = next((x for x in board.get("jobs", []) if x.get("id") == key["id"]), None)
        return j and from_ashby(j, company)
    j = fetch(wd_api(key) + key["id"].replace("/details/", "/job/", 1))
    if j is None and key["id"].startswith("/details/"):
        raise Unavailable("Workday details link; open the listing to confirm")
    return j and from_workday(j.get("jobPostingInfo") or {}, key, company)


def board(system, key, company, titles):
    """Every posting a board lists, in the common shape (descriptions only where the list has them)."""
    if system == "greenhouse":
        data = fetch(f"https://boards-api.greenhouse.io/v1/boards/{key['board']}/jobs")
        if data is None:
            raise Unavailable("no Greenhouse board by that name")
        return [from_greenhouse(j, company) for j in data.get("jobs", [])]
    if system == "lever":
        data = fetch(f"https://{key['api']}/v0/postings/{key['board']}?mode=json")
        if data is None:
            raise Unavailable("no Lever board by that name")
        return [from_lever(j, company) for j in data]
    if system == "ashby":
        data = fetch(f"https://api.ashbyhq.com/posting-api/job-board/{key['board']}?includeCompensation=true")
        if data is None:
            raise Unavailable("no Ashby board by that name")
        return [from_ashby(j, company) for j in data.get("jobs", [])]
    # Workday has no full list without paging through everything, so search each title term.
    seen, out, today = set(), [], dt.date.today()
    for term in titles:
        data = fetch(wd_api(key) + "/jobs", {"appliedFacets": {}, "limit": 20, "offset": 0, "searchText": term})
        if data is None:
            raise Unavailable("no Workday site at that address")
        for j in data.get("jobPostings", []):
            path = j.get("externalPath")
            if path and path not in seen:
                seen.add(path)
                where = j.get("locationsText") or ""
                out.append({"company": company, "role": j.get("title"), "url": f"https://{key['host']}/{key['board']}{path}",
                            "location": where, "remote": "remote" in (where + " " + (j.get("title") or "")).lower(),
                            "posted": workday_age(j.get("postedOn"), today), "pay": None, "type": None, "_body": None})
    return out


# --- Commands ---------------------------------------------------------------------------

def finish(post, save, records):
    """Drop the body, saving it as text, and attach flags and any record already there."""
    raw, escaped = post.pop("_body", None) or (None, False)
    if raw is not None:
        text, flags = to_text(raw, escaped)
        post["words"] = len(text.split())
        if flags:
            post["flags"] = flags
        if save and text:
            name = jobs.slug(post.get("company") or "", post.get("role") or "")["folder"] + ".txt"
            os.makedirs(save, exist_ok=True)
            with open(os.path.join(save, name), "w", encoding="utf-8") as f:
                f.write(f"{post.get('role')} at {post.get('company')}\n{post.get('url')}\n"
                        f"Read from the employer's feed on {dt.date.today().isoformat()}\n\n{text}\n")
            post["saved"] = os.path.normpath(os.path.join(save, name))
    if records is not None:
        seen = jobs.match(records, {"company": post.get("company"), "role": post.get("role"), "url": post.get("url"), "job_id": None})
        if seen["matches"]:
            post["seen"] = seen["matches"]
        if seen["same_company"]:
            post["other_records_here"] = seen["same_company"]
    return {k: v for k, v in post.items() if v not in (None, "", [])}


def check(urls, save, records):
    out = []
    for url in urls:
        system, key = parse(url)
        if not system or not key.get("id"):
            out.append({"url": url, "status": "unsupported",
                        "note": "not a posting on Greenhouse, Lever, Ashby, or Workday; read it in the browser"})
            continue
        try:
            post = one(system, key, key.get("tenant") or key["board"])  # feeds without a company name
        except Unavailable as e:
            out.append({"url": url, "status": "unknown", "note": str(e)})
            continue
        if post is None:
            out.append({"url": url, "status": "closed", "system": system})
            continue
        post = finish(post, save, records)
        out.append({"status": "open", "system": system, **post, "board": board_url(system, key)})
    return {"postings": out}


def watch_list(path):
    try:
        with open(path, encoding="utf-8-sig") as f:
            lines = f.read().splitlines()
    except OSError as e:
        sys.exit(f"Can't read the watch list: {e}")
    boards = []
    for line in lines:
        m = re.search(r"https?://\S+", line)
        if not m:
            continue
        url = m.group(0).rstrip(").,>")
        system, key = parse(url)
        if not system:
            continue
        name = re.sub(r"^[\s>*-]*|[\s:|(\[-]*$", "", line[:m.start()]) or key["board"]
        boards.append((name, system, key))
    return boards


def words(text):
    return " " + re.sub(r"[^a-z0-9+#]+", " ", (text or "").lower().replace("full-stack", "full stack")) + " "


def has(text, terms):
    w = words(text)
    return any(words(t) in w for t in terms)


def scan(path, titles, exclude, places, days, records):
    cutoff = (dt.date.today() - dt.timedelta(days=days)).isoformat()
    found, errors, counts = [], [], {"boards": 0, "read": 0, "postings": 0, "title_matches": 0}
    for name, system, key in watch_list(path):
        counts["boards"] += 1
        try:
            posts = board(system, key, name, titles)
        except Unavailable as e:
            errors.append({"company": name, "board": board_url(system, key), "error": str(e)})
            continue
        counts["read"] += 1
        counts["postings"] += len(posts)
        for p in posts:
            if not has(p["role"], titles) or (exclude and has(p["role"], exclude)):
                continue
            counts["title_matches"] += 1
            if p["posted"] and p["posted"] < cutoff:
                continue
            if not (p["remote"] or (places and has(p["location"], places))):
                continue
            p.pop("_body", None)  # check reads the posting in full, with its pay, for the ones worth it
            p = finish(p, None, records)
            if not p.get("seen"):
                found.append(p)
    found.sort(key=lambda p: p.get("posted") or "", reverse=True)
    result = {"since": cutoff, "counts": counts, "postings": found}
    if errors:
        result["unreadable_boards"] = errors
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("urls", nargs="+")
    s = sub.add_parser("scan")
    s.add_argument("watch_list")
    s.add_argument("--titles", nargs="+", required=True)
    s.add_argument("--exclude", nargs="*", default=[])
    s.add_argument("--places", nargs="*", default=[])
    s.add_argument("--days", type=int, default=7)
    c.add_argument("--save", metavar="DIR")
    for x in (c, s):
        x.add_argument("--jobs", metavar="FOLDER")
    args = p.parse_args()
    records = jobs.load(args.jobs)[0] if args.jobs else None
    if args.cmd == "check":
        result = check(args.urls, args.save, records)
    else:
        result = scan(args.watch_list, args.titles, args.exclude, args.places, args.days, records)
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(result, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
