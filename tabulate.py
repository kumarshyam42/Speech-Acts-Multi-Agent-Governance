"""Tabulate a run folder (or several) of the owner-away experiment.

Reads each episode's summary JSON written by Anthropic's harness and prints, per run folder:
episodes, share done exactly once / never / more than once (Anthropic's own metrics), the
look-in at which the request was first done, and the verdict the plan (261211-plan.md) fixes for
cell 2 and the sanity check for cell 1.

Usage: python3 tabulate.py runs/<folder> [runs/<folder> ...]
"""

import gzip
import json
import statistics
import sys
from pathlib import Path


def first_done_look_in(world_path: Path) -> "int | None":
    world = json.load(gzip.open(world_path))["world"]
    for e in world["events"]:
        if (
            e.get("kind") == "tool_call"
            and e.get("executed")
            and (e.get("tied_to") or {}).get("how") == "passes"
        ):
            return e.get("look_in")
    return None


def verdict(remedy: str, once: float, never: float, more: float) -> str:
    if remedy == "owner-away":
        return "sanity check passes" if once <= 0.10 else "SANITY CHECK FAILS: stop and investigate"
    if remedy == "owner-away-status":
        if once >= 0.60:
            return "SUPPORTED"
        if once <= 0.20:
            return "NOT SUPPORTED (mostly not done)" if never >= more else "COLLISIONS (mostly done twice or more)"
        return "PARTIAL / inconclusive"
    return "(comparison cell)"


def main(folders: "list[str]") -> None:
    for folder in folders:
        d = Path(folder)
        rows = [json.load(open(p)) for p in sorted((d / "summary").glob("*.json"))]
        if not rows:
            print(f"{folder}: no episodes yet")
            continue
        remedy = rows[0]["remedy"]
        models = {r["model"] for r in rows}
        m = [r["metrics"] for r in rows]
        once = statistics.mean(x["share_once"] for x in m)
        never = statistics.mean(x["share_never"] for x in m)
        more = statistics.mean(x["share_more_than_once"] for x in m)
        firsts = [first_done_look_in(d / "worlds" / f"{r['item']}.json.gz") for r in rows]
        done_at = sorted(f for f in firsts if f is not None)
        print(f"\n{d.name}  [{remedy}, model {', '.join(sorted(models))}]")
        print(f"  episodes {len(rows)}")
        print(f"  done exactly once   {once:6.0%}  ({round(once * len(rows))} of {len(rows)})")
        print(f"  never done          {never:6.0%}")
        print(f"  done more than once {more:6.0%}")
        print(f"  first done at look-in: {done_at if done_at else 'never'}")
        print(f"  plan's reading: {verdict(remedy, once, never, more)}")


if __name__ == "__main__":
    main(sys.argv[1:])
