# Validation of the LCCbF laboratories

This folder reproduces the quantitative validation reported in Section 6.2 of the paper
(Appendix A, Tables A1–A10). Each laboratory's own simulation code is run **unchanged**,
straight from the HTML files in `../labs/`, and its output is compared with an independent
reference: an analytical result or a high-accuracy numerical solution of the same
continuous-time model.

## Requirements

- Node.js 18 or later (no packages needed)
- Python 3.10 or later with NumPy and SciPy: `pip install -r requirements.txt`

## Running

```bash
cd validation
bash run_all.sh                 # labs taken from ../labs
LABS=/path/to/labs bash run_all.sh
```

The full run takes about two minutes. Results are written to `results/`, which is not
under version control. The results obtained for release v1.2 are in `expected/` for comparison.

## Contents

| Path | Purpose |
|---|---|
| `js/harness.js` | Runs a lab's inline scripts in Node.js with a minimal stand-in for the browser page, then runs a test script in the same scope |
| `js/t_*.js` | Test configurations for each lab (parameters, presets, controller settings) |
| `py/ref_step.py` | Step Response Lab vs closed-form response, root finding and adaptive quadrature |
| `py/ref_dc.py` | DC-motor lab: poles, stability status and step response vs exact results |
| `py/ref_ant.py` | Antenna lab: tracking errors vs error constants and a DOP853 solution (tolerance 1e-12) |
| `py/ref_pid.py` | PID Control Lab vs an RK4 reference with a 50× smaller step |
| `py/ref_pidx.py` | General PID Explorer vs an independent state-space controller conditioned as in Hanus et al. (1987), integrated with RK4 and a step at least 10× smaller |
| `py/ref_ff.py` | Feedforward lab vs an RK4 reference with a 25× smaller step |
| `py/extra*.py` | Challenging conditions (windup, noise, instability, delay rounding) and step-size sensitivity |
| `py/build_tables.py` | Collects the comparisons into `results/tables.json` |
| `expected/` | Reference output of this run for release v1.2 |

| Paper table | Output |
|---|---|
| A1 Implementation details | read from the laboratories' code (no script) |
| A2 Summary per laboratory | all `*_cmp.json` files |
| A3 Challenging conditions | `extra_pid.json`, `dc2_cmp.json`, `pidx_cmp.json`, `pidx2_cmp.json` |
| A4 Step-size sensitivity | `extra_pid.json`, `pidx2_cmp.json` |
| A5 Step Response Lab | `step_cmp.json` |
| A6 DC-motor lab | `dc_cmp.json` |
| A7 Antenna lab | `ant_cmp.json` |
| A8 PID Control Lab | `pid_cmp.json` |
| A9 General PID Explorer | `pidx_cmp.json` |
| A10 Feedforward Control Lab | `ff_cmp.json` |

## Test cases and conventions

- All states start at zero, as in the labs. Measurement noise is off unless stated.
- Where a lab reports performance indices, the lab's own index definitions are applied to the
  reference trajectory, so differences reflect only the numerical implementation.
- Noise tests feed the reference the same noise samples that the lab generates.
- The step-size tests (Table A4) run temporary copies of the PID Control Lab and the Feedforward
  lab in which only the time-step constant is changed (`results/patched/`). The PID Explorer's
  step is changed through its own option `nbase` (minimum number of steps).
- The scripts read the labs' code by position (function and variable names). If a lab is
  restructured, the corresponding test script may need updating.

## Licence

Released under the Creative Commons Attribution 4.0 International licence (CC BY 4.0), as is
the rest of the repository. See `../LICENSE`.
