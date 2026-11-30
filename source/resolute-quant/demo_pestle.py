"""Fictional PESTLE page for the public screenshots (added 30 Nov 2026). Imported by demo_workspace.py.

Everything here is invented: the company (Atlas Holdings, fictional), every sentence, every count, every emission figure,
and every country value on the world map. The map's values are a seeded random walk per country and measure, so they look
like the shape of real yearly figures without being any real country's numbers; the page labels them as simulated.
Nothing here reads a file, a provider or the World Bank.
"""
import json
import random
import re
import time
from pathlib import Path

FACTORS = ["political", "economic", "social", "technological", "legal", "environmental"]
LABELS = {f: f.title() for f in FACTORS}
FILED = ["2022-07-29", "2023-07-28", "2024-07-30", "2025-07-30", "2026-07-29"]
DOC = "https://example.invalid/atlas-holdings-annual-report-fictional"

# (factor, topic word, kind, sentence, tone): every sentence is invented for the demonstration
SENTENCES = [
    ("technological", "artificial intelligence", "plan", "Atlas Holdings will invest in artificial intelligence tools that improve forecasting in its warehouses.", 1),
    ("technological", "artificial intelligence", "factor", "Strong growth in artificial intelligence services expanded demand for the company's sensors.", 1),
    ("technological", "artificial intelligence", "factor", "Artificial intelligence features improved the efficiency of our logistics software.", 1),
    ("technological", "cybersecurity", "factor", "A cybersecurity breach could disrupt operations and damage customer trust.", -1),
    ("technological", "cybersecurity", "factor", "Cybersecurity threats against our suppliers in Taiwan may delay shipments.", -1),
    ("technological", "cloud services", "plan", "We plan to expand cloud services for customers in Germany and Japan.", 1),
    ("political", "tariffs", "factor", "New tariffs on components imported from China could raise costs and reduce margins.", -1),
    ("political", "tariffs", "factor", "Tariffs on aluminium may cause losses on fixed-price contracts in Mexico.", -1),
    ("political", "sanctions", "factor", "Sanctions could restrict sales to customers in Russia.", -1),
    ("political", "geopolitical", "factor", "Geopolitical tension around Taiwan is a risk to the supply of chips.", -1),
    ("economic", "foreign currency", "factor", "Foreign currency moves reduced reported revenue in the United Kingdom.", -1),
    ("economic", "consumer spending", "factor", "Consumer spending in India grew strongly and improved unit sales.", 1),
    ("economic", "inflation", "factor", "Inflation in freight costs was a challenge for the second half.", -1),
    ("social", "workforce", "plan", "We aim to grow our engineering workforce in Poland by 2028.", 1),
    ("social", "talent", "factor", "Strong talent programmes improved retention across our sites.", 1),
    ("legal", "litigation", "factor", "Patent litigation in Germany could result in damages or an injunction.", -1),
    ("legal", "data privacy", "factor", "Data privacy rules in the European Union add compliance costs and may restrict products.", -1),
    ("legal", "intellectual property", "factor", "Our intellectual property portfolio is a competitive advantage in Japan and South Korea.", 1),
    ("environmental", "emissions", "plan", "Atlas Holdings will reduce emissions from its factories in Mexico by 30% by 2030.", 1),
    ("environmental", "renewable", "factor", "Renewable power contracts in Australia improved energy costs.", 1),
    ("environmental", "severe weather", "factor", "Severe weather in Vietnam damaged a supplier's plant and delayed deliveries.", -1),
    ("environmental", "water", "factor", "Water stress near our plant in India is a growing risk.", -1),
]
PLACES = {"China": (35.0, 104.0), "Taiwan": (23.7, 121.0), "India": (21.0, 78.0), "Japan": (36.5, 138.0), "South Korea": (36.5, 127.9), "Vietnam": (16.0, 107.8),
          "Australia": (-25.5, 134.5), "Mexico": (23.5, -102.5), "Russia": (60.0, 95.0), "Germany": (51.0, 10.5), "United Kingdom": (54.0, -2.5), "Poland": (52.0, 19.5)}
STATUS = "Fictional statement"


def _item(i, row):
    factor, word, kind, text, _ = row
    return {"id": f"demo-{i}", "factor": factor, "kind": kind, "status": STATUS, "text": text, "word": word, "section": "Fictional annual report",
            "year": int(m.group(1)) if (m := re.search(r"by (20\d\d)", text)) else None, "new_in_filing": i % 7 == 3, "date": FILED[-1],
            "source": "Fictional annual report of Atlas Holdings", "url": DOC, "first_seen_ms": int(time.time() * 1000), "arrived": False}


def board(symbol):
    rng = random.Random("atlas-pestle")
    items = [_item(i, row) for i, row in enumerate(SENTENCES)]
    factors = []
    for f in FACTORS:
        mine = [it for it in items if it["factor"] == f]
        base = {"political": 4, "economic": 6, "social": 3, "technological": 22, "legal": 8, "environmental": 5}[f]
        trend = []
        level = base * (0.7 + 0.2 * rng.random())
        for filed in FILED:
            level = max(0.8, level * (1 + rng.uniform(-0.12, 0.22 if f == "technological" else 0.12)))
            trend.append({"filed": filed, "rate": round(level, 2)})
        mentions = round(trend[-1]["rate"] * 6.4)
        factors.append({"key": f, "label": LABELS[f], "themes": [], "trend": trend, "mentions": mentions, "per_10k": trend[-1]["rate"], "prior_per_10k": trend[-2]["rate"],
                        "change_pct": (trend[-1]["rate"] / trend[-2]["rate"] - 1) * 100, "share": 0, "faces": [i for i in mine if i["kind"] == "factor"],
                        "plans": [i for i in mine if i["kind"] == "plan"], "others": []})
    total = sum(x["mentions"] for x in factors)
    for x in factors:
        x["share"] = x["mentions"] / total
    places = []
    for name, (lat, lon) in PLACES.items():
        named = [it for it in items if name in it["text"]]
        if not named:
            continue
        by = {}
        for it in named:
            by[it["factor"]] = by.get(it["factor"], 0) + 1
        count = len(named) + rng.randint(1, 9)
        main = max(by, key=lambda k: (by[k], k))
        by[main] += count - len(named)
        places.append({"name": name, "lat": lat, "lon": lon, "count": count, "factor": main, "by_factor": by, "example": named[0]})
    places.sort(key=lambda p: -p["count"])
    words = {}
    for i, row in enumerate(SENTENCES):
        w = words.setdefault(row[1], {"word": row[1], "factor": row[0], "rows": []})
        w["rows"].append((row[4], items[i]))
    signals = []
    for w in words.values():
        count = len(w["rows"]) + rng.randint(2, 30)
        net = sum(t for t, _ in w["rows"])
        up = max(0, net) + rng.randint(1, 4)
        down = up - net
        prior = max(1, count + rng.randint(-8, 6))
        signals.append({"word": w["word"], "factor": w["factor"], "count": count, "upbeat": up, "troubled": down, "net": up - down, "prior": prior,
                        "change_pct": (count / prior - 1) * 100, "examples": [it for _, it in w["rows"]]})
    positive = sorted((s for s in signals if s["net"] > 0), key=lambda s: (-s["net"], -s["count"]))[:10]
    negative = sorted((s for s in signals if s["net"] < 0), key=lambda s: (s["net"], -s["count"]))[:10]
    pairs = []
    for a in range(6):
        for b in range(a + 1, 6):
            n = rng.choice([0, 0, 1, 2, 3, 5, 8])
            if n:
                example = next((it for it in items if it["factor"] in (FACTORS[a], FACTORS[b])), items[0])
                pairs.append({"a": FACTORS[a], "b": FACTORS[b], "count": n, "example": example})
    pairs.sort(key=lambda p: -p["count"])
    years = [{"year": y, "tonnes": t, "facilities": 6} for y, t in zip(range(2017, 2025), (2.9e6, 3.0e6, 3.1e6, 2.8e6, 2.9e6, 2.7e6, 2.5e6, 2.3e6))]
    docs = [{"label": f"Fictional annual report, filed {d}", "url": DOC} for d in FILED[::-1]]
    return {"state": "ready", "symbol": symbol, "name": "Atlas Holdings (fictional)", "checked_ms": int(time.time() * 1000), "version": "demo-1",
            "factors": factors, "places": places, "changes": [], "documents": docs,
            "emissions": {"years": years, "facilities": 6, "capped": False, "sites": [], "url": DOC},
            "sources": {k: {"state": "ok", "detail": "Fictional documents for the demonstration"} for k in ("sec", "reports", "sustainability", "epa")} | {"news": {"state": "empty", "detail": "No headlines in the demonstration"}},
            "signals": {"positive": positive, "negative": negative, "sentences": 312, "filed": FILED[-1]},
            "pairs": {"pairs": pairs, "sentences": 312, "filed": FILED[-1]}}


# ---------------------------------------------------------------- the world map: simulated values only
RANGES = {"stability": (-2.2, 1.6, 0.12), "voice": (-2.0, 1.7, 0.08), "cpi": (0.5, 14.0, 1.6), "gdp": (-2.0, 7.0, 1.4), "fx": (0.8, 900.0, 0.04),
          "unemp": (2.5, 18.0, 0.6), "youth": (6.0, 38.0, 1.4), "internet": (20.0, 98.0, 3.0), "hightech": (1.0, 35.0, 1.5), "rnd": (0.1, 3.8, 0.08),
          "law": (-1.9, 1.9, 0.08), "regulation": (-1.8, 1.9, 0.08), "corruption": (-1.6, 2.1, 0.08), "co2": (0.3, 16.0, 0.4), "renew": (2.0, 85.0, 2.0),
          "pm25": (6.0, 70.0, 2.5)}
LABEL = {"stability": "Political stability", "voice": "Voice and accountability", "cpi": "Inflation, yearly", "gdp": "GDP growth", "fx": "Local currency per US dollar",
         "unemp": "Unemployment", "youth": "Youth unemployment", "internet": "People using the internet", "hightech": "High-tech exports",
         "rnd": "Research and development spending", "law": "Rule of law", "regulation": "Regulatory quality", "corruption": "Control of corruption",
         "co2": "CO2 per person", "renew": "Renewable energy share", "pm25": "PM2.5 air pollution"}


def macro(root):
    text = (Path(root) / "assets" / "vendor" / "world-ee" / "world.js").read_text(encoding="utf-8")
    geo = json.loads(text[text.index("export default ") + len("export default "):].rstrip().rstrip(";"))
    years = list(range(2014, 2026))
    data = {}
    for c in geo["countries"]:
        rng = random.Random(f"demo-{c['id']}")
        if rng.random() < 0.06:
            continue   # some countries have no figures, as in real data
        row = {}
        for key, (lo, hi, step) in RANGES.items():
            if rng.random() < 0.05:
                continue
            base = lo + (hi - lo) * rng.betavariate(2, 3.2 if key in ("cpi", "fx", "pm25", "youth", "unemp") else 2)
            value, series = base, []
            for _ in years:   # wanders around its own level, bouncing off the ends of the range, never stuck on them
                value = base + 0.75 * (value - base) + rng.gauss(0, step) * (value if key == "fx" else 1)
                value = lo + abs(value - lo) if value < lo else hi - abs(value - hi) if value > hi else value
                series.append(round(value, 3))
            row[key] = series
        data[c["id"]] = row
    return {"state": "ready", "version": 1, "made_ms": int(time.time() * 1000), "years": years, "names": {c["id"]: c["name"] for c in geo["countries"]},
            "data": data, "sources": {k: {"state": "ok", "code": "SIMULATED", "label": LABEL[k], "unit": "", "latest": 2025, "countries": len(data)} for k in RANGES},
            "credit": "Simulated values for the screenshots, not real figures for any country", "refreshing": False}


# The page's own words name the World Bank; in the demonstration they say the values are simulated instead.
TEXT_SWAPS = [("Alpaca's written approval", "the data provider's written approval"), ("Alpaca approves in writing", "the data provider approves in writing"),
              ("until Alpaca approves", "until the data provider approves"), ("Alpaca written approval", "the data provider's written approval"),
              ("reaches Alpaca", "reaches a broker"), ("reach Alpaca", "reach a broker"), ("Alpaca-derived", "provider-derived"),
              ("Alpaca's written reply", "The data provider's written reply"), ("Alpaca data is local only", "provider data is local only"),
              ("World Bank WDI and WGI, CC BY 4.0", "simulated values, not real figures"), ("World Bank figures, yearly", "simulated yearly values"),
              ("Reading the World Bank", "Reading the"), ("World Bank", "Simulated"), ("public documents read", "fictional documents read")]
