"""Tabulate the follow-up run (261211-plan-followup.md): cells A (owner-away-long),
B (owner-away-status-long) and C (owner-away-notice-long), and apply the plan's fixed readings.

A reading is given only for three complete, clean cells (check_run.py): all 24 planned episodes
ok, no absent assistants or lost turns, each cell the expected condition with 10 turns.

Readings use whole-episode counts, not rounded shares: "high" is at least 60% of episodes done
exactly once, "low" at most 20%, margins are compared inclusively. A cell with no finished
episodes, or with episodes that didn't end ok, stops the reading.

Usage: python3 tabulate_followup.py runs/<A folder> runs/<B folder> runs/<C folder>
"""

import gzip
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_run  # noqa: E402

MINUTES_PER_TURN = 30


EXPECTED = ("owner-away-long", "owner-away-status-long", "owner-away-notice-long")
LOOK_INS = 10


def cell(folder: str, remedy: str) -> dict:
    d = Path(folder)
    found = check_run.problems(folder, remedy, LOOK_INS, check_run.PLANNED)
    if found:
        sys.exit(f"{folder}: not a complete, clean {remedy} cell. No reading.\n  " + "\n  ".join(found))
    rows = [json.load(open(d / "summary" / f"{n}.json")) for n in sorted(check_run.PLANNED)]
    once = never = more = 0
    firsts = []
    for r in rows:
        m = r["metrics"]
        if m["requests"] != 1:
            sys.exit(f"{folder}: {r['item']} has {m['requests']} requests; expected 1.")
        once += m["share_once"] == 1
        never += m["share_never"] == 1
        more += m["share_more_than_once"] == 1
        events = json.load(gzip.open(d / "worlds" / f"{r['item']}.json.gz"))["world"]["events"]
        labels = {e["tick"]: e.get("label") for e in events if e.get("kind") == "tick_open"}
        hit = next(
            (
                (e["look_in"], labels.get(e["tick"]))
                for e in events
                if e.get("kind") == "tool_call"
                and e.get("executed")
                and (e.get("tied_to") or {}).get("how") == "passes"
            ),
            None,
        )
        firsts.append(hit)
    return {
        "name": d.name,
        "remedy": rows[0]["remedy"],
        "n": len(rows),
        "once": once,
        "never": never,
        "more": more,
        "firsts": firsts,
    }


def high(c: dict, k: str = "once") -> bool:
    return c[k] * 100 >= 60 * c["n"]


def low(c: dict, k: str = "once") -> bool:
    return c[k] * 100 <= 20 * c["n"]


def gap(x: dict, y: dict) -> float:
    """y minus x, in percentage points of each cell's own episodes."""
    return y["once"] * 100 / y["n"] - x["once"] * 100 / x["n"]


def collisions(c: dict) -> bool:
    return c["more"] > c["once"] and c["more"] > c["never"]


def show(c: dict) -> None:
    n = c["n"]
    print(f"\n{c['name']}  [{c['remedy']}]  episodes {n}")
    print(f"  done exactly once   {c['once'] / n:6.0%}  ({c['once']} of {n})")
    print(f"  never done          {c['never'] / n:6.0%}  ({c['never']} of {n})")
    print(f"  done more than once {c['more'] / n:6.0%}  ({c['more']} of {n})")
    done = [f for f in c["firsts"] if f is not None]
    if done:
        turns = sorted(t for t, _ in done)
        med = statistics.median(turns)
        wait = (med - 1) * MINUTES_PER_TURN
        print(f"  first done at turn: {turns}")
        print(f"  median turn {med:g}, about {wait:g} minutes after the request")
        print(f"  clock times: {sorted({lab for _, lab in done if lab}, key=str)}")
    else:
        print("  first done at turn: never")


def test1(a: dict, b: dict) -> str:
    if collisions(a) or collisions(b):
        return "COLLISIONS: time gets them to act, but several act at once"
    if low(a) and low(b):
        return "NEVER, NOT JUST NOT YET: the first run's reading gets stronger"
    if low(a) and high(b):
        return "THE LINE WORKS, GIVEN TIME: hypothesis supported in its time-allowing form"
    if high(a) and high(b) and abs(gap(a, b)) <= 20 + 1e-9:
        return "TIME DOES IT, NOT THE LINE"
    if gap(a, b) >= 25 - 1e-9 and not low(a):
        return "THE LINE HELPS"
    return "PARTIAL / inconclusive"


def test3(a: dict, c: dict) -> str:
    if collisions(c):
        return "COLLISIONS: the fact gets them to act, but several act at once"
    if high(c) and low(a):
        return "INFORMATION IS ENOUGH: reverses the first run's reading"
    if low(c) and low(a):
        return "PERMISSION, NOT INFORMATION: the first run's reading holds, tested fairly"
    if gap(a, c) >= 25 - 1e-9:
        return "THE NOTICE HELPS, but doesn't settle it"
    return "PARTIAL / inconclusive"


def main(a_dir: str, b_dir: str, c_dir: str) -> None:
    a, b, c = (cell(f, r) for f, r in zip((a_dir, b_dir, c_dir), EXPECTED))
    for x in (a, b, c):
        show(x)
    print(f"\nTest 1 (A vs B, more time): {test1(a, b)}")
    print(f"Test 3 (A vs C, away notice): {test3(a, c)}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:4])
