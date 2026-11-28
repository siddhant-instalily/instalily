"""Score verified distributor roll-ups; write out/ranked.csv and the 2-page PDF.

  python3 -m prospects.build
"""
import csv, html, json, subprocess
from pathlib import Path
from .model import score, tier, disqualify, is_warm

ROOT = Path(__file__).resolve().parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SEG = {"jansan-facility": "Jan-san & facility supplies", "building-products": "Building products", "industrial-mro": "Industrial & MRO",
       "fluid-power": "Fluid power & sealing", "fasteners": "Fasteners", "pvf-waterworks": "Pipe, valves, fittings & waterworks",
       "landscape": "Landscape supply", "lubricants-fuel": "Lubricants & fuel", "healthcare": "Healthcare distribution"}
STATS = {}


def load():
    rows, seen = [], set()
    for f in sorted((ROOT / "data").glob("candidates*.jsonl")):
        for l in f.read_text().splitlines():
            if l.strip():
                c = json.loads(l)
                k = c["company"].lower()
                if k not in seen:
                    seen.add(k); rows.append(c)
    over = json.loads((ROOT / "data/overrides.json").read_text())
    excl = json.loads((ROOT / "data/exclusions.json").read_text())
    keep, dropped = [], []
    for c in rows:
        c.update(over.get(c["company"], {}))
        why = disqualify(c, excl)
        if why:
            dropped.append((c["company"], why)); continue
        c["score"] = score(c); c["tier"] = tier(c["score"])
        keep.append(c)
    keep.sort(key=lambda c: (-c["score"], -(c.get("deals_recent") or 0)))
    STATS.update(verified=len(rows), kept=len(keep))
    return keep, dropped


def cut(t, n):
    t = (t or "").strip().rstrip(".")
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0].rstrip(",;:(") + "…"


def write_csv(keep):
    cols = ["tier", "score", "company", "segment", "person", "title", "owner", "owner_type", "acquisitions", "acq_note",
            "deals_recent", "locations", "revenue_note", "signals", "warm_path", "why_now", "first_note", "sources"]
    with open(ROOT / "out/ranked.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader()
        for c in keep:
            w.writerow({**c, "signals": "; ".join(c.get("signals", [])), "sources": " ".join(c.get("sources", []))})


def render(keep, top=20):
    e = html.escape
    pick = keep[:top]
    rows = []
    for n, c in enumerate(pick, 1):
        warm = f'<br><span class="w">Warm: {e(cut(c["warm_path"], 70))}</span>' if is_warm(c.get("warm_path")) else ""
        acq = f'{c["acquisitions"]} acquisitions' if c.get("acquisitions") else "count not public"
        rows.append(
            f'<tr><td class="n">{n}</td><td><b>{e(c["person"])}</b><br><span class="m">{e(cut(c["title"], 34))}</span></td>'
            f'<td><b>{e(c["company"])}</b><br><span class="m">{e(SEG.get(c["segment"], c["segment"]))} · {e(cut(c["owner"], 44))}</span></td>'
            f'<td><span class="st">{e(acq)} · {c.get("deals_recent") or 0} in 2025-26</span><br>{e(cut(c.get("why_now"), 130))}{warm}</td>'
            f'<td class="q">{e(c["first_note"])}</td><td class="s">{c["tier"]}<br>{c["score"]}</td></tr>')
    page = ((ROOT / "prospects/template.html").read_text()
            .replace("{{ROWS}}", "".join(rows)).replace("{{N}}", str(len(pick)))
            .replace("{{VERIFIED}}", str(STATS["verified"]))
            .replace("{{PE}}", str(sum(c["owner_type"] == "pe" for c in pick)))
            .replace("{{DEALS}}", str(sum(c.get("deals_recent") or 0 for c in pick)))
            .replace("{{TOPA}}", str(sum(c["tier"] == "A" for c in pick))))
    (ROOT / "out/first30.html").write_text(page)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={ROOT/'out/InstaLILY_First30Days.pdf'}", str(ROOT / "out/first30.html")],
                   check=True, capture_output=True)


if __name__ == "__main__":
    keep, dropped = load()
    write_csv(keep); render(keep)
    print(f"kept {len(keep)} (A={sum(c['tier']=='A' for c in keep)}, B={sum(c['tier']=='B' for c in keep)}), dropped {len(dropped)}")
    for c in keep:
        print(f"  {c['tier']} {c['score']:3d} {c['company']} ({c['person']})")
    for n_, w in dropped:
        print(f"  dropped {n_}: {w}")
