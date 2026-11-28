# -*- coding: utf-8 -*-
# Draws a dense broadsheet-style newspaper front page summarising the
# verified world news of Friday 27 November 2026. All facts come from NEWS.md.
import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MX = 12
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

CREAM   = (247, 240, 223)
CREAM2  = (240, 230, 208)
PANEL   = (233, 222, 197)
NAVY    = (20, 33, 74)
NAVY_L  = (58, 78, 128)
RED     = (169, 29, 36)
RED_L   = (198, 74, 64)
BLACK   = (22, 22, 26)
GREY    = (92, 89, 82)
LINE    = (54, 54, 58)
GREEN   = (86, 118, 66)
SAND    = (226, 200, 150)
SKY     = (176, 200, 214)
GOLD    = (206, 168, 74)

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
_F = {}

def F(name, size):
    key = (name, int(size))
    if key not in _F:
        _F[key] = ImageFont.truetype(FONT_DIR + name, int(size))
    return _F[key]

SERIF_B = "DejaVuSerif-Bold.ttf"
SERIF   = "DejaVuSerif.ttf"
SANS    = "DejaVuSans.ttf"
SANS_B  = "DejaVuSans-Bold.ttf"
SANS_C  = "DejaVuSansCondensed.ttf"
SANS_CB = "DejaVuSansCondensed-Bold.ttf"

def r(v):
    return int(round(v))

def tw(d, t, f):
    return f.getlength(t)

def wrap(text, font, maxw):
    words = text.split()
    lines = []
    cur = ""
    for w in words:
        t = w if not cur else cur + " " + w
        if font.getlength(t) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            if font.getlength(w) > maxw:
                piece = ""
                for ch in w:
                    if font.getlength(piece + ch) <= maxw or not piece:
                        piece += ch
                    else:
                        lines.append(piece)
                        piece = ch
                cur = piece
            else:
                cur = w
    if cur:
        lines.append(cur)
    return lines or [""]

def wrap_tokens(tokens, maxw):
    # tokens: list of (word, font)
    lines = []
    cur = []
    curw = 0.0
    space = 0.0
    for w, f in tokens:
        if f.getlength(" ") > space:
            space = f.getlength(" ")
        ww = f.getlength(w)
        add = (space if cur else 0.0) + ww
        if not cur or curw + add <= maxw:
            cur.append((w, f))
            curw += add
        else:
            lines.append(cur)
            cur = [(w, f)]
            curw = ww
    if cur:
        lines.append(cur)
    return lines or [[("", F(SANS, 7))]]

def draw_lines(d, lines, x, y, lh, fill):
    cy = y
    for ln in lines:
        if isinstance(ln, str):
            d.text((r(x), r(cy)), ln, font=lh[1], fill=fill)
        else:
            cx = x
            for w, f in ln:
                d.text((r(cx), r(cy)), w, font=f, fill=fill)
                cx += f.getlength(w) + f.getlength(" ")
        cy += lh[0]
    return cy

def block(text, x, y, w, h, fontname, maxsize, minsize, lead, maxlines=None):
    """Pick the largest font size whose wrapped text fits inside (w,h)."""
    size = maxsize
    while size >= minsize:
        f = F(fontname, size)
        lines = wrap(text, f, w)
        lh = max(size + 1, int(round(size * lead)))
        if (maxlines is None or len(lines) <= maxlines) and len(lines) * lh <= h:
            return f, lines, lh
        size -= 0.5
    f = F(fontname, minsize)
    return f, wrap(text, f, w), int(round(minsize * lead))


def hrule(d, y, x0, x1, col, wdt=1):
    d.rectangle([r(x0), r(y), r(x1), r(y + wdt - 1)], fill=col)

def cols(x0, x1, n, gap):
    total = x1 - x0
    w = (total - gap * (n - 1)) / n
    return [(x0 + i * (w + gap), w) for i in range(n)]


def tint_box(d, x, y, w, h, fill, outline=LINE):
    d.rectangle([r(x), r(y), r(x + w - 1), r(y + h - 1)], fill=fill, outline=outline, width=1)

# ---------------------------------------------------------------- ICONS

def icon(d, kind, x, y, s, c1, c2):
    """Draw a tiny flat-colour motif inside an s x s box."""
    x, y, s = r(x), r(y), r(s)
    cx = x + s / 2.0
    cy = y + s / 2.0
    if kind == "cart":
        d.polygon([(x + 0.18*s, y + 0.30*s), (x + 0.82*s, y + 0.30*s),
                   (x + 0.72*s, y + 0.58*s), (x + 0.28*s, y + 0.58*s)], fill=c1)
        d.line([(x + 0.12*s, y + 0.14*s), (x + 0.26*s, y + 0.30*s)], fill=c2, width=max(2, s//14))
        d.ellipse([x + 0.28*s, y + 0.66*s, x + 0.40*s, y + 0.78*s], fill=c2)
        d.ellipse([x + 0.60*s, y + 0.66*s, x + 0.72*s, y + 0.78*s], fill=c2)
    elif kind == "eu":
        d.rectangle([x + 0.06*s, y + 0.06*s, x + 0.94*s, y + 0.94*s], fill=c1)
        for a in range(8):
            import math
            ang = a * math.pi / 4.0
            px = cx + 0.28*s * math.cos(ang)
            py = cy + 0.28*s * math.sin(ang)
            d.ellipse([px - 0.06*s, py - 0.06*s, px + 0.06*s, py + 0.06*s], fill=c2)
    elif kind == "coin":
        d.ellipse([x + 0.10*s, y + 0.10*s, x + 0.90*s, y + 0.90*s], fill=c1)
        d.rectangle([cx - 0.03*s, y + 0.28*s, cx + 0.03*s, y + 0.72*s], fill=c2)
        d.rectangle([cx - 0.16*s, y + 0.38*s, cx + 0.16*s, y + 0.46*s], fill=c2)
    elif kind == "missile":
        d.polygon([(cx, y + 0.08*s), (cx + 0.16*s, y + 0.34*s), (cx + 0.16*s, y + 0.78*s),
                   (cx - 0.16*s, y + 0.78*s), (cx - 0.16*s, y + 0.34*s)], fill=c1)
        d.polygon([(cx - 0.16*s, y + 0.66*s), (cx - 0.30*s, y + 0.86*s), (cx - 0.16*s, y + 0.86*s)], fill=c2)
        d.polygon([(cx + 0.16*s, y + 0.66*s), (cx + 0.30*s, y + 0.86*s), (cx + 0.16*s, y + 0.86*s)], fill=c2)
    elif kind == "drone":
        d.polygon([(cx, y + 0.30*s), (x + 0.86*s, y + 0.50*s), (cx, y + 0.60*s), (x + 0.14*s, y + 0.50*s)], fill=c1)
        d.line([(x + 0.10*s, y + 0.22*s), (x + 0.90*s, y + 0.22*s)], fill=c2, width=max(2, s//16))
        d.line([(x + 0.20*s, y + 0.70*s), (cx, y + 0.60*s), (x + 0.80*s, y + 0.70*s)], fill=c2, width=max(2, s//18))
    elif kind == "chess":
        d.ellipse([cx - 0.20*s, y + 0.14*s, cx + 0.20*s, y + 0.48*s], fill=c1)
        d.polygon([(cx - 0.24*s, y + 0.84*s), (cx + 0.24*s, y + 0.84*s),
                   (cx + 0.12*s, y + 0.48*s), (cx - 0.12*s, y + 0.48*s)], fill=c1)
        d.rectangle([cx - 0.26*s, y + 0.82*s, cx + 0.26*s, y + 0.90*s], fill=c2)
    elif kind == "sat":
        d.rectangle([cx - 0.14*s, cy - 0.16*s, cx + 0.14*s, cy + 0.16*s], fill=c1)
        d.rectangle([x + 0.06*s, cy - 0.12*s, x + 0.30*s, cy + 0.12*s], fill=c2)
        d.rectangle([x + 0.70*s, cy - 0.12*s, x + 0.94*s, cy + 0.12*s], fill=c2)
        d.line([(cx, cy - 0.16*s), (cx - 0.06*s, y + 0.06*s)], fill=c1, width=max(2, s//16))
    elif kind == "jet":
        d.polygon([(x + 0.12*s, cy), (x + 0.62*s, cy - 0.10*s), (x + 0.92*s, cy - 0.22*s),
                   (x + 0.62*s, cy + 0.10*s)], fill=c1)
        d.polygon([(x + 0.30*s, cy), (x + 0.52*s, cy - 0.34*s), (x + 0.62*s, cy - 0.34*s),
                   (x + 0.54*s, cy + 0.10*s)], fill=c2)
    elif kind == "ship":
        d.polygon([(x + 0.14*s, y + 0.44*s), (x + 0.86*s, y + 0.44*s),
                   (x + 0.72*s, y + 0.66*s), (x + 0.28*s, y + 0.66*s)], fill=c1)
        d.rectangle([x + 0.44*s, y + 0.26*s, x + 0.60*s, y + 0.44*s], fill=c1)
        d.ellipse([x + 0.20*s, y + 0.72*s, x + 0.66*s, y + 0.86*s], fill=c2)
    elif kind == "building":
        d.rectangle([x + 0.24*s, y + 0.14*s, x + 0.76*s, y + 0.86*s], fill=c1)
        for i in range(3):
            for j in range(3):
                d.rectangle([x + (0.32 + i*0.16)*s, y + (0.22 + j*0.16)*s,
                             x + (0.40 + i*0.16)*s, y + (0.30 + j*0.16)*s], fill=c2)
    elif kind == "flame":
        d.polygon([(cx, y + 0.10*s), (x + 0.72*s, y + 0.80*s), (cx, y + 0.62*s),
                   (x + 0.28*s, y + 0.80*s)], fill=c1)
        d.polygon([(cx, y + 0.34*s), (x + 0.58*s, y + 0.80*s), (x + 0.42*s, y + 0.80*s)], fill=c2)
    elif kind == "chart":
        d.line([(x + 0.14*s, y + 0.80*s), (x + 0.14*s, y + 0.16*s)], fill=c2, width=max(2, s//14))
        d.line([(x + 0.14*s, y + 0.80*s), (x + 0.88*s, y + 0.80*s)], fill=c2, width=max(2, s//14))
        d.line([(x + 0.22*s, y + 0.66*s), (x + 0.46*s, y + 0.48*s), (x + 0.62*s, y + 0.56*s),
                (x + 0.84*s, y + 0.26*s)], fill=c1, width=max(3, s//9))
    elif kind == "flag":
        d.rectangle([x + 0.30*s, y + 0.10*s, x + 0.38*s, y + 0.90*s], fill=c2)
        d.rectangle([x + 0.38*s, y + 0.14*s, x + 0.86*s, y + 0.48*s], fill=c1)
    elif kind == "gold":
        d.polygon([(x + 0.10*s, y + 0.74*s), (x + 0.38*s, y + 0.30*s), (x + 0.60*s, y + 0.58*s),
                   (x + 0.74*s, y + 0.40*s), (x + 0.90*s, y + 0.74*s)], fill=c1)
        d.ellipse([x + 0.40*s, y + 0.66*s, x + 0.62*s, y + 0.88*s], fill=c2)
    elif kind == "hack":
        d.rectangle([x + 0.14*s, y + 0.20*s, x + 0.86*s, y + 0.72*s], fill=c1)
        d.line([(x + 0.24*s, y + 0.34*s), (x + 0.76*s, y + 0.60*s)], fill=c2, width=max(2, s//16))
        d.line([(x + 0.76*s, y + 0.34*s), (x + 0.24*s, y + 0.60*s)], fill=c2, width=max(2, s//16))
    else:  # dot block
        d.rectangle([x + 0.2*s, y + 0.2*s, x + 0.8*s, y + 0.8*s], fill=c1)


# ---------------------------------------------------------------- EXTRA ICONS
def icon2(d, kind, x, y, s, c1, c2):
    if kind in ("cart","eu","coin","missile","drone","chess","sat","jet",
                "ship","building","flame","chart","flag","gold","hack"):
        icon(d, kind, x, y, s, c1, c2)
        return
    x, y, s = r(x), r(y), r(s)
    cx = x + s/2.0
    cy = y + s/2.0
    if kind == "drop":
        d.polygon([(cx, y+0.08*s),(x+0.78*s, y+0.62*s),(x+0.60*s, y+0.86*s),
                   (x+0.40*s, y+0.86*s),(x+0.22*s, y+0.62*s)], fill=c1)
        d.ellipse([x+0.36*s, y+0.50*s, x+0.56*s, y+0.70*s], fill=c2)
    elif kind == "med":
        d.rectangle([x+0.06*s, y+0.06*s, x+0.94*s, y+0.94*s], fill=(250,246,236))
        d.rectangle([cx-0.10*s, y+0.16*s, cx+0.10*s, y+0.84*s], fill=c1)
        d.rectangle([x+0.16*s, cy-0.10*s, x+0.84*s, cy+0.10*s], fill=c1)
    elif kind == "ball":
        d.ellipse([x+0.08*s, y+0.08*s, x+0.92*s, y+0.92*s], fill=(248,248,244), outline=c2, width=max(2,s//16))
        d.ellipse([cx-0.16*s, cy-0.16*s, cx+0.16*s, cy+0.16*s], fill=c1)
        for a in range(5):
            import math
            ang = a*2*math.pi/5.0 - 1.0
            px = cx + 0.30*s*math.cos(ang); py = cy + 0.30*s*math.sin(ang)
            d.ellipse([px-0.07*s, py-0.07*s, px+0.07*s, py+0.07*s], fill=c1)
    elif kind == "scales":
        d.rectangle([cx-0.03*s, y+0.16*s, cx+0.03*s, y+0.80*s], fill=c1)
        d.rectangle([x+0.14*s, y+0.82*s, x+0.86*s, y+0.90*s], fill=c1)
        d.line([(x+0.14*s, y+0.24*s),(x+0.86*s, y+0.24*s)], fill=c1, width=max(2,s//16))
        d.polygon([(x+0.14*s, y+0.24*s),(x+0.32*s, y+0.24*s),(x+0.23*s, y+0.42*s)], fill=c2)
        d.polygon([(x+0.68*s, y+0.24*s),(x+0.86*s, y+0.24*s),(x+0.77*s, y+0.42*s)], fill=c2)
    elif kind == "note":
        d.ellipse([x+0.16*s, y+0.62*s, x+0.44*s, y+0.84*s], fill=c1)
        d.ellipse([x+0.54*s, y+0.54*s, x+0.82*s, y+0.76*s], fill=c1)
        d.rectangle([x+0.40*s, y+0.16*s, x+0.46*s, y+0.74*s], fill=c1)
        d.rectangle([x+0.78*s, y+0.10*s, x+0.84*s, y+0.66*s], fill=c1)
        d.polygon([(x+0.40*s, y+0.16*s),(x+0.84*s, y+0.10*s),(x+0.84*s, y+0.22*s),(x+0.40*s, y+0.28*s)], fill=c2)
    else:
        icon(d, "dot", x, y, s, c1, c2)

# ---------------------------------------------------------------- SCENES
def draw_scene(d, kind, x, y, w, h):
    x, y, w, h = r(x), r(y), r(w), r(h)
    d.rectangle([x, y, x+w-1, y+h-1], fill=(238,232,218), outline=LINE, width=1)
    def rr(a, b, c, e, fill, **k):
        d.rectangle([x+a*w, y+b*h, x+c*w, y+e*h], fill=fill, **k)
    def poly(pts, fill):
        d.polygon([(x+px*w, y+py*h) for px, py in pts], fill=fill)
    if kind == "ukraine":
        rr(0,0,1,1,(196,210,226))
        poly([(0,1),(1,1),(1,0.80),(0,0.80)], (120,140,110))
        rr(0.06,0.18,0.30,0.20,(140,60,58))     # flag pole top
        d.rectangle([x+0.065*w, y+0.10*h, x+0.085*w, y+0.80*h], fill=(70,70,74))
        rr(0.085,0.14,0.26,0.30,(58,110,190))   # ukraine blue
        rr(0.085,0.30,0.26,0.42,(228,200,70))   # ukraine yellow
        for fx, col in ((0.46,(30,42,80)),(0.66,(40,40,46))):
            d.ellipse([x+(fx)*w, y+0.30*h, x+(fx+0.09)*w, y+0.46*h], fill=(206,176,140))
            d.polygon([(x+(fx-0.02)*w, y+0.88*h),(x+(fx+0.11)*w, y+0.88*h),
                       (x+(fx+0.09)*w, y+0.46*h),(x+(fx)*w, y+0.46*h)], fill=col)
        d.line([(x+0.52*w, y+0.56*h),(x+0.63*w, y+0.56*h)], fill=(206,176,140), width=r(0.02*h))
        d.rectangle([x+0.74*w, y+0.42*h, x+0.90*w, y+0.74*h], fill=(250,248,240), outline=(160,40,40), width=2)
        d.line([(x+0.76*w, y+0.70*h),(x+0.88*w, y+0.46*h)], fill=(170,30,30), width=r(0.035*h))
        d.line([(x+0.76*w, y+0.46*h),(x+0.88*w, y+0.70*h)], fill=(170,30,30), width=r(0.035*h))
    elif kind == "tanker":
        rr(0,0.74,1,1,(74,72,78))
        rr(0,0.80,1,1,(58,56,62))
        for i in range(6):
            rr(0.04+i*0.16, 0.86, 0.11+i*0.16, 0.90, (230,200,80))
        rr(0,0,1,0.74,(120,132,150))
        rr(0.10,0.30,0.52,0.66,(196,200,205))    # tipped tank body
        rr(0.14,0.36,0.48,0.60,(170,176,184))
        for cx2 in (0.14,0.30,0.46):
            d.ellipse([x+cx2*w, y+0.66*h, x+(cx2+0.10)*w, y+0.78*h], fill=(40,40,44))
        poly([(0.62,0.62),(0.80,0.28),(0.92,0.62)], (222,90,30))
        poly([(0.66,0.62),(0.80,0.38),(0.74,0.62)], (250,200,60))
        for i,(px,py,pr) in enumerate([(0.66,0.16,0.15),(0.80,0.10,0.13),(0.70,0.26,0.11),(0.84,0.22,0.10)]):
            d.ellipse([x+px*w, y+py*h, x+(px+pr)*w, y+(py+pr*1.1)*h], fill=(96,96,100))
    elif kind == "volcano":
        rr(0,0,1,1,(168,196,220))
        poly([(0,1),(1,1),(1,0.86),(0,0.86)], (94,124,70))
        poly([(-0.02,0.90),(0.30,0.34),(0.44,0.40),(0.56,0.36),(0.86,0.90)], (78,64,58))
        poly([(0.30,0.34),(0.40,0.44),(0.50,0.40)], (120,90,70))
        poly([(0.30,0.34),(0.44,0.40),(0.56,0.36),(0.60,0.30),(0.30,0.28)], (232,110,40))
        for (px,py,pr) in [(0.30,0.06,0.20),(0.46,0.02,0.24),(0.62,0.08,0.18),(0.40,0.16,0.20),(0.56,0.20,0.16),(0.24,0.18,0.14)]:
            d.ellipse([x+px*w, y+py*h, x+(px+pr)*w, y+(py+pr*1.2)*h], fill=(120,120,126))
        d.ellipse([x+0.40*w, y+0.02*h, x+0.58*w, y+0.16*h], fill=(158,158,164))
    elif kind == "shopping":
        rr(0,0,1,1,(236,228,210))
        poly([(0.10,0.34),(0.86,0.34),(0.74,0.74),(0.22,0.74)], (170,178,190))
        d.line([(x+0.06*w,y+0.20*h),(x+0.14*w,y+0.34*h)], fill=(70,74,84), width=r(0.05*h))
        d.ellipse([x+0.24*w,y+0.78*h,x+0.34*w,y+0.90*h], fill=(60,60,66))
        d.ellipse([x+0.62*w,y+0.78*h,x+0.72*w,y+0.90*h], fill=(60,60,66))
        rr(0.34,0.14,0.56,0.34,(190,60,56)); rr(0.36,0.16,0.40,0.20,(240,200,80))
        rr(0.56,0.18,0.72,0.34,(60,110,170))
    elif kind == "eu":
        rr(0,0,1,1,(40,70,150))
        import math
        for a in range(12):
            ang=a*2*math.pi/12.0-math.pi/2
            px=0.5+0.26*math.cos(ang); py=0.5+0.26*math.sin(ang)*1.6
            d.ellipse([x+(px-0.04)*w,y+(py-0.05)*h,x+(px+0.04)*w,y+(py+0.05)*h], fill=(240,200,60))
        d.line([(x+0.34*w,y+0.30*h),(x+0.50*w,y+0.62*h),(x+0.62*w,y+0.40*h)], fill=(250,250,250), width=r(0.04*h))
    elif kind == "argentina":
        rr(0,0,1,1,(222,214,196))
        rr(0.04,0.20,0.96,0.92,(190,186,176))
        for i in range(5):
            rr(0.10+i*0.17, 0.26, 0.16+i*0.17, 0.90, (150,146,138))
        poly([(0.02,0.22),(0.5,0.06),(0.98,0.22)], (120,116,108))
        d.ellipse([x+0.34*w, y+0.34*h, x+0.66*w, y+0.74*h], fill=(206,168,74), outline=(120,90,20), width=2)
        d.line([(x+0.32*w,y+0.76*h),(x+0.68*w,y+0.32*h)], fill=(180,30,30), width=r(0.05*h))
    elif kind == "kim":
        rr(0,0,1,1,(60,84,140))
        poly([(0.62,0.92),(0.74,0.20),(0.86,0.20),(0.80,0.92)], (70,74,82))
        poly([(0.74,0.20),(0.80,0.06),(0.86,0.20)], (200,60,50))
        poly([(0.62,0.92),(0.55,0.74),(0.66,0.74)], (240,180,60))
        poly([(0.80,0.92),(0.75,0.74),(0.86,0.74)], (240,180,60))
        d.rectangle([x+0.06*w,y+0.30*h,x+0.42*w,y+0.66*h], fill=(200,40,50))
        import math
        cxa, cya = x+0.24*w, y+0.48*h
        for a in range(3):
            ang=a*2*math.pi/3.0
            px=cxa+0.11*w*math.cos(ang); py=cya+0.16*h*math.sin(ang)
            d.ellipse([px-0.07*w,py-0.09*h,px+0.07*w,py+0.09*h], fill=(250,240,220))
    elif kind == "kuwait":
        rr(0,0,1,1,(210,214,206))
        rr(0,0,1,0.86,(160,168,170))
        poly([(0.18,0.40),(0.82,0.40),(0.50,0.56)], (150,156,166))
        poly([(0.50,0.34),(0.70,0.42),(0.50,0.50),(0.30,0.42)], (110,116,128))
        d.line([(x+0.30*w,y+0.20*h),(x+0.70*w,y+0.20*h)], fill=(90,96,110), width=r(0.03*h))
        rr(0.06,0.60,0.30,0.92,(120,150,90)); rr(0.06,0.76,0.30,0.92,(140,60,60))
        d.line([(x+0.40*w,y+0.62*h),(x+0.52*w,y+0.86*h)], fill=(180,30,30), width=r(0.05*h))
        d.line([(x+0.52*w,y+0.62*h),(x+0.40*w,y+0.86*h)], fill=(180,30,30), width=r(0.05*h))
    elif kind == "chess":
        rr(0,0,1,1,(232,224,206))
        rr(0.10,0.10,0.90,0.90,(60,66,90))
        for i in range(3):
            for jj in range(3):
                if (i+jj)%2==0:
                    rr(0.10+i*0.2667,0.10+jj*0.2667,0.10+(i+1)*0.2667,0.10+(jj+1)*0.2667,(214,206,190))
        d.ellipse([x+0.34*w,y+0.20*h,x+0.66*w,y+0.44*h], fill=(248,246,240))
        d.polygon([(x+0.34*w,y+0.76*h),(x+0.66*w,y+0.76*h),(x+0.58*w,y+0.44*h),(x+0.42*w,y+0.44*h)], fill=(248,246,240))
        d.rectangle([x+0.32*w,y+0.76*h,x+0.68*w,y+0.84*h], fill=(230,226,216))
        d.rectangle([x+0.72*w,y+0.30*h,x+0.80*w,y+0.56*h], fill=(30,30,34))
        d.rectangle([x+0.70*w,y+0.42*h,x+0.82*w,y+0.46*h], fill=(30,30,34))
    elif kind == "spacex":
        rr(0,0,1,1,(28,34,58))
        for (px,py) in [(0.16,0.22),(0.30,0.44),(0.50,0.28),(0.66,0.52),(0.80,0.30),(0.86,0.62),(0.24,0.70),(0.44,0.74),(0.62,0.20)]:
            d.ellipse([x+(px-0.025)*w,y+(py-0.04)*h,x+(px+0.025)*w,y+(py+0.04)*h], fill=(200,210,230))
        d.ellipse([x+0.10*w,y+0.14*h,x+0.90*w,y+0.86*h], outline=(70,90,140), width=2)
        d.rectangle([x+0.72*w,y+0.34*h,x+0.84*w,y+0.44*h], fill=(230,230,230))
        d.rectangle([x+0.66*w,y+0.37*h,x+0.72*w,y+0.41*h], fill=(90,130,210))
        d.rectangle([x+0.84*w,y+0.37*h,x+0.90*w,y+0.41*h], fill=(90,130,210))
    elif kind == "f16":
        rr(0,0,1,1,(184,204,222))
        for i in range(3):
            d.ellipse([x+0.06*w, y+(0.10+i*0.34)*h, x+0.40*w, y+(0.26+i*0.34)*h], fill=(206,220,232))
        poly([(0.20,0.60),(0.86,0.44),(0.20,0.40)], (96,104,120))
        poly([(0.44,0.50),(0.66,0.20),(0.62,0.50)], (120,128,144))
        poly([(0.30,0.54),(0.46,0.74),(0.44,0.54)], (120,128,144))
        poly([(0.20,0.52),(0.12,0.44),(0.22,0.44)], (70,76,90))
        d.ellipse([x+0.30*w,y+0.56*h,x+0.36*w,y+0.62*h], fill=(60,66,80))
        d.rectangle([x+0.74*w,y+0.60*h,x+0.94*w,y+0.86*h], fill=(60,120,70))
        d.text((x+0.78*w, y+0.62*h), "$", font=F(SANS_B, max(8, r(0.22*h))), fill=(250,240,190))
    elif kind == "ibiza":
        rr(0,0,1,0.62,(176,198,216))
        rr(0,0.62,1,1,(60,90,140))
        poly([(0.14,0.66),(0.86,0.60),(0.72,0.78),(0.28,0.80)], (150,60,50))
        d.rectangle([x+0.44*w,y+0.40*h,x+0.58*w,y+0.60*h], fill=(210,210,206))
        poly([(0.30,0.66),(0.70,0.62),(0.62,0.68),(0.38,0.70)], (40,40,44))
        for (px,pr) in [(0.30,0.10),(0.50,0.12),(0.70,0.09)]:
            d.ellipse([x+px*w, y+0.82*h, x+(px+pr)*w, y+0.94*h], fill=(30,28,34))
    elif kind == "gaza":
        rr(0,0,1,1,(206,198,184))
        for (px,pw,ph) in [(0.10,0.16,0.42),(0.30,0.14,0.56),(0.48,0.18,0.34),(0.70,0.16,0.50)]:
            rr(px, 0.90-ph, px+pw, 0.90, (168,158,146))
            for k in range(3):
                rr(px+0.02, 0.90-ph+0.05+k*0.13, px+0.06, 0.90-ph+0.11+k*0.13, (110,104,96))
        rr(0,0.90,1,1,(130,120,110))
        poly([(0.56,0.10),(0.66,0.30),(0.84,0.28),(0.70,0.42),(0.80,0.62),(0.62,0.50),(0.50,0.62),(0.54,0.42),(0.40,0.30),(0.56,0.28)], (240,150,40))
        poly([(0.60,0.20),(0.70,0.34),(0.60,0.44),(0.52,0.34)], (250,220,120))

# ---------------------------------------------------------------- WORLD MAP
def draw_map(d, x, y, w, h):
    x, y, w, h = r(x), r(y), r(w), r(h)
    d.rectangle([x, y, x+w-1, y+h-1], fill=(206,224,236), outline=LINE, width=1)
    land = (150,168,116)
    conts = [
        [(0.05,0.20),(0.28,0.14),(0.34,0.30),(0.28,0.44),(0.15,0.42),(0.07,0.32)],
        [(0.25,0.50),(0.35,0.48),(0.37,0.66),(0.31,0.88),(0.25,0.72),(0.23,0.58)],
        [(0.44,0.20),(0.55,0.18),(0.57,0.32),(0.49,0.36),(0.43,0.30)],
        [(0.44,0.40),(0.61,0.40),(0.63,0.56),(0.53,0.78),(0.46,0.60),(0.42,0.48)],
        [(0.57,0.16),(0.92,0.10),(0.96,0.30),(0.86,0.46),(0.72,0.52),(0.64,0.36),(0.57,0.30)],
        [(0.77,0.64),(0.92,0.62),(0.95,0.80),(0.80,0.84),(0.75,0.74)],
        [(0.62,0.66),(0.70,0.66),(0.70,0.78),(0.63,0.80)],
    ]
    for c in conts:
        d.polygon([(x+px*w, y+py*h) for px, py in c], fill=land, outline=(96,116,70))
    dots = [(0.20,0.34),(0.31,0.72),(0.49,0.29),(0.575,0.30),(0.60,0.44),
            (0.53,0.60),(0.68,0.43),(0.80,0.36),(0.78,0.52),(0.86,0.72)]
    rf = F(SANS_B, max(6, r(h*0.10)))
    for i,(px,py) in enumerate(dots, start=1):
        cx, cy = x+px*w, y+py*h
        rad = max(3.0, h*0.035)
        d.ellipse([cx-rad-1, cy-rad-1, cx+rad+1, cy+rad+1], fill=(250,248,240))
        d.ellipse([cx-rad, cy-rad, cx+rad, cy+rad], fill=RED)
        t = str(i)
        twd = rf.getlength(t)
        d.text((cx-twd/2.0, cy-rf.size*0.56), t, font=rf, fill=(250,248,240))
    d.text((x+0.02*w, y+0.02*h), "SCHEMATIC — NOT TO SCALE", font=F(SANS, max(5, r(h*0.075))), fill=(70,80,90))


# ---------------------------------------------------------------- DATA
LEADS = [
    ("ukraine", "TRUMP AND NATO CHIEF URGE RUSSIA", "NOT TO EXPAND WAR",
     "After a Mar-a-Lago meeting, Trump and NATO's Mark Rutte jointly call on Russia not to widen the Ukraine war; the Kremlin answers by accusing Kyiv of seeking to widen it."),
    ("tanker", "CAIRO TANKER FIRE: DRIVER", "ARRESTED, 31 KILLED",
     "Egyptian prosecutors arrest the driver blamed for the fuel tanker that overturned and burst into flames on Cairo's Ring Road, killing at least 31 people and injuring 21."),
    ("volcano", "MOUNT MAYON ERUPTS IN", "THE PHILIPPINES",
     "The Mayon volcano erupts on Friday, sending a massive ash cloud 3,000 metres into the sky and raising fears of a larger eruption."),
]

MEDIUM = [
    ("cart", "BLACK FRIDAY: AI TOOLS STEER THE CARTS",
     "Shoppers mix basics with gifts as AI tools spread; US online spend hit $82.5bn from 1-22 Nov, up 9.1%."),
    ("eu", "EU SUMMIT ENDS IN DISARRAY",
     "Leaders fail to agree the $1.7 trillion budget and Ukraine aid, clinging to red lines as the summit breaks up."),
    ("coin", "ARGENTINA BARS BANK FROM PRINTING MONEY",
     "The Senate votes to bar the central bank from funding the government and suspends the 2027 primaries."),
    ("missile", "KIM VOWS WIDER NUCLEAR DEPLOYMENT",
     "Kim Jong Un calls for more warheads and wider deployment after Trump's outreach; Pyongyang expels Switzerland's top diplomat."),
    ("drone", "TWO ITALIANS KILLED IN KUWAIT DRONE STRIKE",
     "Two Italians are killed in a drone strike in Kuwait; Iran denies responsibility for the attack."),
    ("chess", "GUKESH AND SINDAROV DRAW MARATHON GAME 3",
     "The World Chess Championship Game 3 in Geneva ends in a long draw; the match stands level at 1.5-1.5."),
    ("sat", "US CLEARS SPACEX FOR 1 MILLION SATELLITES",
     "The FCC clears SpaceX to launch up to one million satellites for orbital data centres."),
    ("f16", "US APPROVES $622M F-16 SALE TO UKRAINE",
     "The US State Department approves a potential $622 million sale of F-16 equipment to Ukraine."),
    ("ibiza", "DIESEL TANKER CAPSIZES OFF IBIZA, ONE DEAD",
     "A diesel tanker carrying up to 7,000 tonnes capsizes near Ibiza, killing one; Spain races to stop the oil spill."),
    ("gaza", "ISRAELI STRIKES KILL SEVEN IN GAZA",
     "Israeli strikes and gunfire kill seven Palestinians in Gaza, including the deputy education minister."),
]

ALSO = [
    ("storm", "Thanksgiving storm delays 6,000+ US flights; the Macy's parade moves to Saturday."),
    ("flag", "China hits back at Trump's new tariffs and vows retaliation."),
    ("chart", "Global stocks rise as US markets reopen for a shortened Black Friday session."),
    ("building", "Hong Kong marks one year since its deadliest high-rise fire in decades."),
    ("flame", "Bangkok oil refinery blast injures nine, three critically."),
    ("scales", "Israeli rights group says Shin Bet tortures Palestinians into confessions."),
    ("ball", "Serbia sets 27 December as the date for an early presidential election."),
    ("border", "Iraq closes two Kurdistan border crossings with Syria and Iran."),
    ("book", "French students prepare nationwide protests over education reforms."),
    ("train", "London Tube drivers begin eight days of winter strikes."),
    ("drop", "Nearly 100 Labour MPs, including ministerial aides, oppose the Rosebank oil field."),
    ("med", "NHS boss warns of a 'horrible spike' in flu as hospital admissions surge."),
    ("burn", "Australia braces for a severe bushfire season as summer approaches."),
    ("note", "Duran Duran guitarist Andy Taylor dies at 65."),
    ("football", "Lille hand Bayern Munich their first defeat of the season, 2-1."),
    ("scales", "India Supreme Court: a judicial member must sit to confirm a PMLA attachment."),
    ("flag", "Pakistan military says it killed 74 'terrorists' in raids."),
    ("book", "Myanmar refuses to comply with parts of the ICJ genocide ruling."),
    ("scales", "Kenyan cult leader serving 200 years convicted of new terror charges."),
    ("gold", "China finds a 'supergiant' gold haul worth almost $300 billion."),
    ("hack", "News agency AFP reports a cyberattack and shuts its content platform."),
    ("drop", "Fourteen dead and twelve missing after flooding at an illegal gold mine in Indonesia."),
    ("missile", "Houthis claim strikes on the Saudi port of Jizan."),
]

UTC = [
    ("00:11", "Argentina bars central bank from funding the government"),
    ("00:15", "Trump and NATO chief discuss Ukraine, Iran and defence spending"),
    ("00:19", "Thanksgiving storm forecast: coast-to-coast storms for the holiday weekend"),
    ("00:30", "Iraq closes two Kurdistan border crossings"),
    ("01:41", "Kim Jong Un vows wider nuclear deployment"),
    ("01:53", "Egypt arrests driver over the Cairo tanker fire"),
    ("02:10", "Mount Mayon erupts, ash 3,000 m high"),
    ("02:59", "FCC clears SpaceX for up to 1 million satellites"),
]

NUMBERS = [
    ("31", "killed in the Cairo tanker fire"),
    ("3,000 m", "high Mayon ash cloud"),
    ("1,000,000", "SpaceX satellites approved"),
    ("$82.5B", "US online spending, 1-22 Nov"),
    ("6,000+", "US flights delayed by the storm"),
    ("$622M", "F-16 equipment sale to Ukraine"),
    ("~$300B", "'supergiant' gold haul in China"),
    ("74", "'terrorists' killed in Pakistan raids"),
]

REGIONS = [
    (1, "NORTH AMERICA", "Washington, New York, Florida"),
    (2, "SOUTH AMERICA", "Buenos Aires"),
    (3, "WESTERN EUROPE", "London, Paris, Brussels, Ibiza, Geneva"),
    (4, "EASTERN EUROPE", "Kyiv, Moscow, Belgrade"),
    (5, "MIDDLE EAST", "Gaza, Kuwait, Jizan, Baghdad"),
    (6, "AFRICA", "Cairo, Nairobi"),
    (7, "SOUTH ASIA", "New Delhi, Islamabad"),
    (8, "EAST ASIA", "Beijing, Pyongyang, Hong Kong"),
    (9, "SOUTHEAST ASIA", "Mayon, Bangkok, Indonesia"),
    (10, "OCEANIA", "Sydney, Australia"),
]

# ---------------------------------------------------------------- LAYOUT HELPERS
def section_bar(d, x, y, w, txt, sub=None):
    h = 17
    d.rectangle([r(x), r(y), r(x+w-1), r(y+h-1)], fill=NAVY)
    d.text((r(x+5), r(y+2)), txt, font=F(SANS_CB, 12), fill=CREAM)
    if sub:
        sw = F(SANS_C, 8).getlength(sub)
        d.text((r(x+w-5-sw), r(y+5)), sub, font=F(SANS_C, 8), fill=(206,212,228))
    return y + h

def fit(d, text, x, y, w, h, fname, hi, lo, lead, maxlines=99, col=BLACK):
    f, lines, lh = block(text, 0, 0, w, h, fname, hi, lo, lead, maxlines)
    cy = y
    for ln in lines:
        if isinstance(ln, str):
            d.text((r(x), r(cy)), ln, font=f, fill=col)
            cy += lh
        else:
            cx = x
            for wd, ff in ln:
                d.text((r(cx), r(cy)), wd, font=ff, fill=col)
                cx += ff.getlength(wd) + ff.getlength(" ")
            cy += lh
    return cy


# ---------------------------------------------------------------- PAGE
def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    P = W - 2*MX

    # ---------- MASTHEAD (y 6..86)
    y = 6
    d.rectangle([r(MX+2), r(y+2), r(W-MX-1), r(y+80)], fill=NAVY)
    d.rectangle([MX, y, W-MX-1, y+76], fill=NAVY)
    d.rectangle([MX, y+76, W-MX-1, y+79], fill=RED)
    f = F(SERIF_B, 46)
    t = "THE WORLD IN ONE DAY"
    while f.getlength(t) > P - 40 and f.size > 20:
        f = F(SERIF_B, f.size - 1)
    twd = f.getlength(t)
    d.text(((W - twd)/2.0, y + 8), t, font=f, fill=CREAM)
    sub = "ONE DAY OF WORLD NEWS, ONE PICTURE \u2014 FRIDAY 27 NOVEMBER 2026"
    fs = F(SANS, 13)
    while fs.getlength(sub) > P - 30 and fs.size > 7:
        fs = F(SANS, fs.size - 1)
    d.text(((W - fs.getlength(sub))/2.0, y + 56), sub, font=fs, fill=(228,214,180))
    y = 86
    hrule(d, y, MX, W-MX, NAVY, 2)
    y += 3

    # ---------- UTC TIMELINE (8 items, 2 columns x 4 rows for legibility)
    yb = section_bar(d, MX, y, P, "THE DAY IN UTC", "all times UTC, 27 Nov 2026")
    y += 20
    rh = 16
    tcolw = (P - 8) / 2.0
    for i, (tm, tx) in enumerate(UTC):
        cx0 = MX + (i % 2) * (tcolw + 8)
        cy0 = y + (i // 2) * rh
        d.rectangle([r(cx0), r(cy0 + 1), r(cx0 + 31), r(cy0 + 12)], fill=RED)
        d.text((r(cx0 + 3), r(cy0 + 2)), tm, font=F(SANS_CB, 8), fill=CREAM)
        fb = F(SANS_C, 9)
        while fb.getlength(tx) > tcolw - 40 and fb.size > 7:
            fb = F(SANS_C, fb.size - 1)
        d.text((r(cx0 + 37), r(cy0 + 1)), tx, font=fb, fill=BLACK)
    y += 4 * rh + 3

    # ---------- NUMBERS STRIP
    yb = section_bar(d, MX, y, P, "THE DAY IN NUMBERS", "figures reported on 27 Nov 2026")
    y += 20
    nh = 42
    ncol = 4
    nw = (P - 3 * 4) / ncol
    for i, (num, lab) in enumerate(NUMBERS):
        cx0 = MX + (i % ncol) * (nw + 4)
        cy0 = y + (i // ncol) * nh
        tint_box(d, cx0, cy0, nw, nh - 3, CREAM2)
        d.rectangle([r(cx0), r(cy0), r(cx0+2), r(cy0+nh-4)], fill=RED)
        fn = F(SERIF_B, 15)
        while fn.getlength(num) > nw - 10 and fn.size > 8:
            fn = F(SERIF_B, fn.size - 1)
        d.text((r(cx0 + 6), r(cy0 + 2)), num, font=fn, fill=NAVY)
        lab_f, lab_lines, lab_lh = block(lab, 0, 0, nw - 10, nh - 20, SANS_C, 8, 6, 1.05, 2)
        cy = cy0 + 18
        for ln in lab_lines:
            d.text((r(cx0 + 6), r(cy)), ln, font=lab_f, fill=BLACK)
            cy += lab_lh
    y += 2 * nh + 3

    # ---------- LEADS (3 large tiles)
    yb = section_bar(d, MX, y, P, "LEAD STORIES", "the three biggest stories of the day")
    y += 20
    lead_h = 198
    gap = 8
    lw = (P - 2 * gap) / 3.0
    for i, (kind, h1, h2, body) in enumerate(LEADS):
        lx = MX + i * (lw + gap)
        tint_box(d, lx, y, lw, lead_h, (250,246,236))
        draw_scene(d, kind, lx + 2, y + 2, lw - 4, 66)
        ty = y + 72
        d.text((r(lx + 4), r(ty)), str(i+1), font=F(SERIF_B, 20), fill=RED)
        hx = lx + 20
        hw = lw - 24
        fh, hlines, hlh = block(h1 + " " + h2, 0, 0, hw, 44, SERIF_B, 13, 8, 1.02, 3)
        cy = ty - 4
        for ln in hlines[:3]:
            d.text((r(hx), r(cy)), ln, font=fh, fill=BLACK)
            cy += hlh
        hrule(d, cy + 1, hx, lx + lw - 4, NAVY, 1)
        fb2, blines, blh = block(body, 0, 0, lw - 8, y + lead_h - (cy + 4) - 2, SANS, 8.5, 6.5, 1.06, 8)
        cy2 = cy + 4
        for ln in blines:
            d.text((r(lx + 4), r(cy2)), ln, font=fb2, fill=(40,40,44))
            cy2 += blh
    y += lead_h + 6

    # ---------- MEDIUM TILES (2 rows x 5)
    yb = section_bar(d, MX, y, P, "MORE TOP STORIES", "ten further stories from 27 November")
    y += 20
    mgap = 5
    mw = (P - 4 * mgap) / 5.0
    mh = 104
    for i, (ic, head, body) in enumerate(MEDIUM):
        mx0 = MX + (i % 5) * (mw + mgap)
        my0 = y + (i // 5) * (mh + 5)
        tint_box(d, mx0, my0, mw, mh, (250,247,238))
        icon2(d, ic, mx0 + 3, my0 + 3, 15, NAVY, RED)
        num = i + 4
        d.text((r(mx0 + mw - 14), r(my0 + 3)), str(num), font=F(SERIF_B, 11), fill=GREY)
        fh, hl, hlh = block(head, 0, 0, mw - 6, 40, SERIF_B, 9.5, 6.5, 1.00, 4)
        cy = my0 + 19
        for ln in hl:
            d.text((r(mx0 + 3), r(cy)), ln, font=fh, fill=BLACK)
            cy += hlh
        hrule(d, cy + 0.5, mx0 + 3, mx0 + mw - 3, RED, 1)
        fb3, bl, blh = block(body, 0, 0, mw - 6, my0 + mh - (cy + 3) - 2, SANS_C, 7.0, 5.5, 1.02, 6)
        cy2 = cy + 3
        for ln in bl:
            d.text((r(mx0 + 3), r(cy2)), ln, font=fb3, fill=(40,40,44))
            cy2 += blh
    y += 2 * mh + 5 + 6

    # ---------- ALSO ON 27 NOVEMBER (full width, four columns)
    yb = section_bar(d, MX, y, P, "ALSO ON 27 NOVEMBER", "23 further one-line stories from the same day")
    y += 20
    ncol_a = 4
    colw2 = (P - 3 * 6) / float(ncol_a)
    per = (len(ALSO) + ncol_a - 1) // ncol_a
    lh2 = 11.0
    for i, (ic, txt) in enumerate(ALSO):
        c = i // per
        rr = i % per
        cx0 = MX + c * (colw2 + 6)
        cy0 = y + rr * lh2
        d.rectangle([r(cx0), r(cy0 + 1), r(cx0 + 7), r(cy0 + 8)], fill=(NAVY if i % 2 == 0 else RED))
        fb4, bl4, blh4 = block(txt, 0, 0, colw2 - 14, 20, SANS_C, 7.5, 5.0, 1.0, 2)
        ccy = cy0
        for ln in bl4[:2]:
            d.text((r(cx0 + 10), r(ccy)), ln, font=fb4, fill=BLACK)
            ccy += blh4
    y += per * lh2 + 3
    d.text((r(MX), r(y)), "Stories named on this page: 36 stories verified for Friday 27 November 2026.", font=F(SANS_CB, 8), fill=NAVY)
    y += 14

    # ---------- WHERE IT HAPPENED (full-width panel: map left, regions right)
    yb = section_bar(d, MX, y, P, "WHERE IT HAPPENED", "ten regions and the places reported from each")
    y += 20
    panel_h = H - 34 - y
    d.rectangle([r(MX), r(y), r(W - MX), r(y + panel_h - 1)], fill=(244,238,224), outline=LINE, width=1)
    map_w = int(P * 0.40)
    draw_map(d, MX + 5, y + 5, map_w, panel_h - 10)
    rx = MX + map_w + 12
    rw = W - MX - 5 - rx
    rcw = (rw - 6) / 2.0
    for i, (idx, name, places) in enumerate(REGIONS):
        c = i // 5
        rr2 = i % 5
        cx0 = rx + c * (rcw + 6)
        cy0 = y + 6 + rr2 * ((panel_h - 12) / 5.0)
        d.ellipse([r(cx0), r(cy0 + 1), r(cx0 + 8), r(cy0 + 9)], fill=RED)
        nf = F(SANS_B, 6)
        d.text((r(cx0 + 4 - nf.getlength(str(idx)) / 2), r(cy0 + 2)), str(idx), font=nf, fill=CREAM)
        nm = F(SANS_CB, 8.5)
        d.text((r(cx0 + 12), r(cy0)), name, font=nm, fill=NAVY)
        pw2 = rcw - 14
        pl, pll, plh = block(places, 0, 0, pw2, 16, SANS_C, 7, 5, 1.0, 2)
        pyy = cy0 + 10
        for ln in pll[:2]:
            d.text((r(cx0 + 12), r(pyy)), ln, font=pl, fill=(60, 60, 64))
            pyy += plh

    # ---------- FOOTER
    fy = H - 30
    d.rectangle([MX, fy, W-MX-1, H-6], fill=NAVY)
    d.rectangle([MX, fy, W-MX-1, fy+2], fill=RED)
    d.text((r(MX+6), r(fy+5)), "DATE CHECK \u2014 Friday 27 November 2026", font=F(SERIF_B, 11), fill=CREAM)
    right = "Sources: AP, Reuters, AFP, BBC, WSJ, UN"
    fr = F(SANS, 8)
    fr2 = "Original drawings"
    w2 = fr.getlength(right)
    w3 = fr.getlength(fr2)
    d.text((r(W-MX-6-w2), r(fy+4)), right, font=fr, fill=(214,220,236))
    d.text((r(W-MX-6-w2), r(fy+14)), fr2, font=fr, fill=(200,180,140))

    img.save(OUT, "PNG", optimize=True)
    sz = os.path.getsize(OUT)
    print("saved", OUT, sz, "bytes", img.size)

if __name__ == "__main__":
    main()
