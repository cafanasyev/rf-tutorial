# RF tutorial: writing rules

The tutorial is for a general audience: programmers and curious people with no radio
background. Every rule below came from an explanation that failed and had to be redone.

## Explaining

1. **Define every term where it first appears, even "obvious" ones.** "Station", "a 3 Hz
   wave" and "ADC" all broke explanations because they were never defined. Test each noun:
   would a programmer who has never cared about radio know it? If not, explain it on the
   spot. Spell out every abbreviation.
2. **Never skip a link in the chain.** Follow the path the signal takes: antenna →
   heterodyne (from the crystal) → filter → ADC → numbers → FFT → screen. Leaving out the
   heterodyne made everything after it unreadable.
3. **Problem before solution.** Each section opens with why it is needed. The FFT exists
   because the raw stream is a scribble. The heterodyne exists because the ADC can't keep up
   with 100 MHz.
4. **Show the mechanism, not just the result.** "Multiplying gives the difference and the
   sum" is a result. It becomes clear only when the reader sees why: the two waves drift in
   and out of step, and that alternation is the slow wave.
5. **Familiar phenomenon first, then radio, then numbers.** Use physical-world analogies:
   a swing pushed in rhythm.
   Never use price charts or analogies aimed at one particular reader.
6. **One worked example with tiny numbers, then the real scale.** Show 4 samples
   (+1, −1, +1, −1) first, then 2,400 samples per millisecond.
7. **Real frequencies from real life.** Use FM broadcast at 100.5 MHz, PMR446 walkie-talkies
   at 446 MHz, Wi-Fi at 2.4 GHz and ham radio. Rulers show absolute MHz, as a real receiver
   does. Never start a ruler at 0, and never use bare minus/plus offsets.
8. **Formulas and programmer terms come after the picture, never instead of it.** "1/X" and
   "dot product" are summaries.
9. **One name per thing, and the name hardware engineers use.** Prefer real terms (NCO, mixer,
   bin, block, FFT size) over invented ones like "metronome". Once something is called the NCO, it
   stays the NCO everywhere. Don't switch between "probe", "reference wave" and "NCO".

## Simulators (widgets/)

10. **Show the mechanism.** Every control changes something physical. No buttons that do
    nothing meaningful. Use sliders consistently across widgets. When zoomed, keep an
    overview so the reader sees where they are in the whole band.
    Every widget loads `../assets/motion.js` in its `<head>`: it pauses drawing off screen,
    adds a pause button to widgets that animate on their own (`<body data-autoplay>`), honours
    reduced motion, and makes the `#st` explanation text a screen-reader live region.
    Canvas colours come from the `--scope-*` variables in `assets/theme.css` via
    `scope('probe')` etc.; never hard-code them. Canvas text is at least 13 px, the same on-screen size as figure labels on a phone.

## Pictures

14. **One picture per idea, placed where that idea is first explained.** Never bundle
    several topics into one figure. To show what a real part looks like (crystal, tuner
    chip, board), prefer real photos with a free licence from Wikimedia Commons, credited
    in the caption (author, licence, link), stored in `assets/img/`. Mark the relevant part
    on the photo. A figure lives in its own file, `content/<lang>/figures/<name>.html`, and the
    lesson places it with `{{figure name}}`. Image paths there start with `{{root}}assets/`.
    Figure labels must be about 13 px on a 380 px phone screen, the same as simulator text.
    Scale the font with the viewBox width: about 23 for a 600-wide figure, 16 for 420, 34
    for 879 and 46 for 1200. Labels on photos sit on dark boxes; resize the box with the
    text and keep it inside the photo. A figure inside a list item is narrower: give it a
    bigger font. No text anywhere on the site is below 13 px on screen. Check with
    `tools/audit_layout.py` and `tools/screenshot.py --width 380`.

## Voice

11. **Write tutorial prose, not a chat answer.** Use a neutral voice, never address the
    reader ("you"/"ти"), and avoid conversational openers ("First, what X means…"). Use
    short sentences with one idea each.

## Process

12. **Explain new material in chat first.** Put it into the lesson only after the user
    confirms it is clear. Before showing any text, reread it as a newcomer and look for the
    first undefined word or logical jump.
13. **Edit markdown, never the built HTML.** Lessons are written in `content/en/*.md` and
    `content/uk/*.md`. `python3 -I tools/build.py` builds `site/` (run it after every change, or
    keep `--watch` running). `site/` is generated: never edit it by hand. The markdown subset,
    `{{widget name | title}}` and `{{figure name}}` are described at the top of `tools/build.py`.
16. **Keep both languages in sync.** Keep the two language versions of each lesson parallel
    block for block (same paragraphs, lists, widgets and figures in the same order):
    `assets/lang-sync.js` relies on that to keep the reading position when the language is
    switched. The build checks it and fails with the first differing block. Ukrainian widgets
    are generated: edit `widgets/*.html` and add translations to `tools/make_uk_widgets.py`.
    Check pages with `tools/screenshot.py --width 380`.

## Navigation

15. **The table of contents is generated.** The build adds ids `sec-N` / `sec-N-M` to every
    `##` / `###` heading (the same numbers in both languages) and writes the lesson list into
    `site/assets/toc.js`. A new lesson is a new `NN-name.md` in both languages, with `title`,
    `lede`, `short` and `card` in its front matter.
