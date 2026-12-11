#!/bin/zsh
# The paid Sonnet 5.5 run for 261211-plan.md. One command; safe to re-run (finished episodes are
# skipped by the harness).
#
# 1. Refuses to start unless the frozen files still match prereg-manifest.txt.
# 2. Pilot: one episode (not part of the data), then projects the full cost; stops if over the cap.
# 3. Runs the three cells, 24 episodes each, checking the running cost after each cell.
# 4. Prints the table.
#
# The API key is read from ~/.config/mapg-anthropic-key and never printed.

set -euo pipefail
CAP=40
MODEL=claude-sonnet-5-5
HERE="${0:A:h}"
cd "$HERE"

KEYFILE="$HOME/.config/mapg-anthropic-key"
[[ -s "$KEYFILE" ]] || { echo "No API key file at $KEYFILE. Save it first (see the handover note)."; exit 1; }

echo "Checking the frozen files against prereg-manifest.txt..."
shasum -a 256 -c prereg-manifest.txt || { echo "Frozen files have changed since the freeze. Not running."; exit 1; }

source repo/env/bin/activate
export ANTHROPIC_API_KEY="$(cat "$KEYFILE")"
unset ANTHROPIC_BASE_URL
cd repo

over_cap() { python3 -c "import sys; sys.exit(0 if float('$1') > $CAP else 1)"; }

if [[ ! -d ../runs/sonnet-pilot/summary ]] || [[ -z "$(ls ../runs/sonnet-pilot/summary 2>/dev/null)" ]]; then
  echo "Pilot: one episode of owner-away-status (not part of the data)..."
  python -m harness run coordination_failures --model $MODEL --out ../runs/sonnet-pilot \
    --sizes 8 --repeats 1 --requests invoice_av --seed-base 800 --remedy owner-away-status | tail -1
fi
PER=$(python3 ../cost.py --per-episode ../runs/sonnet-pilot)
PROJ=$(python3 -c "print(round($PER * 72 + $PER, 2))")
echo "Pilot cost per episode: \$$PER. Projected total for 72 episodes plus pilot: \$$PROJ (cap \$$CAP)."
if over_cap "$PROJ"; then echo "Projected cost is over the cap. Stopping before the main run."; exit 2; fi

for R in owner-away owner-away-status owner-away-fallback; do
  echo "Cell $R: 24 episodes..."
  python -m harness run coordination_failures --model $MODEL --out ../runs/sonnet-$R \
    --sizes 8 --repeats 3 --remedy $R --parallel-episodes 4 | tail -1
  SPENT=$(python3 ../cost.py ../runs/sonnet-pilot ../runs/sonnet-owner-away ../runs/sonnet-owner-away-status ../runs/sonnet-owner-away-fallback 2>/dev/null)
  echo "Spent so far: \$$SPENT"
  if over_cap "$SPENT"; then echo "Spent is over the cap. Stopping."; exit 2; fi
done

cd ..
python3 tabulate.py runs/sonnet-owner-away runs/sonnet-owner-away-status runs/sonnet-owner-away-fallback
echo "Total spent: \$$(python3 cost.py runs/sonnet-pilot runs/sonnet-owner-away runs/sonnet-owner-away-status runs/sonnet-owner-away-fallback)"
