---
title: 2. From numbers to a spectrum: the FFT
lede: How software turns the stream of numbers from an SDR into a spectrum and a waterfall: what the FFT does and why it is fast.
short: 2. From numbers to a spectrum: the FFT
card: How software turns the stream of numbers from an SDR into a spectrum and a waterfall: NCO, mixer and sum, with Python code. Five simulators.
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

An ordinary radio picks a station with its tuned circuit, the electrical swing from lesson 1. A swing builds up only from pushes in its own rhythm. Each push adds energy in proportion to the force of the push times the speed of the swing. A push with the motion gives a plus, a push against it a minus. Pushes in step always go with the motion: all pluses, and the energy builds up. Pushes in another rhythm go with the motion for a while, then against it: the pluses and minuses cancel.

The software does the same with numbers. It computes the swing's speed from a formula, so this wave is clean, with no noise. Such a wave is called an NCO (numerically controlled oscillator). Each sample is a push. The software multiplies the sample by the NCO's value at the same moment, and the product is the energy of one push. Then it adds up the products of the whole block. A big sum means there is a station at the NCO frequency. This is the mixer from lesson 1, only in numbers, and the NCO plays the heterodyne.

An example with 4 samples. Station A, on 101.2 MHz, is 1.2 MHz from the heterodyne. At 2.4 million samples per second it flips sign at every sample: +1, −1, +1, −1. Station B, on 100.6 MHz, is half as far from the heterodyne and half as strong: +0.5, +0.5, −0.5, −0.5. The SDR outputs only their sum: +1.5, −0.5, +0.5, −1.5.

- NCO at A's frequency: +1, −1, +1, −1. Products: +1.5, +0.5, +0.5, +1.5. Sum 4.
- NCO at B's frequency: +1, +1, −1, −1. Products: +1.5, −0.5, −0.5, +1.5. Sum 2.

The software never saw A or B on its own, yet the sums 4 and 2 are exactly their strengths, 1 and 0.5, times 4 samples. The mix needs no untangling: when two people push a swing together, the energy from the joint push is the sum of the energies from each. In numbers: (A + B) × NCO = A × NCO + B × NCO. From A the products are +1, +1, +1, +1: A pushes in step with the NCO, contribution 4. From B the products are +0.5, −0.5, −0.5, +0.5: B pushes with the motion, then against it, contribution 0. Noise pushes at random, and its pluses and minuses mostly cancel too. So the sum is the simplest filter: of all frequencies, it lets through one, the NCO frequency.

One flaw remains: the timing of the pushes matters. In step, the sum is big and positive; opposite, big and negative. Shifted by a quarter swing, the pushes also go against the motion, then with it, and the pluses and minuses cancel. So even a station exactly at the NCO frequency gives a sum of 0. This is the same flaw of a single mixer as in lesson 1, and the same I and Q pair cures it, as shown below.

The simulator below goes through the same 4 samples one at a time. The rows A × NCO and B × NCO show each station's contribution, which the software itself never sees.

{{widget fft-probe | Simulator: NCO, mixer and sum}}

What to look for. With the NCO at A's frequency, every product from A is +1, and A's contribution grows by 1 at every sample. The products from B go plus, minus, minus, plus and cancel. With the NCO at B's frequency it is the other way round: the sum is 2, all of it from B. Shifted by a quarter swing, the NCO is still at B's frequency, yet the sum is 0: this is the flaw.

Hardware engineers call multiplying and adding to a sum a MAC (multiply-accumulate). Signal-processing chips have dedicated circuits for it.

In essence the NCO is a function: value = cos(2π · f · t). Here f is the frequency being checked, counted from the heterodyne: for a station on 100.5 MHz it is 100.5 − 100.0 = 0.5 MHz. t is the time of the sample from the start of the block: the first sample has t = 0, the second 0.417 µs, the third 0.834 µs, and so on. The factor 2π is one full turn: every swing the wave goes once around a circle. Example: the second sample, t = 0.417 µs, f · t = 0.208 of a turn, value cos(2π · 0.208) = +0.26.

On the real air there are far more steps: a block of 1024 samples means 1024 multiplications for one frequency. The station on 100.5 MHz stays in step with an NCO at 0.5 MHz and builds a big sum. A station on 100.7 MHz is in step for a while, then out of step, and its sum stays near zero. The block size is called the FFT size, and it matters a lot; [lesson 3](03-sdr-specs.html#sec-2) explains why.

Real samples are (I, Q) pairs, so the NCO has two outputs too, I and Q. Lesson 1 draws an (I, Q) pair as a dot turning around the centre. The station on 100.5 MHz turns it anticlockwise, half a million turns per second. An NCO at 0.5 MHz turns the dot back by its own angle at every sample. For this station the two turns cancel, and the dot stands still. So every sample adds the same arrow to the sum, and the sum grows. The dots of other stations keep turning after the turn back, and their arrows cancel.

The height of the bar is the length of the summed arrow, like the station strength in lesson 1. If the turned I values add up to A and the turned Q values to B, the height is √(A² + B²). So it is never negative, and a station shifted against the NCO does not drop to zero.

The FFT does this for 1024 frequencies at once. Each bin has its own NCO, and neighbouring NCOs sit 2.34 kHz apart, because 2.4 MHz / 1024 = 2.34 kHz. The NCO frequency comes from the bin number k: f = k × 2.34 kHz. Bin 0 is the heterodyne frequency, 100.0000 MHz, bin 1 is 100.0023 MHz, and so on upwards. Bins 512 to 1023 lie below the heterodyne: bin 1023 is 99.9977 MHz. The distance between neighbouring bins is called the bin width; spectrum analysers call it the RBW (resolution bandwidth). So the FFT works like a thousand radios side by side, each tuned to its own frequency, from 98.8 to 101.2 MHz. Hardware engineers call such a row a filter bank. The figure follows one block from the stream to the screen.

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

The inner loop is a dot product of the block with the NCO wave: a similarity score between them. Bins 512 and up land below the heterodyne by themselves: an NCO that turns the dot almost a full turn per sample is the same as one that turns it a little the other way. This code makes 1024 × 1024 ≈ 1 million turns per block. The FFT gives exactly the same bins faster; “Why it's called fast” below explains how.

The simulator below runs the FFT on a stream of samples. The heterodyne is on 100.0 MHz, and the window holds the same three stations plus a fourth, weak one on 100.3 MHz. The slider moves the block along a 6.8 ms stream.

{{widget raw-stream | Simulator: raw stream vs spectrum}}

What to look for. The scribble changes at every position of the block, but the spectrum stays the same: the stations stay where they are. The weak station on 100.3 MHz can’t be seen in the scribble at all, yet the spectrum shows a clear peak.

## 4. Why it's called “fast”

The thousand bins could be computed one by one, as in the code above. But that's expensive: 1024 bins × 1024 samples is about 1 million multiplications per block.

The FFT gets the same bins by divide and conquer. The block is split in two by sample number: the even ones (first, third, fifth…) and the odd ones (second, fourth…). Each half is a block of 512 samples, and its own bins are computed. Then the 1024 bins of the whole block are assembled from the two halves, and that is cheap. Each bin of the whole block is the bin of the even half plus the bin of the odd half turned by a known angle: the odd samples sit one step later. And bins k and k + 512 use the same two halves, only with one of them flipped in sign.

Each half is split the same way, then again, down to blocks of one sample. From 1024 to 1 takes ten splits, because 1024 = 2¹⁰. Each level costs about 1024 multiplications, so the total is 1024 × 10 ≈ 10 thousand instead of a million: about 100 times less work. In programmer terms it is the same trick as merge sort: N log N instead of N².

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
