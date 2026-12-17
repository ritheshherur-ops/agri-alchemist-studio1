"""Paper-cut SVG illustration library for the transplant-shock explainer."""
LEAF = "#4F9A45"; LEAF2 = "#6DB556"; LEAF_D = "#2F6B3A"; POT = "#C4622D"; POT_R = "#D9743A"
SOIL = "#5A3B22"; INK = "#1F1B16"; CREAM = "#F7F1E3"; RED = "#C8302A"; ORANGE = "#E8601C"
SUN = "#F2B33D"; BLUE = "#6FA8C7"; NET = "#2E5E34"


def leaf(x, y, rot, s, col, mirror=False, cls="lf"):
    m = "scale(-1,1) " if mirror else ""
    return (f'<g transform="translate({x} {y}) {m}rotate({rot}) scale({s})">'
            f'<g class="{cls}"><path d="M0 0 C18 -22 54 -24 80 0 C54 24 18 22 0 0Z" style="fill:{col}"/>'
            f'<path d="M6 0 L72 0" stroke="rgba(0,0,0,.18)" stroke-width="2.5" fill="none"/></g></g>')


def plant(pid, scale=1.0):
    """Potted plant, viewBox 240x300. Leaves have class lf (droop with positive rotation)."""
    L = [leaf(120, 150, -35, 0.9, LEAF), leaf(120, 150, -35, 0.9, LEAF2, True),
         leaf(121, 112, -25, 0.8, LEAF2), leaf(119, 112, -25, 0.8, LEAF, True),
         leaf(120, 78, -55, 0.65, LEAF), leaf(120, 78, -55, 0.65, LEAF2, True)]
    return f'''<svg viewBox="0 0 240 300" width="100%" height="100%" overflow="visible">
<ellipse cx="120" cy="292" rx="72" ry="7" fill="rgba(0,0,0,.16)"/>
<g id="{pid}-top"><path d="M120 184 C117 150 124 110 120 60" stroke="{LEAF_D}" stroke-width="8" fill="none" stroke-linecap="round"/>{''.join(L)}</g>
<path d="M60 190 L180 190 L167 290 L73 290 Z" fill="{POT}"/>
<path d="M60 190 L180 190 L178 206 L62 206 Z" fill="rgba(0,0,0,.12)"/>
<rect x="50" y="176" width="140" height="22" rx="4" fill="{POT_R}"/>
<ellipse cx="120" cy="180" rx="60" ry="6" fill="{SOIL}"/>
</svg>'''


def sun(sid):
    rays = "".join(f'<path transform="rotate({i*30} 100 100)" d="M92 12 L108 12 L100 -18 Z" fill="{SUN}"/>' for i in range(12))
    return f'''<svg viewBox="-30 -30 260 260" width="100%" height="100%" overflow="visible">
<g id="{sid}-rays">{rays}</g><circle cx="100" cy="100" r="62" fill="{SUN}"/><circle cx="100" cy="100" r="46" fill="#F7C65B"/></svg>'''


def net(nid, w, h, poles=False):
    sag = h * 0.28
    shape = f"M0 12 Q{w/2} {12+sag} {w} 12 L{w} {h-40} Q{w/2} {h-40+sag} 0 {h-40} Z" if poles else f"M0 0 L{w} 0 L{w} {h} L0 {h} Z"
    edge = f"M0 12 Q{w/2} {12+sag} {w} 12" if poles else f"M0 0 L{w} 0"
    pl = (f'<rect x="-6" y="0" width="16" height="{h+60}" rx="6" fill="#6B5240"/><rect x="{w-10}" y="0" width="16" height="{h+60}" rx="6" fill="#6B5240"/>'
          f'<circle cx="2" cy="10" r="12" fill="#4A382B"/><circle cx="{w-2}" cy="10" r="12" fill="#4A382B"/>') if poles else ""
    return f'''<svg viewBox="0 0 {w} {h+60}" width="100%" height="100%" preserveAspectRatio="none" overflow="visible">
<defs><pattern id="{nid}-p" width="18" height="18" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
<rect width="18" height="18" fill="{NET}" fill-opacity=".72"/><rect x="0" y="0" width="18" height="4" fill="#1F4426"/><rect x="0" y="0" width="4" height="18" fill="#1F4426"/></pattern></defs>
{pl}<path d="{shape}" fill="url(#{nid}-p)"/><path d="{edge}" stroke="#183A20" stroke-width="10" fill="none"/></svg>'''


def thermo(tid):
    return f'''<svg viewBox="0 0 80 300" width="100%" height="100%">
<rect x="22" y="8" width="36" height="230" rx="18" fill="{CREAM}" stroke="{INK}" stroke-width="5"/>
<circle cx="40" cy="250" r="34" fill="{RED}" stroke="{INK}" stroke-width="5"/>
<rect id="{tid}-merc" x="31" y="40" width="18" height="200" rx="9" fill="{RED}"/>
{''.join(f'<rect x="58" y="{40+i*36}" width="14" height="4" fill="{INK}"/>' for i in range(6))}</svg>'''


def can(cid):
    drops = "".join(f'<path id="{cid}-d{i}" d="M{205+i*14} {150+i*6} q6 10 0 16 q-6 -6 0 -16Z" fill="{BLUE}"/>' for i in range(4))
    return f'''<svg viewBox="0 0 280 240" width="100%" height="100%" overflow="visible">
<g id="{cid}-body"><path d="M40 80 L150 80 L160 200 L30 200 Z" fill="#8A9BA6"/><path d="M40 80 L150 80 L152 100 L38 100 Z" fill="rgba(0,0,0,.15)"/>
<path d="M150 120 L235 70 L242 82 L160 150 Z" fill="#7A8B96"/><ellipse cx="240" cy="74" rx="14" ry="8" fill="#5F707B"/>
<path d="M45 85 C30 20 140 10 150 85" stroke="#5F707B" stroke-width="12" fill="none"/></g>{drops}</svg>'''


def bag(bid):
    return f'''<svg viewBox="0 0 220 280" width="100%" height="100%" overflow="visible">
<path d="M30 40 L190 40 L200 270 L20 270 Z" fill="#E9DCC0"/><path d="M30 40 L190 40 L180 70 L40 70 Z" fill="#CDBB96"/>
<rect x="45" y="110" width="130" height="90" fill="{ORANGE}"/>
<text x="110" y="168" text-anchor="middle" font-family="Anton" font-size="46" fill="{CREAM}">NPK</text>
<text x="110" y="238" text-anchor="middle" font-family="Space Mono" font-weight="700" font-size="34" fill="{INK}">SOLUBLE</text></svg>'''


def tank(tid):
    dots = "".join(f'<circle class="gr" cx="{50+(i*37)%150}" cy="{170+(i*53)%110}" r="5" fill="{ORANGE}"/>' for i in range(16))
    return f'''<svg viewBox="0 0 240 320" width="100%" height="100%" overflow="visible">
<rect x="20" y="30" width="200" height="280" rx="18" fill="#D8E6EC" stroke="{INK}" stroke-width="5"/>
<rect id="{tid}-water" x="25" y="130" width="190" height="175" rx="12" fill="{BLUE}"/>{dots}
<rect x="210" y="270" width="40" height="18" fill="#3D3A34"/></svg>'''


def pots_row(rid, n=3, w=380):
    out = []
    step = w / n
    for i in range(n):
        x = i * step + step / 2
        out.append(f'<g transform="translate({x-40} 70)"><path d="M10 40 L70 40 L63 95 L17 95 Z" fill="{POT}"/><rect x="5" y="32" width="70" height="12" fill="{POT_R}"/>'
                   f'<path d="M40 34 C38 20 42 8 40 -10" stroke="{LEAF_D}" stroke-width="5" fill="none"/>'
                   f'{leaf(40,10,-30,0.4,LEAF)}{leaf(40,10,-30,0.4,LEAF2,True)}{leaf(40,-8,-50,0.32,LEAF2)}{leaf(40,-8,-50,0.32,LEAF,True)}</g>'
                   f'<path id="{rid}-drop{i}" d="M{x} 0 q7 12 0 20 q-7 -8 0 -20Z" fill="{BLUE}"/>')
    pipe = f'<rect x="-40" y="-14" width="{w+40}" height="12" rx="6" fill="#3D3A34"/>' + "".join(
        f'<rect x="{i*step+step/2-5}" y="-6" width="10" height="14" fill="#3D3A34"/>' for i in range(n))
    return f'<svg viewBox="-40 -20 {w+40} 190" width="100%" height="100%" overflow="visible">{pipe}{"".join(out)}</svg>'


def greenhouse(gid):
    rows = []
    for r, (y, s, n) in enumerate([(330, 0.55, 7), (400, 0.7, 6), (480, 0.85, 5)]):
        for i in range(n):
            x = 450 - (n - 1) * 62 * s / 0.55 / 2 * 1.0 + i * 62 * s / 0.55
            rows.append(f'<g transform="translate({x} {y}) scale({s})"><g class="gp"><path d="M-28 0 L28 0 L22 44 L-22 44 Z" fill="{POT}"/>'
                        f'<path d="M0 2 C-2 -20 2 -36 0 -50" stroke="{LEAF_D}" stroke-width="6" fill="none"/>'
                        f'{leaf(0,-22,-30,0.45,LEAF)}{leaf(0,-22,-30,0.45,LEAF2,True)}{leaf(0,-44,-55,0.36,LEAF2)}{leaf(0,-44,-55,0.36,LEAF,True)}</g></g>')
    return f'''<svg viewBox="0 0 900 560" width="100%" height="100%" overflow="visible">
<path d="M40 540 L40 260 C40 40 860 40 860 260 L860 540 Z" fill="#E7F0E6" fill-opacity=".85" stroke="#7E8C7A" stroke-width="8"/>
{''.join(f'<path d="M{40+i*164} 540 L{40+i*164} {260 - (0 if i in (0,5) else 0)}" stroke="#9AA796" stroke-width="5"/>' for i in range(6))}
<path d="M120 120 C300 40 600 40 780 120" stroke="#FFFFFF" stroke-width="18" stroke-opacity=".6" fill="none"/>
<rect x="40" y="520" width="820" height="26" fill="#8B6A45"/>{''.join(rows)}</svg>'''


def gauge(gid, labels=("SLOW", "FAST")):
    return f'''<svg viewBox="0 0 340 210" width="100%" height="100%" overflow="visible">
<path d="M30 180 A140 140 0 0 1 110 54" stroke="{LEAF}" stroke-width="34" fill="none"/>
<path d="M114 52 A140 140 0 0 1 226 52" stroke="{SUN}" stroke-width="34" fill="none"/>
<path d="M230 54 A140 140 0 0 1 310 180" stroke="{RED}" stroke-width="34" fill="none"/>
<g id="{gid}-needle"><path d="M164 180 L176 180 L170 62 Z" fill="{INK}"/></g><circle cx="170" cy="180" r="16" fill="{INK}"/>
<text x="30" y="208" font-family="Space Mono" font-weight="700" font-size="30" fill="{INK}">{labels[0]}</text>
<text x="310" y="208" text-anchor="end" font-family="Space Mono" font-weight="700" font-size="30" fill="{INK}">{labels[1]}</text></svg>'''


def rootpot(rid):
    roots = [
        "M300 250 C290 330 250 380 240 460 C232 520 260 560 320 575",
        "M300 250 C320 340 360 390 370 470 C378 530 340 570 280 578",
        "M300 250 C270 300 200 330 185 420 C175 490 200 560 300 585 C380 590 420 540 415 470",
        "M300 250 C330 300 400 330 415 420 C425 500 390 560 300 588",
        "M300 260 C300 360 300 460 300 560",
        "M240 460 C210 480 200 520 215 555", "M370 470 C400 490 405 530 390 560",
        "M190 520 C230 595 380 600 412 525",
    ]
    rp = "".join(f'<path class="rt" d="{d}" stroke="#F1E4C4" stroke-width="{7 if i<5 else 5}" fill="none" stroke-linecap="round"/>' for i, d in enumerate(roots))
    return f'''<svg viewBox="0 0 600 660" width="100%" height="100%" overflow="visible">
<path d="M150 190 L450 190 L470 620 Q300 650 130 620 Z" fill="#26231F"/>
<path d="M165 215 L435 215 L452 600 Q300 626 148 600 Z" fill="#6B4A2E"/>
{''.join(f'<circle cx="{180+(i*71)%260}" cy="{250+(i*97)%330}" r="{3+i%3}" fill="#4E3420"/>' for i in range(28))}
<g id="{rid}-roots">{rp}</g>
<path d="M300 250 C296 190 304 140 300 70" stroke="{LEAF_D}" stroke-width="10" fill="none"/>
{leaf(300,140,-30,1.0,LEAF)}{leaf(300,140,-30,1.0,LEAF2,True)}{leaf(300,95,-50,0.8,LEAF2)}{leaf(300,95,-50,0.8,LEAF,True)}
<path d="M150 190 L450 190" stroke="#111" stroke-width="10"/></svg>'''


def calendar_page(day, col=RED):
    return f'''<svg viewBox="0 0 300 330" width="100%" height="100%">
<rect x="0" y="0" width="300" height="330" rx="14" fill="#FBF7EE"/><rect x="0" y="0" width="300" height="86" rx="14" fill="{col}"/>
<rect x="0" y="60" width="300" height="26" fill="{col}"/>
<text x="150" y="62" text-anchor="middle" font-family="Space Mono" font-weight="700" font-size="40" fill="{CREAM}">DAY</text>
<text x="150" y="275" text-anchor="middle" font-family="Anton" font-size="190" fill="{INK}">{day}</text>
<circle cx="70" cy="14" r="9" fill="{INK}"/><circle cx="230" cy="14" r="9" fill="{INK}"/></svg>'''


def bed(bid):
    tufts = "".join(f'<path d="M{x} 70 l-8 -22 M{x} 70 l0 -26 M{x} 70 l8 -22" stroke="{LEAF}" stroke-width="5" fill="none" stroke-linecap="round"/>' for x in (60, 180, 420, 540, 650))
    return f'''<svg viewBox="0 0 720 200" width="100%" height="100%" overflow="visible">
<path d="M0 90 C120 50 600 50 720 90 L720 200 L0 200 Z" fill="#7A5332"/>
<path d="M0 120 C160 95 560 95 720 120 L720 200 L0 200 Z" fill="#5F3F24"/>{tufts}
<ellipse id="{bid}-hole" cx="360" cy="86" rx="70" ry="16" fill="#3A2614"/></svg>'''


def trowel():
    return f'''<svg viewBox="0 0 120 260" width="100%" height="100%"><rect x="48" y="0" width="24" height="100" rx="10" fill="#A0522D"/>
<rect x="54" y="96" width="12" height="40" fill="#8C8C8C"/><path d="M60 130 C110 150 100 230 60 258 C20 230 10 150 60 130Z" fill="#B8BEC2"/></svg>'''


def snail():
    return f'''<svg viewBox="0 0 220 140" width="100%" height="100%" overflow="visible">
<path d="M12 128 L176 128 C198 128 206 104 190 94 L160 92 Z" fill="#E3CFA2" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>
<path d="M176 96 L184 46 M194 98 L210 54" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>
<circle cx="184" cy="44" r="8" fill="{INK}"/><circle cx="210" cy="52" r="8" fill="{INK}"/>
<circle cx="98" cy="74" r="54" fill="{ORANGE}" stroke="{INK}" stroke-width="5"/>
<path d="M98 74 m-34 0 a34 34 0 1 1 34 34 a22 22 0 1 1 -18 -30 a10 10 0 1 1 10 14" stroke="#7A2E0C" stroke-width="8" fill="none" stroke-linecap="round"/></svg>'''


def umbrella():
    return f'''<svg viewBox="0 0 400 300" width="100%" height="100%" overflow="visible">
<path d="M20 120 C40 10 360 10 380 120 Q340 100 300 120 Q260 100 200 120 Q140 100 100 120 Q60 100 20 120Z" fill="{NET}"/>
<path d="M20 120 C40 10 360 10 380 120" stroke="#1F4426" stroke-width="6" fill="none"/>
<rect x="194" y="60" width="12" height="240" fill="#5C4A3A"/></svg>'''


def icon_green():
    return greenhouse("ig")


def arrow(col=INK):
    return f'<svg viewBox="0 0 160 60" width="100%" height="100%"><path d="M5 30 C50 10 90 10 125 28" stroke="{col}" stroke-width="9" fill="none" stroke-linecap="round"/><path d="M112 8 L150 32 L108 50 Z" fill="{col}"/></svg>'


def cross(col=RED):
    return f'<svg viewBox="0 0 100 100" width="100%" height="100%"><path d="M14 22 L22 14 L50 42 L78 14 L86 22 L58 50 L86 78 L78 86 L50 58 L22 86 L14 78 L42 50Z" fill="{col}"/></svg>'


def check(col=LEAF_D):
    return f'<svg viewBox="0 0 100 100" width="100%" height="100%"><path d="M10 52 L22 40 L40 58 L80 16 L92 28 L40 82Z" fill="{col}"/></svg>'


def hand_scoop():
    gr = "".join(f'<circle class="gr" cx="{150+(i*13)%40}" cy="{120+(i*17)%30}" r="6" fill="{ORANGE}"/>' for i in range(8))
    return f'''<svg viewBox="0 0 260 260" width="100%" height="100%" overflow="visible">
<g id="scoop"><rect x="10" y="40" width="120" height="26" rx="12" fill="#A0522D" transform="rotate(20 70 53)"/>
<path d="M120 60 L200 70 C210 110 170 130 130 110 Z" fill="#B8BEC2"/></g>{gr}</svg>'''
