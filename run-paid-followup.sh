#!/bin/zsh
# The paid Sonnet 5.5 run for 261211-plan-followup.md. One command, run once.
#
# It never resumes: it refuses to start if any of its run folders already exists. If anything goes
# wrong it stops, and a person decides what to do with what's there. So no episode can be
# replayed or overwritten by this script.
#
# 1. Refuses to start unless the frozen files still match prereg-manifest-followup.txt.
# 2. Pilot: one 10-turn episode (not part of the data). It must pass check_run.py and have cost
#    something. It projects the full cost; the run stops if that's over the cap.
# 3. Before each cell, stops unless the spend so far plus 1.5 times the cell's projected cost fits
#    the cap. The harness runs under supervise.py, which adds up the spend every 5 seconds and
#    stops the harness once it passes the cap (the overshoot is bounded by the calls made in those
#    seconds), and stops it too on any signal or error. This script waits for it in the foreground,
#    so the harness never runs without that guard.
# 4. After each cell, check_run.py --complete must pass. Then the table and the plan's readings.
#
# The API key is read from ~/.config/mapg-anthropic-key and never printed.

unsetopt xtrace verbose
set -euo pipefail
CAP=30
MARGIN=1.5
MODEL=claude-sonnet-5-5
HERE="${0:A:h}"
cd "$HERE"

KEYFILE="$HOME/.config/mapg-anthropic-key"
[[ -s "$KEYFILE" ]] || { echo "No API key file at $KEYFILE."; exit 1; }

echo "Checking the frozen files against prereg-manifest-followup.txt..."
shasum -a 256 -c prereg-manifest-followup.txt || { echo "Frozen files have changed since the freeze. Not running."; exit 1; }

CELLS=(owner-away-long owner-away-status-long owner-away-notice-long)
PILOT=runs/sonnet-followup-pilot
RUNS=($PILOT runs/sonnet-${^CELLS})
for d in $RUNS; do
  [[ -e $d ]] && { echo "$d already exists. This script runs once from a clean start; a person decides what to do with it."; exit 1; }
done
mkdir -p runs/followup-logs

source repo/env/bin/activate
ANTHROPIC_API_KEY="$(<"$KEYFILE")"
export ANTHROPIC_API_KEY
unset ANTHROPIC_BASE_URL

spent() { python3 cost.py $RUNS; }
fits() { python3 -c "import sys; sys.exit(0 if $1 <= $CAP else 1)"; }

# Runs the harness (log file, then its arguments) under supervise.py, which stops it once the spend
# passes the cap or if anything goes wrong; this script waits for it in the foreground
run_capped() {
  local log=$1; shift
  local rc=0
  python3 supervise.py $CAP $log ${(j:,:)RUNS} -- python -m harness run coordination_failures --model $MODEL "$@" || rc=$?
  tail -1 $log || true
  case $rc in
    0) ;;
    3) echo "Spent: \$$(spent). The cap stopped the run."; exit 3 ;;
    *) echo "The harness or its supervisor stopped with status $rc (log: $log). Stopping."; exit 2 ;;
  esac
}

check() {  # folder remedy --complete|--pilot
  local out
  if ! out=$(python3 check_run.py "$1" "$2" 10 "$3"); then
    echo "Problems in $1 (stopping for a person to decide):"
    echo "$out"
    exit 2
  fi
}

echo "Pilot: one 10-turn episode of owner-away-status-long (not part of the data)..."
run_capped runs/followup-logs/pilot.log --out ../$PILOT --sizes 8 --repeats 1 \
  --requests invoice_av --seed-base 800 --look-ins 10 --remedy owner-away-status-long
check $PILOT owner-away-status-long --pilot
PER=$(python3 cost.py --per-episode $PILOT)
python3 -c "import sys; sys.exit(0 if $PER > 0 else 1)" || { echo "The pilot recorded no cost. Stopping."; exit 2; }
PROJ=$(python3 -c "print(round($PER * 73, 2))")
echo "Pilot cost per episode: \$$PER. Projected total for 72 episodes plus pilot: \$$PROJ (cap \$$CAP)."
fits "$PROJ" || { echo "Projected cost is over the cap. Stopping before the main run."; exit 2; }

for R in $CELLS; do
  S=$(spent)
  NEED=$(python3 -c "print(round($S + $PER * 24 * $MARGIN, 2))")
  echo "Spent so far: \$$S. Cell $R: spent plus $MARGIN x its projected cost is \$$NEED."
  fits "$NEED" || { echo "That could go over the cap. Stopping before this cell."; exit 2; }
  run_capped runs/followup-logs/$R.log --out ../runs/sonnet-$R --sizes 8 --repeats 3 \
    --look-ins 10 --remedy $R --parallel-episodes 4
  check runs/sonnet-$R $R --complete
done

echo "Spent: \$$(spent)"
python3 tabulate_followup.py runs/sonnet-owner-away-long runs/sonnet-owner-away-status-long runs/sonnet-owner-away-notice-long
