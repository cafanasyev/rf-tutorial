"""Open every page in headless Chromium, save screenshots and report console errors.

Setup once:   pip install playwright && python -m playwright install chromium
Run:          python tools/screenshot.py            (opens pages from file://)
              python tools/screenshot.py --serve    (serves the folder over http instead)
              python tools/screenshot.py --only direction   (pages whose path contains "direction")
Output:       tools/screens/<page>-<light|dark>.png
Exit code 1 if any page logs an error. Set CHROME_PATH to use an installed Chrome instead.
"""
import argparse
import functools
import http.server
import os
import pathlib
import sys
import threading

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent / "site"
OUT = ROOT.parent / "tools" / "screens"
PAGES = [
    "index.html",
    "lessons/01-radio-and-sdr.html",
    "lessons/02-fft.html",
    "lessons/03-sdr-specs.html",
    "widgets/modulation-am.html",
    "widgets/modulation-fm.html",
    "widgets/sdr-board.html",
    "widgets/sdr-chain.html",
    "widgets/heterodyne.html",
    "widgets/mixer-steps.html",
    "widgets/iq-mixers.html",
    "widgets/sample-sum.html",
    "widgets/window-width.html",
    "widgets/raw-stream.html",
    "widgets/block-waterfall.html",
    "widgets/tuning-dial.html",
    "widgets/fft-block.html",
    "widgets/fft-time-frequency.html",
    "widgets/adc-bits-gain.html",
    "uk/index.html",
    "uk/lessons/01-radio-and-sdr.html",
    "uk/lessons/02-fft.html",
    "uk/lessons/03-sdr-specs.html",
    "uk/widgets/modulation-am.html",
    "uk/widgets/modulation-fm.html",
    "uk/widgets/sdr-board.html",
    "uk/widgets/sdr-chain.html",
    "uk/widgets/heterodyne.html",
    "uk/widgets/mixer-steps.html",
    "uk/widgets/iq-mixers.html",
    "uk/widgets/sample-sum.html",
    "uk/widgets/window-width.html",
    "uk/widgets/raw-stream.html",
    "uk/widgets/block-waterfall.html",
    "uk/widgets/tuning-dial.html",
    "uk/widgets/fft-block.html",
    "uk/widgets/fft-time-frequency.html",
    "uk/widgets/adc-bits-gain.html",
]


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{httpd.server_address[1]}/"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--serve", action="store_true", help="serve over http instead of file://")
    ap.add_argument("--only", default="", help="only pages whose path contains this text")
    ap.add_argument("--width", type=int, default=400, help="viewport width (default: phone-sized 400)")
    args = ap.parse_args()

    base = serve() if args.serve else ROOT.as_uri() + "/"
    OUT.mkdir(parents=True, exist_ok=True)
    failures = 0
    with sync_playwright() as pw:
        launch = {"args": ["--no-sandbox"]}
        if os.environ.get("CHROME_PATH"):
            launch["executable_path"] = os.environ["CHROME_PATH"]
        browser = pw.chromium.launch(**launch)
        for mode in ("light", "dark"):
            ctx = browser.new_context(viewport={"width": args.width, "height": 900},
                                      device_scale_factor=2, color_scheme=mode)
            for rel in PAGES:
                if args.only and args.only not in rel:
                    continue
                page = ctx.new_page()
                errors = []
                page.on("console", lambda m, e=errors: e.append(m.text) if m.type == "error" else None)
                page.on("pageerror", lambda exc, e=errors: e.append(str(exc)))
                page.goto(base + rel)
                # Scroll through the page so lazy iframes load, then let animations run.
                height = page.evaluate("document.documentElement.scrollHeight")
                for y in range(0, height + 900, 600):
                    page.evaluate(f"window.scrollTo(0, {y})")
                    page.wait_for_timeout(150)
                page.wait_for_timeout(2500)
                frames = page.evaluate(
                    "Array.from(document.querySelectorAll('iframe.widget')).map(f => f.getBoundingClientRect().height)")
                page.evaluate("window.scrollTo(0, 0)")
                name = rel.replace("/", "_").replace(".html", "")
                page.screenshot(path=str(OUT / f"{name}-{mode}.png"), full_page=True)
                status = "OK " if not errors else "ERR"
                print(f"{status} {mode:5} {rel}" + (f"  iframe heights: {[round(h) for h in frames]}" if frames else ""))
                for e in errors:
                    print("     ", e)
                failures += bool(errors)
                page.close()
            ctx.close()
        browser.close()
    print(f"\nScreenshots in {OUT}")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
