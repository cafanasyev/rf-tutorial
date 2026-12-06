"""Draw two figures of the FFT section, in content/en/figures/ and content/uk/figures/:
scribble.html (the stream, what is inside it, and its spectrum) and spectrum.html (one spectrum, with its axes).

Top row: what the SDR actually outputs, the I number of each sample over 20 µs: a scribble.
Rows below: what that scribble is made of, three FM stations and noise. Those rows are never
recorded; only their sum arrives.
Bottom: the spectrum the FFT makes from blocks of 1024 such samples, with a hump about 150 kHz wide per station.

Run:  python3 -I tools/make_scribble_figure.py   then   python3 -I tools/build.py
"""
import math
import pathlib
import random

ROOT = pathlib.Path(__file__).resolve().parent.parent
HETERODYNE_MHZ = 100.0
SAMPLES_PER_US = 2.4          # 2.4 million samples per second
DURATION_US = 20
STATIONS = [                  # (frequency in MHz, strength, starting phase)
    (100.5, 0.50, 0.3),
    (100.7, 0.30, 2.1),
    (99.6, 0.15, 4.0),
]
NOISE = 0.06
DEVIATION_MHZ = 0.075         # FM broadcast swings up to 75 kHz either side, so a station is about 150 kHz wide
BLOCKS_AVERAGED = 24          # SDR software averages several blocks, as the tuning-dial simulator does


def make_audio(seed):
    """A few tones between 0.2 and 15 kHz standing in for music: (frequency in MHz, share, phase)."""
    rng = random.Random(seed)
    tones = [(rng.uniform(0.0002, 0.015), rng.random(), rng.uniform(0, 2 * math.pi)) for _ in range(8)]
    total = sum(share for _, share, _ in tones)
    return [(f, share / total, phase) for f, share, phase in tones]


AUDIO = [make_audio(seed) for seed in (1, 2, 3)]

T = {
    "en": dict(
        top="what the SDR outputs: the I number of each sample",
        inside="what is inside, but never recorded:",
        station="station {} MHz", noise="noise", us="µs",
        fft="what the FFT gives: the spectrum", mhz="MHz",
        aria="Top: 20 microseconds of the sample stream, a scribble. Below: the three stations on 100.5, 100.7 and 99.6 MHz and the noise that add up to it. Only the top row reaches the computer. At the bottom, the spectrum the FFT makes from it: peaks at 99.6, 100.5 and 100.7 MHz.",
        cap="20 µs of the stream from an RTL-SDR with the heterodyne on 100.0 MHz; only the I numbers are shown. The top row is what really arrives: one number every 0.417 µs. The four rows below add up to it, but none of them exists on its own anywhere. The bottom row is what the FFT recovers from blocks of 1024 such samples, averaged over 24 blocks as SDR software does. Each station is a hump about 150 kHz wide, because FM music keeps pushing its frequency up and down by up to 75 kHz. A stronger station gives a taller hump.",
    ),
    "uk": dict(
        top="що видає SDR: число I кожного відліку",
        inside="що всередині, але ніде не записується:",
        station="станція {} МГц", noise="шум", us="мкс",
        fft="що дає FFT: спектр", mhz="МГц",
        aria="Угорі: 20 мікросекунд потоку відліків, каракуля. Нижче: три станції на 100.5, 100.7 і 99.6 МГц і шум, які в сумі її дають. До комп’ютера доходить лише верхній рядок. Унизу — спектр, який робить з нього FFT: піки на 99.6, 100.5 і 100.7 МГц.",
        cap="20 мкс потоку від RTL-SDR, гетеродин на 100.0 МГц; показано лише числа I. Верхній рядок — те, що справді приходить: одне число кожні 0.417 мкс. Чотири нижні рядки в сумі дають верхній, але окремо жодного з них ніде немає. Нижній рядок — те, що FFT відновлює з блоків по 1024 таких відліки, усереднених по 24 блоках, як це робить програма SDR. Кожна станція — горб шириною близько 150 кГц, бо музика в FM весь час зсуває її частоту вгору-вниз до 75 кГц. Сильніша станція дає вищий горб.",
    ),
}

L, R = 20, 580
X = lambda t_us: L + (R - L) * t_us / DURATION_US
SCALE = 46                    # pixels per unit of voltage, the same in every row


def station_angle(index, t_us):
    """Where station number `index` is in its swing at time t_us, counted from the heterodyne.

    FM: the sound pushes the frequency up and down by up to DEVIATION_MHZ, so the angle
    gains the running total of those pushes on top of the steady offset.
    """
    freq_mhz, _, phase = STATIONS[index]
    angle = 2 * math.pi * (freq_mhz - HETERODYNE_MHZ) * t_us + phase
    for tone_mhz, share, tone_phase in AUDIO[index]:
        angle += DEVIATION_MHZ * share * (math.cos(tone_phase) - math.cos(2 * math.pi * tone_mhz * t_us + tone_phase)) / tone_mhz
    return angle


def station_wave(index, t_us):
    return STATIONS[index][1] * math.cos(station_angle(index, t_us))


def path(points):
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points)


def fft(values):
    """Plain recursive radix-2 FFT of a list of complex numbers."""
    if len(values) == 1:
        return values
    even, odd = fft(values[0::2]), fft(values[1::2])
    out = [0j] * len(values)
    for k in range(len(values) // 2):
        turned = odd[k] * complex(math.cos(-2 * math.pi * k / len(values)), math.sin(-2 * math.pi * k / len(values)))
        out[k] = even[k] + turned
        out[k + len(values) // 2] = even[k] - turned
    return out


def spectrum(blocks=BLOCKS_AVERAGED, first_block=0):
    """Bin heights from 98.8 to 101.2 MHz, averaged over `blocks` blocks of 1024 samples."""
    size = 1024
    rng = random.Random(11)
    power = [0.0] * size
    for block in range(blocks):
        start_us = (first_block + block) * 2700.0                       # blocks a few milliseconds apart, so the music differs
        samples = []
        for n in range(size):
            t_us = start_us + n / SAMPLES_PER_US
            value = complex(rng.gauss(0, NOISE), rng.gauss(0, NOISE))
            for index, (_, strength, _) in enumerate(STATIONS):
                angle = station_angle(index, t_us)
                value += strength * complex(math.cos(angle), math.sin(angle))
            window = 0.5 - 0.5 * math.cos(2 * math.pi * n / size)  # softens the block edges
            samples.append(value * window)
        for k, v in enumerate(fft(samples)):
            power[k] += abs(v) ** 2 / blocks
    heights = [math.sqrt(p) for p in power[size // 2:] + power[:size // 2]]  # reorder: 98.8 MHz first
    top = max(heights)
    return [h / top * STATIONS[0][1] for h in heights]  # the tallest station drawn at its strength


def figure(t):
    random.seed(7)
    sample_times = [n / SAMPLES_PER_US for n in range(int(DURATION_US * SAMPLES_PER_US) + 1)]
    noise = [random.gauss(0, NOISE) for _ in sample_times]
    total = [sum(station_wave(i, s) for i in range(len(STATIONS))) + w for s, w in zip(sample_times, noise)]

    o = []
    # Top row: the scribble, sample dots joined by straight lines.
    y0 = 94
    o.append(f'<text x="{L}" y="30" font-size="22" fill="var(--text-primary)" font-weight="500">{t["top"]}</text>')
    o.append(f'<line x1="{L}" y1="{y0}" x2="{R}" y2="{y0}" stroke="var(--border)"/>')
    pts = [(X(s), y0 - SCALE * v) for s, v in zip(sample_times, total)]
    o.append(f'<path d="{path(pts)}" fill="none" stroke="var(--text-primary)" stroke-width="1.6"/>')
    o += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.2" fill="var(--text-primary)"/>' for x, y in pts]

    # Rows below: the parts, as smooth waves.
    o.append(f'<line x1="{L}" y1="158" x2="{R}" y2="158" stroke="var(--border-strong)" stroke-dasharray="4 4"/>')
    o.append(f'<text x="{L}" y="190" font-size="22" fill="var(--text-secondary)">{t["inside"]}</text>')
    rows = [(t["station"].format(f), lambda s, i=i: station_wave(i, s), "var(--text-accent)") for i, (f, _, _) in enumerate(STATIONS)]
    fine = [i / 20 for i in range(DURATION_US * 20 + 1)]
    for i, (label, wave, colour) in enumerate(rows):
        y = 254 + 78 * i
        o.append(f'<text x="{L}" y="{y - 33}" font-size="23" fill="{colour}">{label}</text>')
        o.append(f'<line x1="{L}" y1="{y}" x2="{R}" y2="{y}" stroke="var(--border)"/>')
        o.append(f'<path d="{path([(X(s), y - SCALE * wave(s)) for s in fine])}" fill="none" stroke="{colour}" stroke-width="1.8"/>')
    y = 254 + 78 * 3
    o.append(f'<text x="{L}" y="{y - 33}" font-size="23" fill="var(--text-secondary)">{t["noise"]}</text>')
    o.append(f'<line x1="{L}" y1="{y}" x2="{R}" y2="{y}" stroke="var(--border)"/>')
    o.append(f'<path d="{path([(X(s), y - SCALE * w) for s, w in zip(sample_times, noise)])}" fill="none" stroke="var(--text-secondary)" stroke-width="1.4"/>')

    for t_us in (0, 5, 10, 15, 20):
        anchor = "start" if t_us == 0 else "end" if t_us == DURATION_US else "middle"
        o.append(f'<text x="{X(t_us)}" y="538" font-size="23" text-anchor="{anchor}" fill="var(--text-secondary)">{t_us} {t["us"]}</text>')

    # Bottom: the spectrum, with a ruler in MHz.
    o.append(f'<line x1="{L}" y1="562" x2="{R}" y2="562" stroke="var(--border-strong)" stroke-dasharray="4 4"/>')
    o.append(f'<text x="{L}" y="594" font-size="22" fill="var(--text-primary)" font-weight="500">{t["fft"]}</text>')
    base, tall = 736, 196                               # baseline and pixels per unit of strength
    F = lambda mhz: L + (R - L) * (mhz - (HETERODYNE_MHZ - 1.2)) / 2.4
    heights = SPECTRUM
    pts = [(F(HETERODYNE_MHZ - 1.2 + 2.4 * j / len(heights)), base - tall * h) for j, h in enumerate(heights)]
    o.append(f'<path d="{path(pts)} L{R},{base} L{L},{base} Z" fill="var(--bg-accent)" stroke="var(--text-accent)" stroke-width="1.6"/>')
    o.append(f'<line x1="{L}" y1="{base}" x2="{R}" y2="{base}" stroke="var(--text-secondary)"/>')
    for f, _, _ in STATIONS:
        j = round((f - (HETERODYNE_MHZ - 1.2)) / 2.4 * len(heights))
        peak = max(heights[j - 40:j + 40])
        o.append(f'<text x="{F(f):.1f}" y="{base - tall * peak - 8:.1f}" font-size="22" text-anchor="middle" fill="var(--text-accent)">{f}</text>')
    for mhz in (99.0, 99.5, 100.0, 100.5, 101.0):
        o.append(f'<line x1="{F(mhz):.1f}" y1="{base}" x2="{F(mhz):.1f}" y2="{base + 6}" stroke="var(--text-secondary)"/>')
        o.append(f'<text x="{F(mhz):.1f}" y="{base + 30}" font-size="23" text-anchor="middle" fill="var(--text-secondary)">{mhz}</text>')
    o.append(f'<text x="{R}" y="{base + 58}" font-size="23" text-anchor="end" fill="var(--text-secondary)">{t["mhz"]}</text>')
    return "".join(o)


SPECTRUM = spectrum()


def peak_near(heights, mhz):
    j = round((mhz - (HETERODYNE_MHZ - 1.2)) / 2.4 * len(heights))
    return max(heights[j - 40:j + 40])


def ranked_one_block():
    """One block whose humps rank like the stations: 100.5 tallest, then 100.7, then 99.6."""
    for first in range(40):
        heights = spectrum(blocks=1, first_block=first)
        p = [peak_near(heights, f) for f, _, _ in STATIONS]
        if p[0] > 1.3 * p[1] and p[1] > 1.3 * p[2]:
            return heights
    raise SystemExit("no block found with the humps in order")


ONE_BLOCK = ranked_one_block()

SPECTRUM_T = {
    "en": dict(strength="signal strength", freq="frequency, MHz", notime="no time axis: one moment, 0.43 ms",
               aria="One spectrum: a line over frequency from 98.8 to 101.2 MHz, with humps at 99.6, 100.5 and 100.7 MHz. Across is frequency, up is signal strength.",
               cap="The spectrum of one block of 1024 samples, with the heterodyne on 100.0 MHz. Across is frequency, up is how strong the signal is at that frequency. The three humps are the three FM stations: the stronger the station, the taller its hump. Between them is only noise. There is no time here: this is one moment, 0.43 ms of signal."),
    "uk": dict(strength="сила сигналу", freq="частота, МГц", notime="часу немає: одна мить, 0.43 мс",
               aria="Один спектр: лінія над частотою від 98.8 до 101.2 МГц з горбами на 99.6, 100.5 і 100.7 МГц. По горизонталі частота, по вертикалі сила сигналу.",
               cap="Спектр одного блоку з 1024 відліків, гетеродин на 100.0 МГц. По горизонталі — частота, по вертикалі — наскільки сильний сигнал на цій частоті. Три горби — три FM-станції: чим сильніша станція, тим вищий горб. Між ними — лише шум. Часу тут немає: це одна мить, 0.43 мс сигналу."),
}


def spectrum_figure(t):
    left, right, top, base = 62, 576, 48, 236
    F = lambda mhz: left + (right - left) * (mhz - (HETERODYNE_MHZ - 1.2)) / 2.4
    tall = (base - top - 40) / max(ONE_BLOCK)
    o = []
    # axes, with arrows
    o.append(f'<line x1="{left}" y1="{base}" x2="{right + 8}" y2="{base}" stroke="var(--text-secondary)" stroke-width="1.5"/>')
    o.append(f'<path d="M{right + 8},{base - 5} L{right + 16},{base} L{right + 8},{base + 5} Z" fill="var(--text-secondary)"/>')
    o.append(f'<line x1="{left}" y1="{base}" x2="{left}" y2="{top - 14}" stroke="var(--text-secondary)" stroke-width="1.5"/>')
    o.append(f'<path d="M{left - 5},{top - 14} L{left},{top - 22} L{left + 5},{top - 14} Z" fill="var(--text-secondary)"/>')
    o.append(f'<text transform="translate({left - 20},{base}) rotate(-90)" font-size="23" fill="var(--text-secondary)">{t["strength"]}</text>')
    pts = [(F(HETERODYNE_MHZ - 1.2 + 2.4 * j / len(ONE_BLOCK)), base - tall * h) for j, h in enumerate(ONE_BLOCK)]
    o.append(f'<path d="{path(pts)} L{right},{base} L{left},{base} Z" fill="var(--bg-accent)" stroke="var(--text-accent)" stroke-width="1.6"/>')
    for f, _, _ in STATIONS:
        peak = peak_near(ONE_BLOCK, f)
        o.append(f'<text x="{F(f):.1f}" y="{base - tall * peak - 8:.1f}" font-size="22" text-anchor="middle" fill="var(--text-accent)">{f}</text>')
    for mhz in (99.0, 99.5, 100.0, 100.5, 101.0):
        o.append(f'<line x1="{F(mhz):.1f}" y1="{base}" x2="{F(mhz):.1f}" y2="{base + 6}" stroke="var(--text-secondary)"/>')
        o.append(f'<text x="{F(mhz):.1f}" y="{base + 30}" font-size="23" text-anchor="middle" fill="var(--text-secondary)">{mhz}</text>')
    o.append(f'<text x="{right + 14}" y="{base + 60}" font-size="23" text-anchor="end" fill="var(--text-secondary)">{t["freq"]} →</text>')
    o.append(f'<text x="{left + 14}" y="{top - 4}" font-size="22" fill="var(--text-secondary)">{t["notime"]}</text>')
    return "".join(o)


for lang, t in SPECTRUM_T.items():
    svg = (f'<figure style="margin:16px 0" data-fig="spectrum"><svg viewBox="0 0 600 312" role="img" aria-label="{t["aria"]}" '
           'style="width:100%;height:auto;display:block;background:var(--surface);border:0.5px solid var(--border);border-radius:8px;font-family:inherit">'
           + spectrum_figure(t) +
           f'</svg>\n<figcaption style="font-size:14px;color:var(--text-secondary);margin-top:6px">{t["cap"]}</figcaption></figure>\n')
    (ROOT / "content" / lang / "figures" / "spectrum.html").write_text(svg, encoding="utf-8")

for lang, t in T.items():
    svg = (f'<figure style="margin:16px 0" data-fig="scribble"><svg viewBox="0 0 600 808" role="img" aria-label="{t["aria"]}" '
           'style="width:100%;height:auto;display:block;background:var(--surface);border:0.5px solid var(--border);border-radius:8px;font-family:inherit">'
           + figure(t) +
           f'</svg>\n<figcaption style="font-size:14px;color:var(--text-secondary);margin-top:6px">{t["cap"]}</figcaption></figure>\n')
    (ROOT / "content" / lang / "figures" / "scribble.html").write_text(svg, encoding="utf-8")

