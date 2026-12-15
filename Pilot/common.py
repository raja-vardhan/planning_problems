"""Plumbing shared by the steps: where files live, loading/solving/checking PDDL, renaming words."""
import re
from pathlib import Path

from unified_planning.io import PDDLReader
from unified_planning.shortcuts import OneshotPlanner, SequentialSimulator, get_environment

import kitchen

get_environment().credits_stream = None  # hide the planner's banner

HERE = Path(__file__).parent
DOMAIN = HERE / "kitchen-domain.pddl"
OUT = HERE / "output"              # the puzzles; safe to delete and rebuild
PROBLEMS = OUT / "problems"        # step 1
RESULTS = HERE / "results"         # one folder per run (step 3 starts one); keep these, they hold paid answers


def latest_run():
    """The newest run folder in results/. Names start with the date and time, so the newest sorts last."""
    runs = sorted(p for p in RESULTS.iterdir() if p.is_dir()) if RESULTS.exists() else []
    if not runs:
        raise SystemExit("No run folder in results/ yet: run step3_render.py first.")
    return runs[-1]


# ---------- PDDL ----------

def load(n, drop=None):
    """Parse the domain and the n-loaf problem. With drop="P1" (etc.), delete the lines tagged [P1] first."""
    texts = [DOMAIN.read_text(), (PROBLEMS / f"kitchen-{n}.pddl").read_text()]
    if drop:
        texts = [re.sub(rf"^.*\[{drop}\]\s*\n", "", t, flags=re.M) for t in texts]
    return PDDLReader().parse_problem_string(*texts)


def solve(problem):
    """Ask the ENHSP planner (optimal mode, so the shortest plan) for a plan; None if there is none.
    TAMER can't be used here: it rejects sub-types such as `tray - item`."""
    with OneshotPlanner(name="enhsp-opt") as planner:
        return planner.solve(problem).plan


def plan_text(plan):
    """A plan as PDDL lines, e.g. '(put-in-oven tray1)'."""
    return "\n".join(
        "(" + " ".join([a.action.name, *map(str, a.actual_parameters)]) + ")" for a in plan.actions
    )


def read_plan(problem, text):
    """PDDL plan lines -> a plan object for this problem."""
    return PDDLReader().parse_plan_string(problem, text)


def check(problem, plan):
    """Run the plan step by step. Returns None if it reaches the goal, otherwise why it fails."""
    with SequentialSimulator(problem=problem) as sim:
        state = sim.get_initial_state()
        for step, action in enumerate(plan.actions, 1):
            if not sim.is_applicable(state, action):
                return f"step {step} {action}: needs {', '.join(unmet(problem, state, action))}"
            state = sim.apply(state, action)
        return None if sim.is_goal(state) else "goal not reached"


def unmet(problem, state, action):
    """The preconditions of `action` that are false in `state`, e.g. ['oven-open']."""
    em = problem.environment.expression_manager
    params = {em.ParameterExp(p): v for p, v in zip(action.action.parameters, action.actual_parameters)}
    conditions = [a for c in action.action.preconditions for a in (c.args if c.is_and() else [c])]
    grounded = [problem.environment.substituter.substitute(c, params) for c in conditions]
    return [str(c) for c in grounded if not state.get_value(c).bool_constant_value()]


# ---------- Renamed words (common sense switched off) ----------

def _swap(text, table):
    words = sorted(table, key=len, reverse=True)  # longest first: "opened" before "open"
    pattern = re.compile(r"\b(" + "|".join(map(re.escape, words)) + r")\b", re.IGNORECASE)

    def replace(match):
        new = table[match.group(0).lower()]
        return new.capitalize() if match.group(0)[0].isupper() else new

    return pattern.sub(replace, text)


def rename(text):
    return _swap(text, kitchen.RENAME)


def unrename(text):
    return _swap(text, {v: k for k, v in kitchen.RENAME.items()})
