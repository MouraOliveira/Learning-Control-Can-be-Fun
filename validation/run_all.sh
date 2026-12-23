#!/usr/bin/env bash
# Reproduces the validation of the LCCbF laboratories.
# Usage:  bash run_all.sh            (labs taken from ../labs)
#         LABS=/path/to/labs bash run_all.sh
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
LABS="$(cd "${LABS:-$ROOT/../labs}" && pwd)"
OUT="$ROOT/results"; mkdir -p "$OUT/patched"; cd "$OUT"
H="node $ROOT/js/harness.js"; PY="python3 $ROOT/py"
echo "Labs: $LABS"

echo "[1/6] Step Response Lab";        $H "$LABS/step-response-lab.html"  "$ROOT/js/t_step.js" > step.json; $PY/ref_step.py > /dev/null
echo "[2/6] DC-motor stability lab";   $H "$LABS/stability-dc-motor.html" "$ROOT/js/t_dc.js"   > dc.json
                                        $H "$LABS/stability-dc-motor.html" "$ROOT/js/t_dc2.js"  > dc2.json; $PY/ref_dc.py
echo "[3/6] Antenna lab";              $H "$LABS/antenna-system-type.html" "$ROOT/js/t_ant.js" > ant.json; $PY/ref_ant.py > /dev/null
echo "[4/6] PID Control Lab";          $H "$LABS/pid-control-lab.html"    "$ROOT/js/t_pid.js"  > pid.json; $PY/ref_pid.py > /dev/null
echo "[5/6] PID Explorer";             $H "$LABS/pid-explorer.html"    "$ROOT/js/t_pidx.js" > pidx.json; $PY/ref_pidx.py pidx.json pidx_cmp.json > /dev/null
echo "[6/6] Feedforward lab";          $H "$LABS/feedforward-control.html" "$ROOT/js/t_ff.js"  > ff.json; $PY/ref_ff.py > /dev/null

echo "Challenging conditions and step-size tests"
for dt in 0.0025 0.00125; do sed "s/DT=0.005,/DT=$dt,/" "$LABS/pid-control-lab.html" > "patched/pid_$dt.html"; done
for dt in .025 .0125;     do sed "s/const dt=\.05,/const dt=$dt,/" "$LABS/feedforward-control.html" > "patched/ff_$dt.html"; done
$H "$LABS/pid-control-lab.html" "$ROOT/js/t_pid2.js" > pid2_0.005.json
for dt in 0.0025 0.00125; do $H "patched/pid_$dt.html" "$ROOT/js/t_pid2.js" > "pid2_$dt.json"; done
$H "$LABS/feedforward-control.html" "$ROOT/js/t_ff2.js" > ff2_.05.json
for dt in .025 .0125; do $H "patched/ff_$dt.html" "$ROOT/js/t_ff2.js" > "ff2_$dt.json"; done
$H "$LABS/pid-explorer.html" "$ROOT/js/t_pidx2.js" > pidx2.json; $PY/ref_pidx.py pidx2.json pidx2_cmp.json > /dev/null
$PY/extra.py > /dev/null; $PY/extra2.py > /dev/null; $PY/extra3.py > /dev/null

$PY/build_tables.py > /dev/null
echo "Done. Results for Appendix A: results/tables.json (Tables A2, A5-A10) and results/extra_pid.json and results/pidx2_cmp.json (Tables A3, A4)."
