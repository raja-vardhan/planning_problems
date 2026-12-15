"""Step 3: start a new run. Writes the English prompts, one file per variant, to results/<date>_<time>/prompts/.

A variant leaves out the sentence with its tag (see kitchen.sentences) and, for the "-R"
variants, swaps the kitchen words for nonsense ones. Copies of config.py, kitchen.py and
kitchen-domain.pddl go into the run folder too, as a record of what the run used.
Steps 4 and 5 then work on this folder (the newest one in results/).

    python step3_render.py                  # results/2026-12-05_1430/
    python step3_render.py bigger-models    # results/2026-12-05_1430_bigger-models/
"""
import shutil
import sys
from datetime import datetime

import kitchen
from common import DOMAIN, HERE, RESULTS, rename
from config import VARIANTS


def render(n, drop=None, renamed=False):
    scene, rules, goal = kitchen.sentences(n)
    keep = lambda pairs: "\n".join(s for tag, s in pairs if tag is None or tag != drop)
    text = kitchen.PROMPT.format(scene=keep(scene), rules=keep(rules), goal=goal,
                                 actions="\n".join(kitchen.ACTIONS))
    return rename(text) if renamed else text


def main():
    label = f"_{sys.argv[1]}" if len(sys.argv) > 1 else ""
    run = RESULTS / (datetime.now().strftime("%Y-%m-%d_%H%M") + label)
    (run / "prompts").mkdir(parents=True, exist_ok=True)
    for variant, (n, drop, renamed) in VARIANTS.items():
        (run / "prompts" / f"{variant}.txt").write_text(render(n, drop, renamed))
    for source in (HERE / "config.py", HERE / "kitchen.py", DOMAIN):
        shutil.copy(source, run)
    print(f"new run: results/{run.name} ({len(VARIANTS)} prompts). Steps 4 and 5 will use this folder.")


if __name__ == "__main__":
    main()
