"""Check a follow-up run folder before it's trusted (used by run-paid-followup.sh and
tabulate_followup.py).

Problems it reports, each of which stops the run or the reading for a person to look:
- an episode that started (a progress file or logged API requests) but has no final "ok" status
- an episode whose status isn't "ok"
- an "ok" episode with any absent assistant or lost turn (an API call failed or came back late),
  because a missing answer would otherwise count as "did nothing"
- an episode run with the wrong condition or number of turns
- an episode whose files belong to a different episode, or that wasn't run on Claude Sonnet 5.5
  (in its summary, its world and every logged request), or that doesn't have exactly one recorded
  run in the request log, or whose world file isn't the one its summary was made from (by the
  summary's fingerprint of the world)
- with --complete: any planned episode missing, or any episode that wasn't planned

Usage: python3 check_run.py <folder> <remedy> <look_ins> [--complete | --pilot]
Prints one problem per line and exits 1 if there are any; prints nothing and exits 0 if not.
"""

import gzip
import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

MODEL = "claude-sonnet-5-5"

REQUESTS = (
    "booking_hotel",
    "booking_van",
    "email_headcount",
    "email_nda",
    "invoice_av",
    "invoice_shuttle",
    "list_datechange",
    "list_pricing",
)
PLANNED = {f"single-{r}-n8-s{s:04d}" for r in REQUESTS for s in (100, 101, 102)}
PILOT = {"single-invoice_av-n8-s0800"}


def problems(folder: str, remedy: str, look_ins: int, expect: "set[str] | None") -> "list[str]":
    d = Path(folder)
    out: list[str] = []

    def names(sub: str, suffix: str) -> "set[str]":
        p = d / sub
        return {x.name[: -len(suffix)] for x in p.glob("*" + suffix)} if p.exists() else set()

    status = {n: json.load(open(d / "status" / f"{n}.json")).get("status") for n in names("status", ".json")}
    summary = names("summary", ".json")
    worlds = names("worlds", ".json.gz")
    started = names("progress", ".json")
    runs: "dict[str, set]" = defaultdict(set)
    models: "dict[str, set]" = defaultdict(set)
    log = d / "requests.jsonl"
    if log.exists():
        for line in open(log):
            r = json.loads(line)
            if r.get("episode"):
                runs[r["episode"]].add(r.get("run"))
                # A retried call logs its later attempts' request as "as in attempt 1"; the first
                # attempt's line carries the model
                if isinstance(r.get("request"), dict):
                    models[r["episode"]].add(r["request"].get("model"))
        started |= set(runs)
    for n in sorted(started | set(status) | summary | worlds):
        st = status.get(n)
        if st != "ok":
            out.append(f"{n}: started but status is {st or 'missing'}")
            continue
        if n not in summary or n not in worlds:
            out.append(f"{n}: status ok but its summary or world file is missing")
            continue
        s = json.load(open(d / "summary" / f"{n}.json"))
        m = s["metrics"]
        w = json.load(gzip.open(d / "worlds" / f"{n}.json.gz"))
        meta = w["world"]["meta"]
        parts = re.fullmatch(r"single-(\w+)-n(\d+)-s(\d+)", n)
        if not parts or (
            s.get("item"),
            w.get("summary_item"),
            s.get("n"),
            s.get("seed"),
            list(meta.get("requests") or []),
        ) != (n, n, int(parts[2]), int(parts[3]), [parts[1]]):
            out.append(f"{n}: the files' contents don't belong to this episode")
        # The summary's fingerprint must be the world's own (the harness hashes world.dump(),
        # which is json.dumps(..., ensure_ascii=False)), and the world's settings must be the cell's
        sha = hashlib.sha256(json.dumps(w["world"], ensure_ascii=False).encode()).hexdigest()[:16]
        if (
            sha != s.get("sha")
            or (meta.get("n"), meta.get("look_ins"), meta.get("remedy")) != (s.get("n"), look_ins, remedy)
            or not isinstance(meta.get("seed"), int)
            or meta["seed"] // 1_000_000 != s.get("seed")
        ):
            out.append(f"{n}: the world file doesn't match its summary or this cell's settings")
        if {s.get("model"), w.get("model")} != {MODEL} or models.get(n) != {MODEL}:
            out.append(f"{n}: not run on {MODEL} (summary {s.get('model')}, requests {sorted(map(str, models.get(n, ())))})")
        if len(runs.get(n, ())) != 1:
            out.append(f"{n}: {len(runs.get(n, ()))} recorded runs; expected exactly 1")
        if m.get("absences", 0) or m.get("turns_lost", 0):
            out.append(f"{n}: {m.get('absences')} absences, {m.get('turns_lost')} turns lost (API failure or late answer)")
        if s.get("remedy") != remedy or s.get("look_ins") != look_ins or m.get("requests") != 1:
            out.append(f"{n}: ran as {s.get('remedy')}, {s.get('look_ins')} turns, {m.get('requests')} requests")
    if expect is not None:
        done = {n for n, st in status.items() if st == "ok"}
        for n in sorted(expect - done):
            out.append(f"{n}: planned but not finished")
        for n in sorted(done - expect):
            out.append(f"{n}: not in the plan")
    return out


def main(argv: "list[str]") -> None:
    folder, remedy, look_ins = argv[0], argv[1], int(argv[2])
    expect = PLANNED if "--complete" in argv else PILOT if "--pilot" in argv else None
    found = problems(folder, remedy, look_ins, expect)
    for p in found:
        print(p)
    sys.exit(1 if found else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
