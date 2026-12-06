# SDR, explained with simulators

Short lessons on software-defined radio with interactive simulators that run offline in your
browser. They cover what the main SDR specs really do, how to read a waterfall, and how direction
finders separate signals. There's also a hardware comparison of 26 SDRs and spectrum analyzers.

## Open it
- Double-click `index.html`. It works offline, straight from disk.
- Or serve it: `python3 -m http.server 8000`, then open http://localhost:8000

## Keep building with Claude Code
```bash
cd sdr-tutorial
git init && git add -A && git commit -m "Initial import"
claude
```
`CLAUDE.md` tells Claude Code how the project is built and what the conventions are. Things to ask for:
- "Add a lesson on IQ sampling and aliasing, with a simulator."
- "Translate lesson 1 to English and keep the tone."
- "Add a TDOA simulator: three receivers, hyperbolas and a moving transmitter."
- "Switch the direction-finding simulator to a circular array with a 360° view."

## What's inside
```
index.html                     lesson list
lessons/
  01-sdr-basics.html           SDR specs, the intuitive way (Russian) + 3 simulators
  02-8bit-adc-filters.html     what filters and antennas can fix with an 8-bit ADC
  03-direction-finding.html    separating same-frequency signals by direction + simulator
  04-hardware-comparison.html  sortable table of 26 devices (generated)
widgets/                       one simulator per page, each also opens on its own
  window-width.html
  fft-time-frequency.html
  adc-bits-gain.html
  direction-finding.html
assets/                        shared theme (light/dark) and iframe auto-height scripts
data/sdr_comparison.csv        the comparison table as CSV
tools/build_comparison.py      edit the device data here, then rerun to rebuild lesson 4
tools/screenshot.py            screenshots every page and reports console errors
```

## Updating the hardware table
Edit `ROWS` in `tools/build_comparison.py`, then run `python3 tools/build_comparison.py`.
Prices were checked on 2 December 2026 and will drift.

## Checking pages
```bash
pip install playwright && python -m playwright install chromium
python tools/screenshot.py
```

The simulators are simplified models built for intuition, not measurement tools.
