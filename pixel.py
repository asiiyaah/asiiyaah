"""Shared pixel-art drawing helpers for the profile cards (neon pixel theme)."""
import random

BG, BOX_BG, EDGE, TRACK = "#0a0d24", "#0e1232", "#232a52", "#141a3a"
CYAN, VIOLET, PINK = "#22d3ee", "#a78bfa", "#f472b6"
PALETTE = [CYAN, VIOLET, PINK]

# 5x7 pixel font (uppercase, digits, a few symbols)
FONT = {
 "A":"01110,10001,10001,11111,10001,10001,10001","B":"11110,10001,10001,11110,10001,10001,11110",
 "C":"01110,10001,10000,10000,10000,10001,01110","D":"11110,10001,10001,10001,10001,10001,11110",
 "E":"11111,10000,10000,11110,10000,10000,11111","F":"11111,10000,10000,11110,10000,10000,10000",
 "G":"01110,10001,10000,10111,10001,10001,01111","H":"10001,10001,10001,11111,10001,10001,10001",
 "I":"01110,00100,00100,00100,00100,00100,01110","J":"00111,00010,00010,00010,00010,10010,01100",
 "K":"10001,10010,10100,11000,10100,10010,10001","L":"10000,10000,10000,10000,10000,10000,11111",
 "M":"10001,11011,10101,10101,10001,10001,10001","N":"10001,11001,10101,10011,10001,10001,10001",
 "O":"01110,10001,10001,10001,10001,10001,01110","P":"11110,10001,10001,11110,10000,10000,10000",
 "Q":"01110,10001,10001,10001,10101,10010,01101","R":"11110,10001,10001,11110,10100,10010,10001",
 "S":"01111,10000,10000,01110,00001,00001,11110","T":"11111,00100,00100,00100,00100,00100,00100",
 "U":"10001,10001,10001,10001,10001,10001,01110","V":"10001,10001,10001,10001,10001,01010,00100",
 "W":"10001,10001,10001,10101,10101,11011,10001","X":"10001,10001,01010,00100,01010,10001,10001",
 "Y":"10001,10001,01010,00100,00100,00100,00100","Z":"11111,00001,00010,00100,01000,10000,11111",
 "0":"01110,10011,10101,10101,11001,10001,01110","1":"00100,01100,00100,00100,00100,00100,01110",
 "2":"01110,10001,00001,00110,01000,10000,11111","3":"11110,00001,00001,01110,00001,00001,11110",
 "4":"00010,00110,01010,10010,11111,00010,00010","5":"11111,10000,11110,00001,00001,10001,01110",
 "6":"00110,01000,10000,11110,10001,10001,01110","7":"11111,00001,00010,00100,01000,01000,01000",
 "8":"01110,10001,10001,01110,10001,10001,01110","9":"01110,10001,10001,01111,00001,00010,01100",
 "'":"00100,00100,01000,00000,00000,00000,00000",",":"00000,00000,00000,00000,00100,00100,01000",
 ">":"10000,01000,00100,00010,00100,01000,10000","_":"00000,00000,00000,00000,00000,00000,11111",
 "+":"00000,00100,00100,11111,00100,00100,00000","/":"00001,00010,00010,00100,01000,01000,10000",
 "-":"00000,00000,00000,11111,00000,00000,00000",".":"00000,00000,00000,00000,00000,00100,00100",
 "[":"01110,01000,01000,01000,01000,01000,01110","]":"01110,00010,00010,00010,00010,00010,01110",
 "~":"00000,01000,10101,00010,00000,00000,00000","%":"11001,11010,00010,00100,01000,01011,10011",
 ":":"00000,00100,00100,00000,00100,00100,00000","#":"01010,01010,11111,01010,11111,01010,01010",
 " ":"00000,00000,00000,00000,00000,00000,00000",
}
HEART = "01010,11111,11111,01110,00100"
STAR = "00100,00100,11111,00100,00100"
DIAMOND = "00100,01110,11111,01110,00100"


def _w(ch):
    return 3 if ch == " " else 5


def text_width(text, p):
    return sum(_w(ch) + 1 for ch in text) * p - p


def pix_text(text, x, y, p, fill):
    """Pixel-font text. Returns (svg, end_x). (x, y) is the top-left corner."""
    s = p - 1 if p >= 3 else p
    out, cx = [], x
    for ch in text:
        ch = ch.upper() if ch.upper() in FONT else " "
        if ch != " ":
            for r, row in enumerate(FONT[ch].split(",")):
                for c, b in enumerate(row):
                    if b == "1":
                        out.append(f'<rect x="{cx + c*p}" y="{y + r*p}" width="{s}" height="{s}" fill="{fill}"/>')
        cx += (_w(ch) + 1) * p
    return "".join(out), cx - p


def pix_text_right(text, right, y, p, fill):
    return pix_text(text, right - text_width(text, p), y, p, fill)[0]


def pix_text_center(text, cx, y, p, fill):
    return pix_text(text, cx - text_width(text, p) // 2, y, p, fill)[0]


def icon(bitmap, x, y, p, fill):
    s = p - 1 if p >= 3 else p
    out = []
    for r, row in enumerate(bitmap.split(",")):
        for c, b in enumerate(row):
            if b == "1":
                out.append(f'<rect x="{x + c*p}" y="{y + r*p}" width="{s}" height="{s}" fill="{fill}"/>')
    return "".join(out)


def _step_path(x, y, w, h, n):
    pts = [(x+n, y), (x+w-n, y), (x+w-n, y+n/2), (x+w, y+n/2), (x+w, y+h-n/2), (x+w-n, y+h-n/2),
           (x+w-n, y+h), (x+n, y+h), (x+n, y+h-n/2), (x, y+h-n/2), (x, y+n/2), (x+n, y+n/2)]
    return "M" + " L".join(f"{a},{b}" for a, b in pts) + " Z"


def panel(w, h, notch=6):
    """Whole-card dark panel with stepped corners and a gradient neon edge."""
    return (f'<path d="{_step_path(1, 1, w-2, h-2, notch)}" fill="{BG}" stroke="url(#edge)" '
            f'stroke-width="2" shape-rendering="crispEdges"/>')


def box(x, y, w, h, color, notch=4):
    """Small stat box with a flat coloured edge and a top accent line."""
    return (f'<path d="{_step_path(x, y, w, h, notch)}" fill="{BOX_BG}" stroke="{color}" stroke-opacity=".55" '
            f'stroke-width="1.5" shape-rendering="crispEdges"/>'
            f'<rect x="{x+notch+2}" y="{y+1}" width="{w-2*notch-4}" height="2" fill="{color}"/>')


def stars(w, h, n, seed, margin=14):
    rnd = random.Random(seed)
    out = []
    for _ in range(n):
        x, y = rnd.randrange(margin, w - margin, 4), rnd.randrange(8, h - 8, 4)
        col = rnd.choice(PALETTE)
        d, b = round(rnd.uniform(1.8, 4.0), 1), round(rnd.uniform(0, 3), 1)
        out.append(f'<rect x="{x}" y="{y}" width="3" height="3" fill="{col}" opacity=".2">'
                   f'<animate attributeName="opacity" values=".1;.9;.1" dur="{d}s" begin="{b}s" repeatCount="indefinite"/></rect>')
    return "".join(out)


def segbar(x, y, total_w, frac, color, seg_w=8, gap=2, seg_h=10):
    """Loading-bar made of little squares; the last filled one blinks."""
    n = max(1, total_w // (seg_w + gap))
    filled = min(n, max(1 if frac > 0 else 0, round(frac * n)))
    out = []
    for i in range(n):
        sx = x + i * (seg_w + gap)
        if i < filled:
            blink = ""
            if i == filled - 1:
                blink = '<animate attributeName="opacity" values="1;.35;1" dur="1.2s" repeatCount="indefinite"/>'
            out.append(f'<rect x="{sx}" y="{y}" width="{seg_w}" height="{seg_h}" fill="{color}">{blink}</rect>')
        else:
            out.append(f'<rect x="{sx}" y="{y}" width="{seg_w}" height="{seg_h}" fill="{TRACK}"/>')
    return "".join(out)


def defs(w):
    return f'''<defs>
  <linearGradient id="g" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{w}" y2="0">
    <stop offset="0" stop-color="{CYAN}"/><stop offset="0.5" stop-color="{VIOLET}"/><stop offset="1" stop-color="{PINK}"/>
  </linearGradient>
  <linearGradient id="edge" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{w}" y2="0">
    <stop offset="0" stop-color="{CYAN}" stop-opacity=".9"/><stop offset=".5" stop-color="{VIOLET}" stop-opacity=".9"/><stop offset="1" stop-color="{PINK}" stop-opacity=".9"/>
  </linearGradient>
  <filter id="glow" x="-20%" y="-50%" width="140%" height="200%">
    <feGaussianBlur stdDeviation="1.6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
</defs>'''


def svg_doc(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'shape-rendering="crispEdges">{defs(w)}{body}</svg>')


def cursor(x, y, w, h, color=PINK):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}">'
            f'<animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect>')
