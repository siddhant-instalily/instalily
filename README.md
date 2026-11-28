# instalily-prospects

Which distributors need [InstaLILY](https://instalily.ai) next? A small, rerunnable prospect model built for my application to InstaLILY's Analyst, Office of the CEO role (Siddhant Tiwary, [siddhanttiwary.com](https://siddhanttiwary.com)).

## The idea first

**A roll-up buys revenue. Someone still has to sell it.** A private-equity distributor that has bought 20 companies owns 20 catalogs, 20 price books and one sales force that knows only its own slice. The cross-sell that justified every deal lives in people's heads. InstaLILY's InstaBrain codifies exactly that (parts, jobs, pricing), and its anchor customer, SRS Distribution, had bought 86 companies by the time Home Depot bought it.

**The test:** how many companies has this distributor bought, and how recently?

Why that test works:
1. **Cross-sell is a knowledge problem.** Reps sell the catalog they grew up on; a shared company brain turns 20 catalogs into one.
2. **The PE exit clock prices sales per rep.** Sponsors sell at a multiple of EBITDA, so each point of sales lift is worth the multiple. Fast buyers, simple ROI, and InstaLILY already reports results "at the fund level".
3. **Every add-on restarts the integration.** New ERP, price book and SKUs: the work an AI forward deployed engineer is for, and it returns with each deal.
4. **Thin margins force growth per head.** Distributors can't hire their way to a sponsor's plan; revenue per rep is the lever left.

## The model (out of 100, `prospects/model.py`)

| Factor | Points |
|---|---|
| Companies bought: 50+ 25, 20+ 20, 10+ 15, 5+ 10 | 25 |
| PE-owned 20, public 8 | 20 |
| Acquisitions announced 2025-26: 3+ 15, 2 10, 1 6 | 15 |
| Why now: new owner or merger 10, new CEO 5 | 15 |
| Locations: 300+ 10, 100+ 8, 30+ 5 | 10 |
| Core segment (industrial, building, fluid power, fasteners, PVF, jan-san) | 10 |
| Warm path: sponsor appears on InstaLILY's private-equity page | 5 |

A = 75+, B = 60-74. Disqualified: InstaLILY's named customers, roll-ups already absorbed by a strategic, no sourced roll-up activity, or no verified current CEO (`data/exclusions.json`).

## Results (2026-11-28)

23 distributors checked against deal press and filings, 15 ranked, 2 tier A.

| # | Company | Person | Owner | Companies bought | Deals 2025-26 | Fit |
|---|---|---|---|---|---|---|
| 1 | Imperial Brady | Jason Tillis (CEO) | Bain Capital, Advent International, Warburg P | 97 | 2 | A 83 |
| 2 | Motion & Control Enterprises | Charley Hale (CEO) | Bertram Capital (from Frontenac, Oct 2026) | 27 | 4 | A 78 |
| 3 | Singer Industrial | Pete Haberbosch (CEO) | AEA Investors (per Mergr and continuation-fun | 30 | 1 | B 69 |
| 4 | Marco Sealing Solutions | Chad Smith (CEO) | Align Capital Partners (since 2020) | 10 | 3 | B 63 |
| 5 | Distribution Solutions Group | J. Bryan King (Chairman & CEO) | LKCM Headwater (~79%; take-private agreed Jul | 9 | 2 | B 63 |
| 6 | White Cap | Alan Sollenberger (CEO) | CD&R (65%) and The Sterling Group (35%) | n/a | 5 | B 60 |
| 7 | US LBM | L.T. Gibson (Founder, President & CEO) | Bain Capital and Platinum Equity (equal stake | n/a | 2 | B 60 |
| 8 | Midland Industries | Mark Roszkowski (CEO) | Gemspring Capital (from Wynnchurch, 2023) | n/a | 3 | C 58 |
| 9 | SouthernCarlson | Andrei Militaru (President & CEO) | Truelink Capital (from Kyocera, closed ~Jan 2 | n/a | 2 | C 58 |
| 10 | BlackHawk Industrial | John Mark (President & CEO) | Snow Phipps Group (2018, per trade press; som | 16 | 0 | C 50 |
| 11 | SiteOne Landscape Supply | Doug Black (Chairman & CEO) | Public (NYSE: SITE) | n/a | 3 | C 44 |
| 12 | Core & Main | Mark Witkowski (CEO) | Public (NYSE: CNM) | n/a | 5 | C 41 |
| 13 | QXO | Brad Jacobs (Chairman & CEO) | Public (NYSE: QXO) | n/a | 3 | C 41 |
| 14 | RelaDyne | Eric Royse (CEO) | American Industrial Partners (from Audax, Dec | n/a | 1 | C 40 |
| 15 | Hillman Solutions | Jon Michael Adinolfi (President & CEO) | Public (Nasdaq: HLMN) | n/a | 1 | C 32 |

Full rows with first notes and sources: [`out/ranked.csv`](out/ranked.csv). Two-page summary: [`out/InstaLILY_First30Days.pdf`](out/InstaLILY_First30Days.pdf).

**Honest caveats:** lifetime acquisition counts are public for only some companies, so "count not public" scores low even where a company is clearly a serial buyer (US LBM, White Cap); the model under-ranks them on purpose rather than guess. Location counts are missing for most rows. Warm path means the sponsor's logo is on InstaLILY's private-equity page, which does not say each is a client. Some trade-press pages (MDM) were read through search snippets because the site blocks automated fetches. Nothing has been sent to anyone.

## Pipeline

```
RESEARCH-BRIEF.md              what each row must verify, field by field
data/candidates_*.jsonl        one verified row per distributor, with sources
data/exclusions.json           customers, absorbed roll-ups, competitors, giants
python3 -m prospects.build     -> out/ranked.csv, out/InstaLILY_First30Days.pdf
python3 -m prospects.jobs <slug>   hiring check (Ashby/Greenhouse/Lever)
```
