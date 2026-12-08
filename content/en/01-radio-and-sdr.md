---
title: 1. How radio and an SDR work
lede: How a radio wave carries sound, and what the hardware inside an SDR does with it: crystal, heterodyne, mixer and ADC.
short: 1. How radio and an SDR work
card: How a radio wave carries sound, and what the hardware inside an SDR does with it: crystal, heterodyne, mixer, ADC. Seven simulators.
---

An SDR (software-defined radio) is a radio receiver that hands raw samples to a computer, where software does the rest. This lesson covers everything before the software: how a signal travels through the air, and how the SDR's hardware turns it into numbers.

Every radio signal is a wave: a value that rises and falls over and over. Its frequency is the number of full rise-and-fall cycles per second, measured in hertz (Hz). A 3 Hz wave makes 3 cycles per second; a radio station on 100 MHz makes 100 million. A radio station here means a transmitter that broadcasts on one fixed frequency, like the FM stations a car radio plays; the number on the radio's display is that frequency. Music or speech is carried inside the wave by changing it slightly. 1 kHz (kilohertz) is a thousand hertz, 1 MHz (megahertz) a million, 1 GHz (gigahertz) a billion.

## 1. How radio works

A transmitter is an antenna on a mast with an electric current running up and down it. For an FM station on 100.5 MHz, the current changes direction 100.5 million times per second. Such a current sends a wave into the air, the way a stone thrown into water sends out ripples. This wave is called the carrier.

A receiving antenna is just a piece of metal. A passing wave pushes the electrons in it back and forth in the same rhythm. A tiny voltage appears at the antenna's ends, a few millionths of a volt, swinging 100.5 million times per second. But every wave in the air pushes those electrons at once: FM stations, walkie-talkies, Wi-Fi. So the voltage is their sum.

A plain, even carrier carries nothing. It only tells a receiver that a transmitter is there. To send sound, the transmitter changes the wave in step with the sound. This is called modulation.

- **AM (amplitude modulation)** changes the strength of the wave, its amplitude: how far the voltage swings up and down from zero. Airband radio, which pilots use on 118–137 MHz, works this way.
- **FM (frequency modulation)** changes the rhythm of the wave, its frequency: how many times per second the voltage swings. Music stations on 88–108 MHz, the ones a car radio plays, work this way.
- **Digital signals**, such as Wi-Fi, jump between a few clear states. Each state stands for a few bits.

Sound is a swinging of the air, so it has a frequency too. On a 1 kHz note the air swings 1,000 times per second. On a higher note, 2 kHz, it swings 2,000 times. This is the frequency of the sound, not of the radio wave. The radio waves in the examples below swing more than 100 million times per second.

Here is AM in numbers, for the antenna voltage from an airband transmitter on 120 MHz. The voltage is in microvolts, millionths of a volt:

- **Silence.** Every swing is the same: +5, −5, +5, −5. The amplitude is 5 all the time.
- **A quiet 1 kHz note.** The amplitude slowly goes from 5 up to 6, down to 4 and back to 5, a thousand times per second. The highest swings are +6, −6, the lowest +4, −4.
- **A loud 1 kHz note.** Also a thousand times per second, but the change is bigger: the amplitude goes from 5 up to 9, down to 1 and back to 5. The highest swings are +9, −9, the lowest +1, −1.

The simulator below draws this voltage. The first two sliders change the loudness and the pitch of the sound, the third picks the moment the amplitude is shown for.

{{widget modulation-am | Simulator: AM}}

What to look for. The amplitude repeats the sound: the wave swells and shrinks with it. A louder sound changes the amplitude more, a higher one changes it more often. The frequency of the radio wave does not change: the voltage swings 120 million times per second all the time.

And here is FM in numbers, for the antenna voltage from a music station on 100.5 MHz:

- **Silence.** The voltage swings +5, −5, +5, −5 microvolts, 100.5 million times per second. The frequency is 100.5 MHz all the time.
- **A quiet 1 kHz note.** The swings are still +5, −5, but their frequency goes from 100.5 up to 100.515 MHz, down to 100.485 MHz and back to 100.5, a thousand times per second.
- **A loud 1 kHz note.** Also a thousand times per second, but the change is bigger: the frequency goes from 100.5 up to 100.575 MHz, down to 100.425 MHz and back to 100.5. The swings are still +5, −5.

The simulator below draws this voltage. The sliders are the same, but for the chosen moment it shows the frequency of the radio wave.

{{widget modulation-fm | Simulator: FM}}

What to look for. Now the frequency of the radio wave repeats the sound: the swings crowd together and spread apart. A louder sound changes the frequency more, a higher one changes it more often. The amplitude does not change: every swing reaches +5 and −5.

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

### The mixer and the heterodyne: slowing the station down

So the SDR first slows the signal down. The mixer does this. It is analog: it works with the voltage itself, before the ADC, and does not turn it into numbers. That is why it keeps up with 100 million swings per second. The mixer compares two waves, for example 100.5 and 100.0 MHz. Its output holds a slow wave and fast ones together. The frequency of the slow one is the difference of the two frequencies: 100.5 − 100.0 = 0.5 MHz. The fast waves are removed by another part, the filter.

The first wave is the station. The second one the receiver generates itself, at the frequency it is tuned to. It is called the heterodyne, or the local oscillator. Here lies the difference from the tuned circuit: the tuned circuit makes no wave of its own, it only answers the stations.

The heterodyne carries no information of its own. It is an even, unchanging rhythm. Everything in the output, the loudness, the music, the bits, comes from the station alone. Tuning an SDR means setting the heterodyne’s frequency close to the signal of interest. To listen to the station on 100.5 MHz, the heterodyne is set near 100.5 MHz. To search for an unknown signal, the heterodyne’s frequency is changed step by step across the band, and each step shows a different slice of the air.

{{figure board-photo}}

A wave measured too rarely looks slower than it is, and the SDR uses this. A clock shows how. Its minute hand goes round once an hour. In photos taken once an hour, the hand is always in the same place: it seems to stand still. In photos taken once every 61 minutes, the hand is one minute further each time. It seems to move, but very slowly: it needs 60 photos to go round once.

In an SDR the station is the hand of the clock, and the heterodyne sets the rhythm of the photos. The mixer is a very fast switch on the wire from the antenna. During the first half of every swing of the heterodyne the switch passes the voltage as it is: +5 microvolts stay +5. During the second half it flips the voltage: plus becomes minus, and minus becomes plus.

The flip is needed because the station swings too, in almost the same rhythm. When the station is in step with the heterodyne, it is above zero in the first half of the swing and below zero in the second. Measured at four moments of one swing, it gives +5, +5, −5, −5. Added up, they make 0. With the flip both −5 become +5, and the four make +20.

The next part, the filter, does the adding. The mixer itself adds nothing: it only passes and flips. The simplest filter is a capacitor, like the one in the tuned circuit. It stores charge: pluses charge it, and minuses discharge it.

A capacitor is like a bucket of water. If a cup is poured in and scooped out again in quick turns, the level hardly changes. If water is only poured in for a long time, and then only scooped out for a long time, the level clearly rises and falls. Waves behave the same way. The output of the mixer holds, for example, a fast wave of 200.5 MHz, the sum of the frequencies of the station and the heterodyne. Its plus lasts only 2.5 nanoseconds, and the minus follows at once. The capacitor has no time to charge or discharge, and the fast wave disappears. In the slow wave of 0.5 MHz a plus lasts a whole microsecond, 400 times longer. In that time the capacitor does charge, so its voltage follows the slow wave. This is what the ADC gets.

Take a station on 100.5 MHz and the heterodyne on 100.0 MHz. The station is a little faster: while the heterodyne makes one swing, the station makes one full swing and 0.005 of the next. After 0.5 microseconds it is a quarter of a swing ahead. The four moments then give +5, −5, −5, +5, the mixer turns them into +5, −5, +5, −5, and the sum is 0. After 1 microsecond the station is half a swing ahead. The four moments give −5, −5, +5, +5, the mixer turns them into four −5, and the sum is −20. After 2 microseconds the station is a whole swing ahead, in step again, and everything repeats. So the sum itself draws a slow wave: plus, zero, minus, zero. One swing of it takes 2 microseconds, which is 500 thousand swings per second. That is 0.5 MHz, exactly the difference between 100.5 and 100.0.

In the simulator below the buttons set how far the station has run ahead. The slider goes through 8 moments, two swings of the heterodyne. Each moment adds a row to the table. The “output” column is the work of the mixer, the “sum” column is the work of the filter.

{{widget mixer-steps | Simulator: the mixer, one moment at a time}}

What to look for. In step, every output is +5, and the sum grows to +40. A quarter of a swing ahead, pluses and minuses take turns, and the sum keeps coming back to 0. Half a swing ahead, every output is −5, and the sum falls to −40. These are three points of the slow wave: plus, zero, minus. The ADC follows this wave easily: 2.4 million samples per second are almost 5 samples per swing.

The wire from the antenna carries the voltages of all stations at once, so all of them are slowed down together. A station on 100.7 MHz gives a slow wave of 0.7 MHz, a station on 101.0 MHz one of 1.0 MHz. So the ADC gets not one station but a whole slice of the air. This slice is called the window.

The sound is not lost, in AM or in FM. If the station gets twice as strong, the slow wave gets twice as high. If a loud note raises the station's frequency from 100.5 to 100.575 MHz, the slow wave speeds up from 0.5 to 0.575 MHz.

In the next simulator the slider changes the frequency of the heterodyne. The station stays on 100.5 MHz. The picture covers many swings, so only one voltage per swing is marked: the one at the top of the heterodyne. It is called a snapshot here, like a photo of the clock. The snapshots draw the same slow wave as the sums.

{{widget heterodyne | Simulator: heterodyne}}

What to look for. The closer the heterodyne is to the station, the slower the wave. At 100.5 MHz every snapshot catches the station at the same point, like the photos of the clock taken once an hour. The slow wave stands still, and the station lands at the centre of the window. More than 1.2 MHz away, the slow wave is too fast for 2.4 million samples per second, and the station falls out of the window.

### Two mixers: I and Q

One mixer has two flaws. The first: its zero says nothing. Twice in every swing of the slow wave the sum is 0, although the station has not gone anywhere. The same 0 comes out when there is no station at all.

{{figure i-zero}}

The second flaw: the mixer can't tell whether the station is above the heterodyne or below it. A station on 100.5 MHz runs half a swing ahead every microsecond, and a station on 99.5 MHz falls behind by as much. A quarter of a swing ahead, the mixer puts out +5, −5, +5, −5. A quarter behind, it puts out −5, +5, −5, +5. The sum is 0 both times. Over the same 8 moments as above, both stations give the same sums: +40, 0, −40, 0 microvolts.

That is why an SDR has a second mixer. It passes and flips a quarter swing of the heterodyne earlier, and a filter of its own adds up its output. At the four moments of a swing the first mixer passes, passes, flips, flips. The second one passes, flips, flips, passes. When the sum of the first mixer is 0, the second one tells the stations apart. A quarter ahead, the station gives +5, −5, −5, +5. The second mixer flips exactly the two minuses, and its sum is a big plus. A quarter behind, the station gives −5, +5, +5, −5. The second mixer flips exactly the two pluses, and its sum is a big minus. The first mixer and its sum are called I (in-phase), the second mixer and its sum Q (quadrature, meaning shifted by a quarter swing).

The simulator below works like the simulator of one mixer: the same 8 moments and the same microvolts, but two mixers and two sums. The buttons choose where the station is: in step with the heterodyne, a quarter of a swing ahead or a quarter behind. The slider adds the moments one by one.

{{widget iq-mixers | Simulator: two mixers}}

What to look for. A quarter ahead and a quarter behind, sum I ends at 0. Sum Q ends at +40 for the station that is ahead and at −40 for the one that is behind. Without a station both sums would be 0. So both flaws are gone: the pair (I, Q) shows that the station is there and on which side of the heterodyne it is.

This also sets the width of the window. Every swing needs at least two samples, so with 2.4 million samples per second the ADC can follow waves up to 1.2 MHz. The pair (I, Q) tells the two sides apart, so the window reaches 1.2 MHz above and below the heterodyne: from 98.8 to 101.2 MHz. That is why an SDR outputs not single numbers but pairs: I/Q samples.

### On the board: crystal, PLL and mixer

The board below is a simplified RTL-SDR, a cheap USB receiver built from a TV-tuner chip. It has two chips. The R820T2 tuner does the analog work. The RTL2832U digitizes the signal and sends the numbers over USB. Next to them sits the crystal. The upper slider steps through the parts in the order the signal passes them, and the panel shows the signal at that point. The lower slider sets the LO.

{{widget sdr-board | Simulator: on the board}}

- **LNA (low-noise amplifier).** The signal from the antenna is a few microvolts. The LNA makes it tens of times stronger right away, before the circuit's own noise can bury it.
- **Crystal.** A thin plate of quartz in a metal can about a centimetre long. Quartz has a useful property: squeezing it produces a voltage, and a voltage makes it bend. Cut to the right size, it rings like a tuning fork, 28.8 million times per second. The rhythm is very stable, but it can't be changed. The receiver has to tune anywhere from 24 to 1766 MHz, so the crystal can't be the heterodyne itself. It is the reference: the clock every other frequency is measured against.{{figure crystal-photo}}
- **VCO (voltage-controlled oscillator).** An oscillator that can swing at any frequency: more voltage, faster swings. On its own it is imprecise and drifts.
- **PLL (phase-locked loop).** It combines the two. It divides the VCO frequency by a number N and compares the result with the crystal. If the VCO runs fast, the PLL lowers the voltage; if it runs slow, the PLL raises it. This holds the VCO at exactly 28.8 MHz × N. For 102.0 MHz, N = 3.5417; a fractional N is normal and is called fractional-N. The VCO held this way is the heterodyne, the LO. So the crystal and the LO run at different frequencies, but the LO is tied to the crystal through N. Changing the frequency in SDR software just gives the PLL a new N. When an RTL-SDR prints “PLL not locked” in its log, the PLL failed to hold the VCO at the requested frequency.{{figure pll-waves}}
- **Mixer.** The switch that passes and flips, driven by the LO. While the LO is above zero, it passes the voltage. While the LO is below zero, it flips it.
- **Filter.** It smooths the output of the mixer and removes everything farther from the LO than the window reaches.
- **ADC.** It sits in the second chip, the RTL2832U, and its clock comes from the same crystal. Its numbers leave over USB as I/Q pairs.

Because one crystal drives both the LO and the ADC clock, its error spreads to everything. Crystal error is measured in ppm (parts per million). A cheap crystal is off by about 50 ppm: instead of 28.8 MHz it runs at 28.80144 MHz. The heterodyne inherits the error and sits at 100.005 MHz instead of 100.0, so every station shows 5 kHz away from its real frequency. At 446 MHz the same 50 ppm is 22 kHz, at 2.4 GHz it is 120 kHz. The error also changes while the device warms up, so lines on the waterfall drift. A TCXO (temperature-compensated crystal oscillator) keeps the error around 1 ppm.

### Analog and digital: what sits where, and why

Mixers and filters can be analog or digital. They do the same job, but analog ones work with voltage and digital ones with numbers. The border between them is the ADC: before it there is only voltage, after it only numbers.

- **The analog mixer** sits before the ADC, in the R820T2 tuner. It is a switch for voltage. It can't be digital here: a station on 100.5 MHz is too fast for the ADC, so there are no numbers yet.
- **The analog filter** comes right after it, also before the ADC. It removes the fast waves before they reach the ADC. After the ADC it would be too late: a fast wave measured too rarely looks slow, and in the numbers nothing tells it apart from a real station.
- **The digital mixer** sits after the ADC, in the RTL2832U. It is no longer a switch but a multiplication: every number is multiplied by the value of a wave computed from a formula. Here the station is already slow enough, so there are numbers. In numbers it is easy to make two exactly equal mixers, I and Q, and to shift one of them by exactly a quarter swing. Two analog mixers always differ a little.
- **The digital filter** comes after the digital mixer. Instead of a capacitor it adds up neighbouring numbers: fast pluses and minuses cancel out, and the slow wave stays.

The RTL-SDR has both kinds, because it shifts the signal in two steps. The analog mixer shifts it not to zero but to about 3.6 MHz. This stop on the way is called the IF (intermediate frequency). The ADC inside the RTL2832U takes 28.8 million measurements per second, so it keeps up with 3.6 MHz. Then the digital I and Q mixers shift the signal to zero, and the digital filters keep the window. After them 2.4 million pairs per second are enough, and these go out over USB.

Some receivers shift the signal straight to zero. They are called zero-IF. Their I and Q mixers are analog and sit before the ADC, as in the simulator of two mixers. The principle is the same in both cases.

### The whole chain

Antenna, mixer with the heterodyne, filter, ADC, then numbers to the computer. On the computer, software runs the FFT and draws the spectrum. The ADC numbers know nothing about 100 MHz: they describe distances from the heterodyne, such as +0.5 MHz. The software adds the tuning frequency back, so the ruler on the screen shows real megahertz.

The simulator below follows an RTL-SDR on the FM broadcast band. The slider moves the heterodyne, and the yellow frame is the 2.4 MHz window it selects.

{{widget sdr-chain | Simulator: inside an SDR}}

What to look for. The slider moves the frame across the band, and the bottom picture changes with it. Every peak has two labels: the distance the ADC sees (upper ruler) and the real frequency on the screen (lower ruler). With the cheap crystal, the formula at the top changes and every station shows 5 kHz low.

### Glossary: the terms from this lesson

- **LO (local oscillator)**: the heterodyne, the wave that sets the rhythm of the mixer.
- **Reference, TCXO**: the crystal every frequency comes from. A TCXO is a temperature-compensated one, accurate to about 1 ppm.
- **PLL**: the loop that holds the VCO at crystal × N. “Locked” means it is holding.
- **VCO**: the tunable oscillator inside the PLL.
- **Mixer**: the switch that passes and flips the signal in the rhythm of the LO and so shifts it down.
- **IF (intermediate frequency)**: where the signal sits between the mixer and the ADC. Zero-IF means it is shifted straight to 0.
- **LNA (low-noise amplifier)**: the first amplifier after the antenna.
- **Front-end**: everything between the antenna and the ADC: filters, LNA, mixer.
- **Sample rate**: how many numbers per second the ADC delivers, in MS/s. It sets the window width.
- **I/Q**: the pairs of numbers an SDR outputs, from two mixers. The second passes and flips a quarter swing of the LO earlier. Together the two numbers show how strong the station is and on which side of the LO it is.
- **ppm (parts per million)**: crystal error. 1 ppm at 100 MHz is 100 Hz.
- **DC spike**: a peak exactly at the LO frequency, the receiver's own leakage.

Lesson 2 builds on this: how software turns the numbers from the ADC into a spectrum and a waterfall. Lesson 3 covers the SDR specs, such as bandwidth, FFT size, ADC bits and gain, and how each one changes the picture on the screen.
