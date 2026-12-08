---
title: 2. From numbers to a spectrum: the FFT
lede: How software turns the stream of numbers from an SDR into a spectrum and a waterfall: what the FFT does and why it is fast.
short: 2. From numbers to a spectrum: the FFT
card: How software turns the stream of numbers from an SDR into a spectrum and a waterfall: NCO, mixer and sum, with Python code. Seven simulators.
---

An SDR (software-defined radio) is a radio receiver that hands raw samples to a computer, where software does the rest. [Lesson 1](01-radio-and-sdr.html) explains how the SDR's hardware turns radio waves into these numbers. This lesson follows the numbers further and shows how software turns them into a spectrum and a waterfall. The main tool here is the FFT (fast Fourier transform).

## 1. Why an FFT is needed at all

An SDR outputs not a list of stations but a stream of numbers. Each number is the sum of all stations in the window at one moment. Plotted over time, these numbers are a scribble. The top row of the figure is 20 µs of such a stream.

{{figure scribble}}

In fact this scribble holds three FM stations and noise, the lower rows of the figure. The strongest station is on 100.5 MHz, a weaker one on 100.7 MHz, the weakest on 99.6 MHz. But only the top row leaves the SDR; the lower rows are never recorded. The scribble doesn't show how many stations it holds, at which frequencies, or how strong they are. The FFT solves exactly this problem. It takes a stretch of the stream and splits it back into frequencies: this much signal at 99.6 MHz, this much at 100.5 MHz, and so on. That is the bottom row of the figure: one peak per station. And it does so for every frequency in the window at once, thousands of times per second.

Here is what that stream looks like up close. What reaches the computer over USB is plain bytes, each a whole number from 0 to 255. The bytes come in pairs: the first is the output of the I mixer, the second of the Q mixer, the two mixers from lesson 1. Subtracting the middle of the scale, 127.5, and dividing by 127.5 turns each byte into a voltage from −1 to +1. Such a pair of voltages, measured at one moment, is one sample. This is the RTL-SDR built on the R820T2 and RTL2832U chips, the same one as in lesson 1. Its window is 2.4 MHz wide. The window width is set by the speed of the ADC: 2.4 million samples per second give a 2.4 MHz window. So a sample arrives every 0.417 µs: 1 second / 2,400,000 = 0.417 µs. That makes 2.4 million samples, or 4.8 million bytes, every second. The figure shows the first eight bytes and the four samples they make.

{{figure samples}}

In programmer terms, the stream is a byte array `uint8[2*N]`, where N is the number of samples and I and Q take turns: I, Q, I, Q… In the figure N = 4, so there are 8 bytes. For one second N = 2,400,000, so there are 4,800,000 bytes. Programs often pack each (I, Q) pair into one complex number; then the stream is an array of N complex numbers, one per sample.

Each sample is the sum of everything inside the window at that instant. Take sample 1 and its I value. With the heterodyne at 100.0 MHz, three FM stations and the noise each add their own share at that moment:

- station on 100.5 MHz: +0.20
- station on 100.7 MHz: −0.09
- station on 99.6 MHz: +0.05
- noise: −0.02
- the SDR outputs the total: **+0.14**

The four parts are never recorded, only the total. Plotted over time, such totals look like a random scribble. The simulator below takes the stream apart one sample at a time. The slider picks the sample; tapping a row switches that station off.

{{widget sample-sum | Simulator: one sample, taken apart}}

What to look for. Each bar is one station’s share in the chosen sample, and the bottom row is their sum: the only number the SDR outputs. Switching a station off moves every dot in the stream, but nothing in the numbers says which station is missing.

A list of “this much signal at each frequency” is called a spectrum, and every row of the waterfall is one spectrum. Software builds it from the samples with the FFT.

Described as a function, the FFT has this contract. The input is a block: 1024 samples in a row, ordered by time, that is 2048 bytes and 0.43 ms of signal. The output is 1024 numbers, now ordered by frequency. Each such number is called a bin and becomes one bar of the spectrum: how strong the signal is at that frequency. The 2.4 MHz window is shared equally among the 1024 bins, 2.34 kHz per bin. This is not compression: 1024 samples go in, 1024 bins come out, and only the order changes, from “what was there at each moment” to “what is there at each frequency”. A bigger block gives narrower bins but lasts longer; [lesson 3](03-sdr-specs.html#sec-2) explains why that matters. The next block gives the next 1024 bins and the next row of the waterfall. The next two parts assemble the FFT from familiar pieces: the tuning dial of an ordinary radio, and the mixer from lesson 1.

> Stream of samples → block of 1024 samples → FFT → 1024 bins → one waterfall row.

A spectrum is a line. It shows how strong the signal is at each frequency. Across is frequency, up is signal strength. A spectrum has no time axis: it is a photo of the air at one moment, or more exactly over the 0.43 ms of one block.

{{figure spectrum}}

A waterfall is a video made of such photos. Each new spectrum is painted: signal strength becomes a colour instead of the height of the line, from dark blue for weak to yellow and white for strong. That turns the spectrum into one thin row. The new row goes on top, and the older rows move down. So in a waterfall, across is the same frequency, down is time, and signal strength is colour. A waterfall is also called a spectrogram.

The simulator below builds a waterfall row by row. The time slider adds rows; the Play button does it by itself.

{{widget block-waterfall | Simulator: from blocks to a waterfall}}

What to look for. The three FM stations are on all the time, so they draw vertical stripes down the waterfall. At 1 s a weak transmitter on 100.3 MHz switches on: a small hump appears in the spectrum at the top, and a new stripe grows down the waterfall. At 2 s it switches off, and the stripe ends.

## 2. One frequency at a time: the tuning dial

An ordinary FM radio already solves part of this problem. Its dial is set to one frequency, say 100.5 MHz. The radio's circuit responds only to waves at 100.5 MHz, and every other station cancels out inside it, as lesson 1 explains. That's why only one station is heard. Turning the dial checks another frequency.

Turning the dial slowly across the whole band and noting the loudness at each position gives a spectrum, point by point. Early spectrum analyzers worked exactly like that.

{{widget tuning-dial | Simulator: tuning dial vs FFT}}

What to look for. With the sound on, the hiss gives way to a station as the dial comes close, and the meter rises with it. Between stations there is only hiss. Each dial position leaves a dot, so the dial draws the spectrum point by point. Once the whole band has been tried, the FFT line appears: the same shape, drawn in one go from the same samples. The next part explains how the FFT does it.

## 3. Inside one radio: NCO, mixer and sum

The FFT's task is to find how much signal there is at every frequency. The samples hold no separate stations: each sample is already the sum of all stations and noise. It is simpler to start with one frequency, and the FFT then does the same for 1024 frequencies at once.

In films, the wheels of a moving car sometimes seem to stand still or even turn backwards. A camera takes separate frames and records nothing between them. The same happened with the clock in lesson 1: in photos taken once an hour its minute hand seems to stand still. Photographed every 55 minutes, the hand is 5 minutes further back in each photo than in the last, and it seems to go backwards.

An SDR takes frames too: its samples, 2.4 million per second. Each sample is a pair (I, Q), and a pair is easy to draw as one dot: I goes to the right, Q goes up. Take the station on 100.5 MHz from lesson 1, with the heterodyne on 100.0 MHz. In step, I is +40 and Q is 0: the dot is on the right. After 0.5 µs I is 0 and Q is +40: the dot is at the top. After 1 µs it is on the left, after 1.5 µs at the bottom, and after 2 µs on the right again. So a station is a dot turning around the centre. Its distance from the centre, √(I² + Q²), is the station's strength, and the speed of the turn is the station's distance from the heterodyne.

The station on 100.5 MHz turns anticlockwise, half a million turns per second. Between two samples, 0.417 µs apart, it turns 0.21 of a turn, that is 75°. The station on 100.7 MHz turns 105° per sample. Stations below the heterodyne turn clockwise: the one on 99.6 MHz turns 60° per sample the other way.

Software can do what a camera can't: turn each frame back by a chosen angle. It computes a dot of its own from a formula, turning at a chosen speed, and a computed dot has no noise. This dot is called the NCO (numerically controlled oscillator). At every sample, the software turns the sample's dot back by the NCO's angle at that moment. An NCO at 0.5 MHz turns 75° per sample, so the first sample is turned back by 0°, the second by 75°, the third by 150°, and so on. The station on 100.5 MHz now stands still in every frame, like the clock photographed once an hour. The station on 100.7 MHz still turns, by 105° − 75° = 30° per sample. Turning back does the job of the mixer from lesson 1, in numbers: the mixer moved 100.5 MHz down to 0.5 MHz, and the NCO moves 0.5 MHz down to zero.

{{widget nco-frames | Simulator: the NCO turns each sample back}}

What to look for. With the NCO on the station's frequency, the bottom row stands still: every frame shows the dot in the same place. With the NCO one step higher, on 100.6 MHz, it turns 90° per sample, 15° more than the station on 100.5 MHz, and the turned dot slowly goes backwards. A station below the heterodyne turns the other way, and an NCO on its frequency stops it just the same.

Then the software adds up the turned samples of the whole block. Each turned sample is an arrow from the centre to its dot, and adding arrows means laying them head to tail. The arrows of the frozen station all point the same way and make a straight line. With arrows of length 1, a block of 1024 samples makes a line 1024 long. The arrows of the station on 100.7 MHz turn 30° each, so their chain curls into a circle every 12 samples and never gets more than 4 arrow lengths from its start. The bar of the spectrum is the distance from the start of the chain to its end: about 1024 for the frozen station, less than 4 for the other. The number of samples in a block is called the FFT size; [lesson 3](03-sdr-specs.html#sec-2) explains why it matters a lot.

The software never sees the stations apart: each sample is one arrow, the sum of the arrows of all stations and the noise. That doesn't matter, because arrows laid head to tail end at the same point in any order. So the chain of the samples ends where the chains of the separate stations would end, laid one after another. The arrows of the noise point in random directions, and its chain wanders: for 1024 arrows of length 1 it ends only about 32 from its start. So the sum is the simplest filter: of all frequencies, it lets through one, the NCO frequency.

Where the frozen dot stands doesn't matter: a straight chain is just as long in any direction. In code, the end of the chain is the pair (sum of the turned I values, sum of the turned Q values), and the bar height is its distance from the start, √(I² + Q²), just like the strength of a station.

{{widget nco-chain | Simulator: the sum as a chain of arrows}}

What to look for. Each station's chain has the colour of its button. With the NCO off a station's frequency, that station's chain curls up and comes back to its start, so it adds nothing to the bar. With the NCO on it, the chain runs straight, and its length is that station's bar. Only the grey chain of the noise doesn't come back: it makes the low bars between the stations.

Hardware engineers call this turn-and-add step a MAC (multiply-accumulate): turning a dot takes a few multiplications, as the code below shows. Signal-processing chips have dedicated circuits for it.

In essence the NCO is a formula for its angle: angle = 2π · f · t. Here f is the frequency being checked, counted from the heterodyne: for a station on 100.5 MHz it is 100.5 − 100.0 = 0.5 MHz. t is the time of the sample from the start of the block: the first sample has t = 0, the second 0.417 µs, the third 0.834 µs, and so on. The factor 2π is one full turn. Example: the second sample, t = 0.417 µs, f · t = 0.208 of a turn, that is 75°.

The FFT does this for 1024 frequencies at once. Each bin has its own NCO, and neighbouring NCOs sit 2.34 kHz apart, because 2.4 MHz / 1024 = 2.34 kHz. The NCO frequency comes from the bin number k: f = k × 2.34 kHz. Bin 0 is the heterodyne frequency, 100.0000 MHz, bin 1 is 100.0023 MHz, and so on upwards. The NCO of bin k turns k/1024 of a turn per sample, so the NCOs from bin 512 up turn half a turn or more. Like the clock photographed every 55 minutes, they seem to turn backwards: bin 853 turns about 300° per sample, which looks exactly like 60° backwards, the speed of the station on 99.6 MHz. So bins 512 to 1023 lie below the heterodyne: bin 1023 is 99.9977 MHz. The distance between neighbouring bins is called the bin width; spectrum analysers call it the RBW (resolution bandwidth). So the FFT works like a thousand radios side by side, each tuned to its own frequency, from 98.8 to 101.2 MHz. Hardware engineers call such a row a filter bank. The figure follows one block from the stream to the screen.

{{figure block-to-waterfall}}

In programmer terms the whole computation is two nested loops. Here it is in Python, with no tricks. The input is the I and Q of one block, the output is the heights of the 1024 bars:

```python
import math

FFT_SIZE = 1024
SAMPLES_PER_SECOND = 2_400_000
BIN_WIDTH = SAMPLES_PER_SECOND / FFT_SIZE  # 2343.75 Hz


def slow_fft(block_i, block_q):
    bins = []
    for bin_number in range(FFT_SIZE):
        nco_frequency = bin_number * BIN_WIDTH
        sum_i = 0.0
        sum_q = 0.0

        for sample_number in range(FFT_SIZE):
            sample_time = sample_number / SAMPLES_PER_SECOND
            nco_angle = 2 * math.pi * nco_frequency * sample_time

            # Turn the (I, Q) dot back by the NCO angle.
            i = block_i[sample_number]
            q = block_q[sample_number]
            turned_i = i * math.cos(nco_angle) + q * math.sin(nco_angle)
            turned_q = q * math.cos(nco_angle) - i * math.sin(nco_angle)

            # MAC: add the turned dot to the sum.
            sum_i += turned_i
            sum_q += turned_q

        bar_height = math.sqrt(sum_i ** 2 + sum_q ** 2)
        bins.append(bar_height)

    return bins
```

The inner loop is a dot product of the block with the NCO wave: a similarity score between them. This code makes 1024 × 1024 ≈ 1 million turns per block. The FFT gives exactly the same bins faster; “Why it's called fast” below explains how.

The simulator below runs the FFT on a stream of samples. The heterodyne is on 100.0 MHz, and the window holds the same three stations plus a fourth, weak one on 100.3 MHz. The slider moves the block along a 6.8 ms stream.

{{widget raw-stream | Simulator: raw stream vs spectrum}}

What to look for. The scribble changes at every position of the block, but the spectrum stays the same: the stations stay where they are. The weak station on 100.3 MHz can’t be seen in the scribble at all, yet the spectrum shows a clear peak.

## 4. Why it's called “fast”

The thousand bins could be computed one by one, as in the code above. But that's expensive: 1024 bins × 1024 samples is about 1 million multiplications per block.

The FFT saves work with the clock effect from part 3. The even samples of a block, the first, third, fifth and so on (numbers 0, 2, 4… in the code), are frames taken half as often: 1.2 million per second. In such frames, two frequencies 1.2 MHz apart look the same. Between two of these frames the faster dot makes exactly one extra turn, and a full turn can't be seen, like the minute hand photographed every hour.

An example with 8 samples. The station on 100.6 MHz is 0.6 MHz above the heterodyne, so its dot turns 90° per sample: 0°, 90°, 180°, 270°, 0°, 90°, 180°, 270°. The station on 99.4 MHz is 0.6 MHz below and turns the other way: 0°, 270°, 180°, 90°, 0°, 270°, 180°, 90°. In the even samples both read 0°, 180°, 0°, 180°, so nothing tells them apart. In the odd samples they are opposite: 90° against 270°, then 270° against 90°.

The NCOs of these two bins differ in the same way: equal on the even samples, opposite on the odd ones. So the software turns the samples back with the NCO on 100.6 MHz only, and adds up the even and the odd samples separately. The bin at 100.6 MHz is the even sum plus the odd sum. The bin at 99.4 MHz is the even sum minus the odd sum, because its NCO is opposite on the odd samples. For the station on 100.6 MHz both sums are 4, so its own bin gets 4 + 4 = 8 and the other bin 4 − 4 = 0. In a block of 1024 such pairs are bins k and k + 512, always 1.2 MHz apart.

{{widget fft-halves | Simulator: two sums, two bins}}

What to look for. Switching the station between 100.6 and 99.4 MHz changes nothing in the even samples; only the odd ones flip. The even sum stays the same, the odd sum changes sign, and the 8 moves from one bin to the other.

Both sums are themselves bins of half blocks. The even sum is a bin of the even samples on their own. The odd sum is a bin of the odd samples, turned back by one more step of the NCO, because they come one sample later. So the FFT computes the bins of the two halves, 512 each, and gets the 1024 bins of the block with one addition and one subtraction per pair.

Each half is split the same way, then again, down to blocks of one sample. From 1024 to 1 takes ten splits, because 1024 = 2¹⁰. Each level costs about 1024 multiplications, so the total is 1024 × 10 ≈ 10 thousand instead of a million: about 100 times less work. In programmer terms it is divide and conquer, the same trick as merge sort: N log N instead of N².

Here is the same calculation in Python, now fast. The input and output are the same as in slow_fft above, and so are the bins. The NCO of bin 1, at 2.34 kHz, makes exactly one turn per block, because a block lasts 1024 / 2.4 MHz = 0.427 ms. So the NCO of bin k makes k turns per block, and the code needs only the bin number and the block size. The function bin_sums is recursive: it calls itself for the two halves until a single sample is left:

```python
import math


def turn_back(i, q, angle):
    # Turn the (I, Q) dot back by the angle, as in slow_fft.
    turned_i = i * math.cos(angle) + q * math.sin(angle)
    turned_q = q * math.cos(angle) - i * math.sin(angle)
    return turned_i, turned_q


def bin_sums(block_i, block_q):
    # The I and Q sums of every bin of the block: the same sums slow_fft makes.
    size = len(block_i)
    if size == 1:
        # One sample: its only bin is the sample itself.
        return block_i, block_q

    # Divide: even samples (numbers 0, 2, 4, …) and odd samples (1, 3, 5, …).
    # [0::2] takes every second item from item 0, [1::2] from item 1.
    even_i, even_q = bin_sums(block_i[0::2], block_q[0::2])
    odd_i, odd_q = bin_sums(block_i[1::2], block_q[1::2])

    # Conquer: build the bins of the whole block from the bins of the halves.
    half = size // 2
    sums_i = [0.0] * size
    sums_q = [0.0] * size
    for bin_number in range(half):
        # The NCO of this bin makes bin_number full turns over the block,
        # so from one step to the next it turns bin_number / size of a turn.
        # The odd samples come one step later: turn them back by that angle.
        step_angle = 2 * math.pi * bin_number / size
        odd_turned_i, odd_turned_q = turn_back(odd_i[bin_number], odd_q[bin_number], step_angle)

        sums_i[bin_number] = even_i[bin_number] + odd_turned_i
        sums_q[bin_number] = even_q[bin_number] + odd_turned_q

        # The NCO of bin (bin_number + half) turns half a turn more every step.
        # On the even samples that adds whole turns, on the odd ones a sign flip.
        sums_i[bin_number + half] = even_i[bin_number] - odd_turned_i
        sums_q[bin_number + half] = even_q[bin_number] - odd_turned_q

    return sums_i, sums_q


def fast_fft(block_i, block_q):
    # The block size must be a power of two: 1024 = 2¹⁰.
    sums_i, sums_q = bin_sums(block_i, block_q)
    bins = []
    for sum_i, sum_q in zip(sums_i, sums_q):
        bar_height = math.sqrt(sum_i ** 2 + sum_q ** 2)
        bins.append(bar_height)
    return bins
```

Two names are worth telling apart here. The DFT (discrete Fourier transform) is the computation itself, the slow loop from the code above. The FFT is an algorithm that gives exactly the same result, with no approximation: it throws nothing away, it just never computes the same thing twice. The gain grows with the block size: for 1024 samples there is about 100 times less work, for 65,536 about 4,000 times less.

In real time that's the whole difference. A HackRF, an open-source SDR with a 20 MHz window, delivers 20 million samples per second, about 20 thousand blocks every second. Done directly, that's about 20 billion multiplications per second, more than a laptop can keep up with. With the FFT it's about 200 million, which a laptop handles easily.

Lesson 3 builds on this: the SDR specs, such as bandwidth, FFT size, ADC bits and gain, and how each one changes the picture on the screen.
