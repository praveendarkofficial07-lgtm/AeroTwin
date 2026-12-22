#!/usr/bin/env bash
# Clean clone dry run: clone the repository into a temporary folder, build a fresh Python
# environment, and run the tests, training, comparison, audit, prediction export and the
# dashboard build from scratch. Writes the result to docs/dry_run.md.
#
# Run from the project folder (aerotwin/):  bash dry_run.sh [branch]
# Everything must be committed and pushed first, because it clones from GitHub.

BRANCH="${1:-Praveen}"
REPO="${REPO:-https://github.com/praveendarkofficial07-lgtm/AeroTwin.git}"
HERE="$(pwd)"
WORK="$(mktemp -d /tmp/aerotwin_dry.XXXXXX)"
CLONE="$WORK/AeroTwin"
PROJ="$CLONE/aerotwin"
VENV="$WORK/venv"
PY="$VENV/bin/python"
export DDE_BACKEND=pytorch

NAMES=()
RESULTS=()
TIMES=()
LOGS=()

cat > "$WORK/check_predictions.py" << 'PYEOF'
import json
import sys

d = json.load(open(sys.argv[1] + "/dashboard/public/predictions.json"))
assert len(d["times"]) == 11, "expected 11 times"
assert d["vertex_count"] == 4080, "expected 4080 vertices"
assert all(len(row) == 4080 for row in d["values"]), "every row needs 4080 values"
print("predictions.json ok: 11 times x 4080 vertices")
PYEOF

step() {
  local name="$1"
  shift
  local log="$WORK/step$((${#NAMES[@]} + 1)).log"
  local start=$SECONDS
  echo ">>> $name"
  if bash -c "$*" > "$log" 2>&1; then result="PASS"; else result="FAIL"; fi
  local took=$((SECONDS - start))
  NAMES+=("$name")
  RESULTS+=("$result")
  TIMES+=("$took")
  LOGS+=("$log")
  echo "    $result (${took}s)"
  if [ "$result" = "FAIL" ]; then
    echo "    last lines of the output:"
    tail -n 12 "$log" | sed 's/^/    | /'
  fi
}

echo "working in $WORK"
step "Clone branch $BRANCH" "git clone --quiet --depth 1 --branch '$BRANCH' '$REPO' '$CLONE'"
step "Create a fresh Python environment" "python3.12 -m venv '$VENV' || python3 -m venv '$VENV'"
step "Install requirements.txt" "cd '$PROJ' && '$PY' -m pip install -q --upgrade pip && '$PY' -m pip install -q -r requirements.txt"
step "Run the test suite" "cd '$PROJ' && '$PY' -m pytest -q"
step "Train the PINN (seed 0)" "cd '$PROJ' && '$PY' -m physics.train_pinn --curve ''"
step "Compare with the finite difference solver" "cd '$PROJ' && '$PY' -m physics.compare"
step "Physics audit (also trains the box model)" "cd '$PROJ' && '$PY' -m physics.audit"
step "Export predictions" "cd '$PROJ' && '$PY' export_predictions.py"
step "Check predictions.json" "'$PY' '$WORK/check_predictions.py' '$PROJ'"
step "Sensor loader and hot wall reference" "cd '$PROJ' && '$PY' -m data.sensors && '$PY' -m data.generate_hotwall"
step "Dashboard install and build" "cd '$PROJ/dashboard' && npm ci --silent && npm run build"

COMMIT="$(git -C "$CLONE" rev-parse --short HEAD 2>/dev/null)"
PYV="$("$PY" --version 2>&1)"
TORCHV="$("$PY" -c 'import torch; print(torch.__version__)' 2>/dev/null)"
NODEV="$(node -v 2>/dev/null)"
FAILS=0
{
  echo "# Clean clone dry run"
  echo
  echo "Run on $(date '+%Y-%m-%d %H:%M') with \`bash dry_run.sh $BRANCH\`."
  echo "It clones branch \`$BRANCH\` (commit \`$COMMIT\`) into a temporary folder, builds a fresh Python environment from"
  echo "\`requirements.txt\` and runs every step below from scratch. Python: ${PYV}; PyTorch: ${TORCHV:-not installed}; Node: ${NODEV:-not found}."
  echo
  echo "| Step | Result | Seconds |"
  echo "|---|---|---|"
  for i in "${!NAMES[@]}"; do
    echo "| ${NAMES[$i]} | ${RESULTS[$i]} | ${TIMES[$i]} |"
    if [ "${RESULTS[$i]}" = "FAIL" ]; then FAILS=$((FAILS + 1)); fi
  done
  echo
  if [ "$FAILS" -eq 0 ]; then
    echo "Every step passed from a clean clone."
  else
    echo "$FAILS step(s) failed. The end of each failing step's output:"
    for i in "${!NAMES[@]}"; do
      if [ "${RESULTS[$i]}" = "FAIL" ]; then
        echo
        echo "### ${NAMES[$i]}"
        echo
        echo '```'
        tail -n 8 "${LOGS[$i]}"
        echo '```'
      fi
    done
  fi
} > "$HERE/docs/dry_run.md"

echo
cat "$HERE/docs/dry_run.md"
echo
echo "logs for every step are in $WORK"
[ "$FAILS" -eq 0 ]
