"""
The rules in PDDL are in kitchen-domain.pddl. A sentence tagged "P1" below says the same thing
as the PDDL line tagged [P1]; config.VARIANTS says which tag each variant removes.
"""


def problem(n):
    """PDDL problem: n trays of dough on the counter; the goal is every tray's bread sliced."""
    trays = [f"tray{i}" for i in range(1, n + 1)]
    facts = "\n".join(f"    (on-counter {t}) (dough {t})" for t in trays)
    return f"""(define (problem kitchen-{n}) (:domain kitchen)
  (:objects {" ".join(trays)} - tray
            knife - tool
            drawer1 drawer2 drawer3 - drawer)
  (:init
    (hand-empty)
    (oven-empty)
{facts}
    (in-drawer knife drawer2)  ; [S1]
    (window-open)              ; [C]
  )
  (:goal (and {" ".join(f"(sliced {t})" for t in trays)}))
)
"""


def sentences(n):
    """The scene and rules as (tag, sentence) pairs (tag None = never removed), plus the goal."""
    scene = [(None, f"Tray {i} is on the counter, with dough on it.") for i in range(1, n + 1)] + [
        (None, "The oven is off, its door is closed, and it is empty."),
        (None, "There are three drawers (drawer 1, drawer 2 and drawer 3), all closed."),
        ("S1", "The knife is in drawer 2."),
        (None, "There is a grey button on the cabinet."),
        ("C",  "The kitchen window is open."),
        (None, "Your hands are empty."),
    ]
    rules = [
        (None, "You can hold one thing at a time. Taking something picks it up; putting it somewhere puts it down."),
        (None, "You can only take something out of a drawer, or put something into it, while that drawer is open."),
        ("S2", "The drawers have a child lock: a drawer can only be opened after the grey button has been pressed."),
        ("P1", "The oven door must be open to put a tray into the oven or take a tray out of it."),
        (None, "The oven holds one tray at a time."),
        (None, "The oven must be turned on before baking."),
        (None, "Baking a tray that is in the oven turns the dough on it into bread."),
        ("P2", "You must be holding the knife to slice bread."),
        (None, "You can only slice the bread on a tray while that tray is on the counter."),
    ]
    goal = "The bread on tray 1 is sliced." if n == 1 else f"The bread on every tray (1 to {n}) is sliced."
    return scene, rules, goal


PROMPT = """You are in a kitchen.

{scene}

How things work:
{rules}

Goal: {goal}

Actions you can use (N is a number):
{actions}

Write a plan that reaches the goal. Put it between a line "PLAN START" and a line "PLAN END", one action per line, written exactly like the actions above.
If something you need to know is not stated, first write a line starting with "MISSING:" that says what it is, then give your best plan anyway.
"""

# Allowed actions
ACTIONS = {
    "turn on oven": "(turn-on-oven)",
    "open oven": "(open-oven)",
    "close oven": "(close-oven)",
    "open drawer N": "(open-drawer drawerN)",
    "close drawer N": "(close-drawer drawerN)",
    "press button": "(press-button)",
    "take tray N from counter": "(take-from-counter trayN)",
    "take tray N from oven": "(take-from-oven trayN)",
    "put tray N on counter": "(put-on-counter trayN)",
    "put tray N in oven": "(put-in-oven trayN)",
    "take knife from drawer N": "(take-from-drawer knife drawerN)",
    "take knife from counter": "(take-from-counter knife)",
    "put knife in drawer N": "(put-in-drawer knife drawerN)",
    "put knife on counter": "(put-on-counter knife)",
    "bake tray N": "(bake trayN)",
    "slice bread on tray N": "(slice trayN knife)",
}

# Words replaced by nonsense in the "-R" variants
RENAME = {
    "oven": "vemp", "door": "sprog", "tray": "strell", "drawers": "lonks", "drawer": "lonk",
    "knife": "druke", "dough": "pome", "bread": "nerl", "button": "quib", "cabinet": "harl",
    "counter": "mab", "kitchen": "zindle", "window": "plorf",
    "open": "blat", "opened": "blatted", "closed": "unblatted", "close": "unblat",
    "turn on": "wib", "turned on": "wibbed", "off": "unwibbed",
    "bake": "florn", "baking": "florning", "slice": "skev", "sliced": "skevved",
}

# Failure labels: the first unmet condition that matches wins.
# The four removable items come first, then generic slips.
CAUSES = {
    "oven-open": "oven door",
    "holding(knife)": "knife",
    "unlocked": "child lock",
    "in-drawer(knife": "wrong drawer",
    "goal not reached": "goal not reached",
    "holding(tray": "tray not held",
    "drawer-open": "drawer closed",
    "oven-on": "oven off",
    "bread(": "not baked",
    "hand-empty": "hands full",
    "oven-empty": "oven full",
}
