"""Draw the figure for the I/Q section: content/en/figures/i-zero.html and content/uk/figures/i-zero.html.

It shows the problem a single mixer has: its output passes through zero even while a strong
station is there, and then looks the same as no station at all.

Run:  python3 -I tools/make_iq_figure.py   then   python3 -I tools/build.py
"""
import math
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
T = {
    "en": dict(
        top="station on 100.5 MHz: output of mixer I", bottom="no station: output of mixer I", us="µs",
        aria="The output of one mixer over 2 microseconds. With a station on 100.5 MHz it goes +2.8, 0, −2.8, 0, +2.8. With no station it stays at 0. At 0.5 and 1.5 microseconds both read 0.",
        cap="The output of mixer I alone, with the heterodyne on 100.0 MHz. With a station on 100.5 MHz it goes +2.8, 0, −2.8, 0, +2.8 every 2 µs. With no station it stays at 0. At 0.5 µs and 1.5 µs (shaded) both read 0. The station has not gone weaker: it is just a quarter swing ahead of or behind the heterodyne. One number cannot tell these cases apart.",
    ),
    "uk": dict(
        top="станція на 100.5 МГц: вихід змішувача I", bottom="станції немає: вихід змішувача I", us="мкс",
        aria="Вихід одного змішувача протягом 2 мікросекунд. Зі станцією на 100.5 МГц він іде +2.8, 0, −2.8, 0, +2.8. Без станції він стоїть на 0. На 0.5 і 1.5 мікросекунди обидва показують 0.",
        cap="Вихід самого змішувача I, гетеродин на 100.0 МГц. Зі станцією на 100.5 МГц він іде +2.8, 0, −2.8, 0, +2.8 кожні 2 мкс. Без станції він стоїть на 0. На 0.5 мкс і 1.5 мкс (затінено) обидва показують 0. Станція при цьому не ослабла: вона лише на чверть коливання попереду або позаду гетеродина. З одного числа ці випадки не розрізнити.",
    ),
}

L, R = 40, 560
X = lambda t: L + (R - L) * t / 2
TOP_Y, AMP, LOW_Y = 128, 44, 266
TIMES = [0, 0.5, 1, 1.5, 2]


def label(v):
    return "0" if abs(v) < 0.05 else ("+" if v > 0 else "−") + f"{abs(v):.1f}"


def figure(t):
    o = []
    for z in (0.5, 1.5):  # the moments when both read zero
        o.append(f'<rect x="{X(z) - 22}" y="60" width="44" height="218" rx="6" fill="var(--bg-warning)"/>')
    o.append(f'<text x="{L}" y="30" font-size="23" fill="var(--text-accent)">{t["top"]}</text>')
    o.append(f'<line x1="{L}" y1="{TOP_Y}" x2="{R}" y2="{TOP_Y}" stroke="var(--border-strong)"/>')
    pts = " ".join(f"L{X(2 * i / 200):.1f},{TOP_Y - AMP * math.cos(math.pi * 2 * i / 200):.1f}" for i in range(201))
    o.append(f'<path d="M{pts[1:]}" fill="none" stroke="var(--text-accent)" stroke-width="2.5"/>')
    for tt in TIMES:
        v = 2.8 * math.cos(math.pi * tt)
        y = TOP_Y - AMP * math.cos(math.pi * tt)
        zero = abs(v) < 0.05
        col = "var(--text-warning)" if zero else "var(--text-accent)"
        o.append(f'<circle cx="{X(tt)}" cy="{y:.1f}" r="{6 if zero else 5}" fill="{col}"/>')
        anchor = "start" if tt == 0 else "end" if tt == 2 else "middle"
        dy = -14 if zero or v > 0 else 30
        o.append(f'<text x="{X(tt)}" y="{y + dy:.1f}" font-size="23" text-anchor="{anchor}" fill="{col}">{label(v)}</text>')
    o.append(f'<text x="{L}" y="{LOW_Y - 30}" font-size="23" fill="var(--text-secondary)">{t["bottom"]}</text>')
    o.append(f'<line x1="{L}" y1="{LOW_Y}" x2="{R}" y2="{LOW_Y}" stroke="var(--text-secondary)" stroke-width="2.5"/>')
    for tt in TIMES:
        zero = tt in (0.5, 1.5)
        col = "var(--text-warning)" if zero else "var(--text-secondary)"
        o.append(f'<circle cx="{X(tt)}" cy="{LOW_Y}" r="{6 if zero else 5}" fill="{col}"/>')
    for tt in TIMES:
        anchor = "start" if tt == 0 else "end" if tt == 2 else "middle"
        o.append(f'<text x="{X(tt)}" y="316" font-size="23" text-anchor="{anchor}" fill="var(--text-secondary)">{tt:g} {t["us"]}</text>')
    return "".join(o)


for lang, t in T.items():
    svg = (f'<figure style="margin:16px 0" data-fig="i-zero"><svg viewBox="0 0 600 330" role="img" aria-label="{t["aria"]}" '
           'style="width:100%;height:auto;display:block;background:var(--surface);border:0.5px solid var(--border);border-radius:8px;font-family:inherit">'
           + figure(t) +
           f'</svg>\n<figcaption style="font-size:14px;color:var(--text-secondary);margin-top:6px">{t["cap"]}</figcaption></figure>\n')
    (ROOT / "content" / lang / "figures" / "i-zero.html").write_text(svg, encoding="utf-8")
