#!/usr/bin/env python3
"""Hue test: 100 clock times drawn with the clock's hue angles but a random
lightness and chroma for every stripe. Page 1 is the test, page 2 the answers.
Writes hue-test.tex; run pdflatex on it. Change SEED for a different test."""
import math, random

SEED = 1
L_RANGE = (0.40, 0.92)     # lightness limits: not near black, not near white
C_MIN = 0.06               # chroma floor, so nothing looks gray or white
CLOCK = ["FFFFFF", "E40303", "F45A00", "FFAA00", "FFED00", "8DB813",
         "008026", "00AAAA", "0088CC", "004DFF", "3A34D6", "6425CB"]

def oklch_to_linear(L, C, h):
    a, b = C*math.cos(math.radians(h)), C*math.sin(math.radians(h))
    l = (L + 0.3963377774*a + 0.2158037573*b)**3
    m = (L - 0.1055613458*a - 0.0638541728*b)**3
    s = (L - 0.0894841775*a - 1.2914855480*b)**3
    return (4.0767416621*l - 3.3077115913*m + 0.2309699292*s,
            -1.2684380046*l + 2.6097574011*m - 0.3413193965*s,
            -0.0041960863*l - 0.7034186147*m + 1.7076147010*s)

def max_chroma(L, h):
    lo, hi = 0.0, 0.5
    for _ in range(40):
        mid = (lo+hi)/2
        ok = all(-1e-6 <= v <= 1+1e-6 for v in oklch_to_linear(L, mid, h))
        lo, hi = (mid, hi) if ok else (lo, mid)
    return lo

def to_hex(L, C, h):
    enc = lambda v: 12.92*v if v <= 0.0031308 else 1.055*v**(1/2.4)-0.055
    return ''.join('%02X' % round(255*min(1, max(0, enc(v)))) for v in oklch_to_linear(L, C, h))

def hue(hx):
    r, g, b = ((lambda c: c/12.92 if c <= 0.04045 else ((c+0.055)/1.055)**2.4)(int(hx[i:i+2], 16)/255) for i in (0, 2, 4))
    l = (0.4122214708*r + 0.5363325363*g + 0.0514459929*b)**(1/3)
    m = (0.2119034982*r + 0.6806995451*g + 0.1073969566*b)**(1/3)
    s = (0.0883024619*r + 0.2817188376*g + 0.6299787005*b)**(1/3)
    return math.degrees(math.atan2(0.0259040371*l + 0.7827717662*m - 0.8086757660*s,
                                   1.9779984951*l - 2.4285922050*m + 0.4505937099*s)) % 360

HUES = [None] + [hue(hx) for hx in CLOCK[1:]]

def stripe(rng, n):
    """Hex color for number n: white stays white; others get a random lightness and chroma."""
    if n == 0:
        return "FFFFFF"
    while True:
        L = rng.uniform(*L_RANGE)
        top = max_chroma(L, HUES[n])
        if top >= C_MIN + 0.02:
            return to_hex(L, rng.uniform(C_MIN, top), HUES[n])

def flag(x, y, cols, w=0.5, h=1.0):
    s = "".join(r"\definecolor{c}{HTML}{%s}\fill[c] (%.2f,%.2f) rectangle ++(%.2f,%.2f);" % (c, x+i*w, y, w+0.01, h)
                for i, c in enumerate(cols))
    return s + r"\draw[black!50,line width=0.3pt] (%.2f,%.2f) rectangle ++(%.2f,%.2f);" % (x, y, 3*w, h)

rng = random.Random(SEED)
tests = []
for t in rng.sample(range(720), 100):
    hr, mn = t // 60, t % 60
    digits = (hr, mn // 10, mn % 10)
    tests.append(("%d:%02d" % (hr or 12, mn), [stripe(rng, d) for d in digits]))

DX, DY = 2.3, 1.9
pos = lambda i: ((i % 10)*DX, -(i // 10)*DY)
out = [r"\documentclass[tikz,border=0.5in]{standalone}", r"\begin{document}"]
for answers in (False, True):
    out.append(r"\begin{tikzpicture}[x=1cm,y=1cm,font=\sffamily]")
    out.append(r"\node[anchor=west,font=\sffamily\bfseries\large] at (0,2.4) {Hue test %d: %s};" % (SEED, "answers" if answers else "what time is it?"))
    out.append(r"\node[anchor=west,font=\sffamily\small] at (0,1.75) {%s};" % (
        "The same 100 clocks with their times." if answers else
        r"Hour, then the two minute numbers. Each stripe keeps its clock hue angle, but lightness and chroma are random. White (12 or 0) stays white."))
    for i, (time, cols) in enumerate(tests):
        x, y = pos(i)
        out.append(flag(x, y, cols))
        out.append(r"\node[anchor=north,font=\sffamily\scriptsize%s,inner sep=2pt] at (%.2f,%.2f) {%s};"
                   % (r"\bfseries" if answers else "", x+0.75, y, r"%d.\ %s" % (i+1, time) if answers else "%d" % (i+1)))
    out.append(r"\end{tikzpicture}")
out.append(r"\end{document}")
open("hue-test.tex", "w").write("\n".join(out) + "\n")
