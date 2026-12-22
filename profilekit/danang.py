"""Đà Nẵng, seen across the Hàn River. All geometry is in the kit's 1200 × 400 frame."""
from math import cos, sin, tau
from random import Random

from .core import _mix, esc

# Sky, horizon, far hills, near hills, middle distance, waterfront, water, highlights
PALETTES = {
    "day": ("#4cacf0", "#fff1c9", "#8cc1d4", "#619bbb", "#447ba4", "#194973", "#126b93", "#d3ffff"),
    "dusk": ("#433986", "#ffaf89", "#bd7291", "#895e91", "#544783", "#262450", "#312762", "#ffdad0"),
    "night": ("#080f31", "#7364b1", "#464882", "#303766", "#242d59", "#101937", "#0a1637", "#91ddff"),
}

CSS = """
@keyframes glints{50%{opacity:.36;transform:translateX(6px)}}
.glints{animation:glints 3.5s ease-in-out infinite}
@keyframes cruise{from{transform:translateX(-120px)}to{transform:translateX(1250px)}}
.ferry{animation:cruise 82s -18s linear infinite}
@keyframes turn{to{transform:rotate(360deg)}}
.wheel{transform-origin:1045px 191px;animation:turn 100s linear infinite}
@keyframes vapour{50%{transform:translateX(32px)}}
.vapour{animation:vapour 25s ease-in-out infinite}
"""


def _gradient(name, *colors):
    stops = ''.join(f'<stop offset="{i/(len(colors)-1):.2f}" stop-color="{c}"/>'
                    for i, c in enumerate(colors))
    return f'<linearGradient id="{name}" x2="0" y2="1">{stops}</linearGradient>'


def _sky(g, rng, phase, weather, colors):
    sky, rim, far, near, mid, ink, sea, light = colors
    night = phase == "night"
    disk = "#fff6d6" if not night else "#dcf5ff"
    middle = {"day": "#8fdbf3", "dusk": "#dc7698", "night": "#243673"}[phase]
    g.append('<defs>' + _gradient("sky", sky, middle, rim) +
             _gradient("river", mid, sea, ink) +
             _gradient("glass", light, mid, ink) +
             _gradient("gold", "#fffa9f", "#ffbd30", "#fa6d18") +
             f'<radialGradient id="halo"><stop stop-color="{disk}" stop-opacity=".64"/>'
             f'<stop offset="1" stop-color="{disk}" stop-opacity="0"/></radialGradient></defs>'
             '<rect width="1200" height="254" fill="url(#sky)"/>')
    if night:
        for _ in range(85):
            x, y = rng.randrange(1200), rng.randrange(5, 160)
            if x > 280 or y > 90:
                g.append(f'<circle class="star" style="animation-delay:-{x%25/10}s" cx="{x}" cy="{y}" '
                         f'r="{rng.choice([.6,.9,1.3])}" fill="#f0faff"/>')
    x, y, r = {"day": (730, 87, 35), "dusk": (685, 153, 51), "night": (704, 84, 28)}[phase]
    g.append(f'<g opacity="{1 if weather in ("clear","partly") else .32}">'
             f'<circle cx="{x}" cy="{y}" r="{r*4}" fill="url(#halo)"/>'
             f'<circle cx="{x}" cy="{y}" r="{r}" fill="{disk}"/></g>')
    g.append('<g class="vapour">')
    for x, y, w in [(285,77,146),(520,122,228),(876,61,175),(25,148,160),(755,144,360),(425,94,92)]:
        g.append(f'<path d="M{x} {y}q{w*.17} -2 {w*.26} -5t{w*.28} -2q{w*.11} -9 {w*.24} 2l{w*.22} 5z" '
                 f'fill="{disk}" opacity="{.13 if night else .38}"/>')
    g.append('</g>')
    for x, y, k in [(460,63,1.1),(488,48,.74),(500,72,.51),(795,90,.75),(813,83,.48)]:
        g.append(f'<path transform="translate({x} {y}) scale({k})" d="M-9 -3Q-3 -4 0 2Q4 -4 10 -4Q4 -2 0 5Q-3 0 -9 -3" fill="{light if night else ink}"/>')
    g.append(f'<path fill="{far}" d="M0 147L44 131L193 175L246 150L301 163L365 135L400 142L453 123L513 151L537 148L582 167L622 161L687 182L735 165L761 169L839 121L896 105L918 111L960 99L980 104L1000 99L1082 129L1103 128L1200 157V260H0Z"/>'
             f'<path fill="{near}" d="M0 164L49 156L171 192L265 169L308 182L420 153L517 185L560 180L638 197L716 192L820 158L850 159L940 129L963 134L1005 128L1113 166L1170 147L1200 149V260H0Z"/>'
             f'<path fill="{mid}" opacity=".74" d="M0 208L160 175L310 205L420 188L644 222L756 202L886 174L947 165L1030 193L1140 180L1200 165V258H0Z"/>')


def _skyline(g, rng, phase, colors):
    sky, rim, far, near, mid, ink, sea, light = colors
    lamps = ["#ffcf72", "#ffeeb9", light, "#ffa67c"] if phase != "day" else [light, far]
    # Hotel blocks with narrow side faces and scattered lit rooms.
    def block(x, y, w, color):
        g.append(f'<path fill="{color}" d="M{x} 254V{y}h{w}V254Z"/>'
                 f'<path fill="{ink}" opacity=".48" d="M{x+w*.72:.1f} {y}h{w*.28:.1f}V254H{x+w*.72:.1f}Z"/>')
        for j in range(y+5,249,7):
            for i in range(x+4, x+int(w*.72)-2, 6):
                if rng.random() < .35:
                    g.append(f'<path d="M{i} {j}h3" stroke="{rng.choice(lamps)}" stroke-width="2" opacity=".8"/>')

    for x in range(0,1200,17):
        block(x, rng.randint(188,228), rng.randint(15,33), _mix(mid, near, rng.random()*.6))
    # Sun Wheel with concentric rims, spokes and cabins.
    g.append(f'<path d="M1017 255L1045 191L1073 255" stroke="{ink}" fill="none" stroke-width="7"/>'
             '<g class="wheel">')
    for r in (54, 49, 11):
        g.append(f'<circle cx="1045" cy="191" r="{r}" stroke="{lamps[0]}" stroke-width="2" fill="none"/>')
    for i in range(28):
        a = tau*i/28
        x, y = 1045+54*cos(a), 191+54*sin(a)
        g.append(f'<path d="M1045 191L{x:.1f} {y:.1f}" stroke="{lamps[0]}" opacity=".7"/>'
                 f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.4" fill="{lamps[i%len(lamps)]}" stroke="{mid}"/>')
    g.append('</g>')
    for x,y,w in [(0,141,43),(51,169,27),(76,126,39),(122,165,21),(185,141,32),
                  (211,163,34),(259,188,38),(440,196,31),(792,182,26),(872,156,36),
                  (911,169,29),(1097,164,32),(1127,132,41),(1173,162,32)]:
        block(x, y, w, mid)
        g.append(f'<path d="M{x+4} {y}v-5h{w-10}v5" fill="{mid}"/>'
                 f'<path d="M{x} {y}h{w}" stroke="{light}"/>')
    # The rounded glass sail of the administrative centre.
    g.append(f'<path d="M142 246Q117 112 171 92Q196 139 172 246Z" fill="url(#glass)" stroke="{ink}" stroke-width="2"/>'
             f'<path d="M159 246Q183 150 171 92Q196 139 172 246Z" fill="{ink}" opacity=".58"/>'
             f'<path d="M146 200Q125 122 171 92" fill="none" stroke="{light}" stroke-width="2"/>'
             f'<path d="M167 95V81" stroke="{ink}" stroke-width="2"/><circle cx="167" cy="81" r="2" fill="#ff7661" class="glow"/>')
    for y in range(119,217,6):
        g.append(f'<path d="M141 {y}q16 5 37 0" stroke="{light}" opacity=".5"/>')
    for x in range(0,1200,29):
        block(x, rng.randint(213,239), rng.randint(28,47), ink)
    g.append(f'<path d="M0 249H1200" stroke="{ink}" stroke-width="13"/>'
             f'<path d="M0 249H1200" stroke="{lamps[0]}" stroke-width="3" stroke-dasharray="3 7"/>')

def _river(g, rng, colors):
    sky, rim, far, near, mid, ink, sea, light = colors
    g.append('<rect y="254" width="1200" height="146" fill="url(#river)"/>')
    for i in range(4):
        g.append(f'<g class="glints" style="animation-delay:-{i*.8}s">')
        for x, hue in [(77,light),(152,rim),(223,light),(365,"#ffb447"),(530,"#ffc778"),
                       (706,"#fff1ba"),(735,"#ffa25b"),(926,"#ffb94f"),(1046,rim),(1144,light)]:
            d = []
            for j in range(12):
                y = rng.randrange(257,400)
                px = x + int(rng.gauss(0, (y-220)*.15))
                d.append(f'M{px} {y}h{rng.randrange(3,10+(y-245)//6)}')
            g.append(f'<path d="{"".join(d)}" stroke="{hue}" opacity=".{rng.randint(2,5)}" stroke-width="{1+i*.47:.1f}"/>')
        g.append('</g>')
    for i in range(2):
        d = ''.join(f'M{rng.randint(-10,1240)} {rng.randint(260,400)}h{rng.randint(8,75)}' for j in range(125))
        g.append(f'<path class="wave wave{i+1}" d="{d}" stroke="{light}" opacity=".24"/>')


def _dragon(g, ink, light):
    # Three spans. The spine dips below the roadway at each concrete support.
    for x in (68,231,428,628,828,1028,1168):
        g.append(f'<path d="M{x-29} 274q20 10 21 27h16q1 -17 21 -27" fill="{ink}"/>'
                 f'<path d="M{x-22} 302h44" stroke="{ink}" stroke-width="5"/>'
                 f'<path d="M{x-13} 308h22m-16 5h20m-20 7h12" stroke="{ink}" stroke-width="3" opacity=".64"/>')
    for x in (428,628,828):
        for dx in range(20,181,10):
            y = 289-80*sin(dx*tau/400)**2
            g.append(f'<path d="M{x+dx} 270V{y:.1f}" stroke="#ffca57" stroke-width="1.8"/>')
    spine = "M338 195C391 191 387 289 428 289"
    for x in (428,628,828):
        spine += f"C{x+40} 289 {x+49} 209 {x+100} 209S{x+160} 289 {x+200} 289"
    spine += "C1078 289 1064 217 1144 225Q1160 227 1165 202"
    for w, col, dy in [(17,ink,1),(14,"#e36a16",0),(10,"#ffb721",-1),(3,"#fff69d",-5),(2,"#ffe361",3)]:
        g.append(f'<path d="{spine}" transform="translate(0 {dy})" fill="none" stroke="{col}" stroke-width="{w}"/>')
    g.append(f'<path d="{spine}" stroke="#ffe18b" stroke-width="9" stroke-dasharray="1 6" fill="none"/>'
             '<path d="M1110 221Q1148 222 1145 206L1151 217L1175 190Q1172 229 1142 232Z" fill="url(#gold)"/>')
    # Antlers, crest, snout and open jaw of the east-facing dragon.
    g.append('''<g transform="translate(335 196)" stroke-linejoin="round">
<path d="M-11 -14L9 -33L6 -23L38 -39L25 -24L60 -31L20 -8Z" fill="#ffb929" stroke="#ed7918" stroke-width="2"/>
<path d="M-25 -11L-15 -23L-14 -17L4 -24L-1 -16L44 -20L31 -12L56 -10L38 -3L54 7L28 3L37 19L8 6L-28 12L-52 7L-54 -3L-45 -6L-39 -2Z" fill="url(#gold)" stroke="#ffcd43" stroke-width="2"/>
<path d="M-47 9L-15 8L-37 17L-48 16Z" fill="#70234b"/>
<path d="M-48 17L-9 5L1 7L-18 15L-12 18L-31 19L-40 24Z" fill="#ffbb24"/>
<path d="M-29 -8L-12 -13L-4 -8L-21 -3Z" fill="#7b3536"/>
<circle cx="-17" cy="-9" r="3.4" fill="#fffde3"/><circle cx="-46" cy="1" r="2" fill="#ab5416"/>
<path d="M-50 5Q-76 5 -76 -8M-40 5Q-64 22 -88 11M3 -7L28 -9L12 -3L27 4" fill="none" stroke="#ffdf63" stroke-width="2.5"/>
</g>''')
    g.append(f'<path d="M0 273H1200" stroke="{ink}" stroke-width="12"/>'
             '<path d="M0 267H1200" stroke="#ffe389" stroke-width="3"/>'
             f'<path d="M0 275H1200" stroke="{light}" stroke-dasharray="10 3" stroke-width="2"/>')
    for x in range(15,1200,45):
        g.append(f'<path d="M{x} 267v-12l5 -3" fill="none" stroke="{ink}" stroke-width="1.6"/>'
                 f'<circle cx="{x+5}" cy="252" r="2" fill="#fff5b4"/>')


def _foreground(g, ink, light, boats):
    if boats:
        g.append(f'''<g class="ferry">
<path d="M-24 364h120m-126 5h83" stroke="{light}" opacity=".75" stroke-width="2"/>
<path fill="{ink}" d="M0 350h95l-14 13H9Z"/>
<path d="M11 347v-14h55l11 14Z" fill="{ink}" stroke="{light}" stroke-width="2"/>
<path d="M16 340h51" stroke="#ffcf77" stroke-width="7" stroke-dasharray="6 3"/>
<path d="M4 351h82M8 331h61" stroke="#ff8750" stroke-width="3"/>
<path d="M31 330v-12h3v12" stroke="{ink}"/><circle cx="33" cy="317" r="2" fill="#ffde85"/>
</g>''')
    # Coconut palms framing the river.
    for x, y, k in [(25,246,1),(80,314,.64),(1180,276,-.9),(1122,348,-.52)]:
        g.append(f'<g transform="translate({x} {y}) scale({k} {abs(k)})" fill="{ink}">'
                 '<path d="M0 0Q19 53 -4 170H-21Q14 58 -5 0Z"/>')
        for a in (-127,-94,-60,-25,13,52,92):
            g.append(f'<path transform="rotate({a})" d="M0 0Q39 -52 85 -5L67 -12L69 -7L52 -15L53 -10L34 -14Z"/>')
        g.append('</g>')
    g.append(f'<path fill="{ink}" d="M0 356L26 361L39 373L75 368L110 386L137 385L198 400H0ZM1200 369L1171 362L1153 383L1128 374L1110 385L1067 390L1040 400H1200Z"/>')


def landscape(t, mode, city, phase, weather, weather_label, temp, label):
    rng = Random(108227)
    colors = [_mix(col, t["page"], .035 if mode == "light" else .12) for col in PALETTES[phase]]
    ink, light = colors[5], colors[7]
    g = []
    _sky(g, rng, phase, weather, colors)
    _skyline(g, rng, phase, colors)
    _river(g, rng, colors)
    _dragon(g, ink, light)
    _foreground(g, ink, light, "boats" in city.get("creatures", ["boats"]))
    if weather not in ("clear", "partly"):
        g.append(f'<rect width="1200" height="400" fill="{ink}" opacity=".2"/>')
    labels = []
    if label:
        color = "#102950" if phase == "day" else "#ffffff"
        sub = f'{city["lat"]:.2f}° N  ·  {city["lon"]:.2f}° E'
        if temp is not None:
            sub = f'{temp:.0f} °C  ·  {weather_label}'
        labels.append(f'<g fill="{color}"><text x="36" y="48" font-family="Segoe UI,Arial,sans-serif" '
                      f'font-weight="700" font-size="34">{esc(city["name"])}</text>'
                      f'<text class="mono" x="38" y="71" font-size="15" letter-spacing="1">{esc(sub)}</text></g>')
    return g, labels
