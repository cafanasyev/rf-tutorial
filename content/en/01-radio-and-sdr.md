---
title: 1. How radio and an SDR work
lede: How a radio wave carries sound, and what the hardware inside an SDR does with it: crystal, heterodyne, mixer and ADC.
short: 1. How radio and an SDR work
card: How a radio wave carries sound, and what the hardware inside an SDR does with it: crystal, heterodyne, mixer, ADC. Six simulators.
---

An SDR (software-defined radio) is a radio receiver that hands raw samples to a computer, where software does the rest. This lesson covers everything before the software: how a signal travels through the air, and how the SDR's hardware turns it into numbers.

Every radio signal is a wave: a value that rises and falls over and over. Its frequency is the number of full rise-and-fall cycles per second, measured in hertz (Hz). A 3 Hz wave makes 3 cycles per second; a radio station on 100 MHz makes 100 million. A radio station here means a transmitter that broadcasts on one fixed frequency, like the FM stations a car radio plays; the number on the radio's display is that frequency. Music or speech is carried inside the wave by changing it slightly. 1 kHz (kilohertz) is a thousand hertz, 1 MHz (megahertz) a million, 1 GHz (gigahertz) a billion.

## 1. How radio works

A transmitter is an antenna on a mast with an electric current running up and down it. For an FM station on 100.5 MHz, the current changes direction 100.5 million times per second. Such a current sends a wave into the air, the way a stone thrown into water sends out ripples. This wave is called the carrier.

A receiving antenna is just a piece of metal. A passing wave pushes the electrons in it back and forth in the same rhythm. A tiny voltage appears at the antenna's ends, a few millionths of a volt, swinging 100.5 million times per second. But every wave in the air pushes those electrons at once: FM stations, walkie-talkies, Wi-Fi. So the voltage is their sum.

A plain, even carrier carries nothing. It only tells a receiver that a transmitter is there. To send sound, the transmitter changes the wave in step with the sound. This is called modulation.

- **AM (amplitude modulation)** changes the strength of the wave: louder sound, stronger wave. Airband radio, which pilots use on 118–137 MHz, works this way.
- **FM (frequency modulation)** changes its rhythm. On a station at 100.5 MHz, a loud 1 kHz note rocks the frequency between 100.425 and 100.575 MHz, a thousand times per second.
- **Digital signals**, such as Wi-Fi, jump between a few clear states. Each state stands for a few bits.

The simulator below puts a sound into a wave both ways.

{{widget modulation | Simulator: modulation}}

What to look for. In silence the wave is even. With AM it swells and shrinks with the sound. With FM its height stays the same, but the swings crowd together and spread apart. A higher note does that more often.

So receiving is two separate jobs:

1. **Pick one station out of the sum.** This is tuning.
1. **Read the changes back out of the wave**, as sound or as bits. This is demodulation; in programmer terms, parsing the signal. For AM the receiver follows the strength of the wave, for FM its rhythm.

In an ordinary radio, one part solves the first job: the tuned circuit. It is a coil of wire and a capacitor wired together. A capacitor is two sets of metal plates that don’t touch.

{{figure tuned-circuit}}

Electric charge flows from the plates through the coil and back, over and over. A swing moves the same way: it has its own rhythm. Pushes in that rhythm add up, and the swing goes higher and higher. Pushes in another rhythm cancel each other out.

The size of the two parts sets the circuit’s rhythm. The dial slides one set of plates in or out between the other, and the rhythm changes, for example to 100.5 MHz. Every station pushes the circuit at once. The station on 100.5 MHz pushes in rhythm, and it is heard. A station on 100.7 MHz pushes out of rhythm, and its pushes cancel out.

An ordinary radio does both jobs in hardware, for one station at a time. An SDR does only part of the first job in hardware: it cuts a slice out of the air and turns it into numbers. Picking the station and demodulating are left to software. The next section is about that hardware.

## 2. Inside an SDR: from antenna to numbers

The hardware of an SDR has one task: turn a slice of the antenna voltage into numbers a computer can work with.

The part that makes the numbers is the ADC (analog-to-digital converter). It measures the voltage at regular moments, and each measurement is called a sample. To follow a wave, the ADC has to measure it at least twice during every swing, one full cycle up and down: once near the top and once near the bottom. Measured less often, the samples keep landing on similar points of the cycle, and the wave looks slower than it is. A station on 100 MHz swings 100 million times per second, so recording it directly would take more than 200 million samples per second. An RTL-SDR delivers 2.4 million.

The tuned circuit from section 1 doesn’t help here. It lets one station through, but the station stays at 100.5 MHz, still far too fast for the ADC. And it lets through only one station, while an SDR needs a whole slice of the air at once.

### The heterodyne: comparing the station with a rhythm of its own

So the SDR first slows the signal down. For that it has the heterodyne, also called the local oscillator: a wave the receiver generates itself, at the frequency it is tuned to. Here lies the difference from the tuned circuit: the tuned circuit makes no wave of its own, it only answers the stations.

The SDR hardware thus has two signals. The first comes from the antenna: the station. The second the receiver makes itself: the heterodyne. The mixer compares them and puts out how they differ. The heterodyne carries no information of its own. It is an even, unchanging rhythm, like a ruler the station is held against. Everything in the output, the loudness, the music, the bits, comes from the station alone. Tuning an SDR means setting the heterodyne’s frequency close to the signal of interest. To listen to the station on 100.5 MHz, the heterodyne is set near 100.5 MHz. To search for an unknown signal, the heterodyne’s frequency is changed step by step across the band, and each step shows a different slice of the air.

{{figure board-photo}}

Take a radio station on 100.5 MHz and the heterodyne at 100.0 MHz. The two waves are almost in step, but every microsecond the station gets half a swing ahead. So they go in step, then opposite, then in step again: a full cycle every 2 microseconds, 500 thousand times per second. That is 0.5 MHz.

{{figure beat}}

To turn this rhythm into a signal, the SDR uses a mixer. At every moment the wire from the antenna carries one number: a voltage, such as +0.8 or −0.3 volts. The heterodyne at that same moment is also one number. The mixer multiplies the two, again and again, and the products form a new wave.

A real mixer is simpler still. The heterodyne only gives commands. For half of each swing it says “pass”: the station's voltage goes through as it is, times +1. For the other half it says “flip”: plus becomes minus and minus becomes plus, times −1. The mixer is a switch that does this 200 million times a second.

An example with four moments: two while the heterodyne says “pass”, two while it says “flip”. In each half, one moment is early and one is late.

- **In step.** The station: +0.7, +0.7, −0.7, −0.7. The commands: pass, pass, flip, flip. The output: +0.7, +0.7, +0.7, +0.7. Every minus was flipped into a plus. The sum is +2.8: a big plus.
- **Opposite**, 1 µs later, when the station has run half a swing ahead. The station: −0.7, −0.7, +0.7, +0.7. The same commands. The output: −0.7, −0.7, −0.7, −0.7. The sum is −2.8: a big minus.
- **A quarter swing apart**, 0.5 µs after the start. Now the station crosses zero in the middle of each half, so inside one half it has both signs. The station: +0.7, −0.7, −0.7, +0.7. The same commands. The output: +0.7, −0.7, +0.7, −0.7. The sum is 0.

So the average of the output slowly walks: plus, zero, minus, zero, plus, once every 2 µs. That walk is the slow 0.5 MHz wave. A filter takes this average and removes the fast jitter, and the ADC records the slow wave. 2.4 million samples per second follow it easily.

The simulator below does the same arithmetic one moment at a time, over two swings of the heterodyne. The buttons on top set how far the station has run ahead: 0 µs (in step), 0.5 µs (a quarter swing) or 1 µs (opposite). The slider under the table adds the moments one by one.

{{widget mixer-steps | Simulator: the mixer, one moment at a time}}

What to look for. In step, every output is +0.7 and the running sum climbs to +5.6. A quarter swing apart, the outputs alternate, and the sum keeps falling back to zero. Opposite, every output is −0.7, and the sum sinks to −5.6. Plus, zero, minus: three points of the slow 0.5 MHz wave.

A quarter swing apart, the sum stays near zero because the station changes sign right in the middle of each half of the heterodyne’s swing. The first two moments both fall under “pass”. In step, the station is +0.7 and +0.7, and the sum grows by 1.4. A quarter swing apart, it is +0.7 and then −0.7, and the two cancel. The next two moments fall under “flip”. In step, −0.7 and −0.7 become +0.7 and +0.7. A quarter swing apart, −0.7 and +0.7 become +0.7 and −0.7, and cancel again.

In step, the station keeps one sign through each whole half, and that sign matches the command: plus under “pass”, minus under “flip”. Every moment adds a plus. Opposite, the match is reversed, and every moment adds a minus. A quarter swing apart, every half holds one plus and one minus, and adds nothing.

A sum of zero does not mean the station is gone. It is the moment the slow 0.5 MHz wave crosses zero on its way from plus to minus; half a microsecond later the sum is a big minus. This is why an SDR has a second mixer, described below.

Nothing about the station is lost. A louder station gives a taller slow wave. When the station shifts its frequency slightly to carry music, the slow wave changes speed by exactly the same amount.

The simulator below shows this with real frequencies. The slider sets the heterodyne; the station stays at 100.5 MHz.

{{widget heterodyne | Simulator: heterodyne}}

What to look for. The product looks like a fast wave riding on a slow one (dashed). The filter keeps only the slow one. At 100.0 MHz the slow wave is 0.5 MHz, and the ADC gets about 5 samples per swing. At 100.5 MHz the slow wave stands still: the station lands at the centre. More than 1.2 MHz away, the slow wave swings faster than 2.4 million samples per second can follow, and the station falls out of the window.

### Two mixers: I and Q

One mixer has a flaw: its zero says nothing. A station on 100.5 MHz gives a slow wave at the output: +2.8, 0, −2.8, 0, and again every 2 µs. At 0.5 µs and at 1.5 µs the output is zero. The station has not gone weaker or disappeared. Yet the output is just as zero when there is no station at all.

{{figure i-zero}}

The zero comes when the station is a quarter swing ahead of the heterodyne. It comes just the same when the station is a quarter swing behind. Here are both cases on the four moments from the example above. The heterodyne’s commands are the same: pass, pass, flip, flip.

- **A quarter ahead.** Station: +0.7, −0.7, −0.7, +0.7. Output: +0.7, −0.7, +0.7, −0.7. Sum 0.
- **A quarter behind.** Station: −0.7, +0.7, +0.7, −0.7. Output: −0.7, +0.7, −0.7, +0.7. Sum 0.

The mixer checks one thing: whether the station matches the heterodyne. A quarter ahead and a quarter behind match it equally badly. So two different positions give the same zero.

That leads to the second flaw. A station on 100.5 MHz runs ahead and goes through the positions in this order: in step, a quarter ahead, opposite, a quarter behind. A station on 99.5 MHz falls behind and goes through them backwards: in step, a quarter behind, opposite, a quarter ahead. To the mixer, “ahead” and “behind” look the same. So both stations give the same wave +2.8, 0, −2.8, 0. The mixer cannot tell whether the station is above the heterodyne or below it.

To tell “ahead” from “behind”, an SDR has a second mixer. It counts the same way, but its heterodyne runs a quarter swing ahead. At 100 MHz one swing lasts 10 nanoseconds, so its commands come 2.5 nanoseconds earlier. On the four moments they are: pass, flip, flip, pass. The first mixer is called I (in-phase). The second is called Q (quadrature, meaning shifted by a quarter swing).

Here are the four positions of the station with both sums:

- **In step.** Station: +0.7, +0.7, −0.7, −0.7. I = +2.8, Q = 0.
- **A quarter ahead.** Station: +0.7, −0.7, −0.7, +0.7. I = 0, Q = +2.8.
- **Opposite.** Station: −0.7, −0.7, +0.7, +0.7. I = −2.8, Q = 0.
- **A quarter behind.** Station: −0.7, +0.7, +0.7, −0.7. I = 0, Q = −2.8.

I mixes up the second and fourth positions. Q tells exactly those apart: plus means “ahead”, minus means “behind”. Together the pair (I, Q) tells all four positions apart. I says how well the station matches the heterodyne. Q says how well it matches the heterodyne shifted by a quarter, that is, whether it is ahead or behind.

The pair is easy to draw as a dot: I goes to the right, Q goes up. The four positions become four dots on a circle. In step is on the right, a quarter ahead at the top, opposite on the left, a quarter behind at the bottom.

The simulator below computes both mixers. The buttons at the top choose the station: 100.5 MHz or 99.5 MHz. The time slider moves the station against the heterodyne, half a swing per microsecond. The table shows the four moments and both sums, and below it the sums are drawn as a dot.

{{widget iq-mixers | Simulator: two mixers}}

What to look for. At 0.5 µs the I sum is zero, but the dot is not at the centre: it is at the top or the bottom, at the same distance from the centre. The distance from the centre is the station’s strength, and it never drops to zero. A station on 100.5 MHz moves the dot anticlockwise, one on 99.5 MHz moves it clockwise. The I row is the same for both; only the sign of Q differs.

So both flaws are gone. A zero in I is no longer mistaken for silence: the station’s strength is the distance from the centre, √(I² + Q²). At 0.5 µs that is √(0² + 2.8²) = 2.8. The direction of the turn shows the side of the heterodyne. The speed of the turn is the distance from the heterodyne: half a million turns per second means 0.5 MHz.

This also sets the width of the window. 2.4 million pairs per second cover 1.2 MHz on each side of the heterodyne, from 98.8 to 101.2 MHz. A single mixer at the same rate would fold the two sides together: 99.5 and 100.5 would land on the same line. That is why an SDR outputs pairs of numbers, the I/Q samples.

### On the board: crystal, PLL and mixer

The board below is a simplified RTL-SDR, a cheap USB receiver built from a TV-tuner chip. It has two chips. The R820T2 tuner does the analog work. The RTL2832U digitizes the signal and sends the numbers over USB. Next to them sits the crystal. The upper slider steps through the parts in the order the signal passes them, and the panel shows the signal at that point. The lower slider sets the LO.

{{widget sdr-board | Simulator: on the board}}

- **LNA (low-noise amplifier).** The signal from the antenna is a few microvolts. The LNA makes it tens of times stronger right away, before the circuit's own noise can bury it.
- **Crystal.** A thin plate of quartz in a metal can about a centimetre long. Quartz has a useful property: squeezing it produces a voltage, and a voltage makes it bend. Cut to the right size, it rings like a tuning fork, 28.8 million times per second. The rhythm is very stable, but it can't be changed. The receiver has to tune anywhere from 24 to 1766 MHz, so the crystal can't be the heterodyne itself. It is the reference: the clock every other frequency is measured against.{{figure crystal-photo}}
- **VCO (voltage-controlled oscillator).** An oscillator that can swing at any frequency: more voltage, faster swings. On its own it is imprecise and drifts.
- **PLL (phase-locked loop).** It combines the two. It divides the VCO frequency by a number N and compares the result with the crystal. If the VCO runs fast, the PLL lowers the voltage; if it runs slow, the PLL raises it. This holds the VCO at exactly 28.8 MHz × N. For 102.0 MHz, N = 3.5417; a fractional N is normal and is called fractional-N. The VCO held this way is the heterodyne, the LO. So the crystal and the LO run at different frequencies, but the LO is tied to the crystal through N. Changing the frequency in SDR software just gives the PLL a new N. When an RTL-SDR prints “PLL not locked” in its log, the PLL failed to hold the VCO at the requested frequency.{{figure pll-waves}}
- **Mixer.** The pass-or-flip switch described above, driven by the LO. Its output is the slow difference wave with fast jitter on top.
- **Filter.** It removes the jitter and everything farther from the LO than the window reaches.
- **ADC.** It sits in the second chip, the RTL2832U, and its clock comes from the same crystal. Its numbers leave over USB as I/Q pairs.

One more real-world detail. The RTL-SDR shifts the signal in two steps. The R820T2 tuner shifts it not to zero but to about 3.6 MHz, a stop on the way called the IF (intermediate frequency). The RTL2832U makes the last step to zero digitally. The principle is the same, only split in two. So in an RTL-SDR the I and Q mixers are digital: they sit in the RTL2832U and multiply numbers, not voltages. Receivers that shift straight to zero are called zero-IF.

Because one crystal drives both the LO and the ADC clock, its error spreads to everything. Crystal error is measured in ppm (parts per million). A cheap crystal is off by about 50 ppm: instead of 28.8 MHz it runs at 28.80144 MHz. The heterodyne inherits the error and sits at 100.005 MHz instead of 100.0, so every station shows 5 kHz away from its real frequency. At 446 MHz the same 50 ppm is 22 kHz, at 2.4 GHz it is 120 kHz. The error also changes while the device warms up, so lines on the waterfall drift. A TCXO (temperature-compensated crystal oscillator) keeps the error around 1 ppm.

### The whole chain

Antenna, multiplication by the heterodyne, filter, ADC, then numbers to the computer. On the computer, software runs the FFT and draws the spectrum. The ADC numbers know nothing about 100 MHz: they describe distances from the heterodyne, such as +0.5 MHz. The software adds the tuning frequency back, so the ruler on the screen shows real megahertz.

The simulator below follows an RTL-SDR on the FM broadcast band. The slider moves the heterodyne, and the yellow frame is the 2.4 MHz window it selects.

{{widget sdr-chain | Simulator: inside an SDR}}

What to look for. The slider moves the frame across the band, and the bottom picture changes with it. Every peak has two labels: the distance the ADC sees (upper ruler) and the real frequency on the screen (lower ruler). With the cheap crystal, the formula at the top changes and every station shows 5 kHz low.

### Glossary: the terms from this lesson

- **LO (local oscillator)**: the heterodyne, the wave the mixer multiplies by.
- **Reference, TCXO**: the crystal every frequency comes from. A TCXO is a temperature-compensated one, accurate to about 1 ppm.
- **PLL**: the loop that holds the VCO at crystal × N. “Locked” means it is holding.
- **VCO**: the tunable oscillator inside the PLL.
- **Mixer**: the switch that multiplies the signal by the LO and shifts it down.
- **IF (intermediate frequency)**: where the signal sits between the mixer and the ADC. Zero-IF means it is shifted straight to 0.
- **LNA (low-noise amplifier)**: the first amplifier after the antenna.
- **Front-end**: everything between the antenna and the ADC: filters, LNA, mixer.
- **Sample rate**: how many numbers per second the ADC delivers, in MS/s. It sets the window width.
- **I/Q**: the pairs of numbers an SDR outputs, from two mixers, the second fed with the LO a quarter swing earlier. Together they make a dot: its distance from the centre is the station’s strength, the way it turns is the side of the LO.
- **ppm (parts per million)**: crystal error. 1 ppm at 100 MHz is 100 Hz.
- **DC spike**: a peak exactly at the LO frequency, the receiver's own leakage.

Lesson 2 builds on this: how software turns the numbers from the ADC into a spectrum and a waterfall. Lesson 3 covers the SDR specs, such as bandwidth, FFT size, ADC bits and gain, and how each one changes the picture on the screen.
