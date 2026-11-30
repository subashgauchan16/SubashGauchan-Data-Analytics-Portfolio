"""Fictional paper trading, portfolio and company statements for the public screenshots (added 30 Nov 2026).

Imported by demo_workspace.py before the terminal's paper code. It writes a price store of the demo's generated daily bars
for the fictional companies into the demo's empty temporary folder, points the terminal at it (RQ_RAW_DB) and at an empty
paper folder (RQ_PAPER_DIR), then places a few weeks of paper orders through the terminal's own paper desk and risk engine,
with the clock set back to each order's day. So the bot tiles, the BOOK desk and the Portfolio page are the terminal's real
code on invented prices and invented trades. The company statements for the FA tile are invented outright.
Nothing here reads a real store, a key or a provider.
"""
import os
import random
from datetime import datetime
from datetime import time as dtime
from pathlib import Path

PROFILE = "standard"
# (sessions before the latest, symbol, side, shares): a plausible few weeks of a paper book, all invented
ORDERS = [(44, "ATLAS", "buy", 20), (43, "CORVUS", "buy", 10), (41, "BOREAL", "buy", 60), (38, "HALO", "buy", 8), (36, "ELDER", "buy", 25),
          (33, "DRAKE", "buy", 70), (30, "ATLAS", "buy", 6), (27, "BOREAL", "sell", 30), (24, "FERRO", "buy", 35), (21, "CORVUS", "sell", 4),
          (18, "GALE", "buy", 120), (15, "DRAKE", "sell", 35), (12, "HALO", "buy", 3), (9, "ATLAS", "sell", 8), (6, "ELDER", "buy", 10),
          (4, "GALE", "sell", 60), (2, "FERRO", "buy", 10)]
SECTORS = {"ATLAS": ("3571", "Electronic computers", "Manufacturing"), "BOREAL": ("2000", "Food and kindred products", "Manufacturing"),
           "CORVUS": ("7372", "Prepackaged software", "Services"), "DRAKE": ("1311", "Crude petroleum and natural gas", "Mining"),
           "ELDER": ("8062", "Hospitals", "Services"), "FERRO": ("3312", "Steel works", "Manufacturing"), "GALE": ("5331", "Variety stores", "Retail Trade"),
           "HALO": ("4813", "Telephone communications", "Transportation, Communications, Electric, Gas and Sanitary Services")}


def prepare(empty):
    """Before the terminal's paper code is imported: its stores move into the demo's empty folder."""
    os.environ["RQ_RAW_DB"] = str(Path(empty) / "raw.sqlite")
    os.environ["RQ_PAPER_DIR"] = str(Path(empty) / "paper")


def fill_store(md, sim, companies, cal):
    """The generated daily bars, written in the price store's own shape so the terminal's readers can use them."""
    collector = md._native("rq_engine.providers.collector")
    db = collector.connect(Path(os.environ["RQ_RAW_DB"]))
    run = db.execute("INSERT INTO collection_runs(started_ms, provider, feed, adjustment, interval, as_of_ms) VALUES (1,'alpaca','iex','split','1D',1)").lastrowid
    closes = {}
    for symbol in companies:
        for bar in sim.bars(symbol, "1D"):
            db.execute("INSERT OR REPLACE INTO raw_bars VALUES ('alpaca','iex','split','1D',?,?,'invented',?,?,?,?,?,NULL,NULL,1,?)",
                       (symbol, bar["time_ms"], bar["open"], bar["high"], bar["low"], bar["close"], bar["volume"], run))
            closes.setdefault(symbol, []).append((bar["time_ms"], round(bar["close"], 2)))
    db.commit()
    db.close()
    return closes


def trade(paper_desk, closes, cal, before=None):
    """A few weeks of paper orders through the terminal's own desk and risk engine, each on its own (past) day.
    before(desk, at_ms, symbol, side, qty, n), if given, runs just before each order (demo_bots writes its replayed desk cycle)."""
    from decimal import Decimal
    real_now, real_close = paper_desk.PaperDesk._now, paper_desk.last_close
    days = sorted({t for series in closes.values() for t, _ in series})
    clock = [days[-60]]
    paper_desk.PaperDesk._now = staticmethod(lambda: clock[0])
    paper_desk.universe = lambda: sorted(closes)
    price_on = lambda symbol: next((Decimal(str(c)).quantize(Decimal("0.01")) for t, c in reversed(closes[symbol]) if t <= clock[0]), None)  # noqa: E731
    paper_desk.last_close = price_on
    desk = paper_desk.desk
    results = []
    try:
        desk.act({"action": "profile", "profile": PROFILE})
        for n, (back, symbol, side, qty) in enumerate(ORDERS):
            day = days[-1 - back]
            clock[0] = day + 15 * 3_600_000          # mid-session on that day
            if before:
                before(desk, clock[0], symbol, side, qty, n)
            answer, _ = desk.act({"action": "order", "symbol": symbol, "side": side, "qty": qty})
            results.append((symbol, side, qty, answer.get("status"), answer.get("reason")))
    finally:
        paper_desk.PaperDesk._now = staticmethod(real_now)
        paper_desk.last_close = real_close
    return results


def sectors():
    return {s: {"sic": sic, "industry": industry, "division": division} for s, (sic, industry, division) in SECTORS.items()}


def statements(symbol, name):
    """Invented statements in the FA tile's shape: ten fiscal years and eight quarters."""
    rng = random.Random(f"{symbol}-statements")
    def year(rev, label):
        cogs = rev * rng.uniform(0.52, 0.62); gp = rev - cogs; rd = rev * rng.uniform(0.05, 0.09); sga = rev * rng.uniform(0.11, 0.15)
        ebit = gp - rd - sga; da = rev * 0.04; intr = rev * 0.006; pretax = ebit - intr; tax = pretax * 0.19; ni = pretax - tax
        sh = 2.4e8 * (1 - 0.006 * len(label)); cfo = ni + da + rev * rng.uniform(-0.01, 0.03); capex = rev * rng.uniform(0.04, 0.07)
        cash = rev * rng.uniform(0.15, 0.25); debt = rev * rng.uniform(0.2, 0.35); eq = rev * rng.uniform(0.7, 0.9); assets = eq + debt + rev * 0.35
        return {"label": label, "rev": rev, "cogs": cogs, "gp": gp, "rd": rd, "sga": sga, "ebit": ebit, "da": da, "ebitda": ebit + da, "intr": intr, "pretax": pretax,
                "tax": tax, "ni": ni, "eps": ni / sh, "sh": sh / 1e6, "cash": cash, "assets": assets, "debt": debt, "liab": assets - eq, "eq": eq, "netdebt": debt - cash,
                "cfo": cfo, "capex": capex, "fcf": cfo - capex, "div": ni * 0.25, "buy": ni * 0.2, "worked": ["ebitda", "fcf", "netdebt"]}
    rev, annual = 2.1e10, []
    for y in range(2016, 2026):
        rev *= 1 + rng.uniform(-0.03, 0.12)
        annual.append(year(rev, f"FY{y}"))
    quarterly = []
    for i in range(8):
        quarterly.append(year(annual[-2 + i // 4]["rev"] / 4 * rng.uniform(0.9, 1.12), f"Q{i % 4 + 1} {2024 + i // 4}"))
    return {"available": True, "name": f"{name} (fictional)", "cik": None, "annual": annual, "quarterly": quarterly, "shares_outstanding": 2.38e8,
            "shares_as_of": "2026-10-15", "splits": [],
            "rows": {"income": [["rev", "Revenue", True], ["cogs", "Cost of sales", False], ["gp", "Gross profit", True], ["rd", "Research and development", False],
                                ["sga", "Selling, general and administrative", False], ["ebit", "Operating profit", True], ["da", "Depreciation and amortisation", False],
                                ["ebitda", "EBITDA", False], ["intr", "Interest expense", False], ["pretax", "Profit before tax", False], ["tax", "Income tax", False],
                                ["ni", "Net income", True], ["eps", "Diluted earnings per share ($)", False], ["sh", "Diluted shares (millions)", False]],
                     "balance": [["cash", "Cash and equivalents", False], ["assets", "Total assets", True], ["debt", "Total debt", False], ["liab", "Total liabilities", False],
                                 ["eq", "Shareholders' equity", True], ["netdebt", "Net debt", True]],
                     "cash": [["cfo", "Cash from operations", True], ["capex", "Capital expenditure", False], ["fcf", "Free cash flow", True], ["div", "Dividends paid", False],
                              ["buy", "Share buybacks", False]]},
            "worked_out": {"ebitda": "operating profit plus depreciation and amortisation", "fcf": "cash from operations minus capital expenditure", "netdebt": "total debt minus cash"},
            "note": "Invented statements for a fictional company, for the demonstration. Not filed with anyone.", "credit": "Simulated data.", "stale": False}
