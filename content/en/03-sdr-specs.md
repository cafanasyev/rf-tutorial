---
title: 3. SDR specs, the intuitive way
lede: Which specs actually matter, and how each one changes the picture on a waterfall. No fluff, just the 20% that explains 80%.
short: 3. SDR specs
card: Bandwidth, FFT size, ADC bits, gain, crystal and filters, explained with a camera analogy. Four simulators.
---

An SDR (software-defined radio) is a radio receiver that hands raw samples to a computer, where software does the rest. One analogy covers everything: an SDR is a camera that photographs the radio spectrum. The waterfall is its video feed: frequency runs left to right, time runs top to bottom (newest at the top), and color is signal strength.

[Lesson 1](01-radio-and-sdr.html) explains how radio works and what is inside an SDR: the heterodyne, the crystal and the ADC. [Lesson 2](02-fft.html) explains how software turns the numbers into a spectrum and a waterfall. This lesson builds on both.

A signal is recognized by three things: its width, its shape and how it behaves over time (always on, blinking in bursts, hopping, drifting). Every SDR spec either reveals these clues or hides them.

| SDR spec | In a camera | What it decides |
|---|---|---|
| Bandwidth (MS/s, million samples per second) | frame width | how much spectrum is visible at once |
| FFT (fast Fourier transform) size | shutter speed | sharp in frequency or sharp in time |
| ADC (analog-to-digital converter) bits | sensor | whether a weak signal shows up next to a strong one |
| Gain | ISO (light sensitivity) | brightness, and overexposure when pushed too far |
| Clock accuracy (ppm, parts per million) | tripod | whether the picture drifts |
| Antenna and filters | lens | what gets inside at all |

Only one row is not about the receiver itself: FFT size. The FFT is computed by the program on the computer, and its size is a setting of that program. The rest is done by the receiver. The program sets the bandwidth and gain too, but only within what the hardware allows.

## 1. Bandwidth is the frame width

The range on the box, like “24 MHz – 1.7 GHz”, is where the camera can point. How much it sees at once is the bandwidth: about 2.4 MHz for an RTL-SDR (a cheap USB dongle built on a TV-tuner chip), about 20 MHz for a HackRF (an open-source SDR that can also transmit). Marketing loves to blur these two numbers together.

MS/s means millions of samples per second: the ADC speed from lesson 1. It sets the window width. At 2.4 MS/s the ADC follows waves up to 1.2 MHz on each side of the heterodyne, so the window is 2.4 MHz wide. In programmer terms, it's the stream's throughput.

**Gotcha:** a wider window doesn't mean more detail. It means less. The screen has a fixed number of pixels, so the wider the window, the more hertz land on each pixel. Detail comes from zooming in. A window can always be narrowed, but never widened past the hardware maximum.

The simulator below shows the same slice of spectrum in three windows. The receiver is tuned to 446 MHz, where licence-free walkie-talkies (PMR446) live, and the ruler under the waterfall shows the frequency in MHz. The strip at the very bottom is the whole 20 MHz band, and its frame marks the part currently on screen.

{{widget window-width | Simulator: window width}}

What to look for. At 20 MHz the wide signal is visible whole, but the walkie-talkies are a single hair. At 2.4 MHz the wide signal doesn't fit: what's left of it looks like a raised noise floor. At 200 kHz the walkie-talkies separate, and it's clear who talks when.

## 2. FFT size is the shutter speed

[Lesson 2](02-fft.html) shows how the FFT turns a block of samples into bins: each bin is its own NCO and its own sum. How many samples a block holds is set by the FFT size, a setting of the program. A bigger block gives narrower bins but lasts longer. So the FFT size works like shutter speed: the bigger the block, the sharper the picture in frequency, and the more anything fast is smeared in time.

Two NCOs with close frequencies show why. Take one at 100.500 MHz, one at 100.501 MHz, 1 kHz apart, and a station at exactly 100.500 MHz. Both NCOs start in step with the station. The second one slowly runs ahead, by a full swing every millisecond.

- Over 0.1 ms it runs ahead by only a tenth of a swing. Both NCOs stay almost in step and both build a big sum. The two bins (bars) look the same.
- Over 1 ms it runs ahead by a full swing: in step at the start and end, out of step in the middle. In its sum the samples cancel out, and only the 100.500 MHz bin stays tall.

So separating signals 1 kHz apart takes about 1 ms of samples. This is physics, and no hardware gets around it:

> Telling apart details X Hz wide takes 1/X seconds of listening. 1 kHz takes 1 ms. 100 Hz takes 10 ms. 1 Hz takes a full second.

On the air: FM stations sit 200 kHz apart, so 5 µs of samples is enough to separate them. Ham radio Morse code (CW) signals can sit 100 Hz apart, and separating them takes 10 ms.

- Large FFT: sharp in frequency, but anything fast gets smeared.
- Small FFT: sharp in time, but neighboring signals merge.

In programmer terms, it's an aggregation window: the bigger it is, the more accurate the stats, but events inside the window blur into one.

The simulator below uses slow waves, so the timing is easy to see. It cuts a block out of a 4-second stream and shows that block's bins. The stream holds a 5 Hz and a 7 Hz wave, 2 Hz apart, plus a short 25 Hz burst in the middle. By the rule above, separating them takes about half a second of samples.

{{widget fft-block | Simulator: block size}}

What to look for. At 16 samples each bin is 6 Hz wide, so 5 Hz and 7 Hz land in one lump, but the burst shows up only while the block sits on it. At 256 samples the 5 Hz and 7 Hz peaks are cleanly apart, but the block is 2.5 seconds long: the burst is always partly inside, and there's no telling when it happened.

**Gotcha:** frequency resolution is a software setting, not a hardware property. So comparing SDRs by “resolution” is pointless: any SDR shows 1 Hz given enough time. Hardware ruins the picture in a different way: through the crystal from lesson 1.

The same trade-off on a waterfall. The simulator below has three typical radio signals, an FFT size slider and a switch to a cheap crystal.

{{widget fft-time-frequency | Simulator: FFT size}}

What to look for. At 32–128 the bursts and the chirp are crisp, but the two carriers merge into one. At 2048 the carriers separate, but the bursts hopping across three frequencies look like three steady signals, and the chirp looks like a wide smear. That's exactly how signals get misidentified. There's no “right” FFT size, only the one that fits a given signal.

With the cheap crystal the lines wander and smear again, and the fine resolution is gone. Lesson 1 showed why: the heterodyne and the ADC both follow the crystal, so when it drifts, the whole picture drifts. A TCXO at about 1 ppm keeps it still. 1 ppm is 1 Hz of error per MHz, so 1 kHz at 1 GHz.

## 3. ADC bits and gain: the real difference between good and bad hardware

Decibels (dB) compare two powers: +10 dB is 10 times the power, +20 dB is 100 times, +30 dB is 1000 times. Each ADC bit gives about 6 dB of headroom. 8 bits is about 48 dB: a strong signal can be roughly 60,000 times more powerful than a weak one. In real-world spectrum, signals sitting side by side can differ by a factor of a billion or more.

The ADC, the part from lesson 1 that turns voltage into numbers, has a ceiling: anything above it gets clipped. It also has a floor: anything below it drowns in its own noise. The distance between them is the dynamic range, or headroom. More bits means a lower floor. Gain moves all signals up and down between the ceiling and the floor.

The task in the simulator below: spot a weak signal next to two strong ones. It starts at 8 bits, with 12 and 16 bits for comparison.

{{widget adc-bits-gain | Simulator: ADC bits and gain}}

At 8 bits there's no gain setting where the weak signal is visible and there are no ghosts. At 12 bits such a setting exists, but the range is narrow. At 16 bits it's wide. That's what separates cheap hardware from good hardware, not “coverage up to 6 GHz”.

### Gain gotchas

- **More isn't better.** When the receiver overloads, ghosts appear: signals that aren't on the air at all. It's easy to spend hours “identifying” garbage the receiver drew itself.
- **How to test for a ghost.** Lowering the gain by 10 dB tells them apart. A real signal drops by the same 10 dB. A ghost drops much more, or vanishes.
- **The rule.** Gain goes up only until the noise floor starts to rise. Past that point there's no benefit, only overload risk.
- **The bits on the box come with an asterisk.** The SDRplay RSP1B, for example, only gives its 14 bits at sample rates up to about 6 MS/s. And the front-end circuits cut the real headroom further, not just the ADC.

## 4. Antenna and filters are the lens

- **A signal that isn't on screen can still overload the ADC.** A powerful FM (frequency modulation) broadcast station or a nearby cell tower gets inside even when it's outside the window. Front-end filters are the main thing the price of SDRplay and Airspy pays for. A simple FM-band notch filter often saves an RTL-SDR.
- **The antenna and its location matter more than the SDR.** A cheap receiver with a good outdoor antenna sees more than an expensive one with a whip in an apartment. Some of the “signals” on screen are the nearby laptop, chargers, USB hubs and LED (light-emitting diode) bulbs.
- **A spike dead center on the screen** is, on many SDRs, the receiver's own interference. It sits exactly at the heterodyne frequency, at 0 on the ADC's scale. Tuning slightly to the side tells: if the spike moves with the center, it's not a signal.
- **An amplifier at the antenna (LNA, low-noise amplifier)** only helps when there are no powerful transmitters nearby. Otherwise it just reaches overload faster.

### Set-and-forget settings

- **Window:** Blackman-Harris. It gives a strong signal smaller “skirts” that would otherwise cover weak neighbors.
- **Overlap:** 50–75%, so nothing falls through the gaps between blocks.
- **Averaging** pulls out weak steady signals but erases short bursts. Max-hold does the opposite: it remembers the bursts.
- **Waterfall contrast:** the lower bound goes just below the noise floor.

### How to tell crap hardware from decent hardware

1. Frequency coverage barely matters. Covering the frequencies of interest is enough.
1. Bandwidth should match the width of the target signals. Wider isn't better.
1. The key number is real ADC bits at the needed bandwidth.
1. Front-end filters: present or not.
1. A TCXO clock, about 1 ppm or better.
1. Transmit (TX) only matters when transmitting is the goal. It doesn't make receiving any better.

In camera terms:

- **RTL-SDR** is a webcam: 8 bits, 2.4 MHz, about $35–40. Perfect for learning. The V3 and V4L are the ones to get: the V4 is no longer made.
- **HackRF** is an action cam: 20 MHz and transmit, but 8 bits. It sees a lot, but crudely. The HackRF One (about $340) is giving way to the HackRF Pro (about $400), also 8 bits at 20 MS/s.
- **Airspy HF+ Discovery and SDRplay RSPdx-R2** are good DSLRs (pro cameras with interchangeable lenses) for receiving, at about $170 and $235. For identifying weak signals, this is the right class. Frequency coverage still needs checking: the HF+ Discovery only receives up to 31 MHz and in the 60–260 MHz band, while the SDRplay line goes up to 2 GHz.
- **Pluto** (ADALM-Pluto from Analog Devices) is a cheap lab for transmitting, with mediocre receive.
- **USRP** (Universal Software Radio Peripheral, from Ettus Research) is a professional studio, several times the price. It's worth it only with a clear reason.

::: sources
Sources (December 2026):

- [Common SDR architectures — applied-ee](https://applied-ee.github.io/ee-notebook/docs/radio-rf/software-defined-radio/common-sdr-architectures) (Airspy HF+ Discovery frequency ranges)
- [SDRハードウェア — scrapbox](https://scrapbox.io/unarist/SDR%E3%83%8F%E3%83%BC%E3%83%89%E3%82%A6%E3%82%A7%E3%82%A2) (RSP1B: 14 bits up to ~6 MS/s)
:::
