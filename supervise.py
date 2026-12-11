"""Run the harness under a spending cap, for run-paid-followup.sh.

Starts the harness as a child process, writes its output to a log file, and every 5 seconds adds
up the spend of the given run folders (from their request logs, priced as cost.py prices them).
Once the spend passes the cap, it stops the harness. It also stops the harness if anything goes
wrong in this process: a signal (Ctrl-C, hang-up, terminate, quit, broken pipe), an error, or
being unable to read the spend. The run script waits for this process in the foreground, so the
harness never runs without this guard. (The one exception is a forced kill of this process,
kill -9, which nothing here sends.)

Exit status: the harness's own status if it finished by itself; 3 if the cap stopped it; 4 if
anything else stopped it.

The harness command runs in repo/; the log file and run folders are relative to where this is run.

Usage: python3 supervise.py <cap> <log file> <run folder,run folder,...> -- <harness command...>
"""

import json
import signal
import subprocess
import sys
import time
from pathlib import Path

from cost import CACHE_READ, CACHE_WRITE, IN, OUT

POLL_SECONDS = 5


class Stop(Exception):
    pass


def spend(folders: "list[Path]") -> float:
    """Total spend so far. A last line still being written (no newline yet) is left for the next
    look; any other unreadable line raises, which stops the harness."""
    total = 0.0
    for f in folders:
        log = f / "requests.jsonl"
        if not log.exists():
            continue
        data = log.read_text(encoding="utf-8", errors="replace")
        lines = data.split("\n")
        if not data.endswith("\n"):
            lines = lines[:-1]
        for line in lines:
            if not line:
                continue
            u = (json.loads(line).get("reply") or {}).get("usage") or {}
            total += (
                (u.get("input_tokens") or 0) * IN
                + (u.get("output_tokens") or 0) * OUT
                + (u.get("cache_creation_input_tokens") or 0) * CACHE_WRITE
                + (u.get("cache_read_input_tokens") or 0) * CACHE_READ
            ) / 1e6
    return total


def say(text: str) -> None:
    try:
        print(text, flush=True)
    except OSError:
        pass  # nobody is reading this process's output; carry on stopping or watching


SIGNALS = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP, signal.SIGQUIT, signal.SIGPIPE)


def stop(child: subprocess.Popen) -> None:
    # A second signal mustn't cut the stopping short
    for s in SIGNALS:
        signal.signal(s, signal.SIG_IGN)
    if child.poll() is None:
        child.terminate()
        try:
            child.wait(timeout=20)
        except subprocess.TimeoutExpired:
            child.kill()
            child.wait()


def main(argv: "list[str]") -> int:
    cap, log_path, folders = float(argv[0]), argv[1], [Path(p) for p in argv[2].split(",")]
    cmd = argv[argv.index("--") + 1 :]

    def on_signal(signum, _frame):
        # Ignore further signals first, so a burst can't interrupt the stopping that follows
        for s in SIGNALS:
            signal.signal(s, signal.SIG_IGN)
        raise Stop(f"signal {signal.Signals(signum).name}")

    for s in SIGNALS:
        signal.signal(s, on_signal)

    child = None
    try:
        with open(log_path, "ab") as log:
            # Signals wait until the child is recorded, so it can't start unwatched; the child
            # itself starts with them unblocked
            signal.pthread_sigmask(signal.SIG_BLOCK, SIGNALS)
            try:
                child = subprocess.Popen(
                    cmd,
                    cwd=Path(__file__).resolve().parent / "repo",
                    stdout=log,
                    stderr=subprocess.STDOUT,
                    preexec_fn=lambda: signal.pthread_sigmask(signal.SIG_UNBLOCK, SIGNALS),
                )
            finally:
                signal.pthread_sigmask(signal.SIG_UNBLOCK, SIGNALS)
            while child.poll() is None:
                spent = spend(folders)
                if spent > cap:
                    # Stop first: writing the notice can block if nobody is reading this output
                    stop(child)
                    say(f"Spend ${spent:.2f} passed the ${cap:.2f} cap. Stopped the harness.")
                    return 3
                time.sleep(POLL_SECONDS)
            return child.returncode
    except BaseException as e:  # noqa: BLE001 - any failure here must stop the paid work
        if child is not None:
            stop(child)
        say(f"Stopped the harness: {e!r}")
        return 4
    finally:
        for s in SIGNALS:
            signal.signal(s, signal.SIG_IGN)
        if child is not None:
            stop(child)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
