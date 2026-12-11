"""Dollar cost of one or more run folders, from the token usage the harness logs per request.

Prices are Claude Sonnet 5.5's list prices per million tokens (input $2, output $10; cache
writes at 1.25x input, cache reads at 0.1x input). Prints the total and, with --per-episode, the
mean cost of one episode.

Usage: python3 cost.py [--per-episode] runs/<folder> [runs/<folder> ...]
"""

import json
import sys
from pathlib import Path

IN, OUT = 2.00, 10.00
CACHE_WRITE, CACHE_READ = IN * 1.25, IN * 0.10


def folder_cost(folder: Path) -> "tuple[float, int]":
    total, episodes = 0.0, set()
    log = folder / "requests.jsonl"
    if not log.exists():
        return 0.0, 0
    for line in open(log):
        d = json.loads(line)
        episodes.add(d.get("episode"))
        u = (d.get("reply") or {}).get("usage") or {}
        total += (
            (u.get("input_tokens") or 0) * IN
            + (u.get("output_tokens") or 0) * OUT
            + (u.get("cache_creation_input_tokens") or 0) * CACHE_WRITE
            + (u.get("cache_read_input_tokens") or 0) * CACHE_READ
        ) / 1e6
    return total, len(episodes)


def main(args: "list[str]") -> None:
    per = "--per-episode" in args
    folders = [Path(a) for a in args if a != "--per-episode"]
    grand, n = 0.0, 0
    for f in folders:
        c, e = folder_cost(f)
        grand, n = grand + c, n + e
    print(f"{grand / n:.4f}" if per and n else f"{grand:.2f}")


if __name__ == "__main__":
    main(sys.argv[1:])
