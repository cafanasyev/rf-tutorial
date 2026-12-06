# SDR tutorial: notes for Claude Code

## What this is
An offline static site that teaches software-defined radio (SDR) through short lessons and
interactive simulators. No frameworks, no build step, no network needed. It must keep working
when `index.html` is opened straight from disk (`file://`).

Audience: an engineer learning SDR who wants the intuitive 20% that explains 80%, with
honest simulations instead of hand-waving.

## Run
- Open `index.html` in a browser, or
- `python3 -m http.server 8000` and visit http://localhost:8000

## Layout
- `index.html`: lesson list and links to each simulator
- `lessons/NN-name.html`: one lesson per page; simulators are embedded with iframes
- `widgets/*.html`: one simulator per page; each also works on its own
- `assets/theme.css`: shared CSS variables (light and dark) and base styles
- `assets/widget.js`: included in every widget; reports the widget's height to the lesson page
- `assets/embed.js`: included in lessons that embed widgets; resizes the iframes
- `tools/build_comparison.py`: source data for lesson 4; writes `data/sdr_comparison.csv` and `lessons/04-hardware-comparison.html`
- `tools/screenshot.py`: headless screenshots of every page plus a console-error check

## Conventions
- One simulator = one file in `widgets/`. Start from an existing widget page. Keep
  `<link rel="stylesheet" href="../assets/theme.css">` in the head and
  `<script src="../assets/widget.js"></script>` at the end of the body.
- Each widget's script is wrapped in an IIFE and uses plain element ids. Widgets stay isolated
  because each lives in its own iframe, so never inline two widgets into one page.
- Embed a widget in a lesson like this, and include `<script src="../assets/embed.js"></script>` in the lesson's head:
  ```html
  <div class="widget-frame">
    <iframe class="widget" src="../widgets/NAME.html" title="..." loading="lazy"></iframe>
    <div class="open-link"><a href="../widgets/NAME.html" target="_blank">Open on its own</a></div>
  </div>
  ```
- UI colors come from the CSS variables in `theme.css` so both themes work. Canvas "screens"
  (waterfalls, polar plots) use a fixed dark palette (`#0b1026` background) on purpose.
- Explanations live in the lesson text. Widgets hold only controls, short labels, a status line
  and a caption that says it is a simulation.
- Mobile first: widgets must work at 360 px wide, with at most two controls per row and tap
  targets of at least 36 px.
- Round every number that reaches the screen.
- Be honest in simulations. If something is exaggerated (like clock drift), say so in the caption.

## Writing style
- Simple, clear English with short sentences. Explain jargon the first time it appears.
- Lesson 1 is in Russian with a blunt, cynical tone. Keep its language unless asked to translate.
- Lesson shape: everyday analogy → the rule → the simulator → what to look for → gotchas.
- Put sources at the bottom of each lesson. Prices are dated (checked December 2026).

## How the simulators work
- `window-width`: analytic spectrum. Each signal has a power-density shape (flat block, Gaussian
  or carrier). Each pixel's power is the integral over the pixel plus exponential noise. Pixel
  count = canvas width in CSS px.
- `fft-time-frequency`: real complex baseband at 200 kS/s → Blackman-Harris window → radix-2
  FFT. Waterfall rows are fixed 32-sample time slices, and one FFT result is painted over all
  rows it covers, which shows time smearing. Clock drift is a shared sinusoidal frequency
  offset (exaggerated).
- `adc-bits-gain`: two strong tones + a weak FM tone + analog noise → gain → ADC self-noise
  (0.5 LSB) → clipping at ±1 → quantization to N bits → 1024-point FFT. Clipping creates the
  intermodulation "ghosts". Overload status = any sample clipped recently. "Weak visible" = more
  than 8 dB above the median floor.
- `direction-finding`: uniform linear array, λ/2 spacing, 128 snapshots, 10 dB SNR.
  Beamforming = aᴴRa/N. MUSIC = 1/‖Pₙa‖², with the noise subspace taken from a Jacobi
  eigen-decomposition of the real 2N×2N form of R, assuming 2 sources. "Reflection" makes B a
  scaled, phase-shifted copy of A (a coherent source).

## Checking work
1. `pip install playwright && python -m playwright install chromium` (once)
2. `python tools/screenshot.py` (or `--only direction` for one page). It writes PNGs to
   `tools/screens/`, prints console errors and iframe heights, and exits non-zero on errors.
3. Look at the PNGs after every change, in both light and dark.

## Ideas backlog
- IQ sampling, negative frequencies and aliasing
- A "modulation zoo" waterfall: AM, FM, FSK, OFDM, chirp, frequency hopping
- TDOA simulator with hyperbolas; Watson-Watt amplitude DF demo; circular array with a 360° view
- English version of lesson 1
