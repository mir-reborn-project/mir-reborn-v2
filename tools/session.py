#!/usr/bin/env python3
"""A session's mechanical steps (PLAN.md, "How a session works" and "End-of-session steps").

Owner request, 2026-12-17: the plan is split into files (`plan/`, one card a file) and the steps that
are bookkeeping, not judgment, are this script, so no session spends calls on them or gets them wrong.

  python3 tools/session.py start <id>         am I in step? exit 1 = stop and tell the owner what it printed
  python3 tools/session.py queue              the queue with each card's status
  python3 tools/session.py new-id             the next card number no branch or pull request uses
  python3 tools/session.py finish <id> ...    record the session: the main line folds side/, sets the
                                              card's Status, writes the Log row and drafts "Next session";
                                              --side writes a side record and sets the card's Status only
  python3 tools/session.py record --task ...  a session with no card (a tweak, an owner request): a side record
  python3 tools/session.py tokens             this session's tokens so far (finish and record add them to the row)
  python3 tools/session.py fold               fold side/ records into plan/log.md (finish does it)
  python3 tools/session.py check [--fix]      the queue and every card's header (--fix rewrites the ticks)
  python3 tools/session.py archive <id> ...   finished cards (and --log-before <date> rows) to PLAN_ARCHIVE.md

Add --dry-run to finish, record, fold and archive to see what they would write. Python 3 and git only;
`gh` (if present) lists open pull requests.
"""
import argparse, datetime, glob, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARDS = "plan/cards"
LOG = "plan/log.md"
MAIN = os.environ.get("SESSION_MAIN", "origin/main")   # a test may point it at a local commit
FIELDS = ["Status", "Line", "Model", "Budget", "Kind", "After", "Read", "Message"]
DRY = False

# Branches left unmerged on purpose (PLAN.md step 2): never a sign of work in flight.
STALE = {
    "ccr-bf77fb54-1xxtyg": "T23",
    "claude/monster-attack-tells-xaec31": "T18",
    "claude/t2-merchant-merge-twy626": "a T2 Log line",
    "ccr-939ec885-o5arnp": "T37's Log line, archived at Gate 9",
    "ccr-2615bdaf-pssth4": "a Later line written after T46, carried over at Gate 10",
    "ccr-c432ee1e-f5semw": "a Parking lot line, done another way",
    "claude/draw-call-margin-wall-rim-ls18w4": "T55's CI line, archived at Gate 11",
    "claude/plan-md-t51-updates-5evuev": "T51's first copy, PR #83, closed",
    "ccr-ec649c0a-gdjer8": "T74's branch: its last commit parked the wildlife flake, fixed 2026-11-22",
    "ccr-07ec8c01-8hbsr9": "T64b's first copy, PR #119, closed",
    "ccr-9f1aacbd-tk8w7d": "T94's first copy, PR #141, closed at Gate 13b",
    "ccr-b09a8148-7f0pjz": "the Kaggle page's first copy, carried into PR #149",
    "ccr-b195f615-kosvoj": "T94b's copy (T94b reached main with T95)",
    "claude/palette-exported-builds-ycxsxk": "T94b's copy (T94b reached main with T95)",
    "ccr-5e1ea272-djz1sq": "Log rows' CI results and T104b, folded in at Gate 13c",
    "claude/island-jetty-stair-n518rq": "Log rows' CI results and T104b, folded in at Gate 13c",
    "ccr-3f7c3b85-4x7kct": "Log rows' CI results and T104b, folded in at Gate 13c",
    "ccr-2bdc2b30-y63x7s": "Log rows' CI results and T104b, folded in at Gate 13c",
    "kaggle-render-20261201-1036": "Kaggle's first test",
    "kaggle-render-20261201-1037": "Kaggle's first test",
    "claude/new-abilities-effects-render-fdaur6": "T126's Log row, folded in at Gate 15",
    "ccr-7699fe9b-m7048o": "T127's copy, superseded by #213 and #214",
    "claude/t127-finish-179700282921033": "T127's copy, superseded by #213 and #214",
    "ccr-7f2eeadf-ympp9f": "the Captain's blink, reversed by T139 at Gate 15",
    "claude/mir-floor-dimensions-t133-vbniyh": "T133's first copy, PR #223",
    "claude/dungeon-pieces-3d-decals-6n27br": "T107 STOPPED in draft round 1, carried on as T107b-T107d (Gate 16b)",
    "claude/clever-dirac-4l7n33": "T162's first copy, PR #277, closed: folded into T166; its card T165 is T174 (Gate 17)",
    "claude/wonderful-johnson-616e6n": "T163's STOPPED record, carried to main by PR #281",
}


# ---------------------------------------------------------------- files and git

def git(*args, check=True):
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    if check and r.returncode:
        sys.exit("git %s failed: %s" % (" ".join(args), r.stderr.strip()))
    return r.stdout


def read(path, ref=None):
    """A file's text in the working tree (ref None) or at a ref; None if it is not there."""
    if ref is None:
        p = os.path.join(ROOT, path)
        return open(p, encoding="utf-8").read() if os.path.exists(p) else None
    r = subprocess.run(["git", "show", "%s:%s" % (ref, path)], cwd=ROOT, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def listdir(path, ref=None):
    if ref is None:
        p = os.path.join(ROOT, path)
        return sorted(os.listdir(p)) if os.path.isdir(p) else []
    out = git("ls-tree", "--name-only", "%s:%s" % (ref, path), check=False)
    return sorted(x for x in out.split("\n") if x)


def write(path, text):
    if DRY:
        old = read(path) or ""
        print("(dry run) would write %s (%d -> %d lines)" % (path, old.count("\n"), text.count("\n")))
        return
    with open(os.path.join(ROOT, path), "w", encoding="utf-8") as f:
        f.write(text)


def remove(path):
    if DRY:
        print("(dry run) would delete %s" % path)
        return
    subprocess.run(["git", "rm", "-q", "--", path], cwd=ROOT, capture_output=True)
    if os.path.exists(os.path.join(ROOT, path)):
        os.remove(os.path.join(ROOT, path))


def fetch():
    r = subprocess.run(["git", "fetch", "-q", "--prune", "origin", "+refs/heads/*:refs/remotes/origin/*"],
                       cwd=ROOT, capture_output=True, text=True, timeout=300)
    if r.returncode:
        print("warning: git fetch failed (%s); using what this clone already has" % r.stderr.strip()[:200])


def today():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")


# ---------------------------------------------------------------- cards and the queue

def norm(cid):
    cid = cid.strip()
    m = re.match(r"(?i)gate[ -]?(\d+[a-z]?)$", cid)
    if m:
        return "GATE " + m.group(1)
    return cid[0].upper() + cid[1:] if cid else cid


def fname(cid):
    return "%s/%s.md" % (CARDS, cid.replace(" ", "-"))


class Card:
    def __init__(self, cid, text):
        self.id, self.text = cid, text
        lines = text.split("\n")
        self.title = lines[0][2:].strip() if lines and lines[0].startswith("# ") else cid
        self.h = {}
        for l in lines[1:]:
            m = re.match(r"- (\w+): (.*)$", l)
            if m and m.group(1) in FIELDS and m.group(1) not in self.h:
                self.h[m.group(1)] = m.group(2).strip()
            elif self.h and not l.strip():
                break

    def get(self, k):
        return self.h.get(k, "")

    @property
    def state(self):
        s = self.get("Status").lower()
        for k in ("done", "stopped", "held"):
            if s.startswith(k):
                return k
        return "open"

    @property
    def name(self):
        n = self.title[len(self.id):].strip() if self.title.startswith(self.id) else self.title
        return n or self.get("Message")

    @property
    def after(self):
        """The cards this one waits on; words in brackets are a note (an owner's yes), not a card."""
        a = re.sub(r"\([^)]*\)", "", self.get("After"))
        return [norm(x) for x in re.findall(r"T\d+[a-z]?|GATE \d+[a-z]?", a)]

    @property
    def after_note(self):
        m = re.search(r"\(([^)]*)\)", self.get("After"))
        return m.group(1) if m else ""

    @property
    def reads(self):
        r = self.get("Read")
        return [x.strip().rstrip(".") for x in r.split(",") if x.strip() and x.strip() != "—"]


def load_cards(ref=None):
    cards = {}
    for f in listdir(CARDS, ref):
        if not f.endswith(".md") or f.startswith("group_"):
            continue
        cid = f[:-3].replace("-", " ") if f.startswith("GATE") else f[:-3]
        cards[cid] = Card(cid, read("%s/%s" % (CARDS, f), ref) or "")
    return cards


QLINE = re.compile(r"^- \[([ x])\] \*\*(T\d+[a-z]?|GATE \d+[a-z]?)\*\*")


def queue_ids(plan):
    sec = plan.split("\n## Task queue", 1)[1] if "\n## Task queue" in plan else ""
    return [m.group(2) for m in (QLINE.match(l) for l in sec.split("\n")) if m]


def first_open_gate(q, cards):
    return next((i for i, x in enumerate(q) if x.startswith("GATE") and cards.get(x) and cards[x].state == "open"),
                len(q))


def next_main(q, cards):
    return next((x for x in q if x in cards and cards[x].get("Line") == "main" and cards[x].state == "open"), None)


def side_ready(q, cards):
    g = first_open_gate(q, cards)
    return [x for x in q[:g] if x in cards and cards[x].get("Line") == "side" and cards[x].state == "open"
            and all(cards.get(a) and cards[a].state == "done" for a in cards[x].after)]


def set_status(cid, status):
    path = fname(cid)
    text = read(path)
    if text is None:
        sys.exit("no card file %s" % path)
    new, n = re.subn(r"^- Status: .*$", "- Status: " + status, text, count=1, flags=re.M)
    if not n:
        sys.exit("%s has no Status line" % path)
    if new != text:
        write(path, new)


def sync_ticks(cards=None):
    """PLAN.md's queue ticks from the card files (the cards are the truth)."""
    cards = cards or load_cards()
    plan = read("PLAN.md")
    head, sep, sec = plan.partition("\n## Task queue")
    out = []
    for l in sec.split("\n"):
        m = QLINE.match(l)
        if m and m.group(2) in cards:
            tick = "x" if cards[m.group(2)].state == "done" else " "
            l = "- [%s]%s" % (tick, l[5:])
        out.append(l)
    new = head + sep + "\n".join(out)
    if new != plan:
        write("PLAN.md", new)


# ---------------------------------------------------------------- branches and pull requests

def repo_slug():
    url = git("remote", "get-url", "origin", check=False).strip()
    m = re.search(r"github\.com[:/]+([^/]+)/([^/]+?)(?:\.git)?/?$", url)
    if m:
        return "%s/%s" % m.groups()
    parts = [p for p in re.split(r"[/:]", url) if p]
    return "%s/%s" % (parts[-2], parts[-1].removesuffix(".git")) if len(parts) >= 2 else None


def open_prs():
    """Open pull requests via `gh api`, or None if that can't be asked."""
    slug = repo_slug()
    if not slug:
        return None
    try:
        r = subprocess.run(["gh", "api", "repos/%s/pulls?state=open&per_page=100" % slug],
                           capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if r.returncode:
        return None
    try:
        return json.loads(r.stdout)
    except ValueError:
        return None


def unmerged_branches():
    me = git("rev-parse", "--abbrev-ref", "HEAD", check=False).strip()
    out = []
    for b in git("branch", "-r", "--no-merged", MAIN, check=False).split("\n"):
        b = b.strip()
        if not b or "->" in b:
            continue
        name = b.removeprefix("origin/")
        if name in STALE or name in ("main", me):
            continue
        if subprocess.run(["git", "merge-base", MAIN, b], cwd=ROOT, capture_output=True).returncode:
            continue      # no history in common with main (sessions of 2026-11-14 and 15)
        out.append(b)
    return out


def in_flight(cid):
    """Unmerged branches whose commits name the card: work in progress, or a pull request never opened."""
    out = []
    for b in unmerged_branches():
        subj = git("log", "--format=%s", "%s..%s" % (MAIN, b), check=False).split("\n")
        if any(mentions(cid, x) for x in subj):
            out.append(b.removeprefix("origin/"))
    return out


def mentions(cid, text):
    return re.search(r"(?<![\w-])%s(?![\w])" % re.escape(cid), text or "") is not None


# ---------------------------------------------------------------- start

def cmd_start(a):
    if not a.no_fetch:
        fetch()
    plan = read("PLAN.md", MAIN)
    if plan is None or CARDS not in plan:
        sys.exit("STOP: %s has no %s yet: the plan split (2026-12-17) is not merged. Follow PLAN.md as main "
                 "has it." % (MAIN, CARDS))
    q, cards = queue_ids(plan), load_cards(MAIN)
    cid = norm(a.id)
    stop, seen = [], []
    c = cards.get(cid)
    if cid not in q or not c:
        stop.append("%s is not a card in main's queue (%s)" % (cid, "no file" if not c else "not in PLAN.md's queue"))
    else:
        if c.state != "open":
            stop.append("%s is %s on main" % (cid, c.get("Status")))
        if c.get("Line") == "main":
            nm = next_main(q, cards)
            if cid != nm:
                stop.append("main says the next main-line card is %s, not %s" % (nm, cid))
        else:
            waits = [x for x in c.after if not (cards.get(x) and cards[x].state == "done")]
            if waits:
                stop.append("%s waits for %s (its After:), not done on main" % (cid, ", ".join(waits)))
            g = first_open_gate(q, cards)
            if q.index(cid) > g:
                stop.append("%s comes after %s, which has not been reviewed" % (cid, q[g]))
    # Already done or being done somewhere?
    for f in listdir("side", MAIN):
        t = read("side/" + f, MAIN) or ""
        if re.search(r"^Tick:.*%s" % re.escape(cid), t, re.M) and mentions(cid, "".join(
                re.findall(r"^Tick:(.*)$", t, re.M))):
            stop.append("the side record side/%s reports %s done: it waits to be folded, don't redo it" % (f, cid))
    log = read(LOG, MAIN) or ""
    for row in re.findall(r"^\| [\d-]+ \| ([^|]*)\| (DONE)", log, re.M):
        if row[0].strip().startswith(cid + " ") and c and c.state == "open":
            stop.append("a Log row reports %s DONE: \"%s\"" % (cid, row[0].strip()[:80]))
    prs = open_prs()
    if prs is None:
        seen.append("could not list open pull requests (no `gh`): check them with the GitHub tools")
    else:
        for p in prs:
            seen.append("open pull request #%s: %s (%s)" % (p["number"], p["title"], p["head"]["ref"]))
            if mentions(cid, p["title"]):
                stop.append("open pull request #%s does %s: \"%s\": ask the owner to merge it" % (
                    p["number"], cid, p["title"]))
    for b in unmerged_branches():
        subj = git("log", "--format=%s", "%s..%s" % (MAIN, b), check=False).split("\n")
        hits = [s for s in subj if mentions(cid, s)]
        files = git("diff", "--name-only", "%s...%s" % (MAIN, b), check=False).split("\n")
        rec = [f for f in files if f.startswith("side/") and mentions(cid, read(f, b) or "")]
        if hits or rec:
            stop.append("unmerged branch %s has %s's work (\"%s\"): it is in progress or its pull request was "
                        "never opened" % (b.removeprefix("origin/"), cid, (hits or rec)[0][:80]))
        else:
            seen.append("unmerged branch %s: %s" % (b.removeprefix("origin/"), (subj[0] if subj else "")[:80]))
    for s in seen:
        print("  " + s)
    if stop:
        print("STOP: don't write code. Tell the owner, in two lines:")
        for s in stop:
            print("  - " + s)
        nm = next_main(q, cards) if q else None
        print("  Main's next main-line card is %s; side cards that may start: %s." % (nm, ready_text(q, cards)))
        sys.exit(1)
    reads = [fname(cid)] + c.reads
    print("PASS start %s %s" % (cid, c.name))
    print("  line %s, model %s, budget %s, %s" % (c.get("Line"), c.get("Model"), c.get("Budget"), c.get("Kind")))
    if c.after_note:
        print("  only %s" % c.after_note)
    print("  read: " + ", ".join(reads))
    print("  work from %s (%s)" % (MAIN, git("rev-parse", "--short", MAIN).strip()))


# ---------------------------------------------------------------- queue, new-id, check

def cmd_queue(a):
    ref = None if a.here else MAIN
    plan = read("PLAN.md", ref)
    q, cards = queue_ids(plan), load_cards(ref)
    nm, sides = next_main(q, cards), side_ready(q, cards)
    for x in q:
        c = cards.get(x)
        if not c:
            print("  ?? %s (no card file)" % x)
            continue
        mark = "→ " if x == nm else "+ " if x in sides else "  "
        print("%s%-9s %-5s %-24s %s" % (mark, x, c.get("Line"), c.get("Status")[:24], c.name[:70]))
    print("→ the next main-line card; + side cards that may start (After: done, before the first open gate)")


def cmd_new_id(a):
    if not a.no_fetch:
        fetch()
    nums = set()
    grab = lambda t: nums.update(int(n) for n in re.findall(r"(?<![\w])T(\d{1,4})(?:[a-z])?(?![\d])", t or ""))
    grab(git("grep", "-h", "-o", "-E", r"T[0-9]+[a-z]?", MAIN, "--", "PLAN.md", "PLAN_ARCHIVE.md", "plan", "side",
             check=False))
    for f in listdir(CARDS, MAIN):
        grab(f)
    for b in unmerged_branches():
        grab(git("diff", "%s...%s" % (MAIN, b), "--", "PLAN.md", "plan", "side", check=False))
        grab(git("log", "--format=%s", "%s..%s" % (MAIN, b), check=False))
        grab(b)
    for f in ("PLAN.md",):
        grab(read(f))
    grab(" ".join(listdir(CARDS)))
    prs = open_prs()
    for p in prs or []:
        grab(p["title"] + " " + p["head"]["ref"])
    if prs is None:
        print("warning: open pull requests not checked (no `gh`); look at their titles too", file=sys.stderr)
    print("T%d" % (max(nums) + 1))


def cmd_check(a):
    plan = read("PLAN.md")
    q, cards = queue_ids(plan), load_cards()
    bad = []
    if len(q) != len(set(q)):
        bad.append("a card is in the queue twice: %s" % sorted({x for x in q if q.count(x) > 1}))
    for x in q:
        if x not in cards:
            bad.append("%s is in the queue but has no file %s" % (x, fname(x)))
    for x, c in cards.items():
        if x not in q:
            bad.append("%s has a file but no line in PLAN.md's queue" % x)
        miss = [k for k in FIELDS if k not in c.h]
        if miss:
            bad.append("%s: header lacks %s" % (x, ", ".join(miss)))
        if c.get("Line") not in ("main", "side"):
            bad.append("%s: Line is %r, not main or side" % (x, c.get("Line")))
        if not re.match(r"(open|done|STOPPED|HELD)\b", c.get("Status")):
            bad.append("%s: Status %r (open, done <date>, STOPPED <date>, ..., HELD ...)" % (x, c.get("Status")))
        for y in c.after:
            if y not in cards:
                bad.append("%s: After names %s, which has no card" % (x, y))
        for r in c.reads:
            if not os.path.exists(os.path.join(ROOT, r)):
                bad.append("%s: Read names %s, which does not exist" % (x, r))
    for l in plan.split("\n"):
        m = QLINE.match(l)
        if m and m.group(2) in cards and (m.group(1) == "x") != (cards[m.group(2)].state == "done"):
            if a.fix:
                continue
            if m.group(1) == " ":    # a side card set its own Status; the main line's finish ticks it here
                print("  note: %s is done but not yet ticked in PLAN.md (the main line's finish does it)" % m.group(2))
            else:
                bad.append("%s: ticked in PLAN.md but its Status is %r (check --fix)" % (
                    m.group(2), cards[m.group(2)].get("Status")))
    if a.fix:
        sync_ticks(cards)
    for b in bad:
        print("  - " + b)
    print("PASS check" if not bad else "FAIL check: %d problem(s)" % len(bad))
    sys.exit(1 if bad else 0)


# ---------------------------------------------------------------- the Log, side records, fold

def log_table(text):
    """(lines, index of the header row, index of the first data row) of plan/log.md's Log table."""
    lines = text.split("\n")
    h = next(i for i, l in enumerate(lines) if l.startswith("| Date |"))
    return lines, h, h + 2


def insert_row(text, row, replace_task=None):
    lines, h, first = log_table(text)
    date = row[2:12]
    if replace_task is not None:
        for i in range(first, len(lines)):
            if not lines[i].startswith("| "):
                break
            cells = [x.strip() for x in lines[i].strip().strip("|").split("|")]
            if cells[0] == date and cells[1] == replace_task:
                lines[i] = row
                return "\n".join(lines)
    i = first
    while i < len(lines) and lines[i].startswith("| ") and lines[i][2:12] > date:
        i += 1
    lines.insert(i, row)
    return "\n".join(lines)


def add_parking(text, items):
    if not items:
        return text
    lines = text.split("\n")
    s = next(i for i, l in enumerate(lines) if l.startswith("## Parking lot"))
    e = next(i for i in range(s + 1, len(lines)) if lines[i].startswith("## "))
    while e > s and not lines[e - 1].strip():
        e -= 1
    lines[e:e] = ["- " + x.removeprefix("- ") for x in items]
    return "\n".join(lines)


def parse_record(text):
    rows = [l for l in text.split("\n") if re.match(r"^\| 20\d\d-", l)]
    ids = r"(?:T\d+[a-z]?|GATE \d+[a-z]?)"
    ticks = [norm(x) for l in re.findall(r"\bTick:\s*(%s(?:[,;]?\s*%s)*)" % (ids, ids), text)
             for x in re.findall(ids, l)]
    park, on = [], False
    for l in text.split("\n"):
        if l.startswith("Parking lot:"):
            on = True
            continue
        if on and l.startswith("- "):
            park.append(l[2:])
        elif on and l.strip() and not l.startswith("  "):
            on = False
        elif on and l.startswith("  ") and park:
            park[-1] += " " + l.strip()
    return rows, ticks, park


def cmd_fold(a=None, quiet=False):
    on_main = set(listdir("side", MAIN))
    files = [f for f in listdir("side") if f.endswith(".md") and f in on_main]
    if not files:
        if not quiet:
            print("no side records on %s to fold" % MAIN)
        return
    log = read(LOG)
    cards = load_cards()
    recs = []
    for f in files:
        rows, ticks, park = parse_record(read("side/" + f))
        recs.append((rows[0][2:12] if rows else "0000", f, rows, ticks, park))
    for date, f, rows, ticks, park in sorted(recs):
        for r in rows:
            log = insert_row(log, r)
        log = add_parking(log, park)
        for t in ticks:
            if t in cards and cards[t].state != "done":
                set_status(t, "done %s" % date)
        print("folded side/%s: %d Log row(s), ticks %s, %d Parking lot line(s)" % (f, len(rows), ticks or "none", len(park)))
    write(LOG, log)
    for date, f, *_ in recs:
        remove("side/" + f)


# ---------------------------------------------------------------- tokens (owner, 2026-12-22)
#
# Read from the transcript Claude Code keeps on the session's own machine. Its format is internal and may
# change, so nothing here may stop a session being recorded: a transcript it can't read gives no figure.
# The small side calls (titles, a web page's summary) are in no transcript and are not counted. A restarted
# container rebuilds the transcript from the online record, perhaps without the reviewers' or what came before
# a compaction: such a count is a minimum, "≥". The exact figure is the last "result" event's `modelUsage` in
# the session's online record (`list_events`), never `get_session`'s `usage`, which restarts with the container.

KINDS = ["cache_read_input_tokens", "cache_creation_input_tokens", "input_tokens", "output_tokens"]


def transcript():
    base = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
    sid = os.environ.get("CLAUDE_CODE_SESSION_ID")
    found = glob.glob(os.path.join(base, "projects", "*", sid + ".jsonl")) if sid else []
    return found[0] if found else None


def responses(path):
    """[(model, [tokens by KINDS])], one a response, in order: a response is written once for each of its
    blocks, under one message id, so an id counts once."""
    out = {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                m = json.loads(line).get("message")
                use, mid = m["usage"], m["id"]
                now = [int(use.get(k) or 0) for k in KINDS]
            except (ValueError, KeyError, TypeError, AttributeError):
                continue
            old = out.get(mid, (None, [0] * len(KINDS)))[1]
            out[mid] = (m.get("model") or "", [max(x) for x in zip(old, now)])
    return [r for r in out.values() if any(r[1])]


def tokens(path=None):
    """This session's counts, or None where there is no transcript to read."""
    path = path or transcript()
    if not path or not os.path.exists(path):
        return None
    own = responses(path)
    if not own:
        return None
    agents = [r for f in glob.glob(os.path.join(path[:-len(".jsonl")], "subagents", "**", "*.jsonl"), recursive=True)
              for r in responses(f)]
    models = {}
    for name, use in own:
        fam = next((x for x in ("Fable", "Opus", "Sonnet", "Haiku") if x.lower() in name.lower()), "?")
        models[fam] = models.get(fam, 0) + 1
    kinds = [sum(x) for x in zip(*(r[1] for r in own + agents))]
    return {"total": sum(kinds), "new": sum(kinds[1:]), "kinds": kinds, "steps": len(own),
            "start": sum(own[0][1][:3]), "agents": sum(sum(r[1]) for r in agents),
            "models": sorted(models, key=lambda x: -models[x]),
            "least": (os.environ.get("CLAUDE_CODE_WORKER_EPOCH") or "1") != "1"}


def tokens_text():
    """The Log row's half line: "12.3M tokens (0.4M new), 96 steps, Opus, helpers 0.3M"."""
    try:
        t = tokens()
    except Exception as e:                      # a figure is never worth a lost record
        print("tokens: not counted (%s)" % e)
        return ""
    if not t:
        return ""
    m = lambda n: "%.1fM" % (n / 1e6)
    return "%s%s tokens (%s new), %d steps, %s%s" % (
        "≥" if t["least"] else "", m(t["total"]), m(t["new"]), t["steps"], "+".join(t["models"]),
        ", helpers %s" % m(t["agents"]) if t["agents"] else "")


def calls_cell(calls, budget=""):
    out = ("~%s" % calls.lstrip("~") if calls else "?") + (" of %s" % budget if calls and re.match(r"\d+$", budget) else "")
    return "; ".join(x for x in (out, tokens_text()) if x)


def cmd_tokens(a):
    t = tokens(a.transcript)
    if not t:
        sys.exit("no transcript to count (this works inside a Claude Code session)")
    print("%s%s tokens over %d steps (%s)%s" % ("at least " if t["least"] else "", format(t["total"], ","), t["steps"],
                                                "+".join(t["models"]), ", helpers (reviewers) %s of them" %
                                                format(t["agents"], ",") if t["agents"] else ""))
    for name, n in zip(("re-read from cache", "newly cached", "new, not cached", "written"), t["kinds"]):
        print("  %-20s %14s" % (name, format(n, ",")))
    print("  %-20s %14s   (what the first step read: the rules, the tools, the message)" % ("at the start", format(t["start"], ",")))


def row_for(date, task, status, calls, ci, notes):
    clean = lambda s: (s or "").replace("|", "/").replace("\n", " ").strip()
    return "| %s | %s | %s | %s | %s | %s |" % (date, clean(task), status, clean(calls), clean(ci) or "not read yet",
                                               clean(notes))


def side_record(date, slug, row, ticks, parking):
    body = [row, ""]
    if ticks:
        body += ["Tick: " + ", ".join(ticks), ""]
    if parking:
        body += ["Parking lot:"] + ["- " + p.removeprefix("- ") for p in parking] + [""]
    path = "side/%s-%s.md" % (date, re.sub(r"[^a-z0-9]+", "-", slug.lower()).strip("-")[:60])
    if not DRY:
        os.makedirs(os.path.join(ROOT, "side"), exist_ok=True)
    write(path, "\n".join(body))
    print("wrote %s" % path)


def ready_text(q, cards):
    out = []
    for s in side_ready(q, cards):
        busy = in_flight(s)
        out.append("%s (in progress on %s)" % (s, busy[0]) if busy else s)
    return ", ".join(out) or "none"


def draft_next(q, cards):
    nm = next_main(q, cards)
    out = ["## Next session (the owner's instruction; rewritten at the end of every session)", "",
           "- **Before starting:** check that this session's pull request has a green CI check, then merge it "
           "(never merge a red one)."]
    if nm and nm.startswith("GATE"):
        out += ["  Then open the web build on itch.io (or, for the phone, Actions → Build Android APK → Run "
                "workflow on `main`, then install the APK from the `dev` release) and play for ten minutes, using "
                "the dev menu to reach anything far away.",
                "- **Model:** top model", "- **Paste this as the first message:**", "",
                "  > %s review. Read PLAN.md and run the review. Open a pull request when done. My play notes: "
                "<owner fills in>" % ("Gate " + nm.split()[1])]
    elif nm:
        c = cards[nm]
        out += ["- **Model:** %s" % c.get("Model"), "- **Paste this as the first message:**", "",
                "  > Read PLAN.md and do the next task: %s %s (%s). One task, then open a pull request and stop."
                % (nm, c.name, c.get("Message"))]
    sides = side_ready(q, cards)
    if sides:
        out += ["", "- **Side cards that may start now** (\"Side by side\", `plan/sessions.md`), each in a session of "
                "its own:"]
        for s in sides:
            c = cards[s]
            busy = in_flight(s)
            if busy:
                out += ["  - %s is in progress on branch `%s`: no second session." % (s, busy[0]), ""]
                continue
            note = " (%s)" % c.after_note if c.after_note else ""
            out += ["  - %s, model %s%s:" % (s, c.get("Model"), note), "",
                    "    > Read PLAN.md and do the side card %s %s (%s). One task, then open a pull request and stop."
                    % (s, c.name, c.get("Message")), ""]
    return "\n".join(out).rstrip()


def cmd_finish(a):
    cid = norm(a.id)
    cards = load_cards()
    c = cards.get(cid)
    if not c:
        sys.exit("no card %s (%s)" % (cid, fname(cid)))
    date = a.date or today()
    status = a.status.upper()
    if status not in ("DONE", "STOPPED"):
        sys.exit("--status is DONE or STOPPED")
    q = queue_ids(read("PLAN.md"))
    if status == "DONE":
        new_status = "done %s" % date
    else:
        gate = a.gate
        if not gate:
            i = q.index(cid) if cid in q else 0
            gate = next((x.split()[1] for x in q[i:] if x.startswith("GATE")), "?")
        new_status = "STOPPED %s, held for Gate %s: do not start" % (date, gate)
    budget = c.get("Budget")
    calls = calls_cell(a.calls, budget)
    task = a.task or "%s%s" % (c.title, " (side card)" if a.side else "")
    notes = " ".join(x for x in (a.reason, a.notes) if x)
    row = row_for(date, task, status, calls, a.ci, notes)
    if a.side:
        side_record(date, cid, row, [cid] if status == "DONE" else [], a.parking)
        set_status(cid, new_status)
        print("set %s's Status: %s" % (cid, new_status))
        print("A side session leaves PLAN.md, plan/log.md and tools/budget.json alone.")
        return
    cmd_fold(quiet=True)
    set_status(cid, new_status)
    log = insert_row(read(LOG), row, replace_task=task)
    log = add_parking(log, a.parking)
    write(LOG, log)
    cards = load_cards()
    if DRY:
        cards[cid].h["Status"] = new_status
    sync_ticks(cards)
    print("set %s's Status: %s; Log row written to %s" % (cid, new_status, LOG))
    print("\nDraft for PLAN.md's \"Next session\" (check it, add what the owner must know, then paste it in):\n")
    print(draft_next(q, cards))
    print("\nThen: the budget on a green CI run (tools/budget.py --run <n> --record %s), commit, push, open the "
          "pull request." % cid)


def cmd_record(a):
    date = a.date or today()
    row = row_for(date, a.task, a.status.upper(), calls_cell(a.calls), a.ci, a.notes)
    side_record(date, a.slug or a.task, row, [norm(t) for t in a.tick], a.parking)


# ---------------------------------------------------------------- archive (a gate)

def cmd_archive(a):
    cards = load_cards()
    plan = read("PLAN.md")
    arch = read("PLAN_ARCHIVE.md")
    marker = "\n## Log (archived rows)"
    if marker not in arch:
        sys.exit("PLAN_ARCHIVE.md has no \"## Log (archived rows)\"")
    date = a.date or today()
    blocks = []
    going = {norm(i) for i in a.ids}
    for y, c in cards.items():
        if y in going or c.state == "done":
            continue
        named = [x for x in going if x in c.after or fname(x) in c.reads]
        if named:
            sys.exit("%s's After: or Read: names %s: edit %s first (drop it there), then archive" % (
                y, ", ".join(sorted(named)), fname(y)))
    for x in [norm(i) for i in a.ids]:
        c = cards.get(x)
        if not c:
            sys.exit("no card %s" % x)
        if c.state != "done":
            sys.exit("%s is %s, not done: a gate archives finished cards only" % (x, c.get("Status")))
        blocks.append(re.sub(r"^# ", "#### ", c.text.strip(), count=1))
        plan = "\n".join(l for l in plan.split("\n") if not (QLINE.match(l) and QLINE.match(l).group(2) == x))
        remove(fname(x))
    # A group heading left with no cards goes too, with its group file.
    lines, out, i = plan.split("\n"), [], 0
    sec_start = next(k for k, l in enumerate(lines) if l.startswith("## Task queue"))
    while i < len(lines):
        l = lines[i]
        if i > sec_start and l.startswith("### "):
            j = i + 1
            while j < len(lines) and not lines[j].startswith("### ") and not lines[j].startswith("## "):
                j += 1
            if not any(QLINE.match(x) for x in lines[i:j]):
                g = re.search(r"\((plan/cards/group_[^)]+\.md)\)", "\n".join(lines[i:j]))
                if g and read(g.group(1)) is not None:
                    blocks.append(re.sub(r"^# ", "#### ", read(g.group(1)).strip(), count=1))
                    remove(g.group(1))
                i = j
                continue
        out.append(l)
        i += 1
    plan = "\n".join(out)
    if blocks:
        sec = "\n### Archived at %s (from `plan/cards/`)\n\n%s\n" % (date, "\n\n".join(blocks))
        arch = arch.replace(marker, sec + marker, 1)
    if a.log_before:
        log = read(LOG)
        lines, h, first = log_table(log)
        keep, move = lines[:first], []
        for l in lines[first:]:
            (move if l.startswith("| 20") and l[2:12] < a.log_before else keep).append(l)
        write(LOG, "\n".join(keep))
        arch = arch.rstrip("\n") + "\n" + "\n".join(reversed(move)) + "\n"
        print("moved %d Log row(s) before %s" % (len(move), a.log_before))
    write("PLAN.md", plan)
    write("PLAN_ARCHIVE.md", arch)
    print("archived %d card(s)" % len(a.ids))


# ---------------------------------------------------------------- main

def main():
    global DRY
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    x = s.add_parser("start"); x.add_argument("id"); x.add_argument("--no-fetch", action="store_true")
    x = s.add_parser("queue"); x.add_argument("--here", action="store_true", help="the working tree, not origin/main")
    x = s.add_parser("new-id"); x.add_argument("--no-fetch", action="store_true")
    x = s.add_parser("tokens"); x.add_argument("transcript", nargs="?", help="a .jsonl (default: this session's)")
    x = s.add_parser("check"); x.add_argument("--fix", action="store_true")
    x = s.add_parser("fold"); x.add_argument("--dry-run", action="store_true")
    for name in ("finish", "record"):
        x = s.add_parser(name)
        if name == "finish":
            x.add_argument("id")
            x.add_argument("--side", action="store_true", help="not the main line: a side record")
            x.add_argument("--reason", help="why it STOPPED, one sentence")
            x.add_argument("--gate", help="the gate a STOPPED card is held for (default: the next in the queue)")
        else:
            x.add_argument("--slug", help="the record's file name (default: from --task)")
            x.add_argument("--tick", action="append", default=[], help="a card this session finished")
        x.add_argument("--task", required=(name == "record"), help="the Log row's Task cell")
        x.add_argument("--status", default="DONE")
        x.add_argument("--calls", help="approximate tool calls")
        x.add_argument("--ci", help="the CI result, e.g. \"CI run 545 green\"")
        x.add_argument("--notes", default="", help="one sentence")
        x.add_argument("--parking", action="append", default=[], help="a Parking lot line (repeatable)")
        x.add_argument("--date")
        x.add_argument("--dry-run", action="store_true")
    x = s.add_parser("archive"); x.add_argument("ids", nargs="+")
    x.add_argument("--log-before", help="also move Log rows dated before this (YYYY-MM-DD)")
    x.add_argument("--date"); x.add_argument("--dry-run", action="store_true")
    a = p.parse_args()
    DRY = getattr(a, "dry_run", False)
    {"start": cmd_start, "queue": cmd_queue, "new-id": cmd_new_id, "check": cmd_check, "tokens": cmd_tokens, "fold": cmd_fold,
     "finish": cmd_finish, "record": cmd_record, "archive": cmd_archive}[a.cmd](a)


if __name__ == "__main__":
    main()
