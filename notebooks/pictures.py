"""The pictures of the lesson notebooks: StepPicture for slow_fft, FastPicture for fast_fft.

A picture redraws itself every time the code calls it. Each redraw goes to the notebook at once,
not at the end of the cell, so the picture also changes while the debugger stops the code.
"""
import math

import matplotlib.pyplot as plt
from IPython.display import display

# The colours of the simulators on the site (assets/theme.css).
BACKGROUND = "#0b1026"
INK = "#dfe6f2"
DIM = "#8f97ab"
GRID = "#1f2742"
SIGNAL = "#8fd3ff"
PROBE = "#f2c14e"
EVEN = "#5fd47a"
ODD = "#c3a6ff"

TEXT = {
    "en": {
        "bin": "bin {bin}, NCO on {mhz:.1f} MHz",
        "sample": "sample {n}: NCO angle {deg:.0f}°",
        "done": "bin done: bar {bar:.2f}",
        "sums": "the sum after each sample: length of total",
        "arrows": "arrows: the turned samples; white: the one added next",
        "next": "amber outline: the sum after the next line",
        "spectrum": "spectrum: the last sum of every bin",
        "sample_axis": "sample",
        "mhz": "MHz",
        "block": "a block of {size}: samples {numbers}",
        "one": "a block of one sample, number {numbers}: its only bin is the sample itself",
        "pair": "{low} = even + odd,   {high} = even − odd",
        "turns": "turns: {turns} of {fast} (slow way: {slow})",
        "bin_name": "bin {bin}",
        "mhz_name": "{mhz:.1f} MHz",
        "halves": "the bins of the two halves: length",
        "bins": "the bins of this block",
        "spectrum_fast": "the bins of the whole block: the spectrum",
        "bin_axis": "bin of each half",
        "bins_axis": "bin",
        "legend": "green: even half; purple: odd half, already turned back; arrows: where they point",
        "next_pair": "amber outline: the two bins that the next two lines compute",
    },
    "uk": {
        "bin": "бін {bin}, NCO на {mhz:.1f} МГц",
        "sample": "відлік {n}: кут NCO {deg:.0f}°",
        "done": "бін готовий: стовпчик {bar:.2f}",
        "sums": "сума після кожного відліку: довжина total",
        "arrows": "стрілки: повернуті відліки; біла: її додадуть наступною",
        "next": "жовтий контур: сума після наступного рядка",
        "spectrum": "спектр: остання сума кожного біна",
        "sample_axis": "відлік",
        "mhz": "МГц",
        "block": "блок із {size}: відліки {numbers}",
        "one": "блок з одного відліку, номер {numbers}: його єдиний бін — сам відлік",
        "pair": "{low} = парний + непарний,   {high} = парний − непарний",
        "turns": "поворотів: {turns} з {fast} (повільно: {slow})",
        "bin_name": "бін {bin}",
        "mhz_name": "{mhz:.1f} МГц",
        "halves": "біни двох половин: довжина",
        "bins": "біни цього блоку",
        "spectrum_fast": "біни всього блоку: спектр",
        "bin_axis": "бін кожної половини",
        "bins_axis": "бін",
        "legend": "зелений: парна половина; фіолетовий: непарна, вже повернута; стрілки: куди вони дивляться",
        "next_pair": "жовтий контур: два біни, які порахують наступні два рядки",
    },
}


def bin_frequency(bin_number, size, samples_per_second, heterodyne_mhz):
    """The frequency of a bin in MHz. Bins from the middle of the block up lie below the heterodyne."""
    offset = bin_number if bin_number < size // 2 else bin_number - size
    return heterodyne_mhz + offset * samples_per_second / size / 1_000_000


def draw_arrow(ax, start, end, color, width, head, zorder):
    ax.annotate("", xy=end, xytext=start, zorder=zorder, arrowprops=dict(
        arrowstyle="-|>", color=color, lw=width, mutation_scale=head, shrinkA=0, shrinkB=0))


def style_chart(ax, title, slots, largest):
    """The look both pictures share. All charts of one picture have the same height scale."""
    ax.set_facecolor(BACKGROUND)
    ax.set_xlim(-0.6, slots - 0.4)
    # The room above the largest sum holds its number.
    ax.set_ylim(0, 1.18 * largest)
    ax.tick_params(colors=DIM, labelsize=9)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(DIM)
    ax.set_title(title, color=DIM, fontsize=10, loc="left")


def draw_bar(ax, x, value, color, width, largest, coming=False, label=True, size=9):
    """A bar as high as the value is long. A coming bar is only an amber outline."""
    length = abs(value)
    ax.bar(x, length, width=width, color="none" if coming else color, edgecolor=PROBE if coming else color,
           lw=2 if coming else 0)
    if label:
        ax.text(x, length + 0.03 * largest, f"{length:.2f}", color=PROBE if coming else INK,
                fontsize=size, ha="center", va="bottom")


def draw_arrow_row(ax, arrows, slots, longest):
    """Arrows in a row, each centred under its bar: (x, value, colour)."""
    ax.clear()
    ax.set_facecolor(BACKGROUND)
    ax.set_xlim(-0.6, slots - 0.4)
    ax.set_ylim(-1.15, 1.15)
    # One unit up is as long on the screen as `wide` units to the right, so arrows keep their angle.
    box = ax.get_window_extent()
    wide = (box.height / 2.3) / (box.width / slots)
    for x, value, color in arrows:
        if abs(value) > 1e-9:
            i, q = value.real / longest * wide, value.imag / longest
            draw_arrow(ax, (x - i / 2, -q / 2), (x + i / 2, q / 2), color, 2, 13, zorder=3)
    ax.set_yticks([])
    ax.tick_params(colors=DIM, labelsize=9, length=0)
    for spine in ax.spines.values():
        spine.set_visible(False)


class Picture:
    """Two charts on a dark screen: the work on the left, with arrows under the bars, the bins on the right."""

    def __init__(self, samples, samples_per_second, heterodyne_mhz, lang, legend, next_step):
        self.text = TEXT[lang]
        self.samples = samples
        self.size = len(samples)
        self.samples_per_second = samples_per_second
        self.heterodyne_mhz = heterodyne_mhz
        # The largest sum possible: every turned sample pointing the same way.
        self.largest = sum(abs(sample) for sample in samples) or 1.0
        # The bins from the lowest frequency to the highest.
        self.order = sorted(range(self.size), key=self.mhz)
        self.fig = plt.figure(figsize=(9.6, 4.8), dpi=100, facecolor=BACKGROUND)
        self.left_ax = self.fig.add_axes([0.05, 0.40, 0.48, 0.38])
        self.arrows_ax = self.fig.add_axes([0.05, 0.22, 0.48, 0.12])
        self.bars_ax = self.fig.add_axes([0.60, 0.22, 0.38, 0.56])
        self.title = self.fig.text(0.02, 0.93, "", color=INK, fontsize=13)
        self.detail = self.fig.text(0.02, 0.87, "", color=DIM, fontsize=11)
        self.fig.text(0.02, 0.075, self.text[legend], color=INK, fontsize=10)
        self.fig.text(0.02, 0.025, self.text[next_step], color=PROBE, fontsize=10)

    def _show(self):
        # The handle below shows the figure; the end of the cell must not show it a second time.
        plt.close(self.fig)
        self._draw()
        self.handle = display(self.fig, display_id=True)

    def _update(self):
        self._draw()
        self.handle.update(self.fig)

    def mhz(self, bin_number):
        return bin_frequency(bin_number, self.size, self.samples_per_second, self.heterodyne_mhz)

    def _spectrum_axis(self, title, current):
        ax = self.bars_ax
        ax.set_xticks(range(self.size), [f"{self.mhz(b):.1f}" for b in self.order],
                      rotation=0 if self.size <= 8 else 90)
        style_chart(ax, title, self.size, self.largest)
        for bin_number in current:
            ax.get_xticklabels()[self.order.index(bin_number)].set_color(PROBE)
        ax.set_xlabel(self.text["mhz"], color=DIM, fontsize=9)


class StepPicture(Picture):
    """slow_fft. On the left, the sum of the bin being computed, after each sample; on the right, the spectrum so far."""

    def __init__(self, samples, samples_per_second, heterodyne_mhz, lang="en"):
        super().__init__(samples, samples_per_second, heterodyne_mhz, lang, "arrows", "next")
        self.strongest = max(abs(sample) for sample in samples) or 1.0
        self.bars = [None] * self.size
        self.bin_number = 0
        # The turned samples of this bin, and the sum after each of them.
        self.turned = []
        self.sums = []
        # True while the newest turned sample is drawn but not yet added to the sum.
        self.pending = False
        self._show()

    def new_bin(self, bin_number):
        self.bin_number = bin_number
        self.turned, self.sums = [], []
        self.pending = False
        self.detail.set_text("")
        self._update()

    def add_arrow(self, sample_number, nco_angle, turned):
        self.sums.append((self.sums[-1] if self.sums else 0) + turned)
        self.turned.append(turned)
        self.pending = True
        self.detail.set_text(self.text["sample"].format(n=sample_number, deg=round(math.degrees(nco_angle)) % 360))
        self._update()

    def add_bar(self, bar):
        self.bars[self.bin_number] = bar
        self.pending = False
        self.detail.set_text(self.text["done"].format(bar=bar))
        self._update()

    def _draw(self):
        self.title.set_text(self.text["bin"].format(bin=self.bin_number, mhz=self.mhz(self.bin_number)))
        newest = len(self.sums) - 1 if self.pending else None
        self.left_ax.clear()
        for n, total in enumerate(self.sums):
            draw_bar(self.left_ax, n, total, SIGNAL, 0.6, self.largest, coming=n == newest)
        style_chart(self.left_ax, self.text["sums"], self.size, self.largest)
        self.left_ax.set_xticks([])
        draw_arrow_row(self.arrows_ax, [(n, turned, INK if n == newest else SIGNAL)
                                        for n, turned in enumerate(self.turned)], self.size, self.strongest)
        self.arrows_ax.set_xticks(range(self.size))
        self.arrows_ax.set_xlabel(self.text["sample_axis"], color=DIM, fontsize=9)
        self.bars_ax.clear()
        for x, bin_number in enumerate(self.order):
            if self.bars[bin_number] is not None:
                draw_bar(self.bars_ax, x, self.bars[bin_number], SIGNAL, 0.6, self.largest, label=False)
        # The bar of the bin being computed follows the newest sum on the left.
        if self.bars[self.bin_number] is None and self.sums:
            draw_bar(self.bars_ax, self.order.index(self.bin_number), self.sums[-1], SIGNAL, 0.6, self.largest,
                     coming=True, label=False)
        self._spectrum_axis(self.text["spectrum"], [self.bin_number])


class FastPicture(Picture):
    """fast_fft. On the left, the bins of the two halves, side by side; on the right, the bins of the block they make.

    The picture always shows one block: the one that the current fast_fft call works on.
    """

    def __init__(self, samples, samples_per_second, heterodyne_mhz, lang="en"):
        super().__init__(samples, samples_per_second, heterodyne_mhz, lang, "legend", "next_pair")
        # The fast_fft calls that have not returned yet, and the one in the picture.
        self.calls = []
        self.block = {"numbers": list(range(self.size)), "halves": 0, "pairs": []}
        self.pending = False
        self.turns = 0
        self.counter = self.fig.text(0.98, 0.93, "", color=DIM, fontsize=11, ha="right")
        self._show()

    def new_block(self):
        """fast_fft was called. Inside another call, the first call is the even half, the second the odd half."""
        numbers = list(range(self.size))
        if self.calls:
            parent = self.calls[-1]
            numbers = parent["numbers"][parent["halves"]::2]
            parent["halves"] += 1
        self.block = {"numbers": numbers, "halves": 0, "pairs": []}
        self.pending = False
        if len(numbers) > 1:
            self.calls.append(self.block)
        self._update()

    def add_pair(self, even, odd_turned):
        """The odd bin is turned back. The next two lines of the code add it and subtract it."""
        self.block = self.calls[-1]
        self.block["pairs"].append((even, odd_turned))
        self.pending = True
        self.turns += 1
        if len(self.block["pairs"]) == len(self.block["numbers"]) // 2:
            self.calls.pop()  # the last pair: this fast_fft call returns next
        self._update()

    def finish(self):
        self.pending = False
        self._update()

    def _name(self, bin_number):
        whole = len(self.block["numbers"]) == self.size
        return self.text["mhz_name" if whole else "bin_name"].format(bin=bin_number, mhz=self.mhz(bin_number))

    def _draw(self):
        numbers, pairs = self.block["numbers"], self.block["pairs"]
        size, half = len(numbers), len(numbers) // 2
        newest = len(pairs) - 1 if self.pending else None
        self.title.set_text(self.text["block" if size > 1 else "one"].format(
            size=size, numbers=", ".join(map(str, numbers))))
        self.detail.set_text("" if newest is None else self.text["pair"].format(
            low=self._name(newest), high=self._name(newest + half)))
        self.counter.set_text(self.text["turns"].format(
            turns=self.turns, fast=self.size // 2 * (self.size.bit_length() - 1), slow=self.size ** 2))
        self._draw_halves(pairs, newest)
        self._draw_bins(size, half, pairs, newest)

    def _draw_halves(self, pairs, newest):
        groups = self.size // 2
        font = 9 if self.size <= 8 else 7
        self.left_ax.clear()
        arrows = []
        for n, pair in enumerate(pairs):
            for x, value, color in ((n - 0.2, pair[0], EVEN), (n + 0.2, pair[1], ODD)):
                draw_bar(self.left_ax, x, value, color, 0.32, self.largest, size=font)
                # The bars show the lengths, so the arrows show only the direction: all are equally long.
                if abs(value) > 1e-9:
                    arrows.append((x, value / abs(value), INK if n == newest else color))
        style_chart(self.left_ax, self.text["halves"], groups, self.largest)
        self.left_ax.set_xticks([])
        draw_arrow_row(self.arrows_ax, arrows, groups, 1.0)
        self.arrows_ax.set_xticks(range(len(self.block["numbers"]) // 2))
        self.arrows_ax.set_xlabel(self.text["bin_axis"], color=DIM, fontsize=9)

    def _draw_bins(self, size, half, pairs, newest):
        ax = self.bars_ax
        ax.clear()
        whole = size == self.size
        bins = {}
        for n, (even, odd_turned) in enumerate(pairs):
            bins[n], bins[n + half] = even + odd_turned, even - odd_turned
        if size == 1:
            bins[0] = self.samples[self.block["numbers"][0]]
        current = [] if newest is None else [newest, newest + half]
        for bin_number, value in bins.items():
            draw_bar(ax, self.order.index(bin_number) if whole else bin_number, value, SIGNAL, 0.6, self.largest,
                     coming=bin_number in current, size=9 if self.size <= 8 else 7)
        if whole:
            self._spectrum_axis(self.text["spectrum_fast"], current)
            return
        ax.set_xticks(range(size))
        style_chart(ax, self.text["bins"], self.size, self.largest)
        for bin_number in current:
            ax.get_xticklabels()[bin_number].set_color(PROBE)
        ax.set_xlabel(self.text["bins_axis"], color=DIM, fontsize=9)
