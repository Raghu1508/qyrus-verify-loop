#!/usr/bin/env python3
"""Build RESULTS.md from the loop's run logs. Usage, from ~/qyrus-challenge: python3 -I loop/results.py"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
RUNS = ROOT / "runs" / "loop"
BUGS = {
    "01-item-total": "Item total counts only the last item",
    "02-price-sort": "Price low to high sorts prices as text",
    "03-stale-badge": "Cart badge not updated after a remove",
    "04-postal-code": "Empty postal code accepted",
    "05-mobile-checkout": "Checkout button cut off at 900px or less",
    "06-remove-all": "None: new 'Remove all' feature",
}


def load(run_dir):
    log = json.loads((run_dir / "log.json").read_text())
    for rec in log["rounds"]:
        r_dir = run_dir / f"round-{rec['round']}"
        rejudged = (r_dir / "judge-rerun.json").exists()
        judge = r_dir / ("judge-rerun.json" if rejudged else "judge.json")
        if judge.exists():
            results = [c["result"] for c in json.loads(judge.read_text())["checks"]]
            rec["counts"] = {k: results.count(k) for k in ("pass", "fail", "unverified")}
            rec["rejudged"] = rejudged
        rec["ran"] = (r_dir / "result.json").exists()
        shots = r_dir / "screenshots"
        rec["shots"] = len(list(shots.iterdir())) if shots.is_dir() else 0
    return log


def verdict(rec):
    c = rec.get("counts")
    if not c:
        return "not judged"
    total = sum(c.values())
    word = "Fail" if c["fail"] else "Pass" if c["pass"] == total else "Unverified"
    detail = {"Fail": f"{c['fail']} of {total} failed", "Pass": f"{total} of {total}",
              "Unverified": f"{c['unverified']} of {total} unverified"}[word]
    return f"{word} ({detail})" + (", re-judged" if rec.get("rejudged") else "")


def mins(seconds):
    return f"{seconds / 60:.0f} min"


def tokens(agents):
    keys = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")
    return sum((a.get("usage") or {}).get(k, 0) for a in agents for k in keys)


def table(header, rows):
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    return "\n".join(lines + ["| " + " | ".join(str(c) for c in row) + " |" for row in rows])


def main():
    runs = {s: [load(d) for d in sorted((RUNS / s).iterdir()) if (d / "log.json").exists()]
            for s in BUGS if (RUNS / s).is_dir()}

    final_rows, attempt_rows = [], []
    totals = {"qyrus_runs": 0, "qyrus_seconds": 0, "agent_calls": 0, "cost": 0.0, "tokens": 0}
    for scenario, logs in runs.items():
        for log in logs:
            judged = [r for r in log["rounds"] if r["ran"]]
            cost = sum(a["cost_usd"] or 0 for a in log["agents"])
            qyrus_seconds = sum(r.get("qyrus_seconds", 0) for r in judged)
            attempt_rows.append([scenario, log["started"], len(judged), mins(qyrus_seconds), len(log["agents"]),
                                 f"${cost:.2f}", f"{tokens(log['agents']):,}", log["outcome"] or "crashed, no outcome logged"])
            totals["qyrus_runs"] += len(judged)
            totals["qyrus_seconds"] += qyrus_seconds
            totals["agent_calls"] += len(log["agents"])
            totals["cost"] += cost
            totals["tokens"] += tokens(log["agents"])

        log = logs[-1]
        judged = [r for r in log["rounds"] if "counts" in r]
        first, last = judged[0], judged[-1]
        seeded = scenario != "06-remove-all"
        final_rows.append([
            scenario, BUGS[scenario],
            ("Yes" if first["unit_tests"] == "fail" else "No") if seeded else "n/a",
            ("Yes" if first["counts"]["fail"] else "No") if seeded else "n/a",
            len(judged) - 1, verdict(last), sum(r["shots"] for r in judged),
            mins(sum(r.get("qyrus_seconds", 0) for r in judged)),
            f"${sum(a['cost_usd'] or 0 for a in log['agents']):.2f}", len(logs),
        ])

    out = [
        "# Results", "",
        "Built by `loop/results.py` from the logs in `runs/loop/`. Do not edit the tables by hand.", "",
        "## Final run of each scenario", "",
        table(["Scenario", "Planted bug", "Unit tests caught it", "Qyrus caught it", "Fix rounds", "Final verdict",
               "Evidence images", "Qyrus time", "Agent cost", "Attempts"], final_rows), "",
        "- **Qyrus caught it:** at least one check failed on screenshot evidence in round 0, with the bug planted.",
        "- **Final verdict:** the verifier's judgement of the last round. \"Re-judged\" means the verifier judged that "
        "round again from the same Qyrus run after a loop fix, with no new Qyrus run.",
        "- **Qyrus time:** the cloud run plus the evidence download, summed over the rounds.",
        "- **Agent cost:** the builder and verifier calls the loop logged for that run. Re-judgements are not in the logs.", "",
        "## Every attempt", "",
        table(["Scenario", "Started (UTC)", "Qyrus runs", "Qyrus time", "Agent calls", "Agent cost", "Tokens",
               "Outcome in the log"], attempt_rows), "",
        f"**Totals:** {totals['qyrus_runs']} Qyrus cloud runs, {mins(totals['qyrus_seconds'])} of Qyrus time, "
        f"{totals['agent_calls']} agent calls, ${totals['cost']:.2f}, {totals['tokens']:,} tokens "
        "(input, cached input and output together).", "",
    ]
    notes = ROOT / "loop" / "results-notes.md"
    if notes.exists():
        out.append(notes.read_text().rstrip() + "\n")
    (ROOT / "RESULTS.md").write_text("\n".join(out))
    print(f"wrote {ROOT / 'RESULTS.md'}")


if __name__ == "__main__":
    main()
