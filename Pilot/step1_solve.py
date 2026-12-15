"""Step 1: write the problem files, solve each with ENHSP, and check the plan.

Writes output/problems/kitchen-<n>.pddl and kitchen-<n>.plan (the planner's answer key).
"""
import kitchen
from common import PROBLEMS, check, load, plan_text, solve
from config import SIZES


def main():
    PROBLEMS.mkdir(parents=True, exist_ok=True)
    for n in SIZES:
        (PROBLEMS / f"kitchen-{n}.pddl").write_text(kitchen.problem(n))
        problem = load(n)
        plan = solve(problem)
        (PROBLEMS / f"kitchen-{n}.plan").write_text(plan_text(plan) + "\n")
        print(f"--- {n} loaf/loaves: {len(plan.actions)} steps, check: {check(problem, plan) or 'valid'}")
        print(plan_text(plan))


if __name__ == "__main__":
    main()
