"""
For each answer: find the PLAN START/END block, turn each line into a PDDL action, run the
plan against the FULL problem (nothing removed), and note why it fails.

Reads <run>/answers.jsonl; writes <run>/results.csv and <run>/results.md.

    python step5_score.py                              # the newest run in results/
    python step5_score.py results/2026-12-04_0059      # any other run folder
"""
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

import kitchen
from common import check, latest_run, load, read_plan, unrename
from config import SIZES, VARIANTS

FULL = {n: load(n) for n in SIZES}


def to_pddl(line):
    """'2. Open the oven.' -> '(open-oven)'. Raises ValueError for anything not allowed."""
    line = re.sub(r"^(\d+[.)]|[-*•]|step \d+:)\s*", "", line.strip().lower()).strip(" .`")
    line = line.replace("the ", "").replace(" into ", " in ")
    for english, pddl in kitchen.ACTIONS.items():
        match = re.fullmatch(english.replace("N", r"(\d+)"), line)
        if match:
            return pddl.replace("N", match.group(1)) if match.groups() else pddl
    raise ValueError(f"not an allowed action: {line!r}")


def score(row):
    n, _, renamed = VARIANTS[row["variant"]]
    text = unrename(row["answer"]) if renamed else row["answer"]
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S).replace("*", "")  # drop reasoning, bold
    missing = " | ".join(re.findall(r"MISSING:\s*(.+)", text))
    block = re.search(r"PLAN START(.*?)PLAN END", text, re.S)
    try:
        if not block:
            raise ValueError("no PLAN START / PLAN END block")
        lines = [line for line in block.group(1).splitlines()
                 if line.strip(" `") and not line.strip().upper().startswith("MISSING:")]
        reason = check(FULL[n], read_plan(FULL[n], "\n".join(map(to_pddl, lines))))
    except Exception as e:
        answer = row["answer"]
        cause = "cut off" if "[CUT OFF]" in answer else "no answer" if not answer.strip() else "format"
        return {"result": "format error", "cause": cause, "detail": str(e), "missing": missing}
    if reason is None:
        return {"result": "valid", "cause": "", "detail": "", "missing": missing}
    cause = next((label for key, label in kitchen.CAUSES.items() if key in reason), "other")
    return {"result": "invalid", "cause": cause, "detail": reason, "missing": missing}


def table(rows):
    """Markdown table: valid plans out of runs, the most common failure, and M<k> = answers with a MISSING: line."""
    models = list(dict.fromkeys(r["model"] for r in rows))
    lines = ["| variant | " + " | ".join(models) + " |", "|---" * (len(models) + 1) + "|"]
    for variant in VARIANTS:
        cells = []
        for model in models:
            group = [r for r in rows if r["variant"] == variant and r["model"] == model]
            valid = sum(r["result"] == "valid" for r in group)
            fails = Counter(r["cause"] for r in group if r["result"] != "valid")
            flags = sum(bool(r["missing"]) for r in group)
            cell = f"{valid}/{len(group)}" if group else ""
            cell += f" {fails.most_common(1)[0][0]}" if fails else ""
            cell += f" M{flags}" if flags else ""
            cells.append(cell)
        lines.append(f"| {variant} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def main():
    run_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else latest_run()
    rows = [json.loads(line) for line in (run_dir / "answers.jsonl").read_text().splitlines()]
    rows = [{k: r[k] for k in ("variant", "model", "run")} | score(r) for r in rows]
    with (run_dir / "results.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    (run_dir / "results.md").write_text(table(rows) + "\n")
    print(table(rows))
    print(f"\n{len(rows)} answers scored -> {run_dir / 'results.csv'} and results.md")


if __name__ == "__main__":
    main()
