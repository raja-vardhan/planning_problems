"""Step 4: send every prompt of the newest run to every model RUNS times; append the answers to its answers.jsonl.

The newest run is the newest folder in results/ (step 3 starts one).
Models and keys are set in config.py and .env. A model whose key is empty is skipped.
Re-running only asks for answers that are not saved yet, so a crash or Ctrl-C loses nothing.
The run folder's copy of config.py is refreshed, so it shows the models that were asked.

    python step4_run_models.py              # all models
    python step4_run_models.py gpt-4.1      # just one model (a name from config.MODELS)
"""
import json
import os
import shutil
import sys
import time

import anthropic
from dotenv import load_dotenv
from openai import OpenAI

from common import HERE, latest_run
from config import MODELS, RUNS

load_dotenv(HERE / ".env", override=True)


def ask(cfg, key, prompt):
    """One prompt in, the model's text answer out. Default temperature, no system prompt.
    The SDKs wait and retry on rate limits (up to 5 times). An answer that hit the length
    limit gets "[CUT OFF]" at the end, so the scorer can tell it apart from a wrong plan."""
    options = cfg.get("options", {})
    messages = [{"role": "user", "content": prompt}]
    if cfg["sdk"] == "anthropic":
        reply = anthropic.Anthropic(api_key=key, max_retries=5).messages.create(
            model=cfg["model"], max_tokens=16000, messages=messages, **options)
        if reply.stop_reason == "refusal":  # record it rather than retry on another model
            return "[REFUSED]"
        text = "".join(block.text for block in reply.content if block.type == "text")
        return text + ("\n[CUT OFF]" if reply.stop_reason == "max_tokens" else "")
    reply = OpenAI(api_key=key, base_url=cfg.get("base_url"), max_retries=5).chat.completions.create(
        model=cfg["model"], messages=messages, **options)
    choice = reply.choices[0]
    return (choice.message.content or "") + ("\n[CUT OFF]" if choice.finish_reason == "length" else "")


def main():
    run_dir = latest_run()
    answers = run_dir / "answers.jsonl"
    print(f"run: results/{run_dir.name}")
    shutil.copy(HERE / "config.py", run_dir)
    done = set()
    if answers.exists():
        done = {(r["variant"], r["model"], r["run"]) for r in map(json.loads, answers.read_text().splitlines())}
    prompts = sorted((run_dir / "prompts").glob("*.txt"))

    for name in sys.argv[1:] or list(MODELS):
        cfg = MODELS[name]
        key = os.getenv(cfg["key"])
        if not key:
            print(f"skip {name}: {cfg['key']} is not set in .env")
            continue
        for path in prompts:
            for run in range(1, RUNS + 1):
                if (path.stem, name, run) in done:
                    continue
                start = time.time()
                try:
                    answer = ask(cfg, key, path.read_text())
                except Exception as e:  # keep going; the next re-run retries this one
                    print(f"{name:15} {path.stem:8} run {run}  ERROR {type(e).__name__}: {e}")
                    continue
                row = {"variant": path.stem, "model": name, "run": run,
                       "seconds": round(time.time() - start, 1), "answer": answer}
                with answers.open("a") as f:
                    f.write(json.dumps(row) + "\n")
                print(f"{name:15} {path.stem:8} run {run}  {row['seconds']}s")


if __name__ == "__main__":
    main()
