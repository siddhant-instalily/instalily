"""The fit model: which distributors need InstaLILY next.

THESIS: A roll-up buys revenue but has to build the sales team that sells it.
A private-equity distributor that has bought 20 companies owns 20 catalogs,
20 price books and 20 ways of quoting, and one sales force that only knows
its own legacy slice. The cross-sell is the whole deal thesis, and it lives in
people's heads. InstaLILY's InstaBrain codifies exactly that (parts, jobs,
pricing), and its anchor customer, SRS Distribution, was itself a roll-up
(86 acquisitions by 2024).

TEST:   "How many companies has this distributor bought, and how recently?"

Why (economics, not vibes):
 1. Cross-sell is the roll-up's promised synergy, and it is a knowledge
    problem. Reps sell the catalog they grew up on; a shared company brain is
    what turns 20 catalogs into one.
 2. The PE exit clock prices revenue per rep. A sponsor sells in 3-7 years at
    a multiple of EBITDA, so every point of sales lift is worth the multiple.
    That makes the buyer fast and the ROI case simple (InstaLILY already sells
    "at the fund level").
 3. Every add-on is a fresh integration. Multiple ERPs and price books are
    the work an AI forward deployed engineer exists to do, and the pain
    restarts with each deal.
 4. Distribution margins are thin, so growth has to come from more sales per
    head, not more heads.

One JSON line per company in data/candidates_*.jsonl. Fields:
  company, domain, person, title, segment,
  owner, owner_type ("pe" | "public" | "family"),
  acquisitions     public count of companies bought, or null
  acq_note         the sentence that count comes from
  deals_recent     sourced acquisitions announced 2025-2026
  locations        branch/location count if public, else null
  revenue_note, signals (new_owner | new_ceo), warm_path, why_now, first_note, sources
"""

CORE = {"jansan-facility", "building-products", "industrial-mro", "fluid-power", "fasteners", "pvf-waterworks"}
OWNER = {"pe": 20, "public": 8, "family": 4}
WARM = 5


def pts_acq(n):
    if not n:
        return 5
    return 25 if n >= 50 else 20 if n >= 20 else 15 if n >= 10 else 10 if n >= 5 else 5


def pts_recent(n):
    n = n or 0
    return 15 if n >= 3 else 10 if n == 2 else 6 if n == 1 else 0


def pts_loc(n):
    if not n:
        return 3
    return 10 if n >= 300 else 8 if n >= 100 else 5 if n >= 30 else 3


def pts_now(signals):
    s = set(signals or [])
    return min(15, (10 if "new_owner" in s else 0) + (5 if "new_ceo" in s else 0))


def score(c):
    s = pts_acq(c.get("acquisitions"))
    s += pts_recent(c.get("deals_recent"))
    s += OWNER.get(c.get("owner_type"), 4)
    s += pts_now(c.get("signals"))
    s += pts_loc(c.get("locations"))
    s += 10 if c.get("segment") in CORE else 6
    s += WARM if is_warm(c.get("warm_path")) else 0
    return min(100, s)


def is_warm(text):
    return bool((text or "").strip())


def tier(p):
    return "A" if p >= 75 else "B" if p >= 60 else "C"


def disqualify(c, excl):
    n = c.get("company", "").lower()
    for g, names in excl.items():
        if g.startswith("_"):
            continue
        if any(x.lower() == n for x in names):
            return f"excluded: {g}"
    if not c.get("acquisitions") and not c.get("deals_recent"):
        return "no sourced roll-up activity"
    if not c.get("sources"):
        return "no source"
    if not c.get("person"):
        return "no verified current decision-maker"
    return ""
