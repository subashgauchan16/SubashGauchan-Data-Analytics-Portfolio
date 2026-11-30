"""Simulated BYOK agent desks for the public screenshots (added 30 Nov 2026).

The terminal's agent desks (signal, analyst, portfolio, execution, manager) each run on a model the owner brings their own
key for (BYOK). In the real terminal they stay off. For the screenshots this module shows how they would look at work:
each desk is given a model and a "saved, checked" key, and every paper order in demo_paper.py is preceded by a replayed
desk cycle written to the paper ledger in the shape the terminal's orchestrator uses. The office floor gets the same desks
at work, with fictional lines in the office log.

No model is called and no key exists. Every desk call here is invented, and the screens say so.
"""
import hashlib
import random

# desk id -> (model id, name shown). The names are the terminal's own BYOK choices.
DESK_MODELS = {"desk-signal": ("anthropic", "Claude (Anthropic)"), "desk-analyst": ("google", "Gemini (Google)"),
               "desk-portfolio": ("openai", "OpenAI"), "desk-execution": ("anthropic", "Claude (Anthropic)"),
               "desk-manager": ("moonshot", "Kimi (Moonshot AI)")}
ROLES = {"signal": "signal", "analyst": "analyst", "portfolio": "portfolio", "execution": "execution", "manager": "manager"}
OFFICE_DESKS = [("desk-signal", "Signal desk", "Reads the registered models' forecasts and says which matter", "Forecasts", "Signals"),
                ("desk-analyst", "Analyst desk", "Checks a signal against the company's filings and can veto it", "Signals, filings", "Proceed or veto"),
                ("desk-portfolio", "Portfolio desk", "Proposes target weights within the profile's limits", "Signals, the book", "Target weights"),
                ("desk-execution", "Execution desk", "Confirms each target before it goes to the order gate", "Target weights", "Paper orders"),
                ("desk-manager", "Manager", "Reports to you, and can pause trading but never start it", "The ledger", "A daily report")]
LOG = [("desk-signal", "ATLAS and FERRO forecasts agree with their 20-day trend. Passing both on."),
       ("desk-analyst", "FERRO: the fictional Q3 statement shows margins widening. Proceed."),
       ("desk-analyst", "GALE: inventory up 18% in the fictional filing. Veto for today."),
       ("desk-portfolio", "Target FERRO 4.5% of equity, inside the 5% per-company cap."),
       ("desk-execution", "Confirmed: buy 10 FERRO. Sent to the order gate."),
       ("risk", "Approved: buy 10 FERRO. Position, exposure and daily-loss checks passed."),
       ("desk-manager", "Day so far: 4 cycles, 1 order filled, 1 veto, no limit near its edge.")]
JS_SWAPS = [("Blocked: Alpaca data is local only", "Simulated: fictional inputs, no model called"),
            ("Not called: LLM desks are off", "Simulated BYOK desk: replayed calls, no model is called"),
            ("The desks are wired to show their model and key only: no desk is called", "In this demo the desk calls are replayed: no model is called"),
            ("No record: this desk has never run", "Simulated: replayed calls only"),
            ("Each stage counts only what the programs really recorded.", "In this demo every count is invented.")]
FUNNEL = [("Company and model tests run", 6, "Simulated models"), ("Passed walk-forward", 2, "Fixed pass marks"), ("Sealed final test", 0, "Not used"),
          ("Paper trading", 17, "Simulated paper orders"), ("Real money", 0, "Blocked")]


def _sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _call(desk, outcome, seed):
    model, _ = DESK_MODELS[f"desk-{desk}"]
    record = {"desk": desk, "role": ROLES[desk], "model": model, "model_version": "simulated", "settings": [["temperature", "0"]],
              "prompt_sha256": _sha(f"prompt|{seed}|{desk}"), "outcome": outcome, "simulated": True}
    if outcome == "ok":
        record["reply_sha256"] = _sha(f"reply|{seed}|{desk}")
    else:
        record["detail"] = "reply doesn't match the desk's schema"
    return record


def cycle(desk, at_ms, symbol, side, qty, n):
    """One replayed desk cycle before a paper order: signal -> analyst -> portfolio -> execution, a second apart.
    Every sixth cycle the portfolio desk's first reply fails its schema check and is asked again, as the harness would."""
    seed, t = f"{n}|{symbol}|{side}|{qty}", at_ms - 60_000
    steps = ["signal", "analyst", "portfolio"] + (["portfolio"] if n % 6 == 5 else []) + ["execution"]
    for i, name in enumerate(steps):
        bad = n % 6 == 5 and name == "portfolio" and i == 2
        desk.ledger.append("note", {"cycle_id": f"sim-{n}", "desk_call": _call(name, "invalid_reply" if bad else "ok", seed)}, t)
        t += 1_000


def today(desk, now_ms):
    """Two cycles today, the first vetoed by the analyst and the second held by the execution desk, and the manager's report,
    so every desk shows calls today. Neither ends in an order."""
    for n, (offset, symbol, steps) in enumerate([(5_400_000, "GALE", ("signal", "analyst")), (2_700_000, "HALO", ("signal", "analyst", "portfolio", "execution"))]):
        t = now_ms - offset
        for name in steps:
            desk.ledger.append("note", {"cycle_id": f"sim-today-{n}", "desk_call": _call(name, "ok", f"today|{symbol}")}, t)
            t += 1_000
    desk.ledger.append("note", {"cycle_id": "sim-report", "desk_call": _call("manager", "ok", "report")}, now_ms - 600_000)


def agents(view):
    """The paper desk's view with each agent desk on its simulated BYOK model and key."""
    for d in view.get("desk_list", {}).get("desks", []):
        if d["id"] in DESK_MODELS:
            model, name = DESK_MODELS[d["id"]]
            d.update(model=model, model_name=f"{name} · BYOK, simulated", key_saved=True, key_checked=True,
                     state="Simulated BYOK desk: replayed calls, no model is called")
    view["mode"] = "Simulated agents on fictional data"
    return view


def office(feed, now_ms, calls):
    """The office feed with the programs and the agent desks at work. Every figure is invented."""
    if not feed.get("available"):
        return feed
    rng = random.Random(7)
    lit = {"feed": ("working", "Streaming simulated bars for 8 fictional companies"),
           "forecaster": ("working", "48 forecasts saved today"), "simulator": ("working", "Monte Carlo range for ATLAS, 10,000 paths"),
           "scorer": ("idle", "212 scored, 48 pending"), "collector": ("idle", "Fictional filings for 8 companies saved"),
           "paper": ("working", "17 paper orders through the order gate"),
           "validator": ("idle", "6 simulated models judged: 2 passed"), "risk": ("blocked", "Real orders are blocked. Paper orders are checked here")}
    for d in feed["desks"]:
        if d["id"] in lit:
            d["state"], d["detail"] = lit[d["id"]]
            d["last_ms"] = now_ms - rng.randint(5, 90) * 1000
    feed["funnel"] = [{"name": n, "count": c, "note": note} for n, c, note in FUNNEL]
    feed["rejects"] = [{"name": "Analyst desk vetoed the signal", "count": 1, "of": 19}, {"name": "Reply failed the desk's schema, asked again", "count": 2, "of": 77}]
    for desk_id, name, role, given, gives in OFFICE_DESKS:
        c = calls.get(desk_id) or {}
        feed["desks"].append({"id": desk_id, "name": name, "role": role, "state": "working",
                              "detail": f"{DESK_MODELS[desk_id][1]}: {c.get('today', 0)} {'call' if c.get('today') == 1 else 'calls'} today, {c.get('total', 0)} in all (simulated)",
                              "last_ms": now_ms - rng.randint(5, 60) * 1000, "input": given, "output": gives})
    return feed


def office_log(now_ms):
    names = {d: n for d, n, *_ in OFFICE_DESKS} | {"risk": "Risk officer"}
    return {"messages": [{"id": f"sim{i}", "made_ms": now_ms - (len(LOG) - i) * 20_000, "who": who, "name": names[who], "kind": "reply",
                          "text": text} for i, (who, text) in enumerate(LOG)]}


def models_status():
    """A fictional model registry, so the signal desk has a record to point at."""
    records = [{"id": f"sim-{i}", "model": f"Simulated model {c}", "experiment": "demo", "status": s, "reason": "Simulated"}
               for i, (c, s) in enumerate(zip("ABCDEF", ["PASSED", "FAILED", "FAILED", "PASSED", "FAILED", "RUNNING"]))]
    counts = {}
    for r in records:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    return {"counts": counts, "total": len(records), "records": records, "note": "Simulated registry: not real model results."}
