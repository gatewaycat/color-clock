#!/usr/bin/env python3
"""Generate oklch-hue-rings.tex: hue rings of constant OKLCH lightness and
chroma. For each lightness L, the chroma is the largest one that every hue
can reach inside the sRGB gamut, so each row is the most vivid ring that is
still perfectly even in lightness and chroma."""
import math

def oklch_to_linear(L, C, h):
    a, b = C*math.cos(math.radians(h)), C*math.sin(math.radians(h))
    l = (L + 0.3963377774*a + 0.2158037573*b)**3
    m = (L - 0.1055613458*a - 0.0638541728*b)**3
    s = (L - 0.0894841775*a - 1.2914855480*b)**3
    return (4.0767416621*l - 3.3077115913*m + 0.2309699292*s,
            -1.2684380046*l + 2.6097574011*m - 0.3413193965*s,
            -0.0041960863*l - 0.7034186147*m + 1.7076147010*s)

def in_gamut(L, C, h):
    return all(-1e-6 <= v <= 1+1e-6 for v in oklch_to_linear(L, C, h))

def max_chroma(L, h):
    lo, hi = 0.0, 0.5
    for _ in range(40):
        mid = (lo+hi)/2
        lo, hi = (mid, hi) if in_gamut(L, mid, h) else (lo, mid)
    return lo

def ring_chroma(L):
    """Largest chroma reachable by every hue at this lightness, and the hue that limits it."""
    return min((max_chroma(L, h/2), h/2) for h in range(720))

def to_hex(L, C, h):
    enc = lambda v: 12.92*v if v <= 0.0031308 else 1.055*v**(1/2.4)-0.055
    return ''.join('%02X' % round(255*min(1, max(0, enc(v)))) for v in oklch_to_linear(L, C, h))

NH = 24                                   # hues per ring, 15 degrees apart
LS = [x/100 for x in range(95, 25, -5)]   # lightness levels, light to dark
rows = [(L, *ring_chroma(L)) for L in LS]
best = max(rows, key=lambda r: r[1])

def cusp(h):
    """Lightness and chroma of the most vivid in-gamut color of a hue."""
    return max((max_chroma(L/200, h), L/200) for L in range(40, 200))[::-1]

CMF = [  # CIE 1931 2-degree observer: (nm, x, y, z), 5 nm steps
    (380, 0.00137, 4e-05, 0.00645), (385, 0.00224, 6e-05, 0.01055), (390, 0.00424, 0.00012, 0.02005),
    (395, 0.00765, 0.00022, 0.03621), (400, 0.01431, 0.0004, 0.06785), (405, 0.02319, 0.00064, 0.1102),
    (410, 0.04351, 0.00121, 0.2074), (415, 0.07763, 0.00218, 0.3713), (420, 0.13438, 0.004, 0.6456),
    (425, 0.21477, 0.0073, 1.03905), (430, 0.2839, 0.0116, 1.3856), (435, 0.3285, 0.01684, 1.62296),
    (440, 0.34828, 0.023, 1.74706), (445, 0.34806, 0.0298, 1.7826), (450, 0.3362, 0.038, 1.77211),
    (455, 0.3187, 0.048, 1.7441), (460, 0.2908, 0.06, 1.6692), (465, 0.2511, 0.0739, 1.5281),
    (470, 0.19536, 0.09098, 1.28764), (475, 0.1421, 0.1126, 1.0419), (480, 0.09564, 0.13902, 0.81295),
    (485, 0.05795, 0.1693, 0.6162), (490, 0.03201, 0.20802, 0.46518), (495, 0.0147, 0.2586, 0.3533),
    (500, 0.0049, 0.323, 0.272), (505, 0.0024, 0.4073, 0.2123), (510, 0.0093, 0.503, 0.1582),
    (515, 0.0291, 0.6082, 0.1117), (520, 0.06327, 0.71, 0.07825), (525, 0.1096, 0.7932, 0.05725),
    (530, 0.1655, 0.862, 0.04216), (535, 0.22575, 0.91485, 0.02984), (540, 0.2904, 0.954, 0.0203),
    (545, 0.3597, 0.9803, 0.0134), (550, 0.43345, 0.99495, 0.00875), (555, 0.51205, 1.0, 0.00575),
    (560, 0.5945, 0.995, 0.0039), (565, 0.6784, 0.9786, 0.00275), (570, 0.7621, 0.952, 0.0021),
    (575, 0.8425, 0.9154, 0.0018), (580, 0.9163, 0.87, 0.00165), (585, 0.9786, 0.8163, 0.0014),
    (590, 1.0263, 0.757, 0.0011), (595, 1.0567, 0.6949, 0.001), (600, 1.0622, 0.631, 0.0008),
    (605, 1.0456, 0.5668, 0.0006), (610, 1.0026, 0.503, 0.00034), (615, 0.9384, 0.4412, 0.00024),
    (620, 0.85445, 0.381, 0.00019), (625, 0.7514, 0.321, 0.0001), (630, 0.6424, 0.265, 5e-05),
    (635, 0.5419, 0.217, 3e-05), (640, 0.4479, 0.175, 2e-05), (645, 0.3608, 0.1382, 1e-05),
    (650, 0.2835, 0.107, -0.0), (655, 0.2187, 0.0816, 0.0), (660, 0.1649, 0.061, 0.0),
    (665, 0.1212, 0.04458, 0.0), (670, 0.0874, 0.032, 0.0), (675, 0.0636, 0.0232, 0.0),
    (680, 0.04677, 0.017, 0.0), (685, 0.0329, 0.01192, 0.0), (690, 0.0227, 0.00821, 0.0),
    (695, 0.01584, 0.00572, 0.0), (700, 0.01136, 0.0041, 0.0), (705, 0.00811, 0.00293, 0.0),
    (710, 0.00579, 0.00209, 0.0), (715, 0.00411, 0.00148, 0.0), (720, 0.0029, 0.00105, 0.0),
    (725, 0.00205, 0.00074, 0.0), (730, 0.00144, 0.00052, 0.0),
]

def oklab_hue(X, Y, Z):
    l = 0.8189330101*X + 0.3618667424*Y - 0.1288597137*Z
    m = 0.0329845436*X + 0.9293118715*Y + 0.0361456387*Z
    s = 0.0482003018*X + 0.2643662691*Y + 0.6338517070*Z
    l, m, s = (math.copysign(abs(v)**(1/3), v) for v in (l, m, s))
    return math.degrees(math.atan2(0.0259040371*l + 0.7827717662*m - 0.8086757660*s,
                                   1.9779984951*l - 2.4285922050*m + 0.4505937099*s)) % 360

# OKLCH hue of each single wavelength; falls steadily from violet (~298) to red (~20).
SPECTRUM = [(oklab_hue(x, y, z), w) for w, x, y, z in CMF if 400 <= w <= 700]

def wavelength(h):
    """Wavelength (nm) of the spectral light with OKLCH hue h, or None if no
    single wavelength has that hue (the purples and magentas)."""
    for (h1, w1), (h2, w2) in zip(SPECTRUM, SPECTRUM[1:]):
        if h2 <= h <= h1 and h1 > h2:
            return w1 + (w2-w1)*(h1-h)/(h1-h2)
    return None

W = 1.2  # swatch size (cm)

def clock_wheel():
    return wheel_page("3. The 12 clock colors on the hue wheel (OKLCH)",
                      [(n, name, hx, *to_oklch(hx)) for n, name, hx in CLOCK],
                      r"Evenly spaced around the whole wheel, the 11 hues would be 33$^\circ$ apart.\\[4pt] "
                      r"White has no hue, so it sits at the center.\\[4pt] "
                      r"Wavelengths around the rim are the single-wavelength light with that hue.")

def even_wheel():
    hs = EVEN_HUES
    Ls, cmin, rows = variants(hs)
    a, b, c = (cols for label, cols in rows)
    names = []
    for h in hs:
        wl = wavelength(h)
        names.append(r"$\approx$ %.0f nm" % wl if wl else (r"$\approx$ 700 nm" if h < 180 else "past 400 nm"))
    return wheel_page("6. The evenly spaced hues on the hue wheel (OKLCH)",
                      [(str(i+1), names[i], to_hex(*a[i]), *a[i]) for i in range(len(hs))],
                      r"Numbered dots: version A, the most vivid color at each hue, so each sits on the gray outline.\\[4pt] "
                      r"Small dots: versions B and C, at one shared lightness (%.3f). C dots all sit at chroma %.3f; "
                      r"where B is no more vivid than that, the two dots coincide.\\[4pt] "
                      r"Hues are 28$^\circ$ apart from 20$^\circ$ to 300$^\circ$; the last gap, back round to red, is 80$^\circ$." % (Ls, cmin),
                      namehead="wavelength", small=c + b)

def hue_of(wl):
    """OKLCH hue of a single wavelength (nm)."""
    for (h1, w1), (h2, w2) in zip(SPECTRUM, SPECTRUM[1:]):
        if w1 <= wl <= w2:
            return h1 + (h2-h1)*(wl-w1)/(w2-w1)

# The four "unique hues": the red, yellow, green and blue that observers judge to
# contain no trace of a neighboring hue. CIECAM02's standard values, converted
# to OKLCH hue angles.
UNIQUE = [("R", "unique red", 20), ("Y", "unique yellow", 92), ("G", "unique green", 163), ("B", "unique blue", 241)]
SCREEN = [("r", "screen red", "FF0000"), ("y", "screen yellow", "FFFF00"),
          ("g", "screen green", "00FF00"), ("b", "screen blue", "0000FF")]
CONES = [("L", 570), ("M", 540), ("S", 445)]   # approximate peak sensitivity, nm

def landmarks_wheel():
    fine = [x/1000 for x in range(200, 1000)]
    data = []
    for lab, name, h in UNIQUE:      # shown at the most vivid screen color of that hue
        C, L = max((max_chroma(L, h), L) for L in fine)
        data.append((lab, name, to_hex(L, C, h), L, C, h))
    data += [(lab, name, hx, *to_oklch(hx)) for lab, name, hx in SCREEN]
    cones = [(lab, hue_of(wl)) for lab, wl in CONES]
    cone_txt = ", ".join(r"%s $\approx$ %d nm (hue %.0f$^\circ$)" % (lab, wl, hue_of(wl)) for lab, wl in CONES)
    return wheel_page("7. Landmarks on the hue wheel: pure hues, screen primaries and cone peaks (OKLCH)", data,
                      r"Circles R, Y, G, B: the ``unique hues'' -- the red, yellow, green and blue that people judge to be pure, "
                      r"with no trace of a neighboring hue (standard CIECAM02 values; individuals vary by 10$^\circ$ or more). "
                      r"Shown at the most vivid screen color of that hue.\\[4pt] "
                      r"Squares r, y, g, b: the screen's own pure colors.\\[4pt] "
                      r"Black markers inside the ring: the wavelength each cone type responds to most strongly: " + cone_txt + r".\\[4pt] "
                      r"Small dots: the 11 clock colors.",
                      namehead="landmark", small=[to_oklch(hx) for n, name, hx in CLOCK[1:]],
                      squares={lab for lab, name, hx in SCREEN}, inner=cones, gaps=False)

def combined_wheel(title="10. All the series on one hue wheel (OKLCH)", custom=None, footnote=None):
    """Series on one wheel, each in its own lane, placed by hue only.
    custom: [(lane name, radius, shape, [(label, hue, hex)])] to replace the default lanes."""
    R1, R2 = 7.5, 8.3
    fine = [x/1000 for x in range(200, 1000)]
    vivid = lambda h: max((max_chroma(L, h), L) for L in fine)
    out = [r"\begin{tikzpicture}[x=1cm,y=1cm,font=\sffamily]",
           r"\node[anchor=west,font=\sffamily\bfseries\large] at (-10.3,11.6) {%s};" % title,
           r"\node[anchor=west,font=\sffamily\small] at (-10.3,10.95) {Angle = hue. Each series has its own lane, "
           r"so markers on the same spoke have the same hue. Distance from the center means nothing here.};"]
    step = 2
    for h in range(0, 360, step):
        L, C = cusp(h + step/2)
        out.append(r"\definecolor{c}{HTML}{%s}\fill[c] (%d:%.2f) arc (%d:%.1f:%.2f) -- (%.1f:%.2f) arc (%.1f:%d:%.2f) -- cycle;"
                   % (to_hex(L, C, h + step/2), h, R1, h, h+step+0.3, R1, h+step+0.3, R2, h+step+0.3, h, R2))
    for h in range(0, 360, 30):
        wl = wavelength(h)
        out.append(r"\draw[black!15,line width=0.4pt] (0,0) -- (%d:%.2f);" % (h, R1))
        out.append(r"\node[font=\sffamily\scriptsize,align=center] at (%d:%.2f) {%d$^\circ$%s};"
                   % (h, R2+0.6, h, r"\\%.0f nm" % wl if wl else ""))
    h_violet, h_red = SPECTRUM[0][0], SPECTRUM[-1][0]
    out.append(r"\draw[line width=1pt] (%.1f:%.2f) arc (%.1f:%.1f:%.2f);" % (h_violet, R2+1.3, h_violet, h_red+360, R2+1.3))
    out.append(r"\draw[line width=1pt] (%.1f:%.2f) -- (%.1f:%.2f) (%.1f:%.2f) -- (%.1f:%.2f);"
               % (h_violet, R2+1.1, h_violet, R2+1.5, h_red, R2+1.1, h_red, R2+1.5))
    out.append(r"\node[font=\sffamily\scriptsize\itshape,align=center,rotate=70] at (-20:%.2f) {non-spectral hues};" % (R2+1.75))

    # Each series: (lane name, radius, shape, [(label, hue, hex or None for black)])
    clock = [(n, to_oklch(hx)[2], hx) for n, name, hx in CLOCK[1:]]
    even = []
    for i, h in enumerate(EVEN_HUES):
        C, L = vivid(h)
        even.append((str(i+1), h, to_hex(L, C, h)))
    pure = []
    for lab, name, h in UNIQUE:
        C, L = vivid(h)
        pure.append((lab, h, to_hex(L, C, h)))
    screen = [(lab, to_oklch(hx)[2], hx) for lab, name, hx in SCREEN]
    cones = [(lab, hue_of(wl), None) for lab, wl in CONES]
    series = [("Clock colors", 6.7, "circle", clock), ("Evenly spaced hues", 5.6, "rectangle", even),
              ("Pure hues", 4.5, "circle", pure), ("Screen primaries", 3.4, "rectangle", screen),
              ("Cone peaks", 2.3, "circle", cones)]
    if custom:
        series = custom
    for name, r, shape, items in series:
        out.append(r"\draw[black!30,line width=0.5pt] (0,0) circle (%.2f);" % r)
        out.append(r"\node[font=\sffamily\scriptsize\bfseries,fill=white,inner sep=2pt,rotate=70] at (340:%.2f) {%s};" % (r, name))
    for name, r, shape, items in series:
        for lab, h, hx in items:
            out.append(r"\draw[black!55,line width=0.5pt] (%.1f:%.2f) -- (%.1f:%.2f);" % (h, r, h, R1))
    for name, r, shape, items in series:
        for lab, h, hx in items:
            L = to_oklch(hx)[0] if hx else 0
            out.append(r"%s\node[%s,fill=%s,draw=black,line width=0.6pt,inner sep=0pt,minimum size=%s,"
                       r"font=\sffamily\bfseries\scriptsize,text=%s] at (%.1f:%.2f) {%s};"
                       % (r"\definecolor{c}{HTML}{%s}" % hx if hx else "", shape, "c" if hx else "black",
                          {"rectangle": "0.52cm", "circle": "0.6cm", "diamond": "0.8cm"}.get(shape, "0.68cm"),
                          "black" if L > 0.66 else "white", h, r, lab))
    out.append(r"\node[circle,fill=white,draw=black,line width=0.6pt,inner sep=0pt,minimum size=0.6cm,"
               r"font=\sffamily\bfseries\scriptsize] at (0,0) {12};")
    # Table: hue of every marker, lane by lane
    x0, y = 11.2, 7.6
    names = {n: name for n, name, hx in CLOCK}
    names.update({lab: name for lab, name, h in UNIQUE})
    names.update({lab: name for lab, name, hx in SCREEN})
    names.update({lab: "%s cone, %d nm" % (lab, wl) for lab, wl in CONES})
    for sname, r, shape, items in series:
        out.append(r"\node[anchor=west,font=\sffamily\bfseries\small] at (%.2f,%.2f) {%s};" % (x0, y, sname))
        y -= 0.2
        per_row = 4
        for i, (lab, h, hx) in enumerate(items):
            cx, cy = x0 + (i % per_row)*2.6, y - 0.55*(i//per_row + 1)
            L = to_oklch(hx)[0] if hx else 0
            out.append(r"%s\node[%s,fill=%s,draw=black,line width=0.5pt,inner sep=0pt,minimum size=0.42cm,"
                       r"font=\sffamily\bfseries\tiny,text=%s] at (%.2f,%.2f) {%s};"
                       % (r"\definecolor{c}{HTML}{%s}" % hx if hx else "", shape, "c" if hx else "black",
                          "black" if L > 0.66 else "white", cx+0.2, cy, lab))
            out.append(r"\node[anchor=west,font=\sffamily\small] at (%.2f,%.2f) {%.0f$^\circ$};" % (cx+0.5, cy, h))
        y -= 0.55*((len(items)-1)//per_row + 1) + 0.75
    out.append(r"\node[anchor=north west,font=\sffamily\small,text width=10.2cm,align=left] at (%.2f,%.2f) "
               r"{%s};" % (x0-0.1, y+0.3, footnote or r"White (12) has no hue and sits at the center.\\[4pt]"
                           r"Evenly spaced hues and pure hues are shown at the most vivid screen color of that hue."))
    out.append(r"\end{tikzpicture}")
    return out

def vivid_clock():
    """The clock's hue angles at their most vivid: [(number, name, hex, L, C, h)], white unchanged."""
    hs = [to_oklch(hx)[2] for n, name, hx in CLOCK[1:]]
    a = variants(hs)[2][0][1]
    return ([(CLOCK[0][0], CLOCK[0][1], CLOCK[0][2], *to_oklch(CLOCK[0][2]))]
            + [(n, name, to_hex(*c), *c) for (n, name, hx), c in zip(CLOCK[1:], a)])

def series_wheel(num=11, vivid=False):
    """Clock colors and evenly spaced hues on one wheel at their true chroma,
    each series joined by a line, with the pure hues as radial lines."""
    out, S, R1, R2 = wheel_base("%d. %s and evenly spaced hues on one wheel (OKLCH)"
                                % (num, "Clock hues at their most vivid" if vivid else "Clock colors"))
    clock = vivid_clock() if vivid else [(n, name, hx, *to_oklch(hx)) for n, name, hx in CLOCK]
    even = []
    for i, (L, C, h) in enumerate(variants(EVEN_HUES)[2][0][1]):
        wl = wavelength(h)
        even.append((str(i+1), r"$\approx$ %.0f nm" % wl if wl else (r"$\approx$ 700 nm" if h < 180 else "past 400 nm"),
                     to_hex(L, C, h), L, C, h))
    # Pure hues: radial lines, lettered on the hue ring
    for lab, name, h in UNIQUE:
        out.append(r"\draw[black,line width=1.1pt] (0,0) -- (%.1f:%.2f);" % (h, R1))
        out.append(r"\node[circle,fill=black,draw=white,line width=0.6pt,text=white,inner sep=0pt,minimum size=0.5cm,"
                   r"font=\sffamily\bfseries\scriptsize] at (%.1f:%.2f) {%s};" % (h, (R1+R2)/2, lab))
    # A line through each series, in order
    path = lambda rows: " -- ".join("(%.1f:%.3f)" % (h, C*S) for n, name, hx, L, C, h in rows if C > 0.01)
    out.append(r"\draw[white,line width=3pt,line join=round] %s;" % path(even))
    out.append(r"\draw[black,line width=1.3pt,line join=round,dash pattern=on 5pt off 2.5pt] %s;" % path(even))
    out.append(r"\draw[white,line width=3pt,line join=round] %s;" % path(clock))
    out.append(r"\draw[black,line width=1.3pt,line join=round] %s;" % path(clock))
    def marker(n, hx, L, pos, shape, size):
        out.append(r"\definecolor{c}{HTML}{%s}\node[%s,fill=c,draw=black,line width=0.6pt,inner sep=0pt,minimum size=%s,"
                   r"font=\sffamily\bfseries\scriptsize,text=%s] at %s {%s};"
                   % (hx, shape, size, "black" if L > 0.66 else "white", pos, n))
    # Squares are drawn first and slightly larger, so a circle on the same spot still shows both.
    for n, name, hx, L, C, h in even:
        marker(n, hx, L, "(%.1f:%.3f)" % (h, C*S), "rectangle", "0.7cm")
    for n, name, hx, L, C, h in clock:
        marker(n, hx, L, "(%.1f:%.3f)" % (h, C*S) if C > 0.01 else "(0,0)", "circle", "0.56cm")
    # Two tables
    x0, dy = 11.2, 0.6
    def table(y0, head, namehead, rows, shape, linestyle):
        out.append(r"\node[anchor=west,font=\sffamily\bfseries] at (%.2f,%.2f) {%s};" % (x0-0.1, y0+0.75, head))
        out.append(r"\draw[black,line width=1.3pt%s] (%.2f,%.2f) -- ++(1.6,0);" % (linestyle, x0+7.0, y0+0.75))
        cols = [(1.0, "west", namehead), (3.3, "west", "hex"), (5.8, "east", "$L$"), (7.1, "east", "$C$"), (8.4, "east", "hue")]
        for dx, anc, h in cols:
            out.append(r"\node[anchor=%s,font=\sffamily\bfseries\small] at (%.2f,%.2f) {%s};" % (anc, x0+dx, y0, h))
        out.append(r"\draw[line width=0.5pt] (%.2f,%.2f) -- ++(8.7,0);" % (x0-0.1, y0-0.32))
        for j, (n, name, hx, L, C, h) in enumerate(rows):
            y = y0 - (j+1)*dy - 0.05
            marker(n, hx, L, "(%.2f,%.2f)" % (x0+0.3, y), shape, "0.44cm")
            for (dx, anc, _), txt in zip(cols, (name, r"\texttt{%s}" % hx, "%.2f" % L, "%.2f" % C,
                                                "%.0f$^\\circ$" % h if C > 0.01 else "--")):
                out.append(r"\node[anchor=%s,font=\sffamily\small] at (%.2f,%.2f) {%s};" % (anc, x0+dx, y, txt))
        return y0 - (len(rows)+1)*dy
    y = table(9.6, "Clock hues, most vivid (circles, solid line)" if vivid else "Clock colors (circles, solid line)",
              "color", clock, "circle", "")
    y = table(y - 1.2, "Evenly spaced hues (squares, dashed line)", "wavelength", even, "rectangle", ",dash pattern=on 5pt off 2.5pt")
    out.append(r"\node[anchor=north west,font=\sffamily\small,text width=9cm,align=left] at (%.2f,%.2f) "
               r"{%s\\[4pt]"
               r"Black radial lines R, Y, G, B: the hues people judge to be pure red, yellow, green and blue "
               r"(20$^\circ$, 92$^\circ$, 163$^\circ$, 241$^\circ$).\\[4pt]White (12) has no hue and sits at the center.};"
               % (x0-0.1, y-0.3, "Both series are shown at their most vivid, so both sit on the screen outline; "
                  "the clock's hue angles are kept, but not its lightness or chroma." if vivid
                  else "Evenly spaced hues are shown at their most vivid, so they sit on the screen outline."))
    out.append(r"\end{tikzpicture}")
    return out

def lightness_disk(num, white_center=False, vivid=False):
    """Diagram 2 bent into a disk: angle = hue, distance from the center =
    lightness, every point as vivid as the screen allows. Black is in the
    middle and white at the rim, or the other way round with white_center."""
    R = 8.0
    rad = (lambda L: (1-L)*R) if white_center else (lambda L: L*R)
    inner, outer = ("white", "black") if white_center else ("black", "white")
    out = [r"\begin{tikzpicture}[x=1cm,y=1cm,font=\sffamily]",
           r"\node[anchor=west,font=\sffamily\bfseries\large] at (-10.3,11.6) {%d. Lightness disk%s: %s at the center, %s at the rim (OKLCH, sRGB gamut)};"
           % (num, ", clock hues at their most vivid" if vivid else "", inner, outer),
           r"\node[anchor=west,font=\sffamily\small] at (-10.3,10.95) {Angle = hue. Distance from the center = %s. "
           % ("darkness (lightness falls from 1 at the center to 0 at the rim)" if white_center else "lightness"),
           r"Every point is the most vivid color a screen can show at that hue and lightness (diagram 2 as a disk).};"]
    hstep, n = 3, 40
    # Painted from the rim inward as whole pie slices, so inner rings cover outer ones and no seams show.
    for j in reversed(range(n)):
        L = 1-(j+0.5)/n if white_center else (j+0.5)/n
        r1 = (j+1)/n*R
        for h in range(0, 360, hstep):
            hx = to_hex(L, max_chroma(L, h+hstep/2), h+hstep/2)
            out.append(r"\definecolor{c}{HTML}{%s}\fill[c] (0,0) -- (%d:%.3f) arc (%d:%.1f:%.3f) -- cycle;"
                       % (hx, h, r1, h, h+hstep+0.4, r1))
    out.append(r"\draw[black!40,line width=0.5pt] (0,0) circle (%.2f);" % (R+0.02))
    for L in (0.2, 0.4, 0.6, 0.8):
        out.append(r"\draw[white,opacity=0.35,line width=0.4pt] (0,0) circle (%.2f);" % rad(L))
        out.append(r"\node[font=\sffamily\tiny,text=white,fill=black,fill opacity=0.45,text opacity=1,inner sep=1pt] at (345:%.2f) {%.1f};" % (rad(L), L))
    for h in range(0, 360, 30):
        wl = wavelength(h)
        out.append(r"\draw[black!50,line width=0.4pt] (%d:%.2f) -- (%d:%.2f);" % (h, R+0.05, h, R+0.2))
        out.append(r"\node[font=\sffamily\scriptsize,align=center] at (%d:%.2f) {%d$^\circ$%s};"
                   % (h, R+0.75, h, r"\\%.0f nm" % wl if wl else ""))
    h_violet, h_red = SPECTRUM[0][0], SPECTRUM[-1][0]
    out.append(r"\draw[line width=1pt] (%.1f:%.2f) arc (%.1f:%.1f:%.2f);" % (h_violet, R+1.5, h_violet, h_red+360, R+1.5))
    out.append(r"\draw[line width=1pt] (%.1f:%.2f) -- (%.1f:%.2f) (%.1f:%.2f) -- (%.1f:%.2f);"
               % (h_violet, R+1.3, h_violet, R+1.7, h_red, R+1.3, h_red, R+1.7))
    out.append(r"\node[font=\sffamily\scriptsize\itshape,align=center,rotate=70] at (-20:%.2f) {non-spectral hues};" % (R+1.95))
    # Pure hues: pointers on the rim
    for lab, name, h in UNIQUE:
        out.append(r"\draw[black,line width=1.1pt] (%.1f:%.2f) -- (%.1f:%.2f);" % (h, R-0.35, h, R+0.3))
        out.append(r"\node[circle,fill=black,text=white,inner sep=0pt,minimum size=0.46cm,font=\sffamily\bfseries\scriptsize] at (%.1f:%.2f) {%s};"
                   % (h, R+0.5 if h % 30 > 4 and h % 30 < 26 else R+1.25, lab))
    clock = ([(n_, hx, L, C, h) for n_, name, hx, L, C, h in vivid_clock()[1:]] if vivid
             else [(n_, hx, *to_oklch(hx)) for n_, name, hx in CLOCK[1:]])
    even = [(str(i+1), to_hex(L, C, h), L, C, h) for i, (L, C, h) in enumerate(variants(EVEN_HUES)[2][0][1])]
    path = lambda rows: " -- ".join("(%.1f:%.3f)" % (h, rad(L)) for n_, hx, L, C, h in rows)
    out.append(r"\draw[white,line width=3pt,line join=round] %s;" % path(even))
    out.append(r"\draw[black,line width=1.3pt,line join=round,dash pattern=on 5pt off 2.5pt] %s;" % path(even))
    out.append(r"\draw[white,line width=3pt,line join=round] %s;" % path(clock))
    out.append(r"\draw[black,line width=1.3pt,line join=round] %s;" % path(clock))
    # With white in the center the light colors crowd together, so the markers are smaller there.
    sizes = ("0.44cm", "0.38cm", r"\tiny") if white_center else ("0.7cm", "0.56cm", r"\scriptsize")
    for rows, shape, size in ((even, "rectangle", sizes[0]), (clock, "circle", sizes[1])):
        for n_, hx, L, C, h in rows:
            out.append(r"\definecolor{c}{HTML}{%s}\node[%s,fill=c,draw=black,line width=0.6pt,inner sep=0pt,minimum size=%s,"
                       r"font=\sffamily\bfseries%s,text=%s] at (%.1f:%.3f) {%s};"
                       % (hx, shape, size, sizes[2], "black" if L > 0.66 else "white", h, rad(L), n_))
    x0 = 11.0
    out.append(r"\draw[black,line width=1.3pt] (%.2f,6.0) -- ++(1.4,0);" % x0)
    out.append(r"\node[anchor=west,font=\sffamily\small] at (%.2f,6.0) {%s};" % (x0+1.6, "Clock hues (circles), at their most vivid" if vivid else "Clock colors (circles), in their actual colors"))
    out.append(r"\draw[black,line width=1.3pt,dash pattern=on 5pt off 2.5pt] (%.2f,5.3) -- ++(1.4,0);" % x0)
    out.append(r"\node[anchor=west,font=\sffamily\small] at (%.2f,5.3) {Evenly spaced hues (squares), at their most vivid};" % (x0+1.6))
    out.append(r"\node[anchor=north west,font=\sffamily\small,text width=9.5cm,align=left] at (%.2f,4.7) "
               r"{Markers R, Y, G, B on the rim: the hues people judge to be pure red, yellow, green and blue.\\[4pt]"
               r"White (clock 12) has no hue: it is the %s. Black is the %s.\\[4pt]"
               r"Hex, lightness, chroma and hue for both series are in the tables on diagram %d.\\[4pt]%s};"
               % (x0-0.1, *(("center point", "whole rim") if white_center else ("whole rim", "center point")),
                  14 if vivid else 11,
                  "Each marker sits at the lightness where its hue is most vivid, so every marker blends into the disk behind it." if vivid
                  else "A clock circle that blends into the disk is as vivid as the screen allows at that hue and lightness; "
                       "one that stands out as duller (lime, green, cyan, azure) is less vivid than it could be."))
    out.append(r"\end{tikzpicture}")
    return out

# Johannes Itten's 12-part wheel (1961), in a widely used screen rendering of his printed colors.
ITTEN = [("Y", "yellow", "F4E500"), ("YO", "yellow-orange", "FDC60B"), ("O", "orange", "F18E1C"),
         ("RO", "red-orange", "EA621F"), ("R", "red", "E32322"), ("RV", "red-violet", "C4037D"),
         ("V", "violet", "6D398B"), ("BV", "blue-violet", "444E99"), ("B", "blue", "2A71B0"),
         ("BG", "blue-green", "0696BB"), ("G", "green", "008E5B"), ("YG", "yellow-green", "8CBB26")]
# Albert Munsell's 10 hues: each one's middle sample (value 5, chroma 6) converted to a screen color.
MUNSELL = [("R", "5R red", "AA6765"), ("YR", "5YR yellow-red", "A46D46"), ("Y", "5Y yellow", "8E782C"),
           ("GY", "5GY green-yellow", "6D8138"), ("G", "5G green", "3B8767"), ("BG", "5BG blue-green", "238781"),
           ("B", "5B blue", "2D849A"), ("PB", "5PB purple-blue", "617BA2"), ("P", "5P purple", "8A7099"),
           ("RP", "5RP red-purple", "A2697E")]

# Edith Jeanblanc Miller's 11 hues (about 1950). Colors sampled from a video frame of a
# printed reconstruction and brightened so the paper reads as white: rough estimates only.
MILLER = [("R", "red", "FF5752"), ("RO", "red-orange", "FC9335"), ("YO", "yellow-orange", "F9B12A"),
          ("Y", "yellow", "F1DA28"), ("YG", "yellow-green", "76B426"), ("G", "green", "23A256"),
          ("BG", "blue-green", "1FACB1"), ("T", "turquoise", "02A7F4"), ("B", "blue", "1885F4"),
          ("P", "purple", "5D54C4"), ("RP", "red-purple", "D345A2")]

def historic_wheel(num=16):
    """Itten's 12 and Munsell's 10 on the chroma wheel, with the clock colors."""
    out, S, R1, R2 = wheel_base("%d. Itten's 12, Munsell's 10 and Miller's 11 on the hue wheel, with the clock colors (OKLCH)" % num)
    fine = [x/1000 for x in range(200, 1000)]
    clock = [(n, name, hx, *to_oklch(hx)) for n, name, hx in CLOCK]
    itten = sorted(((lab, name, hx, *to_oklch(hx)) for lab, name, hx in ITTEN), key=lambda r: r[5])
    miller = sorted(((lab, name, hx, *to_oklch(hx)) for lab, name, hx in MILLER), key=lambda r: r[5])
    munsell = []
    for lab, name, hx in MUNSELL:      # keep the hue angle, show at the most vivid screen color
        h = to_oklch(hx)[2]
        C, L = max((max_chroma(L, h), L) for L in fine)
        munsell.append((lab, name, to_hex(L, C, h), L, C, h))
    munsell.sort(key=lambda r: r[5])
    path = lambda rows: " -- ".join("(%.1f:%.3f)" % (h, C*S) for n, name, hx, L, C, h in rows if C > 0.01)
    styles = {"munsell": ",dash pattern=on 1.5pt off 2pt", "itten": ",dash pattern=on 5pt off 2.5pt", "clock": "",
              "miller": ",dash pattern=on 7pt off 2pt on 1.5pt off 2pt"}
    for key, rows, closed in (("munsell", munsell, True), ("itten", itten, True), ("miller", miller, True), ("clock", clock, False)):
        p = path(rows) + (" -- cycle" if closed else "")
        out.append(r"\draw[white,line width=3pt,line join=round] %s;" % p)
        out.append(r"\draw[black,line width=1.3pt,line join=round%s] %s;" % (styles[key], p))
    def marker(n, hx, L, pos, shape, size):
        out.append(r"\definecolor{c}{HTML}{%s}\node[%s,fill=c,draw=black,line width=0.6pt,inner sep=0pt,minimum size=%s,"
                   r"font=\sffamily\bfseries\tiny,text=%s] at %s {%s};"
                   % (hx, shape, size, "black" if L > 0.66 else "white", pos, n))
    for n, name, hx, L, C, h in munsell:
        marker(n, hx, L, "(%.1f:%.3f)" % (h, C*S), "diamond", "0.82cm")
    for n, name, hx, L, C, h in itten:
        marker(n, hx, L, "(%.1f:%.3f)" % (h, C*S), "rectangle", "0.56cm")
    for n, name, hx, L, C, h in miller:
        marker(n, hx, L, "(%.1f:%.3f)" % (h, C*S), "regular polygon,regular polygon sides=6", "0.7cm")
    for n, name, hx, L, C, h in clock:
        marker(n, hx, L, "(%.1f:%.3f)" % (h, C*S) if C > 0.01 else "(0,0)", "circle", "0.5cm")
    x0, dy = 11.2, 0.47
    def table(y0, head, rows, shape, size, linestyle):
        out.append(r"\node[anchor=west,font=\sffamily\bfseries] at (%.2f,%.2f) {%s};" % (x0-0.1, y0+0.75, head))
        out.append(r"\draw[black,line width=1.3pt%s] (%.2f,%.2f) -- ++(1.6,0);" % (linestyle, x0+8.6, y0+0.75))
        cols = [(1.0, "west", "color"), (4.4, "west", "hex"), (6.9, "east", "$L$"), (8.0, "east", "$C$"),
                (9.1, "east", "hue"), (10.3, "east", "gap")]
        for dx, anc, h in cols:
            out.append(r"\node[anchor=%s,font=\sffamily\bfseries\small] at (%.2f,%.2f) {%s};" % (anc, x0+dx, y0, h))
        out.append(r"\draw[line width=0.5pt] (%.2f,%.2f) -- ++(10.5,0);" % (x0-0.1, y0-0.32))
        for j, (n, name, hx, L, C, h) in enumerate(rows):
            y = y0 - (j+1)*dy - 0.05
            marker(n, hx, L, "(%.2f,%.2f)" % (x0+0.3, y), shape, size)
            gap = (rows[(j+1) % len(rows)][5] - h) % 360
            for (dx, anc, _), txt in zip(cols, (name, r"\texttt{%s}" % hx, "%.2f" % L, "%.2f" % C,
                                                "%.0f$^\\circ$" % h, "%.0f$^\\circ$" % gap)):
                out.append(r"\node[anchor=%s,font=\sffamily\small] at (%.2f,%.2f) {%s};" % (anc, x0+dx, y, txt))
        return y0 - (len(rows)+1)*dy
    y = table(9.6, "Itten's 12, 1961 (squares, dashed line)", itten, "rectangle", "0.38cm", styles["itten"])
    y = table(y - 1.15, "Munsell's 10, 1905 (diamonds, dotted line)", munsell, "diamond", "0.56cm", styles["munsell"])
    y = table(y - 1.15, "Miller's 11, about 1950 (hexagons, dash-dot line)", miller,
              "regular polygon,regular polygon sides=6", "0.5cm", styles["miller"])
    out.append(r"\draw[black,line width=1.3pt] (%.2f,%.2f) -- ++(1.6,0);" % (x0+8.6, y-0.55))
    out.append(r"\node[anchor=west,font=\sffamily\bfseries] at (%.2f,%.2f) {Clock colors (circles, solid line)};" % (x0-0.1, y-0.55))
    out.append(r"\node[anchor=north west,font=\sffamily\small,text width=10.4cm,align=left] at (%.2f,%.2f) "
               r"{Itten's colors are a common screen rendering of his printed wheel, at their true positions.\\[4pt]"
               r"Munsell's hue angles come from his middle samples (value 5, chroma 6); each is drawn at the most vivid "
               r"screen color of that hue, so the diamonds sit on the screen outline.\\[4pt]"
               r"Miller's colors are rough estimates sampled from a video frame of a printed reconstruction; "
               r"her hue angles are more reliable than her lightness or chroma.\\[4pt]"
               r"Clock values are in the table on diagram 11. ``Gap'' is the hue step to the next color round the wheel.};" % (x0-0.1, y-1.0))
    out.append(r"\end{tikzpicture}")
    for label, rows in (("Itten", itten), ("Munsell", munsell), ("Miller", miller)):
        print(label, [(n, round(h)) for n, name, hx, L, C, h in rows])
    return out

def series_graph(num=17, lightness=False):
    """The hue wheel straightened out: hue angle across, chroma (or lightness)
    up, one line per series."""
    XS = 0.08                                # cm per degree
    # Axis minimum and maximum, cm per unit. Nothing plotted goes below lightness 0.35, so that axis starts there.
    base, top, YS = (0.35, 1.0, 19.4) if lightness else (0.0, 0.42, 30.0)
    what = "lightness" if lightness else "chroma"
    X, Y = (lambda h: h*XS), (lambda c: (c-base)*YS)
    W, H = 360*XS, (top-base)*YS
    fine = [x/1000 for x in range(200, 1000)]
    out = [r"\begin{tikzpicture}[x=1cm,y=1cm,font=\sffamily]",
           r"\node[anchor=west,font=\sffamily\bfseries\large] at (-1.6,%.2f) {%d. The hue wheel straightened out: %s of every series (OKLCH)};" % (H+2.6, num, what),
           r"\node[anchor=west,font=\sffamily\small] at (-1.6,%.2f) {Across = hue angle. Up = %s. Each dot is one color of a series, in its own color. %s};"
           % (H+1.95, what, "Gray line: the lightness at which a screen shows each hue most vividly. Dashed gray: the same for any real surface in daylight. "
              "The lightness axis starts at 0.35." if lightness else
              "Gray line: the most vivid a screen can show. Dashed gray: the most vivid any real surface can be in daylight.")]
    # Grid, axes and the hue strip
    for c in ((0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0) if lightness else (0.1, 0.2, 0.3, 0.4)):
        out.append(r"\draw[black!15,line width=0.4pt] (0,%.2f) -- (%.2f,%.2f);" % (Y(c), W, Y(c)))
        out.append(r"\node[anchor=east,font=\sffamily\scriptsize] at (-0.15,%.2f) {%.1f};" % (Y(c), c))
    out.append(r"\node[anchor=east,font=\sffamily\scriptsize] at (-0.15,0) {%s};" % ("%.2f" % base if base else "0"))
    out.append(r"\node[font=\sffamily\small,rotate=90] at (-1.1,%.2f) {%s};" % (H/2, what))
    for h in range(0, 360, 2):
        L, C = cusp(h+1)
        out.append(r"\definecolor{c}{HTML}{%s}\fill[c] (%.2f,-0.1) rectangle ++(%.2f,-0.5);" % (to_hex(L, C, h+1), X(h), 2*XS+0.02))
    out.append(r"\fill[white] (%.2f,-0.05) rectangle ++(0.1,-0.6);" % W)
    for h in range(0, 361, 30):
        out.append(r"\draw[black!15,line width=0.4pt] (%.2f,0) -- (%.2f,%.2f);" % (X(h), X(h), H))
        out.append(r"\node[font=\sffamily\scriptsize] at (%.2f,-0.9) {%d$^\circ$};" % (X(h), h))
    out.append(r"\node[font=\sffamily\small] at (%.2f,-1.45) {hue angle};" % (W/2))
    out.append(r"\draw[line width=0.6pt] (0,%.2f) -- (0,0) -- (%.2f,0);" % (H, W))
    # Wavelengths along the top, and the non-spectral stretch
    for wl in (700, 600, 590, 580, 570, 560, 540, 500, 490, 480, 470, 460, 440):
        x = X(hue_of(wl) if wl < 700 else SPECTRUM[-1][0])
        out.append(r"\draw[line width=0.5pt] (%.2f,%.2f) -- ++(0,0.12);" % (x, H))
        out.append(r"\node[font=\sffamily\tiny,rotate=60,anchor=west] at (%.2f,%.2f) {%d};" % (x-0.05, H+0.15, wl))
    out.append(r"\node[anchor=west,font=\sffamily\scriptsize] at (%.2f,%.2f) {nm};" % (X(hue_of(440))+0.45, H+0.3))
    out.append(r"\draw[line width=0.9pt] (%.2f,%.2f) -- (%.2f,%.2f);" % (X(SPECTRUM[0][0]), H+0.12, W, H+0.12))
    out.append(r"\draw[line width=0.9pt] (0,%.2f) -- (%.2f,%.2f);" % (H+0.12, X(SPECTRUM[-1][0]), H+0.12))
    out.append(r"\node[font=\sffamily\scriptsize\itshape] at (%.2f,%.2f) {non-spectral};" % ((X(SPECTRUM[0][0])+W)/2+0.4, H+0.4))
    # Pure hues
    for lab, name, h in UNIQUE:
        out.append(r"\draw[black!55,line width=0.6pt,dash pattern=on 1pt off 1.5pt] (%.2f,0) -- (%.2f,%.2f);" % (X(h), X(h), H))
        out.append(r"\node[circle,fill=black,text=white,inner sep=0pt,minimum size=0.36cm,font=\sffamily\bfseries\tiny] at (%.2f,%.2f) {%s};"
                   % (X(h), H-0.25, lab))
    # Limits
    edge = [(h+1, cusp(h+1)[0 if lightness else 1]) for h in range(0, 360, 2)]
    out.append(r"\draw[black!40,line width=0.7pt] %s;" % " -- ".join("(%.2f,%.3f)" % (X(h), Y(c)) for h, c in edge))
    if lightness:
        out.append(r"\draw[black!55,line width=0.7pt,dash pattern=on 3pt off 2pt] %s;"
                   % " -- ".join("(%.2f,%.3f)" % (X(h), Y(v)) for h, v in surface_limit_lightness()))
    else:
        out.append(r"\draw[black!55,line width=0.7pt,dash pattern=on 3pt off 2pt] %s;"
                   % " -- ".join("(%.2f,%.3f)" % (X(h), Y(c)) for h, c in surface_limit()))
    # Series: (name, line color, closed loop?, [(hex, value plotted, h)])
    def pts(colors):
        return sorted(((hx, to_oklch(hx)[0 if lightness else 1], to_oklch(hx)[2]) for hx in colors), key=lambda p: p[2])
    even = sorted(((to_hex(L, C, h), L if lightness else C, h) for L, C, h in variants(EVEN_HUES)[2][0][1]), key=lambda p: p[2])
    series = [("Clock colors", "000000", False, pts(hx for n, name, hx in CLOCK[1:])),
              ("Evenly spaced hues (most vivid)", "0072B2", False, even),
              ("Miller's 11 (estimated)", "CC79A7", True, pts(hx for lab, name, hx in MILLER)),
              ("Itten's 12", "D55E00", True, pts(hx for lab, name, hx in ITTEN)),
              ("Munsell's 10 (value 5, chroma 6)", "009E73", True, pts(hx for lab, name, hx in MUNSELL))]
    if lightness:   # the lightness graph leaves Munsell out
        series = series[:-1]
    for i, (name, col, closed, p) in enumerate(series):
        out.append(r"\definecolor{s%d}{HTML}{%s}" % (i, col))
    if lightness:
        # Tie lines: join each series' first color, second color, and so on (counting from red).
        start = lambda p: min(range(len(p)), key=lambda i: (p[i][2] - 15) % 360)   # first color at or after 15 degrees
        ordered = [p[start(p):] + p[:start(p)] for name, col, closed, p in series]
        for k in range(max(len(o) for o in ordered)):
            grp = sorted((o[k][2], o[k][1]) for o in ordered if k < len(o))
            if len(grp) > 1:
                out.append(r"\draw[black!65,line width=0.6pt,dash pattern=on 2pt off 1.2pt,line join=round] %s;"
                           % " -- ".join("(%.2f,%.3f)" % (X(h), Y(v)) for h, v in grp))
            # number each group just below its lowest point
            h, v = min(grp, key=lambda g: g[1])
            out.append(r"\node[circle,fill=white,draw=black!65,line width=0.4pt,inner sep=0pt,minimum size=0.3cm,"
                       r"font=\sffamily\bfseries\tiny] at (%.2f,%.3f) {%d};" % (X(h), Y(v)-0.38, k+1))
    out.append(r"\begin{scope}")
    out.append(r"\clip (0,0) rectangle (%.2f,%.2f);" % (W, H))
    for i, (name, col, closed, p) in enumerate(series):
        line = ([(p[-1][1], p[-1][2]-360)] if closed else []) + [(c, h) for hx, c, h in p] + ([(p[0][1], p[0][2]+360)] if closed else [])
        out.append(r"\draw[s%d,line width=1.4pt,line join=round] %s;"
                   % (i, " -- ".join("(%.2f,%.3f)" % (X(h), Y(c)) for c, h in line)))
    out.append(r"\end{scope}")
    for i, (name, col, closed, p) in enumerate(series):
        for hx, c, h in p:
            out.append(r"\definecolor{c}{HTML}{%s}\node[circle,fill=c,draw=s%d,line width=0.9pt,inner sep=0pt,minimum size=0.26cm] at (%.2f,%.3f) {};"
                       % (hx, i, X(h), Y(c)))
    # Labels in the right margin, level with where each line ends (spread apart so they do not collide)
    ends = []
    for i, (name, col, closed, p) in enumerate(series):
        if closed:      # value where the wrapped line crosses the right edge
            (c1, h1), (c2, h2) = (p[-1][1], p[-1][2]), (p[0][1], p[0][2]+360)
            ends.append([Y(c1 + (c2-c1)*(360-h1)/(h2-h1)), W, i, name])
        else:
            ends.append([Y(p[-1][1]), X(p[-1][2]), i, name])
    ends.sort()
    ys = [e[0] for e in ends]
    for k in range(1, len(ys)):
        ys[k] = max(ys[k], ys[k-1]+0.5)
    for (y, x, i, name), ly in zip(ends, ys):
        out.append(r"\draw[s%d,line width=0.6pt] (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f);" % (i, x+0.15, y, W+0.5, ly, W+0.8, ly))
        out.append(r"\node[anchor=west,font=\sffamily\small\bfseries,text=s%d] at (%.2f,%.2f) {%s};" % (i, W+0.85, ly, name))
    out.append(r"\node[anchor=north west,font=\sffamily\small,text width=%.1fcm,align=left] at (0,-1.9) "
               r"{Black markers R, Y, G, B and dotted verticals: the hues people judge to be pure red, yellow, green and blue. "
               r"Numbers along the top are the wavelength (nm) of the single-wavelength light with that hue.\\[3pt]"
               r"Miller's colors are rough estimates sampled from a video frame of a printed reconstruction. "
               r"Itten's are a common screen rendering of his printed wheel. %s are full circles, "
               r"so their lines continue off the right edge and back in on the left.%s};"
               % (W, "Miller and Itten" if lightness else "Munsell's are his middle samples converted to screen colors. Miller, Itten and Munsell",
                  r"\\[3pt]Short dashed ties join the first color of every series, the second, and so on, counting from red; "
                  r"the small numbers say which." if lightness else ""))
    out.append(r"\end{tikzpicture}")
    return out

def hue_slices(num=19):
    """One panel per clock hue: every lightness and chroma a screen can show at that hue."""
    XS, YS = 20.0, 8.0                       # cm per unit chroma, cm per unit lightness
    CM = 0.34                                # chroma axis maximum
    PW, PH, GX, GY = CM*XS, YS, 2.0, 2.6     # panel size and gaps
    BOX = (0.60, 0.75, 0.08, 0.12)           # trial shared band: L low, L high, C low, C high
    cols = 4
    top = 3*PH + 2*GY
    out = [r"\begin{tikzpicture}[x=1cm,y=1cm,font=\sffamily]",
           r"\node[anchor=west,font=\sffamily\bfseries\large] at (-0.9,%.2f) {%d. The lightness--chroma space of each clock hue (OKLCH, sRGB gamut)};" % (top+2.3, num),
           r"\node[anchor=west,font=\sffamily\small] at (-0.9,%.2f) {Each panel holds one hue angle fixed and shows every color a screen can make with it. "
           r"Up = lightness (black to white). Across = chroma (gray to vivid).};" % (top+1.65)]
    for i, (n, name, hx) in enumerate(CLOCK[1:]):
        L0, C0, h = to_oklch(hx)
        Lc, Cc = cusp(h)
        ox, oy = (i % cols)*(PW+GX), top - PH - (i//cols)*(PH+GY)
        out.append(r"\begin{scope}[shift={(%.2f,%.2f)}]" % (ox, oy))
        out.append(r"\node[anchor=south west,font=\sffamily\bfseries\small,inner sep=0pt] at (0,%.2f) {%s\quad %s\quad %.0f$^\circ$};" % (PH+0.25, n, name, h))
        for k in range(2, 100):              # one row of cells per 0.01 of lightness
            L = (k+0.5)/100
            m = max_chroma(L, h)
            c = 0.0
            while c < m - 1e-9:
                w = min(0.01, m-c)
                out.append(r"\definecolor{c}{HTML}{%s}\fill[c] (%.3f,%.3f) rectangle ++(%.3f,%.3f);"
                           % (to_hex(L, min(c+0.005, m), h), c*XS, k/100*YS, w*XS+0.01, YS/100+0.01))
                c += 0.01
        out.append(r"\draw[black!55,line width=0.4pt] (0,0) rectangle (%.2f,%.2f);" % (PW, PH))
        for c in (0, 0.1, 0.2, 0.3):
            out.append(r"\draw[black!55,line width=0.4pt] (%.2f,0) -- ++(0,-0.1) node[anchor=north,font=\sffamily\tiny,inner sep=1.5pt] {%s};" % (c*XS, "%.1f" % c if c else "0"))
        for L in (0, 0.2, 0.4, 0.6, 0.8, 1.0):
            out.append(r"\draw[black!55,line width=0.4pt] (0,%.2f) -- ++(-0.1,0) node[anchor=east,font=\sffamily\tiny,inner sep=1.5pt] {%s};" % (L*YS, "%.1f" % L if L else "0"))
        # trial shared band
        b = (BOX[2]*XS, BOX[0]*YS, BOX[3]*XS, BOX[1]*YS)
        out.append(r"\draw[white,line width=1.4pt] (%.2f,%.2f) rectangle (%.2f,%.2f);" % b)
        out.append(r"\draw[black,line width=0.6pt,dash pattern=on 2pt off 1.2pt] (%.2f,%.2f) rectangle (%.2f,%.2f);" % b)
        # most vivid point and the clock color
        out.append(r"\node[diamond,fill=white,draw=black,line width=0.5pt,inner sep=0pt,minimum size=0.24cm] at (%.3f,%.3f) {};" % (Cc*XS, Lc*YS))
        out.append(r"\definecolor{c}{HTML}{%s}\node[circle,fill=c,draw=white,line width=1.6pt,inner sep=0pt,minimum size=0.36cm] at (%.3f,%.3f) {};" % (hx, C0*XS, L0*YS))
        out.append(r"\node[circle,draw=black,line width=0.6pt,inner sep=0pt,minimum size=0.36cm] at (%.3f,%.3f) {};" % (C0*XS, L0*YS))
        out.append(r"\node[anchor=north west,font=\sffamily\scriptsize,inner sep=0pt,align=left] at (0,-0.55) "
                   r"{clock \texttt{%s}: $L$ %.2f, $C$ %.2f\\[1pt]most vivid \texttt{%s}: $L$ %.2f, $C$ %.2f};" % (hx, L0, C0, to_hex(Lc, Cc, h), Lc, Cc))
        out.append(r"\end{scope}")
    # legend in the twelfth slot
    ox, oy = 3*(PW+GX), top - PH - 2*(PH+GY)
    out.append(r"\begin{scope}[shift={(%.2f,%.2f)}]" % (ox, oy))
    out.append(r"\node[circle,fill=black!30,draw=black,line width=0.6pt,inner sep=0pt,minimum size=0.36cm] at (0.3,%.2f) {};" % (PH-0.4))
    out.append(r"\node[anchor=west,font=\sffamily\small,text width=%.1fcm,align=left] at (0.7,%.2f) {the clock color as it is now};" % (PW-0.7, PH-0.4))
    out.append(r"\node[diamond,fill=white,draw=black,line width=0.5pt,inner sep=0pt,minimum size=0.24cm] at (0.3,%.2f) {};" % (PH-1.3))
    out.append(r"\node[anchor=west,font=\sffamily\small,text width=%.1fcm,align=left] at (0.7,%.2f) {the most vivid color of that hue};" % (PW-0.7, PH-1.3))
    out.append(r"\draw[black,line width=0.6pt,dash pattern=on 2pt off 1.2pt] (0.08,%.2f) rectangle ++(0.44,0.44);" % (PH-2.5))
    out.append(r"\node[anchor=north west,font=\sffamily\small,text width=%.1fcm,align=left] at (0.7,%.2f) "
               r"{a trial band shared by all 11 hues: lightness %.2f--%.2f, chroma %.2f--%.2f. Colors drawn from inside it differ only in hue.};"
               % (PW-0.7, PH-2.0, BOX[0], BOX[1], BOX[2], BOX[3]))
    out.append(r"\node[anchor=north west,font=\sffamily\small,text width=%.1fcm,align=left] at (0,%.2f) "
               r"{Every panel uses the same axes, so the shapes can be compared directly. The right-hand edge is the limit of the screen.};" % (PW, PH-4.3))
    out.append(r"\end{scope}")
    out += [r"\end{tikzpicture}", ""]
    return out

def fine_rings(num=20, step=5):
    """Diagram 1 again with hues every `step` degrees: narrow swatches, hex codes turned sideways."""
    n = 360 // step
    CW, CH = 0.55, 1.3
    hues = [k*step for k in range(n)]
    lab = lambda L, C, h: (L, C*math.cos(math.radians(h)), C*math.sin(math.radians(h)))
    out = [r"\begin{tikzpicture}[x=1cm,y=1cm,font=\sffamily]",
           r"\node[anchor=west,font=\sffamily\bfseries\large] at (0,2.6) {%d. Equal lightness and equal chroma, hues every %d$^\circ$ (OKLCH, sRGB gamut)};" % (num, step),
           r"\node[anchor=west,font=\sffamily\small] at (0,1.95) {Diagram 1 with finer hue steps. Each row: %d hues at one lightness $L$, all at the largest chroma $C$ that every hue can reach. "
           r"Outlined: the swatch nearest each numbered clock color.};" % n,
           r"\node[anchor=east,font=\sffamily\bfseries\small] at (-0.2,1.0) {$\approx$ nm};",
           r"\node[anchor=east,font=\sffamily\bfseries\small] at (-0.2,0.35) {$L$ \quad $C$};",
           r"\node[anchor=west,font=\sffamily\bfseries\small] at (%.2f,0.35) {limited by hue};" % (n*CW+0.2)]
    nonspec = []
    for k, h in enumerate(hues):
        out.append(r"\node[font=\sffamily\tiny,inner sep=0pt] at (%.3f,0.35) {%d$^\circ$};" % (k*CW+CW/2, h))
        wl = wavelength(h)
        if wl is None:
            nonspec.append(k)
        else:
            out.append(r"\node[font=\sffamily\tiny,inner sep=0pt] at (%.3f,1.0) {%.0f};" % (k*CW+CW/2, wl))
    runs = []
    for k in nonspec:
        if runs and runs[-1][1] == k-1: runs[-1][1] = k
        else: runs.append([k, k])
    for a, b in runs:
        out.append(r"\draw[line width=0.8pt] (%.2f,0.75) -- ++(0,0.5) (%.2f,0.75) -- ++(0,0.5) (%.2f,1.0) -- (%.2f,1.0);"
                   % (a*CW+0.08, (b+1)*CW-0.08, a*CW+0.08, (b+1)*CW-0.08))
        if b - a >= 3:
            out.append(r"\node[fill=white,inner sep=2pt,font=\sffamily\scriptsize\itshape] at (%.2f,1.0) {non-spectral};" % ((a+b+1)*CW/2))
    for j, (L, C, hl) in enumerate(rows):
        y = -j*CH
        bold = (L, C, hl) == best
        f = r"\sffamily\small" + (r"\bfseries" if bold else "")
        out.append(r"\node[anchor=east,font=%s] at (-0.2,%.2f) {%.2f \quad %.3f};" % (f, y-CH/2, L, C))
        out.append(r"\node[anchor=west,font=%s] at (%.2f,%.2f) {%.0f$^\circ$%s};"
                   % (f, n*CW+0.2, y-CH/2, hl, r" \quad$\leftarrow$ most vivid ring" if bold else ""))
        for k, h in enumerate(hues):
            hx = to_hex(L, C, h)
            out.append(r"\definecolor{c}{HTML}{%s}\fill[c] (%.3f,%.2f) rectangle ++(%.3f,-%.2f);" % (hx, k*CW, y, CW+0.005, CH+0.005))
            out.append(r"\node[font=\ttfamily\tiny,text=%s,rotate=90,inner sep=0pt] at (%.3f,%.2f) {%s};"
                       % ("black" if L > 0.66 else "white", k*CW+CW/2, y-CH/2, hx))
    marks = {}
    for num_, name, hx in CLOCK:
        L0, C0, h0 = to_oklch(hx)
        if C0 < 0.01:
            continue
        d, j, k = min((math.dist(lab(L0, C0, h0), lab(L, C, h)), j, k) for j, (L, C, hl) in enumerate(rows) for k, h in enumerate(hues))
        marks.setdefault((j, k), []).append(num_)
        print("  fine %2s %-10s %s -> L %.2f hue %d  distance %.3f" % (num_, name, hx, rows[j][0], hues[k], d))
    for (j, k), nums in marks.items():
        out.append(r"\draw[line width=1.4pt] (%.3f,%.2f) rectangle ++(%.3f,-%.2f);" % (k*CW+0.03, -j*CH-0.03, CW-0.06, CH-0.06))
        for i, m in enumerate(nums):
            out.append(r"\node[circle,fill=black,draw=white,line width=0.5pt,text=white,inner sep=0pt,minimum size=0.36cm,"
                       r"font=\sffamily\bfseries\tiny] at (%.3f,%.2f) {%s};" % (k*CW+CW/2+(i-(len(nums)-1)/2)*0.4, -j*CH, m))
    out += [r"\end{tikzpicture}", ""]
    return out

def fine_max(num=21, step=5):
    """Diagram 2 again with hues every `step` degrees."""
    n = 360 // step
    CW, CH = 0.6, 1.3
    hues = [k*step for k in range(n)]
    lab = lambda L, C, h: (L, C*math.cos(math.radians(h)), C*math.sin(math.radians(h)))
    data = [[(L, max_chroma(L, h), h) for h in hues] for L in LS]
    data.append([cusp(h) + (h,) for h in hues])
    out = [r"\begin{tikzpicture}[x=1cm,y=1cm,font=\sffamily]",
           r"\node[anchor=west,font=\sffamily\bfseries\large] at (0,2.6) {%d. Equal lightness, maximum chroma per hue, hues every %d$^\circ$ (OKLCH, sRGB gamut)};" % (num, step),
           r"\node[anchor=west,font=\sffamily\small] at (0,1.95) {Diagram 2 with finer hue steps. Each row: one lightness $L$, every hue as vivid as the screen allows. Last row: lightness also free. "
           r"In each swatch: hex code, then chroma; the last row also shows lightness.};",
           r"\node[anchor=east,font=\sffamily\bfseries\small] at (-0.2,1.0) {$\approx$ nm};",
           r"\node[anchor=east,font=\sffamily\bfseries\small] at (-0.2,0.35) {$L$};",
           r"\node[anchor=west,font=\sffamily\bfseries\small] at (%.2f,0.35) {chroma range};" % (n*CW+0.2)]
    nonspec = []
    for k, h in enumerate(hues):
        out.append(r"\node[font=\sffamily\tiny,inner sep=0pt] at (%.3f,0.35) {%d$^\circ$};" % (k*CW+CW/2, h))
        wl = wavelength(h)
        if wl is None:
            nonspec.append(k)
        else:
            out.append(r"\node[font=\sffamily\tiny,inner sep=0pt] at (%.3f,1.0) {%.0f};" % (k*CW+CW/2, wl))
    runs = []
    for k in nonspec:
        if runs and runs[-1][1] == k-1: runs[-1][1] = k
        else: runs.append([k, k])
    for a, b in runs:
        out.append(r"\draw[line width=0.8pt] (%.2f,0.75) -- ++(0,0.5) (%.2f,0.75) -- ++(0,0.5) (%.2f,1.0) -- (%.2f,1.0);"
                   % (a*CW+0.08, (b+1)*CW-0.08, a*CW+0.08, (b+1)*CW-0.08))
        if b - a >= 3:
            out.append(r"\node[fill=white,inner sep=2pt,font=\sffamily\scriptsize\itshape] at (%.2f,1.0) {non-spectral};" % ((a+b+1)*CW/2))
    FH = 1.5                                  # the free row is a little taller
    ytop = lambda j: -j*CH
    for j, cols in enumerate(data):
        free = j == len(data)-1
        y, hgt = ytop(j), (FH if free else CH)
        cs = [c for _, c, _ in cols]
        f = r"\sffamily\small" + (r"\bfseries" if free else "")
        out.append(r"\node[anchor=east,font=%s] at (-0.2,%.2f) {%s};" % (f, y-hgt/2, "free" if free else "%.2f" % cols[0][0]))
        out.append(r"\node[anchor=west,font=%s] at (%.2f,%.2f) {%.2f--%.2f};" % (f, n*CW+0.2, y-hgt/2, min(cs), max(cs)))
        for k, (L, C, h) in enumerate(cols):
            hx = to_hex(L, C, h)
            out.append(r"\definecolor{c}{HTML}{%s}\fill[c] (%.3f,%.2f) rectangle ++(%.3f,-%.2f);" % (hx, k*CW, y, CW+0.005, hgt+0.005))
            tc = "black" if L > 0.66 else "white"
            lines = [hx, "C %.3f" % C, "L %.3f" % L] if free else [hx, "%.3f" % C]
            for i, txt in enumerate(lines):
                out.append(r"\node[font=\ttfamily\tiny,text=%s,rotate=90,inner sep=0pt] at (%.3f,%.2f) {%s};"
                           % (tc, k*CW+CW/2+(i-(len(lines)-1)/2)*0.19, y-hgt/2, txt))
    def nearest(colors):
        marks = {}
        for num_, name, hx in colors:
            L0, C0, h0 = to_oklch(hx)
            if C0 < 0.01:
                continue
            d, j, k = min((math.dist(lab(L0, C0, h0), lab(*sw)), j, k) for j, row in enumerate(data[:-1]) for k, sw in enumerate(row))
            marks.setdefault((j, k), []).append(num_)
            print("  fine2 %2s %-10s %s -> L %.2f hue %d  distance %.3f" % (num_, name, hx, data[j][k][0], hues[k], d))
        return marks
    cm, em = nearest(CLOCK), nearest([(str(i+1), "even", to_hex(*c)) for i, c in enumerate(variants(EVEN_HUES)[2][0][1])])
    # Outline the whole column of every marked swatch: solid for clock colors, dashed for evenly spaced hues.
    colbot = ytop(len(data)-1) - FH
    for k in sorted({k for j, k in em}):
        box = "(%.3f,-0.05) rectangle (%.3f,%.2f);" % (k*CW+0.08, (k+1)*CW-0.08, colbot+0.05)
        out.append(r"\draw[white,line width=0.9pt] " + box)
        out.append(r"\draw[line width=0.9pt,dash pattern=on 2.5pt off 2.5pt] " + box)
    for k in sorted({k for j, k in cm}):
        box = "(%.3f,0) rectangle (%.3f,%.2f);" % (k*CW+0.015, (k+1)*CW-0.015, colbot)
        out.append(r"\draw[white,line width=1.5pt] " + box)
        out.append(r"\draw[line width=0.8pt] " + box)
    for (j, k), nums in cm.items():
        out.append(r"\draw[line width=1.4pt] (%.3f,%.2f) rectangle ++(%.3f,-%.2f);" % (k*CW+0.03, ytop(j)-0.03, CW-0.06, CH-0.06))
        for i, m in enumerate(nums):
            out.append(r"\node[circle,fill=black,draw=white,line width=0.5pt,text=white,inner sep=0pt,minimum size=0.36cm,"
                       r"font=\sffamily\bfseries\tiny] at (%.3f,%.2f) {%s};" % (k*CW+CW/2+(i-(len(nums)-1)/2)*0.4, ytop(j), m))
    for (j, k), nums in em.items():
        box = "(%.3f,%.2f) rectangle ++(%.3f,-%.2f);" % (k*CW+0.08, ytop(j)-0.1, CW-0.16, CH-0.2)
        out.append(r"\draw[white,line width=1.2pt] " + box)
        out.append(r"\draw[line width=1.2pt,dash pattern=on 2.5pt off 2.5pt] " + box)
        for i, m in enumerate(nums):
            out.append(r"\node[rectangle,fill=white,draw=black,line width=0.5pt,text=black,inner sep=0pt,minimum size=0.32cm,"
                       r"font=\sffamily\bfseries\tiny] at (%.3f,%.2f) {%s};" % (k*CW+CW/2+(i-(len(nums)-1)/2)*0.4, ytop(j)-CH, m))
    bottom = ytop(len(data)-1) - FH
    for lab_, name, h in UNIQUE:
        x = (h/step + 0.5)*CW
        out.append(r"\fill (%.2f,0.03) -- ++(-0.11,0.17) -- ++(0.22,0) -- cycle;" % x)
        out.append(r"\fill (%.2f,%.2f) -- ++(-0.11,-0.17) -- ++(0.22,0) -- cycle;" % (x, bottom-0.03))
        out.append(r"\node[circle,fill=black,text=white,inner sep=0pt,minimum size=0.42cm,font=\sffamily\bfseries\scriptsize] at (%.2f,%.2f) {%s};"
                   % (x, bottom-0.45, lab_))
    out.append(r"\node[anchor=north west,font=\sffamily\small,align=left] at (0,%.2f) {"
               r"Solid outline, round badge on top: the swatch nearest each numbered clock color.\\[3pt]"
               r"Dashed outline, square badge below: the swatch nearest each evenly spaced hue at its most vivid (diagram 5, row A).\\[3pt]"
               r"The whole column of each marked swatch is outlined the same way (solid or dashed), top to bottom.\\[3pt]"
               r"Matches are made within the fixed-lightness rows only, not the last row.\\[3pt]"
               r"Pointers on the top and bottom edges, lettered R, Y, G, B: the hues people judge to be pure red, yellow, green and blue "
               r"(20$^\circ$, 92$^\circ$, 163$^\circ$, 241$^\circ$).};" % (bottom-0.9))
    out += [r"\end{tikzpicture}", ""]
    return out

def spectrum_page(title, to_x, from_x, ticks, unit, note):
    """The spectrum from red (left) to violet (right), 30 cm wide.
    to_x: wavelength (nm) -> cm; from_x: the inverse; ticks: [(label, cm)]."""
    ybar = {w: y for w, x, y, z in CMF}
    def lum(wl):                           # eye's brightness response, 0..1
        w1 = int(wl//5)*5
        return ybar[w1] + (ybar.get(w1+5, 0)-ybar[w1])*(wl-w1)/5
    fine = [x/200 for x in range(40, 200)]
    out = [r"\begin{tikzpicture}[x=1cm,y=1cm,font=\sffamily]",
           r"\node[anchor=west,font=\sffamily\bfseries\large] at (-5.2,4.6) {%s};" % title,
           r"\node[anchor=west,font=\sffamily\small] at (-5.2,3.95) {A screen cannot show true spectral colors; each one is shown as "
           r"the most vivid screen color of the same hue.};"]
    for i in range(150):
        x = i*0.2
        wl = min(max(from_x(x+0.1), 400), 699.9)
        h = hue_of(wl)
        C, Lc = max((max_chroma(L, h), L) for L in fine)
        # Strip 1: equal light power in every slice, so brightness follows the eye's sensitivity.
        # A screen cannot be both very light and vivid, so lightness is capped at the hue's most vivid level.
        L = min(lum(wl)**(1/3), Lc)
        out.append(r"\definecolor{c}{HTML}{%s}\fill[c] (%.2f,3.2) rectangle ++(0.22,-1.6);" % (to_hex(L, max_chroma(L, h), h), x))
        # Strip 2: each hue at its most vivid.
        out.append(r"\definecolor{c}{HTML}{%s}\fill[c] (%.2f,1.3) rectangle ++(0.22,-1.6);" % (to_hex(Lc, C, h), x))
    out.append(r"\fill[white] (30,3.3) rectangle (30.3,-0.4);")
    out.append(r"\node[anchor=east,font=\sffamily\bfseries\small,align=right] at (-0.25,2.4) {Equal light power\\in every step};")
    out.append(r"\node[anchor=east,font=\sffamily\bfseries\small,align=right] at (-0.25,0.5) {Most vivid color\\at every step};")
    for lab, x in ticks:
        out.append(r"\draw[line width=0.5pt] (%.2f,-0.3) -- ++(0,-0.15);" % x)
        out.append(r"\node[font=\sffamily\scriptsize] at (%.2f,-0.7) {%s};" % (x, lab))
    out.append(r"\node[anchor=west,font=\sffamily\scriptsize] at (30.4,-0.7) {%s};" % unit)
    # Marker rows
    def lane(y, label, items, shape):
        out.append(r"\node[anchor=east,font=\sffamily\bfseries\small] at (-0.25,%.2f) {%s};" % (y, label))
        out.append(r"\draw[black!25,line width=0.4pt] (0,%.2f) -- (30,%.2f);" % (y, y))
        last = -9
        for x, lab, hx in sorted((to_x(wl), lab, hx) for wl, lab, hx in items):
            dy = 0.3 if x - last < 0.6 else 0     # nudge up when two markers would overlap
            last = x if dy == 0 else last
            L = to_oklch(hx)[0] if hx else 0
            out.append(r"%s\node[%s,fill=%s,draw=black,line width=0.5pt,inner sep=0pt,minimum size=0.5cm,"
                       r"font=\sffamily\bfseries\scriptsize,text=%s] at (%.2f,%.2f) {%s};"
                       % (r"\definecolor{c}{HTML}{%s}" % hx if hx else "", shape, "c" if hx else "black",
                          "black" if L > 0.66 else "white", x, y+dy, lab))
    lane(-1.6, "Clock colors", [(wavelength(to_oklch(hx)[2]), n, hx) for n, name, hx in CLOCK[1:]], "circle")
    even_a = variants(EVEN_HUES)[2][0][1]
    lane(-2.7, "Evenly spaced hues", [(wavelength(h) or (700 if h < 180 else 400), str(i+1), to_hex(*even_a[i]))
                                      for i, h in enumerate(EVEN_HUES)], "rectangle")
    lane(-3.8, "Pure hues", [(wavelength(h) or 700, lab, None) for lab, name, h in UNIQUE], "circle")
    # Graph: hue angle along the same axis
    y0, sc = -11.2, 0.02
    out.append(r"\node[anchor=east,font=\sffamily\bfseries\small,align=right] at (-1.1,%.2f) {Hue angle\\at each step};" % (y0+3))
    for d in range(0, 301, 60):
        out.append(r"\draw[black!20,line width=0.4pt] (0,%.2f) -- (30,%.2f);" % (y0+d*sc, y0+d*sc))
        out.append(r"\node[anchor=east,font=\sffamily\scriptsize] at (-0.1,%.2f) {%d$^\circ$};" % (y0+d*sc, d))
    for lab, x in ticks:
        out.append(r"\draw[black!12,line width=0.4pt] (%.2f,%.2f) -- ++(0,6);" % (x, y0))
    out.append(r"\draw[line width=1.2pt,line join=round] %s;" % " -- ".join("(%.2f,%.3f)" % (to_x(w), y0+h*sc) for h, w in SPECTRUM))
    out.append(r"\node[anchor=north west,font=\sffamily\small,text width=29cm,align=left] at (0,%.2f) "
               r"{%s\\[3pt]Even hue 11 (300$^\circ$) is just past the violet end and is drawn at the violet edge. "
               r"Pure red (20$^\circ$) is drawn at the red edge.};" % (y0-0.4, note))
    out.append(r"\end{tikzpicture}")
    return out

C_LIGHT = 299792.458   # nm x THz

def wavelength_page():
    return spectrum_page("8. The spectrum in equal steps of wavelength, red to violet (sRGB approximation)",
                         lambda wl: (700-wl)*0.1, lambda x: 700-x*10,
                         [(str(w), (700-w)*0.1) for w in range(700, 399, -20)], "nm",
                         r"Where the line is steep, a small step changes the hue a lot (orange to yellow, and cyan to blue). "
                         r"Where it is flat, hue barely changes (deep reds beyond 620 nm, greens from 550 to 510 nm, violets below 440 nm).")

def frequency_page():
    f_red, f_violet = C_LIGHT/700, C_LIGHT/400
    k = 30/(f_violet-f_red)
    return spectrum_page("9. The spectrum in equal steps of frequency, red to violet (sRGB approximation)",
                         lambda wl: (C_LIGHT/wl-f_red)*k, lambda x: C_LIGHT/(f_red+x/k),
                         [(str(f), (f-f_red)*k) for f in range(440, 750, 20)], "THz",
                         r"Frequency is the speed of light divided by wavelength, so the scale runs from %.0f THz (700 nm) to %.0f THz (400 nm). "
                         r"Compared with the wavelength layout, the red end is squeezed and the blue-violet end is stretched: "
                         r"reds beyond 620 nm (below 484 THz) take 17\%% of the width here against 27\%% there, "
                         r"and violets below 440 nm (above 681 THz) take 21\%% against 13\%%." % (f_red, f_violet))

def nearest_marks(rowdata, skip_last=False, colors=None):
    """Map (row, column) -> clock numbers whose color is nearest that swatch
    (straight-line distance in Oklab), and list the matches with distances."""
    lab = lambda L, C, h: (L, C*math.cos(math.radians(h)), C*math.sin(math.radians(h)))
    marks, dists = {}, []
    for n, name, hx in (colors or CLOCK):
        L, C, h = to_oklch(hx)
        if C < 0.01:
            continue  # white has no hue
        d, j, k = min((math.dist(lab(L, C, h), lab(*sw)), j, k)
                      for j, row in enumerate(rowdata[:-1] if skip_last else rowdata) for k, sw in enumerate(row[3]))
        marks.setdefault((j, k), []).append(n)
        dists.append((n, name, hx, rowdata[j][0].split()[0], k*360//NH, to_hex(*rowdata[j][3][k]), d))
    return marks, dists

def page(title, sub, lhead, rhead, rowdata, show_chroma=False, marks={}, marks2={}, footer=None, axis_marks=()):
    """rowdata: list of (left label, right label, bold, [(L, C, h) per hue])."""
    out = [r"\begin{tikzpicture}[x=1cm,y=1cm,font=\sffamily]",
           r"\node[anchor=west,font=\sffamily\bfseries\large] at (0,2.6) {%s};" % title,
           r"\node[anchor=west,font=\sffamily\small] at (0,1.95) {%s};" % sub,
           r"\node[anchor=east,font=\sffamily\bfseries\small] at (-0.2,1.0) {$\approx$ nm};",
           r"\node[anchor=east,font=\sffamily\bfseries\small] at (-0.2,0.35) {%s};" % lhead,
           r"\node[anchor=west,font=\sffamily\bfseries\small] at (%.2f,0.35) {%s};" % (NH*W+0.2, rhead)]
    nonspec = []
    for k in range(NH):
        out.append(r"\node[font=\sffamily\scriptsize] at (%.2f,0.35) {%d$^\circ$};" % (k*W+W/2, k*360//NH))
        wl = wavelength(k*360/NH)
        if wl is None:
            nonspec.append(k)
        else:
            out.append(r"\node[font=\sffamily\scriptsize] at (%.2f,1.0) {%.0f};" % (k*W+W/2, wl))
    # Bracket each run of adjacent hues that no single wavelength produces.
    runs = []
    for k in nonspec:
        if runs and runs[-1][1] == k-1: runs[-1][1] = k
        else: runs.append([k, k])
    for a, b in runs:
        out.append(r"\draw[line width=0.8pt] (%.2f,0.75) -- ++(0,0.5) (%.2f,0.75) -- ++(0,0.5) (%.2f,1.0) -- (%.2f,1.0);"
                   % (a*W+0.08, (b+1)*W-0.08, a*W+0.08, (b+1)*W-0.08))
        out.append(r"\node[fill=white,inner sep=2pt,font=\sffamily\scriptsize\itshape] at (%.2f,1.0) {non-spectral};"
                   % ((a+b+1)*W/2))
    for j, (left, right, bold, cols) in enumerate(rowdata):
        y = -j*W
        f = r"\sffamily\small" + (r"\bfseries" if bold else "")
        out.append(r"\node[anchor=east,font=%s] at (-0.2,%.2f) {%s};" % (f, y-W/2, left))
        out.append(r"\node[anchor=west,font=%s] at (%.2f,%.2f) {%s};" % (f, NH*W+0.2, y-W/2, right))
        for k, (L, C, h) in enumerate(cols):
            hx = to_hex(L, C, h)
            out.append(r"\definecolor{c}{HTML}{%s}\fill[c] (%.2f,%.2f) rectangle ++(%.2f,-%.2f);" % (hx, k*W, y, W, W))
            tc = "black" if L > 0.66 else "white"
            if show_chroma and bold:  # the free-lightness row: lightness varies too
                for dy, txt in ((0.3, hx), (0, "C %.3f" % C), (-0.3, "L %.3f" % L)):
                    out.append(r"\node[font=\ttfamily\tiny,text=%s] at (%.2f,%.2f) {%s};" % (tc, k*W+W/2, y-W/2+dy, txt))
            elif show_chroma:
                out.append(r"\node[font=\ttfamily\tiny,text=%s] at (%.2f,%.2f) {%s};" % (tc, k*W+W/2, y-W/2+0.15, hx))
                out.append(r"\node[font=\ttfamily\tiny,text=%s] at (%.2f,%.2f) {%.3f};" % (tc, k*W+W/2, y-W/2-0.15, C))
            else:
                out.append(r"\node[font=\ttfamily\tiny,text=%s] at (%.2f,%.2f) {%s};" % (tc, k*W+W/2, y-W/2, hx))
    for (j, k), nums in marks.items():
        out.append(r"\draw[line width=1.6pt] (%.2f,%.2f) rectangle ++(%.2f,-%.2f);" % (k*W+0.03, -j*W-0.03, W-0.06, W-0.06))
        for i, n in enumerate(nums):
            out.append(r"\node[circle,fill=black,draw=white,line width=0.5pt,text=white,inner sep=0pt,minimum size=0.36cm,"
                       r"font=\sffamily\bfseries\tiny] at (%.2f,%.2f) {%s};" % (k*W+W/2+(i-(len(nums)-1)/2)*0.4, -j*W, n))
    # Second set of marks: dashed outline, white square badge on the bottom edge.
    for (j, k), nums in marks2.items():
        box = "(%.2f,%.2f) rectangle ++(%.2f,-%.2f);" % (k*W+0.1, -j*W-0.1, W-0.2, W-0.2)
        out.append(r"\draw[white,line width=1.2pt] " + box)   # white underlay keeps the dashes visible on dark swatches
        out.append(r"\draw[line width=1.2pt,dash pattern=on 2.5pt off 2.5pt] " + box)
        for i, n in enumerate(nums):
            out.append(r"\node[rectangle,fill=white,draw=black,line width=0.5pt,text=black,inner sep=0pt,minimum size=0.32cm,"
                       r"font=\sffamily\bfseries\tiny] at (%.2f,%.2f) {%s};" % (k*W+W/2+(i-(len(nums)-1)/2)*0.4, -(j+1)*W, n))
    # Hue-axis marks: a pointer on the top and bottom edges at the exact hue, lettered below.
    bottom = -len(rowdata)*W
    for lab, h in axis_marks:
        x = (h/(360/NH) + 0.5)*W
        out.append(r"\fill (%.2f,0.03) -- ++(-0.11,0.17) -- ++(0.22,0) -- cycle;" % x)
        out.append(r"\fill (%.2f,%.2f) -- ++(-0.11,-0.17) -- ++(0.22,0) -- cycle;" % (x, bottom-0.03))
        out.append(r"\node[circle,fill=black,text=white,inner sep=0pt,minimum size=0.42cm,font=\sffamily\bfseries\scriptsize] at (%.2f,%.2f) {%s};"
                   % (x, bottom-0.45, lab))
    if footer:
        out.append(r"\node[anchor=north west,font=\sffamily\small,align=left] at (0,%.2f) {%s};"
                   % (bottom - (0.9 if axis_marks else 0.35), footer))
    out.append(r"\end{tikzpicture}")
    return out

CLOCK = [("12", "white", "FFFFFF"), ("1", "red", "E40303"), ("2", "tangerine", "F45A00"),
         ("3", "orange", "FFAA00"), ("4", "yellow", "FFED00"), ("5", "lime", "8DB813"),
         ("6", "green", "008026"), ("7", "cyan", "00AAAA"), ("8", "azure", "0088CC"),
         ("9", "blue", "004DFF"), ("10", "indigo", "3A34D6"), ("11", "violet", "6425CB")]

def to_oklch(hx):
    r, g, b = ((lambda c: c/12.92 if c <= 0.04045 else ((c+0.055)/1.055)**2.4)(int(hx[i:i+2], 16)/255)
               for i in (0, 2, 4))
    l = (0.4122214708*r + 0.5363325363*g + 0.0514459929*b)**(1/3)
    m = (0.2119034982*r + 0.6806995451*g + 0.1073969566*b)**(1/3)
    s = (0.0883024619*r + 0.2817188376*g + 0.6299787005*b)**(1/3)
    a = 1.9779984951*l - 2.4285922050*m + 0.4505937099*s
    b2 = 0.0259040371*l + 0.7827717662*m - 0.8086757660*s
    return (0.2104542553*l + 0.7936177850*m - 0.0040720468*s, math.hypot(a, b2),
            math.degrees(math.atan2(b2, a)) % 360)

# Daylight (CIE D65) relative power, 380-730 nm in 5 nm steps, matching CMF.
D65 = [50.0, 52.3, 54.6, 68.7, 82.8, 87.1, 91.5, 92.5, 93.4, 90.1, 86.7, 95.8, 104.9, 110.9, 117.0, 117.4,
       117.8, 116.3, 114.9, 115.4, 115.9, 112.4, 108.8, 109.1, 109.4, 108.6, 107.8, 106.3, 104.8, 106.2,
       107.7, 106.0, 104.4, 104.2, 104.0, 102.0, 100.0, 98.2, 96.3, 96.1, 95.8, 92.2, 88.7, 89.3, 90.0,
       89.8, 89.6, 88.6, 87.7, 85.5, 83.3, 83.5, 83.7, 81.9, 80.0, 80.1, 80.2, 81.2, 82.3, 80.3, 78.3,
       74.0, 69.7, 70.7, 71.6, 73.0, 74.3, 68.0, 61.6, 65.7, 69.9]

_surface_limit = []
_surface_limit_L = []   # lightness at which that largest chroma occurs

def surface_limit(bin_deg=3):
    """Largest chroma any real surface can have at each hue, seen in daylight:
    [(hue, chroma)]. The most colorful possible surfaces reflect all of one
    band of wavelengths and none of the rest ("optimal colors"), so every such
    band is tried and the largest chroma in each hue bin is kept."""
    if _surface_limit:
        return _surface_limit
    bands = []   # light reaching the eye from each 1 nm slice of a perfect white surface
    for i in range(len(CMF)-1):
        for t in range(5):
            f = t/5
            d = D65[i] + (D65[i+1]-D65[i])*f
            bands.append([d*(CMF[i][c] + (CMF[i+1][c]-CMF[i][c])*f) for c in (1, 2, 3)])
    white_y = sum(b[1] for b in bands)
    n, best, best_L = len(bands), {}, {}
    for i in range(n):
        X = Y = Z = 0.0
        for k in range(n-1):
            b = bands[(i+k) % n]
            X += b[0]; Y += b[1]; Z += b[2]
            l = 0.8189330101*X + 0.3618667424*Y - 0.1288597137*Z
            m = 0.0329845436*X + 0.9293118715*Y + 0.0361456387*Z
            s = 0.0482003018*X + 0.2643662691*Y + 0.6338517070*Z
            l, m, s = (math.copysign((abs(v)/white_y)**(1/3), v) for v in (l, m, s))
            a = 1.9779984951*l - 2.4285922050*m + 0.4505937099*s
            b2 = 0.0259040371*l + 0.7827717662*m - 0.8086757660*s
            key = int(math.degrees(math.atan2(b2, a)) % 360 // bin_deg)
            C = math.hypot(a, b2)
            if C > best.get(key, 0):
                best[key] = C
                best_L[key] = 0.2104542553*l + 0.7936177850*m - 0.0040720468*s
    _surface_limit.extend((k*bin_deg + bin_deg/2, best[k]) for k in sorted(best))
    _surface_limit_L.extend((k*bin_deg + bin_deg/2, best_L[k]) for k in sorted(best))
    return _surface_limit

def surface_limit_lightness():
    """[(hue, lightness)]: the lightness at which a real surface of each hue is most vivid."""
    surface_limit()
    return _surface_limit_L

def wheel_base(title):
    """The parts every chroma wheel shares: hue ring, chroma circles, screen and
    surface outlines, hue and wavelength labels. Returns (lines, S, R1, R2)."""
    S = 17.5            # cm per unit of chroma
    R1, R2 = 7.5, 8.3   # hue ring
    out = [r"\begin{tikzpicture}[x=1cm,y=1cm,font=\sffamily]",
           r"\node[anchor=west,font=\sffamily\bfseries\large] at (-10.3,11.6) {%s};" % title,
           r"\node[anchor=west,font=\sffamily\small] at (-10.3,10.95) {Angle = hue. Distance from the center = chroma. "
           r"Solid gray outline: the most vivid color a screen can show at each hue. "
           r"Dashed outline: the most vivid color any real surface can have in daylight; dotted outline: one third of that.};"]
    step = 2
    edge = []
    for h in range(0, 360, step):
        L, C = cusp(h + step/2)
        edge.append("(%.1f:%.3f)" % (h + step/2, C*S))
        out.append(r"\definecolor{c}{HTML}{%s}\fill[c] (%d:%.2f) arc (%d:%.1f:%.2f) -- (%.1f:%.2f) arc (%.1f:%d:%.2f) -- cycle;"
                   % (to_hex(L, C, h + step/2), h, R1, h, h+step+0.3, R1, h+step+0.3, R2, h+step+0.3, h, R2))
    for c in (0.1, 0.2, 0.3, 0.4):
        out.append(r"\draw[black!20,line width=0.4pt] (0,0) circle (%.2f);" % (c*S))
        out.append(r"\node[font=\sffamily\tiny,text=black!55,fill=white,inner sep=1pt] at (247:%.2f) {%.1f};" % (c*S, c))
    out.append(r"\draw[black!45,line width=0.7pt] %s -- cycle;" % " -- ".join(edge))
    out.append(r"\draw[black!70,line width=0.7pt,dash pattern=on 3pt off 2pt] %s -- cycle;"
               % " -- ".join("(%.1f:%.3f)" % (h, C*S) for h, C in surface_limit()))
    out.append(r"\draw[black!70,line width=0.7pt,dash pattern=on 1pt off 2pt] %s -- cycle;"
               % " -- ".join("(%.1f:%.3f)" % (h, C*S/3) for h, C in surface_limit()))
    for h in range(0, 360, 30):
        wl = wavelength(h)
        out.append(r"\draw[black!20,line width=0.4pt] (0,0) -- (%d:%.2f);" % (h, R1))
        out.append(r"\node[font=\sffamily\scriptsize,align=center] at (%d:%.2f) {%d$^\circ$%s};"
                   % (h, R2+0.6, h, r"\\%.0f nm" % wl if wl else ""))
    h_violet, h_red = SPECTRUM[0][0], SPECTRUM[-1][0]
    out.append(r"\draw[line width=1pt] (%.1f:%.2f) arc (%.1f:%.1f:%.2f);" % (h_violet, R2+1.3, h_violet, h_red+360, R2+1.3))
    out.append(r"\draw[line width=1pt] (%.1f:%.2f) -- (%.1f:%.2f) (%.1f:%.2f) -- (%.1f:%.2f);"
               % (h_violet, R2+1.1, h_violet, R2+1.5, h_red, R2+1.1, h_red, R2+1.5))
    out.append(r"\node[font=\sffamily\scriptsize\itshape,align=center,rotate=70] at (-20:%.2f) {non-spectral hues};" % (R2+1.75))
    return out, S, R1, R2

def wheel_page(title, data, note, namehead="color", small=(), squares=(), inner=(), gaps=True):
    """Polar plot: angle = OKLCH hue, distance from center = chroma.
    data: (label, name, hex, L, C, h) per numbered dot; small: extra
    unlabelled (L, C, h) colors drawn as small dots; squares: labels drawn
    as squares; inner: (label, hue) markers just inside the hue ring."""
    out, S, R1, R2 = wheel_base(title)
    for L, C, h in small:
        out.append(r"\definecolor{c}{HTML}{%s}\node[circle,fill=c,draw=black,line width=0.4pt,inner sep=0pt,minimum size=0.3cm] at (%.1f:%.3f) {};"
                   % (to_hex(L, C, h), h, C*S))
    for n, name, hx, L, C, h in data:
        if C > 0.01:
            out.append(r"\draw[black!60,line width=0.5pt] (%.1f:%.2f) -- (%.1f:%.2f);" % (h, C*S, h, R2))
    for n, name, hx, L, C, h in data:
        pos = "(%.1f:%.3f)" % (h, C*S) if C > 0.01 else "(0,0)"
        out.append(r"\definecolor{c}{HTML}{%s}\node[%s,fill=c,draw=black,line width=0.6pt,inner sep=0pt,"
                   r"minimum size=%s,font=\sffamily\bfseries\scriptsize,text=%s] at %s {%s};"
                   % (hx, "rectangle" if n in squares else "circle", "0.5cm" if n in squares else "0.62cm",
                      "black" if L > 0.66 else "white", pos, n))
    for lab, h in inner:
        out.append(r"\draw[black,line width=0.9pt] (%.1f:%.2f) -- (%.1f:%.2f);" % (h, R1-0.25, h, R2))
        out.append(r"\node[circle,fill=black,text=white,inner sep=0pt,minimum size=0.5cm,font=\sffamily\bfseries\scriptsize] at (%.1f:%.2f) {%s};"
                   % (h, R1-0.45, lab))
    # Table of values
    x0, y0, dy = 11.2, 7.2, 0.75
    cols = [(0, "west", ""), (1.0, "west", namehead), (3.1, "west", "hex"), (5.6, "east", "$L$"),
            (6.9, "east", "$C$"), (8.2, "east", "hue")] + ([(10.2, "east", "gap to next")] if gaps else [])
    for dx, anc, head in cols:
        out.append(r"\node[anchor=%s,font=\sffamily\bfseries\small] at (%.2f,%.2f) {%s};" % (anc, x0+dx, y0, head))
    out.append(r"\draw[line width=0.5pt] (%.2f,%.2f) -- ++(10.4,0);" % (x0-0.1, y0-0.38))
    chrom = [d for d in data if d[4] > 0.01]
    for j, (n, name, hx, L, C, h) in enumerate(data):
        y = y0 - (j+1)*dy
        if C > 0.01:
            i = chrom.index((n, name, hx, L, C, h))
            gap = (chrom[(i+1) % len(chrom)][5] - h) % 360
            hs, gs = "%.0f$^\\circ$" % h, "%.0f$^\\circ$" % gap
        else:
            hs, gs = "--", "--"
        out.append(r"\definecolor{c}{HTML}{%s}\node[%s,fill=c,draw=black,line width=0.5pt,inner sep=0pt,minimum size=%s,"
                   r"font=\sffamily\bfseries\scriptsize,text=%s] at (%.2f,%.2f) {%s};"
                   % (hx, "rectangle" if n in squares else "circle", "0.46cm" if n in squares else "0.55cm",
                      "black" if L > 0.66 else "white", x0+0.3, y, n))
        for (dx, anc, _), txt in zip(cols[1:], (name, r"\texttt{%s}" % hx, "%.2f" % L, "%.2f" % C, hs, gs)):
            out.append(r"\node[anchor=%s,font=\sffamily\small] at (%.2f,%.2f) {%s};" % (anc, x0+dx, y, txt))
    yb = y0 - (len(data)+1)*dy - 0.2
    out.append(r"\node[anchor=north west,font=\sffamily\small,text width=10.2cm,align=left] at (%.2f,%.2f) {%s};" % (x0-0.1, yb, note))
    out.append(r"\end{tikzpicture}")
    return out


EVEN_HUES = [20.0 + 28*i for i in range(11)]

def variants(hs):
    """Re-color a list of hue angles three ways. Returns (shared lightness,
    shared chroma, rows) where each row is (label, [(L, C, h) per hue])."""
    fine = [x/1000 for x in range(200, 1000)]
    free = [max((max_chroma(L, h), L) for L in fine) for h in hs]
    # One shared lightness: the one whose weakest hue is strongest.
    cmin, Ls = max((min(max_chroma(L, h) for h in hs), L) for L in fine)
    return Ls, cmin, [
        ("A. Most vivid at each hue", [(L, C, h) for (C, L), h in zip(free, hs)]),
        ("B. One lightness, most vivid", [(Ls, max_chroma(Ls, h), h) for h in hs]),
        ("C. One lightness, one chroma", [(Ls, cmin, h) for h in hs]),
    ]

def variants_page(title, sub, heads, hs, ref_label, ref_cols, ref_heads=None):
    """heads: column titles for the hues hs. The reference row is shown above
    rows A, B and C; give ref_heads if its hues differ from hs, and it gets its
    own column labels."""
    Ls, cmin, rows = variants(hs)
    CW, CH, GAP, HEAD = 2.0, 1.7, 0.25, 1.35
    n = len(hs)
    out = [r"\begin{tikzpicture}[x=1cm,y=1cm,font=\sffamily]",
           r"\node[anchor=west,font=\sffamily\bfseries\large] at (-5.6,2.5) {%s};" % title,
           r"\node[anchor=west,font=\sffamily\small] at (-5.6,1.85) {%s "
           r"B and C share lightness %.3f, the one where the weakest hue is strongest; C uses that weakest chroma, %.3f, for every hue.};"
           % (sub, Ls, cmin)]

    def header(y, titles, hues):
        for k, (head, h) in enumerate(zip(titles, hues)):
            wl = wavelength(h)
            x = k*CW + CW/2
            # The spectrum covers hues from about 20.4 (700 nm) to 297.7 (400 nm).
            lo, hi = SPECTRUM[-1][0], SPECTRUM[0][0]
            if wl:
                note, it = r"$\approx$ %.0f nm" % wl, ""
            elif lo - 1 <= h < lo:
                note, it = r"$\approx$ 700 nm", ""
            elif hi < h <= hi + 5:
                note, it = "just past 400 nm", r"\itshape"
            else:
                note, it = "non-spectral", r"\itshape"
            out.append(r"\node[font=\sffamily\bfseries\small] at (%.2f,%.2f) {%s};" % (x, y+1.05, head))
            out.append(r"\node[font=\sffamily\scriptsize] at (%.2f,%.2f) {%s$^\circ$};" % (x, y+0.62, "%.0f" % h if h == round(h) else "%.1f" % h))
            out.append(r"\node[font=\sffamily\scriptsize%s] at (%.2f,%.2f) {%s};" % (it, x, y+0.25, note))

    def row(y, label, cols):
        out.append(r"\node[anchor=east,font=\sffamily\bfseries\small] at (-0.25,%.2f) {%s};" % (y-CH/2, label))
        for k, (L, C, h) in enumerate(cols):
            hx = to_hex(L, C, h)
            tc = "black" if L > 0.66 else "white"
            out.append(r"\definecolor{c}{HTML}{%s}\fill[c] (%.2f,%.2f) rectangle ++(%.2f,-%.2f);" % (hx, k*CW, y, CW, CH))
            for dy, txt in ((0.42, hx), (0, "L %.3f" % L), (-0.42, "C %.3f" % C)):
                out.append(r"\node[font=\ttfamily\scriptsize,text=%s] at (%.2f,%.2f) {%s};" % (tc, k*CW+CW/2, y-CH/2+dy, txt))

    y = 0.0
    if ref_heads:   # reference row has its own hues: label it, then label the new hues below it
        header(y, ref_heads, [h for L, C, h in ref_cols])
        row(y, ref_label, ref_cols)
        y -= CH + GAP + HEAD + 0.2
        header(y, heads, hs)
    else:
        header(y, heads, hs)
        row(y, ref_label, ref_cols)
        y -= CH + GAP
    for label, cols in rows:
        row(y, label, cols)
        y -= CH + GAP
    out.append(r"\end{tikzpicture}")
    print(title)
    for label, cols in [(ref_label, ref_cols)] + rows:
        print("  " + label)
        print("     " + "  ".join("%s L%.3f C%.3f" % (to_hex(*c), c[0], c[1]) for c in cols))
    return out

def clock_page():
    base = [to_oklch(hx) for n, name, hx in CLOCK[1:]]   # skip white
    return variants_page("4. The clock's 11 hues, re-colored three ways (OKLCH, sRGB gamut)",
                         "Hue angles are kept exactly.",
                         ["%s %s" % (n, name) for n, name, hx in CLOCK[1:]],
                         [h for L, C, h in base], "Clock colors now", base)

def even_page():
    """11 hues in equal 28-degree steps from 20 degrees (the red end of the
    spectrum) to 300 degrees (just past the violet end, about 298)."""
    hs = EVEN_HUES
    base = [to_oklch(hx) for n, name, hx in CLOCK[1:]]
    return variants_page("5. Eleven evenly spaced hues across the spectrum (OKLCH, sRGB gamut)",
                         r"Hues run from 20$^\circ$ to 300$^\circ$ in steps of 28$^\circ$, covering the spectrum from its red end to its violet end.",
                         [str(i+1) for i in range(11)], hs, "Clock colors now",
                         base, ["%s %s" % (n, name) for n, name, hx in CLOCK[1:]])

if __name__ == '__main__':
    hues = [k*360/NH for k in range(NH)]
    note = " Outlined: the swatch nearest each numbered clock color."
    r1 = [("%.2f \\quad %.3f" % (L, C),
           "%.0f$^\\circ$%s" % (hl, r" \quad$\leftarrow$ most vivid ring" if (L, C, hl) == best else ""),
           (L, C, hl) == best, [(L, C, h) for h in hues]) for L, C, hl in rows]
    m1, d1 = nearest_marks(r1)
    p1 = page("1. Equal lightness and equal chroma (OKLCH, sRGB gamut)",
              r"Each row: 24 hues 15$^\circ$ apart at one lightness $L$, all at the largest chroma $C$ that every hue can reach." + note,
              r"$L$ \quad $C$", "limited by hue", r1, marks=m1)
    r2 = []
    for L in LS:
        cs = [max_chroma(L, h) for h in hues]
        r2.append(("%.2f" % L, "%.2f--%.2f" % (min(cs), max(cs)), False, [(L, c, h) for c, h in zip(cs, hues)]))
    cu = [cusp(h) for h in hues]
    r2.append(("free", "%.2f--%.2f" % (min(c for _, c in cu), max(c for _, c in cu)), True,
               [(L, C, h) for (L, C), h in zip(cu, hues)]))
    m2, d2 = nearest_marks(r2, skip_last=True)  # match within the fixed-lightness rows only
    even_a = variants(EVEN_HUES)[2][0][1]        # version A of the evenly spaced hues
    m2e, d2e = nearest_marks(r2, skip_last=True,
                             colors=[(str(i+1), "even", to_hex(*c)) for i, c in enumerate(even_a)])
    p2 = page("2. Equal lightness, maximum chroma per hue (OKLCH, sRGB gamut)",
              r"Each row: one lightness $L$, every hue as vivid as the screen allows. Last row: lightness also free. Chroma is under each hex code; the last row also shows lightness.",
              r"$L$", "chroma range", r2, show_chroma=True, marks=m2, marks2=m2e,
              footer=r"Solid outline, round badge on top: the swatch nearest each numbered clock color.\\[3pt]"
                     r"Dashed outline, square badge below: the swatch nearest each evenly spaced hue at its most vivid (diagram 5, row A).\\[3pt]"
                     r"Matches are made within the fixed-lightness rows only, not the last row.\\[3pt]"
                     r"Pointers on the top and bottom edges, lettered R, Y, G, B: the hues people judge to be pure red, yellow, green and blue "
                     r"(20$^\circ$, 92$^\circ$, 163$^\circ$, 241$^\circ$).",
              axis_marks=[(lab, h) for lab, name, h in UNIQUE])
    hdr = ["% Generated by oklch-hue-rings.py -- do not edit by hand.",
           r"\documentclass[tikz,border=0.5in]{standalone}", r"\usetikzlibrary{shapes.geometric}", r"\begin{document}"]
    open('oklch-hue-rings.tex', 'w').write('\n'.join(hdr + p1 + p2 + clock_wheel() + clock_page() + even_page() + even_wheel() + landmarks_wheel() + wavelength_page() + frequency_page() + combined_wheel() + series_wheel() + lightness_disk(12) + lightness_disk(13, white_center=True) + series_wheel(14, vivid=True) + lightness_disk(15, vivid=True) + historic_wheel(16) + series_graph(17) + series_graph(18, lightness=True) + hue_slices(19) + fine_rings(20) + fine_max(21) + [r"\end{document}"]) + '\n')
    for label, d in (("page 1", d1), ("page 2", d2), ("page 2 even", d2e)):
        print(label)
        for n, name, hx, row, col, sw, dist in d:
            print(f"  {n:>2} {name:10} {hx} -> {sw} (row {row}, hue {col})  distance {dist:.3f}")
