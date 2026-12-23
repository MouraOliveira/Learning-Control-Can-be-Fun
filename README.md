# Learning Control Can be Fun

A static website of interactive virtual laboratories for feedback control systems.
No build step, no server, no dependencies: open `index.html` or upload the folder to any web host.

Live site: https://mouraoliveira.github.io/Learning-Control-Can-be-Fun/

## Running the laboratories

The laboratories run in any modern web browser (Chrome, Firefox, Edge or Safari) on a desktop,
laptop or tablet. No installation, server, plug-in or commercial software is needed. Use them
online, or download the repository and open `index.html` or any file in `labs/`.

## Laboratories and models

The six laboratories below are described in the accompanying paper (Algorithms, MDPI, under
review), which gives their models, the prompts used to generate them, and their numerical
validation (Appendix A). The laboratories were generated with Anthropic's Claude from
natural-language specifications; no code was edited manually.

| Laboratory | File | Model |
|---|---|---|
| Step Response Lab | `labs/step-response-lab.html` | Canonical second-order system, Eq. (1) |
| Stability of a DC-Motor Position Loop | `labs/stability-dc-motor.html` | K / (s(s + 1)(s + 2)), Eq. (2) |
| Antenna Tracking and System Type | `labs/antenna-system-type.html` | 1 / (s² + 2s + k) with P or PI control, Eq. (3) |
| PID Control Lab | `labs/pid-control-lab.html` | First-order lag, second-order and lag-plus-dead-time processes, Eqs. (4)–(6) |
| General PID Explorer | `labs/pid-explorer.html` | User-defined process; PID with controller and reference filters, implemented with the conditioning technique, Eqs. (7)–(11) |
| Feedforward Control Lab | `labs/feedforward-control.html` | First-order-plus-time-delay process and disturbance models, static and dynamic feedforward, Eqs. (12)–(14) |

The other files in `labs/` were added after the paper and are not covered by it.

## Validation

The `validation/` folder contains the scripts that reproduce the numerical validation reported
in Appendix A of the paper. Each laboratory's own code is run unchanged and compared with
analytical results or high-accuracy reference simulations. Requirements: Node.js 18 or later
and Python 3.10 or later with NumPy and SciPy. Run `bash validation/run_all.sh`. See
`validation/README.md` for details.

## Structure

```
index.html          homepage (cards, search, level filter)
assets/
  labs.js           LAB REGISTRY: the only file you edit to add a lab
  app.js            homepage logic
  site.css          homepage styles
  lab-nav.js        floating Home / Prev / Next button used inside every lab
labs/               one self-contained HTML file per laboratory
validation/         scripts reproducing the numerical validation in the paper
```

## Adding a new laboratory

1. Save the lab as a single HTML file in `labs/` (for example `labs/bode-plot.html`).
2. Add two lines just before `</body>` in that file:
   ```html
   <script src="../assets/labs.js"></script>
   <script src="../assets/lab-nav.js"></script>
   ```
3. Add one entry to `window.LABS` in `assets/labs.js` (title, file, level, summary,
   three objectives, tags, and a `preview` style). The card, the filters, the search and
   the Prev/Next navigation update automatically.

## Publishing

Upload the whole folder, keeping its structure, to GitHub Pages, Netlify, Cloudflare Pages or
any university web server. Keep `index.html` at the root of the site.

## Version

Release v1.2 corresponds to the version described in the paper.

## Licence

This work is licensed under the Creative Commons Attribution 4.0 International licence
(CC BY 4.0). See `LICENSE`.

## Notes

- Two labs (Step Response Lab, Antenna Tracking) request Google Fonts. Offline they fall back to
  system fonts and work normally.
- Labs follow the visitor's light or dark system setting, as does the homepage.
