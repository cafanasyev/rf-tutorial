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
ODD = "#c3a6ff"

TEXT = {
    "en": {
        "bin": "bin {bin}, NCO on {mhz:.1f} MHz",
        "sample": "sample {n}: NCO angle {deg:.0f}°",
        "done": "bin done: bar {bar:.2f}",
        "sums": "the sum after each sample: length of (sum_i, sum_q)",
        "arrows": "arrows: the turned samples (turned_i, turned_q); white: the one added next",
        "next": "amber outline: the sum after the next two lines",
        "spectrum": "spectrum: the last sum of every bin",
        "sample_axis": "sample",
        "mhz": "MHz",
        "samples": "bin_sums for samples {numbers}",
        "sample_one": "bin_sums for sample {numbers}: its only bin is the sample itself",
        "pair": "bins {low} and {high}, from bin {low} of each half",
        "turned": "odd bin turned back by step_angle = {deg:.0f}°",
        "turns": "turns so far: {turns} of {fast} (slow_fft: {slow})",
        "plus": "bin {bin} = even + turned odd: length {length:.2f}",
        "minus": "bin {bin} = even − turned odd: length {length:.2f}",
        "bin_short": "bin {bin}",
        "sample_short": "sample {n}",
        "even": "blue: the bin of the even half",
        "odd": "purple: the bin of the odd half (on the right, already turned back)",
        "result": "amber: the two new bins",
        "top_row": "top row: the bins' frequencies, MHz",
    },
    "uk": {
        "bin": "бін {bin}, NCO на {mhz:.1f} МГц",
        "sample": "відлік {n}: кут NCO {deg:.0f}°",
        "done": "бін готовий: стовпчик {bar:.2f}",
        "sums": "сума після кожного відліку: довжина (sum_i, sum_q)",
        "arrows": "стрілки: повернуті відліки (turned_i, turned_q); біла: її додадуть наступною",
        "next": "жовтий контур: сума після наступних двох рядків",
        "spectrum": "спектр: остання сума кожного біна",
        "sample_axis": "відлік",
        "mhz": "МГц",
        "samples": "bin_sums для відліків {numbers}",
        "sample_one": "bin_sums для відліку {numbers}: його єдиний бін — сам відлік",
        "pair": "біни {low} і {high}, з біна {low} кожної половини",
        "turned": "непарний бін: назад на {deg:.0f}°",
        "turns": "поворотів: {turns} з {fast} (slow_fft: {slow})",
        "plus": "бін {bin} = парний + непарний: {length:.2f}",
        "minus": "бін {bin} = парний − непарний: {length:.2f}",
        "bin_short": "бін {bin}",
        "sample_short": "відл. {n}",
        "even": "блакитний: бін парної половини",
        "odd": "фіолетовий: бін непарної половини (праворуч уже повернутий)",
        "result": "жовтий: два нові біни",
        "top_row": "верхній ряд: частоти бінів, МГц",
    },
}


def bin_frequency(bin_number, size, samples_per_second, heterodyne_mhz):
    """The frequency of a bin in MHz. Bins from the middle of the block up lie below the heterodyne."""
    offset = bin_number if bin_number < size // 2 else bin_number - size
    return heterodyne_mhz + offset * samples_per_second / size / 1_000_000


def draw_arrow(ax, start, end, color, width, head, zorder, alpha=1.0):
    ax.annotate("", xy=end, xytext=start, zorder=zorder, arrowprops=dict(
        arrowstyle="-|>", color=color, alpha=alpha, lw=width, mutation_scale=head, shrinkA=0, shrinkB=0))


class StepPicture:
    """On the left, the sum of the bin being computed, after each sample; on the right, the spectrum so far."""

    def __init__(self, block_i, block_q, samples_per_second, heterodyne_mhz, lang="en"):
        self.text = TEXT[lang]
        self.size = len(block_i)
        self.samples_per_second = samples_per_second
        self.heterodyne_mhz = heterodyne_mhz
        lengths = [math.hypot(i, q) for i, q in zip(block_i, block_q)]
        self.strongest = max(lengths) or 1.0
        # The largest sum possible: every turned sample pointing the same way.
        self.largest = sum(lengths) or 1.0
        self.bars = [None] * self.size
        self.bin_number = 0
        # The turned samples of this bin, and the sum (I, Q) after each of them.
        self.turned = []
        self.sums = []
        # True while the newest turned sample is drawn but not yet added to the sum.
        self.pending = False
        self.fig = plt.figure(figsize=(9.6, 4.8), dpi=100, facecolor=BACKGROUND)
        self.sums_ax = self.fig.add_axes([0.05, 0.40, 0.48, 0.38])
        self.arrows_ax = self.fig.add_axes([0.05, 0.22, 0.48, 0.12])
        self.bars_ax = self.fig.add_axes([0.60, 0.22, 0.38, 0.56])
        self.title = self.fig.text(0.02, 0.93, "", color=INK, fontsize=13)
        self.detail = self.fig.text(0.02, 0.87, "", color=DIM, fontsize=11)
        self.fig.text(0.02, 0.075, self.text["arrows"], color=INK, fontsize=10)
        self.fig.text(0.02, 0.025, self.text["next"], color=PROBE, fontsize=10)
        # The handle below shows the figure; the end of the cell must not show it a second time.
        plt.close(self.fig)
        self._draw()
        self.handle = display(self.fig, display_id=True)

    def mhz(self, bin_number):
        return bin_frequency(bin_number, self.size, self.samples_per_second, self.heterodyne_mhz)

    def new_bin(self, bin_number):
        self.bin_number = bin_number
        self.turned, self.sums = [], []
        self.pending = False
        self.detail.set_text("")
        self._update()

    def add_arrow(self, sample_number, nco_angle, turned_i, turned_q):
        sum_i, sum_q = self.sums[-1] if self.sums else (0.0, 0.0)
        self.turned.append((turned_i, turned_q))
        self.sums.append((sum_i + turned_i, sum_q + turned_q))
        self.pending = True
        self.detail.set_text(self.text["sample"].format(n=sample_number, deg=math.degrees(nco_angle) % 360))
        self._update()

    def add_bar(self, bar_height):
        self.bars[self.bin_number] = bar_height
        self.pending = False
        self.detail.set_text(self.text["done"].format(bar=bar_height))
        self._update()

    def _update(self):
        self._draw()
        self.handle.update(self.fig)

    def _draw(self):
        self.title.set_text(self.text["bin"].format(bin=self.bin_number, mhz=self.mhz(self.bin_number)))
        self._draw_sums()
        self._draw_arrows()
        self._draw_spectrum()

    def _style(self, ax, title):
        ax.set_facecolor(BACKGROUND)
        ax.set_xlim(-0.6, self.size - 0.4)
        # Both charts have the same scale; the room above the largest sum holds its number.
        ax.set_ylim(0, 1.18 * self.largest)
        ax.tick_params(colors=DIM, labelsize=9)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color(DIM)
        ax.set_title(title, color=DIM, fontsize=10, loc="left")

    def _draw_sums(self):
        ax = self.sums_ax
        ax.clear()
        for n, (sum_i, sum_q) in enumerate(self.sums):
            length = math.hypot(sum_i, sum_q)
            coming = self.pending and n == len(self.sums) - 1
            ax.bar(n, length, width=0.6, color="none" if coming else SIGNAL,
                   edgecolor=PROBE if coming else SIGNAL, lw=2 if coming else 0)
            ax.text(n, length + 0.03 * self.largest, f"{length:.2f}", color=PROBE if coming else INK,
                    fontsize=9, ha="center", va="bottom")
        self._style(ax, self.text["sums"])
        ax.set_xticks([])

    def _draw_arrows(self):
        ax = self.arrows_ax
        ax.clear()
        ax.set_facecolor(BACKGROUND)
        ax.set_xlim(-0.6, self.size - 0.4)
        ax.set_ylim(-1.15, 1.15)
        # One unit up is as long on the screen as `wide` units to the right, so arrows keep their angle.
        box = ax.get_window_extent()
        wide = (box.height / 2.3) / (box.width / self.size)
        for n, (i, q) in enumerate(self.turned):
            coming = self.pending and n == len(self.turned) - 1
            x, y = i / self.strongest * wide, q / self.strongest
            if math.hypot(i, q) > 1e-9:
                # The arrow is centred in its place, under its bar.
                draw_arrow(ax, (n - x / 2, -y / 2), (n + x / 2, y / 2), INK if coming else SIGNAL, 2, 13, zorder=3)
        ax.set_xticks(range(self.size))
        ax.set_yticks([])
        ax.tick_params(colors=DIM, labelsize=9, length=0)
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.set_xlabel(self.text["sample_axis"], color=DIM, fontsize=9)

    def _draw_spectrum(self):
        ax = self.bars_ax
        ax.clear()
        order = sorted(range(self.size), key=self.mhz)
        for x, bin_number in enumerate(order):
            if self.bars[bin_number] is not None:
                ax.bar(x, self.bars[bin_number], width=0.6, color=SIGNAL)
        # The bar of the bin being computed follows the newest sum on the left.
        current = order.index(self.bin_number)
        if self.bars[self.bin_number] is None and self.sums:
            ax.bar(current, math.hypot(*self.sums[-1]), width=0.6, color="none", edgecolor=PROBE, lw=2)
        ax.set_xticks(range(self.size), [f"{self.mhz(b):.1f}" for b in order],
                      rotation=0 if self.size <= 8 else 90)
        self._style(ax, self.text["spectrum"])
        ax.get_xticklabels()[current].set_color(PROBE)
        ax.set_xlabel(self.text["mhz"], color=DIM, fontsize=9)


class FastPicture:
    """On the left, the blocks that bin_sums splits and the bins found so far; on the right, the current pair.

    The top row is the whole block. Each row below holds the halves of the blocks above it: the even
    samples on the left, the odd samples on the right. The bottom row holds single samples.
    """

    def __init__(self, block_i, block_q, samples_per_second, heterodyne_mhz, lang="en"):
        self.text = TEXT[lang]
        self.size = len(block_i)
        self.rows = self.size.bit_length()
        self.samples_per_second = samples_per_second
        self.heterodyne_mhz = heterodyne_mhz
        self.strongest = max(math.hypot(i, q) for i, q in zip(block_i, block_q)) or 1.0
        # (row, column) -> (I, Q) of every bin found so far.
        self.found = {}
        # The bin_sums calls that have not returned yet.
        self.calls = []
        self.current = None
        self.pair = None
        self.turns = 0
        self.fig = plt.figure(figsize=(9.6, 5.6), dpi=100, facecolor=BACKGROUND)
        self.tree_ax = self.fig.add_axes([0.01, 0.13, 0.63, 0.72])
        self.plus_ax = self.fig.add_axes([0.67, 0.48, 0.32, 0.27])
        self.minus_ax = self.fig.add_axes([0.67, 0.13, 0.32, 0.27])
        self.title = self.fig.text(0.02, 0.94, "", color=INK, fontsize=13)
        self.detail = self.fig.text(0.02, 0.88, "", color=DIM, fontsize=11)
        self.counter = self.fig.text(0.67, 0.88, "", color=DIM, fontsize=10)
        self.turned = self.fig.text(0.67, 0.83, "", color=ODD, fontsize=10)
        self.fig.text(0.02, 0.075, self.text["even"], color=SIGNAL, fontsize=10)
        self.fig.text(0.02, 0.025, self.text["odd"], color=ODD, fontsize=10)
        self.fig.text(0.67, 0.075, self.text["result"], color=PROBE, fontsize=10)
        self.fig.text(0.67, 0.025, self.text["top_row"], color=DIM, fontsize=10)
        # The handle below shows the figure; the end of the cell must not show it a second time.
        plt.close(self.fig)
        self._draw()
        self.handle = display(self.fig, display_id=True)

    def mhz(self, bin_number):
        return bin_frequency(bin_number, self.size, self.samples_per_second, self.heterodyne_mhz)

    def new_block(self, block_i, block_q):
        """bin_sums was called. Inside another call, the first call is the even half, the second the odd half."""
        if self.calls:
            parent = self.calls[-1]
            half = parent["halves"]
            parent["halves"] += 1
            call = {"row": parent["row"] + 1, "column": parent["column"] + half * len(block_i),
                    "samples": parent["samples"][half::2], "halves": 0}
        else:
            call = {"row": 0, "column": 0, "samples": list(range(self.size)), "halves": 0}
        self.current, self.pair = call, None
        if len(block_i) == 1:
            # One sample: bin_sums returns it as it is.
            self.found[call["row"], call["column"]] = (block_i[0], block_q[0])
        else:
            self.calls.append(call)
        self._set_title("sample_one" if len(block_i) == 1 else "samples")
        self.detail.set_text("")
        self.turned.set_text("")
        self._update()

    def show_pair(self, bin_number, step_angle, even, odd_turned):
        """The odd bin is turned back. The next lines of the code add it and subtract it."""
        self.current = self.calls[-1]
        high = bin_number + len(self.current["samples"]) // 2
        self.pair = {"low": bin_number, "high": high, "even": even, "odd": odd_turned}
        self.turns += 1
        self._set_title("samples")
        self.detail.set_text(self.text["pair"].format(low=bin_number, high=high))
        self.turned.set_text(self.text["turned"].format(deg=math.degrees(step_angle)))
        self._update()

    def add_pair(self, bin_number, sums_i, sums_q):
        """Both new bins are in sums_i and sums_q."""
        half = len(sums_i) // 2
        for number in (bin_number, bin_number + half):
            self.found[self.current["row"], self.current["column"] + number] = (sums_i[number], sums_q[number])
        if bin_number == half - 1:
            self.calls.pop()  # the last pair: this bin_sums call returns next
        self._update()

    def _set_title(self, name):
        self.title.set_text(self.text[name].format(numbers=", ".join(map(str, self.current["samples"]))))

    def _update(self):
        self._draw()
        self.handle.update(self.fig)

    def _draw(self):
        self.counter.set_text(self.text["turns"].format(
            turns=self.turns, fast=self.size // 2 * (self.rows - 1), slow=self.size ** 2))
        self._draw_tree()
        self._draw_sum(self.plus_ax, "plus", "low", 1)
        self._draw_sum(self.minus_ax, "minus", "high", -1)

    def _draw_tree(self):
        ax = self.tree_ax
        ax.clear()
        ax.set_xlim(-0.55, self.size - 0.45)
        ax.set_ylim(self.rows - 0.45, -0.55)
        ax.axis("off")
        # The cells of the current pair: two bins of the halves, two new bins above them.
        outlines = {}
        if self.pair:
            row, column = self.current["row"], self.current["column"]
            low, high = self.pair["low"], self.pair["high"]
            outlines = {(row, column + low): PROBE, (row, column + high): PROBE,
                        (row + 1, column + low): SIGNAL, (row + 1, column + high): ODD}
        blocks = [list(range(self.size))]
        for row in range(self.rows):
            width = self.size >> row
            for number, samples in enumerate(blocks):
                first = number * width
                active = self.current and (self.current["row"], self.current["column"]) == (row, first)
                ax.add_patch(plt.Rectangle((first - 0.46, row - 0.46), width - 0.08, 0.92, facecolor="none",
                                           edgecolor=INK if active else GRID, lw=1.6))
                for bin_number in range(width):
                    self._draw_cell(row, first + bin_number, bin_number, samples,
                                    outlines.get((row, first + bin_number)))
            blocks = [half for samples in blocks for half in (samples[0::2], samples[1::2])]

    def _draw_cell(self, row, column, bin_number, samples, outline):
        ax = self.tree_ax
        if outline:
            ax.add_patch(plt.Rectangle((column - 0.41, row - 0.41), 0.82, 0.82,
                                       facecolor="none", edgecolor=outline, lw=2))
        if len(samples) == 1:
            label = self.text["sample_short"].format(n=samples[0])
        elif row == 0:
            label = f"{self.mhz(bin_number):.1f}"
        else:
            label = self.text["bin_short"].format(bin=bin_number)
        if self.size > 8 and row > 0:
            # Narrow cells: only the number of the sample or of the bin.
            label = str(samples[0] if len(samples) == 1 else bin_number)
        ax.text(column, row - 0.29, label, color=outline or DIM, fontsize=9, ha="center", va="center")
        if (row, column) not in self.found:
            return
        i, q = self.found[row, column]
        length = math.hypot(i, q)
        # The longest arrow possible in this row reaches 22 % of the cell height, at any angle.
        box = ax.get_window_extent()
        narrow = (box.height / self.rows) / (box.width / self.size)
        reach = 0.22 / (self.strongest * len(samples))
        middle = row + 0.02
        ax.plot([column], [middle], "o", color=DIM, ms=3, zorder=3)
        if length > 1e-9:
            draw_arrow(ax, (column, middle), (column + i * reach * narrow, middle - q * reach),
                       outline or INK, 1.8, 9, zorder=4)
        ax.text(column, row + 0.33, f"{length:.2f}", color=INK if length > 1e-9 else DIM,
                fontsize=9, ha="center", va="center")

    def _draw_sum(self, ax, name, which, sign):
        ax.clear()
        ax.axis("off")
        if not self.pair:
            return
        even, odd = self.pair["even"], self.pair["odd"]
        end = (even[0] + sign * odd[0], even[1] + sign * odd[1])
        # Both drawings have the same scale and the same start point, with room for both chains.
        corners = [(0, 0), even, (even[0] + odd[0], even[1] + odd[1]), (even[0] - odd[0], even[1] - odd[1])]
        xs, ys = zip(*corners)
        box = ax.get_window_extent()
        half_height = 0.65 * max(max(ys) - min(ys), (max(xs) - min(xs)) * box.height / box.width, 1e-6)
        half_width = half_height * box.width / box.height
        middle_x, middle_y = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
        ax.set_xlim(middle_x - half_width, middle_x + half_width)
        ax.set_ylim(middle_y - half_height, middle_y + half_height)
        # Arrows on one line would hide each other: the odd one is then drawn a little to the side.
        side_x = side_y = 0.0
        lengths = math.hypot(*even) * math.hypot(*odd)
        if lengths > 1e-9 and abs(even[0] * odd[1] - even[1] * odd[0]) < 0.05 * lengths:
            shift = 0.22 * half_height / math.hypot(*even)
            side_x, side_y = even[1] * shift, -even[0] * shift
        # The new bin is a wide band under the two arrows that make it.
        if math.hypot(*end) > 1e-9:
            draw_arrow(ax, (0, 0), end, PROBE, 10, 30, zorder=2, alpha=0.6)
        if math.hypot(*even) > 1e-9:
            draw_arrow(ax, (0, 0), even, SIGNAL, 4, 18, zorder=3)
        if math.hypot(*odd) > 1e-9:
            draw_arrow(ax, (even[0] + side_x, even[1] + side_y), (end[0] + side_x, end[1] + side_y),
                       ODD, 4, 18, zorder=4)
        ax.plot([0], [0], "o", color=DIM, ms=6, zorder=5)
        ax.set_title(self.text[name].format(bin=self.pair[which], length=math.hypot(*end)),
                     color=PROBE, fontsize=10, loc="left")
