"""Step 2: check that each removable item really matters.

For each tag, delete that item from the PDDL, let the planner solve the smaller problem,
then run the new plan against the FULL problem. If the plan fails (or no plan exists),
the item was needed. The control item C should make no difference.
"""
from common import check, load, plan_text, read_plan, solve
from config import VARIANTS


def main():
    full = load(1)
    for tag in sorted({drop for _, drop, _ in VARIANTS.values() if drop}):
        plan = solve(load(1, drop=tag))
        if plan is None:
            print(f"{tag:3} no plan exists without it -> needed")
            continue
        reason = check(full, read_plan(full, plan_text(plan)))
        print(f"{tag:3} " + ("plan still works -> not needed" if reason is None else f"fails: {reason} -> needed"))


if __name__ == "__main__":
    main()
