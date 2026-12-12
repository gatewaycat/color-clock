# Color clock: color exploration notes

A handoff for a fresh session. It covers what was built, what was found, and what is still open.

## The goal

The clock shows a time as three stripes (hour, tens of minutes, minutes) using 12 colors: white plus 11 hues. The question being explored: are the 11 hues well chosen, and can they be told apart by hue alone, without help from lightness and chroma?

The planned experiment is a clock that randomizes lightness and chroma for each stripe every minute, keeping only the hue angle fixed.

Current position: keep the existing 11 hue angles for now, and test them.

## The clock colors

OKLCH values are lightness L, chroma C, hue h.

| # | Name | Hex | L | C | h |
|---|---|---|---|---|---|
| 12 / 0 | white | FFFFFF | 1.00 | 0 | none |
| 1 | red | E40303 | 0.58 | 0.24 | 29° |
| 2 | tangerine | F45A00 | 0.66 | 0.20 | 41° |
| 3 | orange | FFAA00 | 0.80 | 0.17 | 73° |
| 4 | yellow | FFED00 | 0.93 | 0.20 | 104° |
| 5 | lime | 8DB813 | 0.73 | 0.18 | 125° |
| 6 | green | 008026 | 0.52 | 0.16 | 146° |
| 7 | cyan | 00AAAA | 0.67 | 0.11 | 195° |
| 8 | azure | 0088CC | 0.60 | 0.14 | 242° |
| 9 | blue | 004DFF | 0.52 | 0.27 | 263° |
| 10 | indigo | 3A34D6 | 0.46 | 0.23 | 274° |
| 11 | violet | 6425CB | 0.47 | 0.23 | 292° |

## Files

| File | What it is |
|---|---|
| `oklch-hue-rings.py` | Generator for the 21-page diagram PDF. Self-contained Python, writes `oklch-hue-rings.tex`. |
| `oklch-hue-rings.pdf` | The 21 diagrams (list below). |
| `hue-test.py`, `hue-test.pdf` | 100 random clock times with random lightness and chroma; page 2 has the answers. `SEED`, `L_RANGE`, `C_MIN` are at the top. |
| `hex-swatches-64.tex/.pdf` | 4×4×4 hex grid (digits F, A, 5, 0) with the 12 swatches nearest the clock colors marked. |
| `hex-swatches-216.tex/.pdf` | The 216 web-safe colors, same marking. |

Build:

```
python3 -B oklch-hue-rings.py && pdflatex -interaction=nonstopmode -halt-on-error oklch-hue-rings.tex
python3 -B hue-test.py && pdflatex -interaction=nonstopmode -halt-on-error hue-test.tex
```

Needs TeX Live with TikZ (`texlive-latex-base`, `-latex-recommended`, `-pictures`, `-latex-extra`, `-fonts-recommended`). The generator takes a while to run. Check each change by rendering the page with `pdftoppm -r 80 -f N -l N -png`.

## The diagrams in `oklch-hue-rings.pdf`

1. Equal lightness and equal chroma rings, 24 hues, clock colors marked.
2. Equal lightness, maximum chroma per hue, plus a free-lightness row. Clock colors, evenly spaced hues and pure-hue pointers marked.
3. Clock colors on the hue wheel.
4. The clock hue angles re-colored three ways: A most vivid, B one shared lightness, C one shared lightness and chroma.
5. Eleven evenly spaced hues (20° to 300° in 28° steps), same three ways.
6. Evenly spaced hues on the wheel.
7. Landmarks on the wheel: pure hues, screen primaries, cone peaks.
8. The spectrum by wavelength, red to violet.
9. The spectrum by frequency.
10. All series in lanes on one wheel.
11. Clock and evenly spaced hues on a chroma wheel, joined by lines.
12. Lightness disk, black in the center.
13. Lightness disk, white in the center.
14. As 11, with clock hues at maximum chroma.
15. As 12, with clock hues at maximum chroma.
16. Itten's 12, Munsell's 10, Miller's 11 and the clock on the wheel.
17. Hue against chroma as an xy graph, all series.
18. Hue against lightness as an xy graph, with ties joining the first, second, … color of each series.
19. The lightness–chroma triangle for each of the 11 clock hues.
20. Diagram 1 with hues every 5°.
21. Diagram 2 with hues every 5°, whole columns of marked swatches outlined.

## Findings

### Reference hues (OKLCH angles)

- Hues people judge to be pure: red 20°, yellow 92°, green 163°, blue 241° (converted from CIECAM02).
- Screen primaries: red 29°, yellow 110°, green 142°, blue 264°.
- Cone peaks, approximate: long 570 nm (112°), medium 540 nm (148°), short 445 nm (286°).
- Single-wavelength light covers about 20° (700 nm) round to about 298° (400 nm). Hues from about 298° through 360° to 20° are purples and magentas that no single wavelength makes.

### About the clock colors

- **The clock uses lightness as a cue.** Lime, green, cyan and azure sit well below their most vivid point (green is at lightness 0.52 where the screen's most vivid green is 0.87). Red, tangerine, orange, yellow and blue are at or near their most vivid.
- **Itten and Miller made similar lightness choices.** On diagram 18 the clock, Itten and Miller track each other closely, especially red through lime; the evenly spaced most-vivid series is far lighter in the greens and cyans.
- **Likely reasons greens are dark.** At full vividness on a screen, yellow, lime and green are all very light (0.87–0.93), so lightness can't separate them. Real pigments can't make light vivid greens (the real-surface limit on diagram 18 drops to about 0.6 by 160°). The typical "green" people picture is mid-lightness (from memory, not checked).
- **Closest hue pairs.** Blue and indigo are 11° apart, red and tangerine 12°. These are the pairs most likely to fail when lightness is randomized. Blue, indigo and violet currently differ partly by lightness and chroma.
- **Hue separation depends on chroma.** The distance between two hues is roughly chroma × angle, so low-chroma versions of neighbouring hues are much closer together.
- **Cyan has the narrowest range.** Its maximum chroma is about 0.15, the least of the 11, so it limits any chroma band shared by all hues.
- **The usable shapes differ a lot.** Each hue's lightness–chroma region is a triangle (black, white, most vivid point). The vivid tip is high for yellow through cyan and low for blue through violet. The triangles only overlap near the gray side.

### About hue angles and perception

- **The user's own observation:** three evenly spaced oranges between red and yellow could not be told apart reliably, but slightly-orange red against red, and slightly-green yellow against yellow, were easy. This suggests placing hues at pure hues, just off them, and at one midpoint, rather than evenly.
- **Naming is harder than comparing.** Reading a clock is naming a color with nothing beside it. People manage roughly 10–12 hues this way, so 11 is near the ceiling (from memory).
- **Warm hues change name when dark.** Dark orange reads as brown, dark yellow as olive, light red as pink.
- **Constant-hue lines are not exact.** The user sees the constant-hue columns on diagrams 20 and 21 as crooked, sometimes bending more than once. Likely causes: OKLCH is an average fit to other people's matches; real hue shifts with lightness and chroma (Abney, Bezold–Brücke); name changes; neighbouring swatches; an uncalibrated screen or viewer.

### History notes (from memory unless stated)

- Itten's 12-color wheel (1961) is the most famous school color wheel. The hex values used here are a common screen rendering, not measured.
- Munsell's 10 hues are plotted at value 5, chroma 6, converted with the `colour-science` library.
- Edith Jeanblanc Miller (1902–1972) made an 11-color wheel: R, RO, YO, Y, YG, G, BG, T, B, P, RP. The hex values here are rough samples from a video frame of a printed reconstruction supplied by the user. Web sources for her could not be reached from the session.
- Discussion also covered Newton's ROYGBIV (his "blue" was possibly nearer cyan and "indigo" nearer today's blue) and Russian having separate basic words for light and dark blue.

### Hex grid matches

- 64-grid nearest swatches: FFF, F00, F50, FA0, FF0, 5A0, 050, 0AA, 0AF, 05F, 00F, 50F.
- 216-grid nearest swatches: FFF, C00, F60, F90, FF0, 9C0, 093, 099, 39C, 03F, 33C, 63C.

## The hue test

`hue-test.pdf` keeps each clock hue angle and randomizes lightness (0.40–0.92) and chroma (0.06 up to the screen limit at that lightness). White stays white.

Known weaknesses:

- Chroma is drawn up to each hue's own limit, so some cues survive. A very light vivid stripe can only be yellow or lime; a very vivid dark one can only be blue, indigo or violet.
- Many stripes come out brownish or olive, which tests naming as much as hue.

The test has been generated but the user has not reported results yet.

## Open questions and ideas

- **Take the test and record which pairs get confused.** The prediction is blue/indigo, red/tangerine, and the brown versions of red/tangerine/orange.
- **A stricter test.** Use one shared band for all hues (for example lightness 0.60–0.75, chroma 0.08–0.12) so lightness and chroma carry no information at all. Cyan sets the chroma limit. Neighbouring hues only need to share most of their range, so the band could drift slowly round the wheel.
- **Personal constant-hue lines.** Build an interactive page where, for each clock hue and lightness, the user nudges the angle until it matches a reference. Then define each clock hue as a crooked line rather than one angle. This was offered and not yet built.
- **Adjust the 11 angles.** If the test shows failures, respace the blue–violet end and the red–orange end. Compare against the anchor idea (pure hues plus near neighbours).
- **Default lightness and chroma per hue.** Decide a default point in each triangle on diagram 19, and a region around it to randomize within.
- **The live clock.** Add a mode to `index.html` that randomizes lightness and chroma each minute. Not started; `index.html` has not been changed.
- **How to treat white.** It has no hue. Options: keep it white, or let it vary through light grays with a chroma floor keeping the hues distinct from it.

## Working conventions used so far

- Diagrams are generated with LaTeX/TikZ from Python; every change is checked by rendering the page.
- Work is committed and pushed to branch `claude/happy-cray-od79qy`. No pull request has been opened.
- Captions and notes on diagrams are written in plain words, with explanations below the figure rather than in long subtitles.
