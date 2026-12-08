---
title: 2. From numbers to a spectrum: the FFT
lede: How software turns the stream of numbers from an SDR into a spectrum and a waterfall: what the FFT does and why it is fast.
short: 2. From numbers to a spectrum: the FFT
card: How software turns the stream of numbers from an SDR into a spectrum and a waterfall, and why the FFT is fast. Four simulators, and two Python notebooks to step through the code.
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

## 3. Inside the FFT: one sum per frequency

Software can do the work of the dial with numbers alone, on samples that are already recorded. It repeats the trick of the mixer from lesson 1. There the heterodyne set the rhythm: the mixer passed the voltage or flipped it, and the results were added up. In step with the heterodyne, the station gave a big sum. Out of step, pluses and minuses cancelled out.

In software a wave computed from a formula sets the rhythm. It is called the NCO (numerically controlled oscillator), and it can have any frequency. To check one frequency, the software sets the NCO to it, goes through all the samples of the block and adds them up in the rhythm of the NCO.

A tiny example with a block of 4 samples: +1, −1, +1, −1. Where the NCO is above zero, the sample is added as it is. Where the NCO is below zero, the sample is flipped first.

- **The NCO has the same rhythm:** plus, minus, plus, minus. The flips turn both −1 into +1. The sum is 1 + 1 + 1 + 1 = **4**. There is a station at this frequency.
- **The NCO is twice as slow:** plus, plus, minus, minus. The sum is 1 − 1 − 1 + 1 = **0**. There is no station at this frequency.

A real block has 1024 samples, so the difference is much bigger. A station on the frequency of the NCO stays in step through the whole block, and every sample makes the sum bigger. A station on another frequency keeps running ahead or falling behind, and its samples cancel out. Noise has no rhythm, so it cancels out almost completely. The size of the sum is the height of one bar of the spectrum.

As in lesson 1, there are two sums, I and Q. Thanks to them a station that is a quarter of a swing off the NCO is not lost.

The FFT gives this result for 1024 frequencies at once. Each bin has its own NCO and its own sum. Neighbouring NCOs are 2.34 kHz apart, because 2.4 MHz / 1024 = 2.34 kHz. This distance is called the bin width; spectrum analysers call it the RBW (resolution bandwidth). So the FFT works like a thousand radios side by side, each tuned to its own frequency, from 98.8 to 101.2 MHz. Hardware engineers call such a row a filter bank. The number of samples in a block is called the FFT size; [lesson 3](03-sdr-specs.html#sec-2) explains why it matters a lot. The figure follows one block from the stream to the screen.

{{figure block-to-waterfall}}

The simulator below runs the FFT on a stream of samples. The heterodyne is on 100.0 MHz, and the window holds the same three stations plus a fourth, weak one on 100.3 MHz. The slider moves the block along a 6.8 ms stream.

{{widget raw-stream | Simulator: raw stream vs spectrum}}

What to look for. The scribble changes at every position of the block, but the spectrum stays the same: the stations stay where they are. The weak station on 100.3 MHz can’t be seen in the scribble at all, yet the spectrum shows a clear peak.

## 4. Why it's called “fast”

The thousand sums could be computed one by one: 1024 bins × 1024 samples is about 1 million steps per block. That is the slow way.

The fast way uses the fact that many of these steps repeat. The FFT splits the block into two halves: every second sample goes into one half, the rest into the other. It computes the bins of each half separately and then joins them. One bin of the first half and one bin of the second give two bins of the whole block: one by addition, the other by subtraction. So the same work serves two bins.

Two halves of 512 samples cost 2 × 512 × 512, about half a million steps: already half the work. But each half can be split the same way, then again, down to blocks of one sample. From 1024 to 1 takes ten splits. Each level costs about 1024 steps, so the total is 1024 × 10 ≈ 10 thousand instead of a million: about 100 times less work. In programmer terms it is divide and conquer, the same trick as merge sort: N log N instead of N².

Two names are worth telling apart here. The DFT (discrete Fourier transform) is the computation itself: one sum per frequency. The FFT is a fast algorithm for it. The result is exactly the same: the FFT throws nothing away, it just never computes the same thing twice. The gain grows with the block size: for 1024 samples there is about 100 times less work, for 65,536 about 4,000 times less.

In real time that's the whole difference. A HackRF, an open-source SDR with a 20 MHz window, delivers 20 million samples per second, about 20 thousand blocks every second. Done the slow way, that's about 20 billion steps per second, more than a laptop can keep up with. With the FFT it's about 200 million, which a laptop handles easily.

## 5. Under the hood: the code

The parts above are enough to read a spectrum and to go on to lesson 3. How exactly the sums are computed is easiest to see in code that runs step by step. There are two notebooks for that. A notebook is a page where text stands next to Python code that can be run. Both work on a block of 8 samples, so every number can be followed.

- **[The slow FFT](https://github.com/cafanasyev/rf-tutorial/blob/master/notebooks/slow-fft.en.ipynb).** Two nested loops: for every bin, for every sample. It shows the NCO, the sum and how a bar of the spectrum grows.
- **[The fast FFT](https://github.com/cafanasyev/rf-tutorial/blob/master/notebooks/fast-fft.en.ipynb).** The same bars from two halves. It shows how the block is split and how one addition and one subtraction give two bins.

The links above show the notebooks for reading. To run them, nothing has to be installed: GitHub Codespaces opens them in VS Code, a code editor, right in the browser. It needs a GitHub account; a free one includes a monthly number of hours.

1. Open **[the notebooks in GitHub Codespaces](https://codespaces.new/cafanasyev/rf-tutorial?quickstart=1)** and confirm with the green button. The first start takes a few minutes.
2. Run the cells from the top with Shift+Enter. If VS Code asks for a kernel, the program that runs the code, choose Python Environments and the Python it recommends.
3. At the function, set a breakpoint: a click to the left of a line puts a red dot there, and the code will stop at that line.
4. Choose Debug Cell in the menu next to the run button of the cell. The code stops at the breakpoint, the Variables panel shows every number, and the picture under the cell shows the current step.
5. Press F10 to go one line further, or F5 to go to the next stop.

Each notebook says which line to stop at and what to look for.

Lesson 3 builds on this: the SDR specs, such as bandwidth, FFT size, ADC bits and gain, and how each one changes the picture on the screen.
