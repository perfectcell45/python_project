"""
Two red roses (exactly 40 petals each) in a clear glass vase with water.
Everything is drawn with Python's built-in turtle module - no images, no
extra libraries to install.

Each rose = 12 outer + 12 middle + 10 inner + 6 centre petals.
Every petal is a real curved shape (a centre-line that bends, with a width
profile that is narrow at the base, widest near the tip and rounded at the
end), shaded in several bands from dark red to light red, with a cast shadow
on the petals below it.

Run it, wait while the picture is drawn live, then close the window.
"""
import math
import random
import turtle

# =====================================================================
#  SETTINGS  -  change these numbers to customise the picture
# =====================================================================
WINDOW_W, WINDOW_H = 800, 480       # drawing window size in pixels
SPEED = 0                           # pen speed while drawing (1 slow ... 10 fast)
ANIMATE = True                      # False = no animation, shows the finished picture

# ---- lighting -------------------------------------------------------
LIGHT_ANGLE = 135                   # direction the light comes FROM, in degrees
                                    # (0 = right, 90 = above, 135 = upper left, 180 = left)
LIGHT_STRENGTH = 0.85               # 0 = flat light ... 1 = strong light/shadow contrast
SHADOW_STRENGTH = 0.85              # darkness of shadows between the petals (0 - 1)

# ---- petals ---------------------------------------------------------
PETAL_SCALE = 1.0                   # makes ALL petals bigger / smaller (1.0 = normal)

# ---- vase -----------------------------------------------------------
VASE_TOP_Y = 20                     # y of the vase opening
VASE_BOTTOM_Y = -250                # y of the vase bottom
VASE_HALF_W_TOP = 80                # half width at the opening (wider at the top)
VASE_HALF_W_BOTTOM = 62             # half width at the bottom
WATER_LEVEL = 0.62                  # water height: 0 = empty ... 1 = full
TABLE_Y = -200                      # where the wall meets the table

# ---- the two roses --------------------------------------------------
#   x, y          : position of the centre of the bloom
#   radius        : overall size of the bloom
#   petal_scale   : size of the petals only (relative to radius)
#   color         : base (medium) red as (R, G, B)
#   tilt_deg      : rotates the whole bloom (angle of the rose)
#   squash        : 1 = seen from straight above, lower = seen more from the side
#   stretch       : width of the bloom (1 = round)
#   openness      : bigger = more open, petals less curled
#   spiral        : +1 / -1 direction in which the petals wind
#   cup           : how much the inner petals rise (3D depth of the bloom)
#   phase_deg     : rotates the petal arrangement
#   jitter        : random irregularity of petal directions (radians)
#   center_off    : shifts the heart of the rose (fractions of radius)
#   stem_x        : where the stem starts at the bottom of the vase
#   seed          : random seed (natural variations, always 40 petals)
ROSES = [
    dict(name="rose 1 (left)", x=-90, y=150, radius=105, petal_scale=1.00,
         color=(178, 14, 40), tilt_deg=7, squash=0.80, stretch=1.00,
         openness=1.05, spiral=+1, cup=0.85, phase_deg=12, jitter=0.10,
         center_off=(-0.03, 0.02), stem_x=-14, seed=11),
    dict(name="rose 2 (right)", x=85, y=185, radius=92, petal_scale=1.04,
         color=(164, 10, 36), tilt_deg=-13, squash=0.90, stretch=0.96,
         openness=0.82, spiral=-1, cup=1.25, phase_deg=47, jitter=0.18,
         center_off=(0.07, -0.05), stem_x=14, seed=29),
]
DRAW_ORDER = [1, 0]                 # the rose behind is drawn first

# ---- the four petal layers (sizes are fractions of the rose radius) --
#   count    : petals in the layer (12 + 12 + 10 + 6 = 40)
#   dist     : how far from the centre the petal base sits
#   length   : petal length          width : petal width
#   bend     : how much the petal curls sideways (more = more curled)
#   samples  : smoothness of the outline    wave : ruffled edge amount
#   depth    : extra darkness (inner petals sit deeper in shadow)
#   lift     : how high the layer rises (3D cup shape)
#   offs     : how strongly the layer follows the shifted heart
LAYERS = [
    dict(name="outer",  count=12, dist=0.10, length=1.00, width=1.00, bend=0.30,
         samples=12, wave=0.10, depth=0.00, lift=0.000, offs=0.00,
         veins=2, rim=True, bands=3),
    dict(name="middle", count=12, dist=0.07, length=0.80, width=0.84, bend=0.62,
         samples=11, wave=0.06, depth=0.07, lift=0.035, offs=0.30,
         veins=1, rim=True, bands=3),
    dict(name="inner",  count=10, dist=0.045, length=0.56, width=0.64, bend=1.05,
         samples=9, wave=0.00, depth=0.15, lift=0.075, offs=0.65,
         veins=0, rim=True, bands=2),
    dict(name="center", count=6, dist=0.02, length=0.32, width=0.36, bend=1.75,
         samples=8, wave=0.00, depth=0.25, lift=0.115, offs=1.00,
         veins=0, rim=False, bands=2),
]
assert sum(layer["count"] for layer in LAYERS) == 40, "a rose needs exactly 40 petals"

# ---- colours of the rest of the scene -------------------------------
WATER = (126, 168, 190)             # light blue / grey water
STEM_GREEN = (24, 76, 40)           # dark green stems
LEAF_GREEN = (52, 128, 66)          # leaves
SEPAL_GREEN = (36, 92, 52)

# =====================================================================
#  TURTLE SET-UP
# =====================================================================
screen = turtle.Screen()
screen.setup(WINDOW_W, WINDOW_H)
screen.title("Two red roses (40 petals each) in a glass vase")
screen.tracer(1 if ANIMATE else 0, 0)    # 1 = show every stroke as it is drawn
pen = turtle.Turtle()
pen.hideturtle()
pen.penup()

LX = math.cos(math.radians(LIGHT_ANGLE))   # light direction on the screen
LY = math.sin(math.radians(LIGHT_ANGLE))


# =====================================================================
#  SMALL HELPER FUNCTIONS
# =====================================================================
def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


def hexcol(c):
    """(r, g, b) -> '#rrggbb' that turtle understands."""
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(v))) for v in c)


def mix(a, b, k):
    """Blend colour a towards colour b by k (0 = a, 1 = b)."""
    k = clamp(k)
    return tuple(a[i] + (b[i] - a[i]) * k for i in range(3))


def shade(c, k):
    """Multiply a colour (k < 1 darker, k > 1 lighter)."""
    return tuple(max(0, min(255, v * k)) for v in c)


def _jump(p):
    """Move the pen without drawing (instant), then restore drawing speed."""
    pen.penup()
    pen.speed(0)
    pen.goto(p)
    pen.speed(SPEED)


def poly(points, fill=None, outline=None, width=1):
    """Filled and/or outlined polygon."""
    _jump(points[0])
    pen.pensize(width)
    pen.pencolor(hexcol(outline if outline else (fill or (0, 0, 0))))
    if fill:
        pen.fillcolor(hexcol(fill))
        pen.begin_fill()
    pen.pendown()
    for p in points[1:]:
        pen.goto(p)
    pen.goto(points[0])
    if fill:
        pen.end_fill()
    pen.penup()


def line(points, color, width=2):
    """Open poly-line."""
    _jump(points[0])
    pen.pensize(width)
    pen.pencolor(hexcol(color))
    pen.pendown()
    for p in points[1:]:
        pen.goto(p)
    pen.penup()


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def ellipse_pts(cx, cy, rx, ry, n=36, ang=0.0):
    ca, sa = math.cos(ang), math.sin(ang)
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        x, y = rx * math.cos(a), ry * math.sin(a)
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return pts


def arc_pts(cx, cy, rx, ry, a0, a1, n=12):
    return [(cx + rx * math.cos(a0 + (a1 - a0) * i / n),
             cy + ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def bezier3(p0, p1, p2, p3, k):
    """Point on a cubic Bezier curve (used for the stems)."""
    m = 1 - k
    x = m**3 * p0[0] + 3 * m * m * k * p1[0] + 3 * m * k * k * p2[0] + k**3 * p3[0]
    y = m**3 * p0[1] + 3 * m * m * k * p1[1] + 3 * m * k * k * p2[1] + k**3 * p3[1]
    return x, y


def streak(xfun, y0, y1, w0, w1, color, steps=6):
    """Tapered highlight strip (used for the reflections on the glass)."""
    left, right = [], []
    for i in range(steps + 1):
        u = i / steps
        y = y0 + (y1 - y0) * u
        w = w0 + (w1 - w0) * u
        x = xfun(y)
        left.append((x - w / 2, y))
        right.append((x + w / 2, y))
    poly(left + right[::-1], fill=color)


# =====================================================================
#  VASE GEOMETRY
# =====================================================================
def vase_half_width(y):
    """Half width of the glass at height y (wider at the top)."""
    t = (y - VASE_BOTTOM_Y) / (VASE_TOP_Y - VASE_BOTTOM_Y)
    return VASE_HALF_W_BOTTOM + (VASE_HALF_W_TOP - VASE_HALF_W_BOTTOM) * t


def water_surface_y():
    return VASE_BOTTOM_Y + WATER_LEVEL * (VASE_TOP_Y - VASE_BOTTOM_Y)


def underwater(c):
    """Colour of something seen through the water."""
    return mix(c, WATER, 0.45)


# =====================================================================
#  BACKGROUND  (calm gradient wall + soft glow + plain table)
# =====================================================================
def draw_background():
    top, bottom = (16, 28, 38), (40, 54, 62)
    n = 24
    h = (WINDOW_H / 2 - TABLE_Y) / n
    for i in range(n):                                   # wall gradient
        y0 = WINDOW_H / 2 - i * h
        poly(rect(-WINDOW_W / 2, y0, WINDOW_W / 2, y0 - h - 1),
             fill=mix(top, bottom, i / (n - 1)))
    rings = 14                                           # soft light behind the roses
    for i in range(rings):
        k = i / (rings - 1)
        rx, ry = 520 * (1 - k) + 120 * k, 330 * (1 - k) + 110 * k
        poly(ellipse_pts(0, 110, rx, ry, 28),
             fill=mix((26, 40, 48), (86, 108, 116), 0.80 * k ** 1.8))
    stripes = 7                                          # table top
    th = (TABLE_Y + WINDOW_H / 2) / stripes
    for i in range(stripes):
        y0 = TABLE_Y - i * th
        poly(rect(-WINDOW_W / 2, y0, WINDOW_W / 2, y0 - th - 1),
             fill=mix((98, 84, 74), (50, 43, 39), i / (stripes - 1)))
    for rx, ry, k in ((430, 52, 0.08), (300, 34, 0.15), (170, 18, 0.24)):
        poly(ellipse_pts(0, -310, rx, ry, 30),
             fill=mix((88, 76, 67), (186, 164, 142), k))   # soft sheen
    line([(-WINDOW_W / 2, TABLE_Y), (WINDOW_W / 2, TABLE_Y)], (150, 130, 112), 2)
    # shadow under the vase and a warm light patch refracted through the water
    base_y = VASE_BOTTOM_Y - 6
    for rx, ry, c in ((114, 20, (60, 50, 44)), (90, 15, (44, 36, 32)),
                      (66, 11, (30, 24, 21))):
        poly(ellipse_pts(0, base_y, rx, ry, 28), fill=c)
    poly(ellipse_pts(56, base_y - 10, 58, 8, 22), fill=(138, 128, 114))
    poly(ellipse_pts(56, base_y - 10, 34, 4.5, 18), fill=(184, 174, 152))


# =====================================================================
#  WATER
# =====================================================================
def draw_water():
    wy = water_surface_y()
    steps = 6
    ys = [wy - i * (wy - VASE_BOTTOM_Y) / steps for i in range(steps + 1)]
    body = [(-vase_half_width(y), y) for y in ys]
    body += [(vase_half_width(y), y) for y in reversed(ys)]
    poly(body, fill=WATER)                                   # water body
    deep_y = VASE_BOTTOM_Y + (wy - VASE_BOTTOM_Y) * 0.45     # darker toward the bottom
    poly([(-vase_half_width(deep_y), deep_y), (vase_half_width(deep_y), deep_y),
          (vase_half_width(VASE_BOTTOM_Y), VASE_BOTTOM_Y),
          (-vase_half_width(VASE_BOTTOM_Y), VASE_BOTTOM_Y)],
         fill=mix(WATER, (30, 62, 84), 0.40))
    poly([(-20, wy - 14), (-4, wy - 14), (30, VASE_BOTTOM_Y + 12),
          (12, VASE_BOTTOM_Y + 12)],
         fill=mix(WATER, (225, 242, 250), 0.20))             # soft light band in the water
    w = vase_half_width(wy)
    ry = max(7, w * 0.15)
    poly(ellipse_pts(0, wy, w, ry, 34), fill=mix(WATER, (225, 242, 250), 0.45),
         outline=(205, 228, 242), width=1)                   # water surface
    poly(ellipse_pts(0, wy - 1, w - 8, ry * 0.62, 28),
         fill=mix(WATER, (225, 242, 250), 0.25))


# =====================================================================
#  LEAVES AND STEMS
# =====================================================================
def draw_leaf(x, y, length, width, ang, color, serrate=True):
    """One pointed, finely toothed leaf with a midrib and side veins."""
    ca, sa = math.cos(ang), math.sin(ang)

    def P(u, v):
        return (x + u * length * ca - v * sa, y + u * length * sa + v * ca)

    n = 14
    profile = [(i / n, width / 2 * math.sin(math.pi * i / n) ** 0.85
                * (0.88 if serrate and i % 2 else 1.0)) for i in range(n + 1)]
    poly([P(u, h) for u, h in profile], fill=shade(color, 1.14),
         outline=shade(color, 0.58), width=1)
    poly([P(u, -h) for u, h in profile], fill=shade(color, 0.86),
         outline=shade(color, 0.58), width=1)
    for u in (0.25, 0.45, 0.65):                              # side veins
        for s in (1, -1):
            line([P(u, 0), P(u + 0.14, s * width * 0.34)], shade(color, 1.32), 1)
    line([P(0, 0), P(0.96, 0)], shade(color, 1.5), 2)         # midrib


STEMS = []                          # filled in by build_stems()


def build_stems(roses):
    """One stem per rose: from the vase bottom up to the middle of the bloom."""
    STEMS.clear()
    for r in roses:
        sx = r.stem_x
        STEMS.append(((sx, VASE_BOTTOM_Y + 8),
                      (sx * 1.5, VASE_BOTTOM_Y + 170),
                      (r.x * 0.68, r.y * 0.5),
                      (r.x, r.y - 6)))


def stem_point(i, k):
    return bezier3(*STEMS[i], k)


def draw_stem(i, below):
    """Draw the part of stem i that is under (below=True) or above the water."""
    wy = water_surface_y()
    pts = [stem_point(i, k / 48) for k in range(49)]
    pts = [p for p in pts if (p[1] < wy) == below]
    if len(pts) < 2:
        return
    if below:                                    # the water bends the light a little
        pts = [(x + 4, y) for x, y in pts]
    base = underwater(STEM_GREEN) if below else STEM_GREEN
    line(pts, shade(base, 0.70), 9)              # dark body of the stem
    line([(x + 2, y) for x, y in pts], shade(base, 1.45), 3)   # light edge


def draw_thorn(i, k, side):
    x, y = stem_point(i, k)
    poly([(x, y + 5), (x + side * 11, y + 9), (x, y - 4)],
         fill=(120, 70, 50), outline=(70, 38, 28), width=1)


def draw_plants(below):
    """below=True: everything under the water. below=False: everything above."""
    for i in range(len(STEMS)):
        draw_stem(i, below)
    if below:
        # pale leaves pressed against the glass inside the water
        for x, y, ang, L, w in ((-46, -150, 1.45, 80, 32), (44, -190, 1.70, 72, 30),
                                (-20, -215, 0.80, 58, 24)):
            draw_leaf(x, y, L, w, ang, underwater(LEAF_GREEN))
        return
    for i, k, s in ((0, 0.62, 1), (0, 0.70, -1), (1, 0.64, -1), (1, 0.72, 1)):
        draw_thorn(i, k, s)
    for si, k, L, w, ang in ((0, 0.62, 84, 34, math.pi - 0.30),
                             (1, 0.63, 82, 33, 0.28),
                             (0, 0.76, 64, 26, 0.50),
                             (1, 0.76, 62, 25, math.pi - 0.55)):
        x, y = stem_point(si, k)
        draw_leaf(x, y, L, w, ang, LEAF_GREEN)


# =====================================================================
#  THE ROSE
# =====================================================================
class Rose:
    """Holds the settings of one rose and turns flat rose-plane points into
    screen points (rotation by the tilt, squash for the viewing angle, and
    a lift per layer so the inner petals rise like a real cupped flower)."""

    def __init__(self, spec):
        self.name = spec["name"]
        self.x, self.y = spec["x"], spec["y"]
        self.radius = spec["radius"]
        self.R = spec["radius"] * spec["petal_scale"] * PETAL_SCALE
        self.color = spec["color"]
        self.tilt = math.radians(spec["tilt_deg"])
        self.squash = spec["squash"]
        self.stretch = spec["stretch"]
        self.openness = spec["openness"]
        self.spiral = spec["spiral"]
        self.cup = spec["cup"]
        self.phase = math.radians(spec["phase_deg"])
        self.jitter = spec["jitter"]
        self.center_off = spec["center_off"]
        self.stem_x = spec["stem_x"]
        self.rng = random.Random(spec["seed"])     # natural but repeatable variations
        self.count = 0                             # petals drawn so far

    def to_screen(self, p, lift=0.0):
        x, y = p
        ct, st = math.cos(self.tilt), math.sin(self.tilt)
        xr = x * ct - y * st
        yr = x * st + y * ct
        return (self.x + xr * self.stretch,
                self.y + yr * self.squash + lift * self.radius)


def petal_samples(origin, theta, length, width, bend, wave, wave_phase, n):
    """Centre-line of a curved petal.
    Returns n+1 samples (x, y, heading, half_width) from the base to the tip.
    The heading turns gradually (bend) so the petal curls; the half width is
    narrow at the base, widest about 65% along and rounded at the tip."""
    x, y = origin
    ds = length / n
    out = []
    for i in range(n + 1):
        s = i / n
        heading = theta + bend * s
        profile = math.sin(math.pi * s ** 1.55) ** 0.78 if s > 0 else 0.0
        half = width / 2 * profile * (1 + wave * math.sin(6.0 * s + wave_phase))
        out.append((x, y, heading, half))
        x += math.cos(heading) * ds
        y += math.sin(heading) * ds
    return out


def petal_outline(samples, s0, s1, wscale, taper=False, bias=0.0):
    """Outline polygon of a slice of the petal (rose-plane coordinates).
    taper=True makes a lens shape that narrows at both ends (used for the
    lighter bands), bias shifts the slice toward one edge (toward the light)."""
    n = len(samples) - 1
    i0 = int(round(s0 * n))
    i1 = max(i0 + 1, int(round(s1 * n)))
    left, right = [], []
    for i in range(i0, i1 + 1):
        cx, cy, heading, half = samples[i]
        nx, ny = -math.sin(heading), math.cos(heading)       # normal of the centre-line
        k = 1.0
        if taper:
            k = math.sin(math.pi * (i - i0) / (i1 - i0)) ** 0.6
        w = half * wscale * k
        cx += nx * bias * half
        cy += ny * bias * half
        left.append((cx + nx * w, cy + ny * w))
        right.append((cx - nx * w, cy - ny * w))
    return left + right[::-1]


def petal_palette(base, lit, depth):
    """Colours of one petal, from shadow to highlight.
    lit  : 0 (turned away from the light) ... 1 (facing the light)
    depth: extra darkness for petals deep inside the flower"""
    dark = (18, 0, 4)
    c_shadow = mix(base, dark, 0.58 - 0.22 * lit + depth)               # dark red, shadows
    c_base = mix(base, dark, 0.14 - 0.14 * lit + depth * 0.6)           # medium red, base
    c_light = mix(base, (255, 96, 104), 0.10 + 0.26 * lit - depth * 0.3)       # lighter red
    c_high = mix(base, (255, 190, 190), 0.20 + 0.34 * lit - depth * 0.3)       # lit areas
    c_edge = mix(base, dark, 0.82)                                      # fine outline
    return c_shadow, c_base, c_light, c_high, c_edge


def draw_petal(rose, layer, theta):
    """Draw ONE petal of the given layer, pointing in direction theta.
    Steps: cast shadow -> dark body -> lighter bands -> veins -> rim light."""
    rng = rose.rng
    R = rose.R
    open_f = rose.openness

    # --- size and curl of this particular petal (small natural variations) ---
    length = layer["length"] * R * rng.uniform(0.92, 1.08)
    width = layer["width"] * R * rng.uniform(0.92, 1.08)
    if layer["name"] == "outer":
        length *= 0.82 + 0.18 * open_f          # a more open rose has longer outer petals
    elif layer["name"] == "middle":
        length *= 0.90 + 0.10 * open_f
    bend = layer["bend"] * rose.spiral * rng.uniform(0.85, 1.15) / (open_f ** 1.2)

    # --- where the petal starts (the heart can be shifted for variety) ---
    dist = layer["dist"] * R
    ox = math.cos(theta) * dist + rose.center_off[0] * R * layer["offs"]
    oy = math.sin(theta) * dist + rose.center_off[1] * R * layer["offs"]
    lift = layer["lift"] * rose.cup
    samples = petal_samples((ox, oy), theta, length, width, bend,
                            layer["wave"], rng.uniform(0, 6.28), layer["samples"])

    def S(p):
        return rose.to_screen(p, lift)

    # --- lighting: how much does this petal face the light? ---
    mid = samples[len(samples) // 2]
    c0 = rose.to_screen((0, 0), lift)
    m = S((mid[0], mid[1]))
    dx, dy = m[0] - c0[0], m[1] - c0[1]
    d = math.hypot(dx, dy) or 1.0
    facing = 0.5 + 0.5 * ((dx / d) * LX + (dy / d) * LY)
    lit = clamp(0.5 + (facing - 0.5) * LIGHT_STRENGTH * 1.6 + rng.uniform(-0.06, 0.06))
    c_shadow, c_base, c_light, c_high, c_edge = petal_palette(
        rose.color, lit, layer["depth"])

    # which edge of the petal is turned toward the light? (for highlights)
    li = int(len(samples) * 0.75)
    cx_, cy_, hd, hf = samples[li]
    nx, ny = -math.sin(hd), math.cos(hd)
    pl = S((cx_ + nx * hf, cy_ + ny * hf))
    pr = S((cx_ - nx * hf, cy_ - ny * hf))
    side = 1 if (pl[0] * LX + pl[1] * LY) > (pr[0] * LX + pr[1] * LY) else -1

    # 1) cast shadow: a dark copy shifted away from the light, falls on the petals below
    sh = 0.045 * R * (0.4 + SHADOW_STRENGTH)
    shadow = [(px - LX * sh, py - LY * sh)
              for px, py in (S(p) for p in petal_outline(samples, 0, 1, 1.07))]
    poly(shadow, fill=mix(rose.color, (10, 0, 2), 0.55 + 0.4 * SHADOW_STRENGTH))

    # 2) the petal itself: dark red body with a fine dark outline
    body = [S(p) for p in petal_outline(samples, 0, 1, 1.0)]
    poly(body, fill=c_shadow, outline=c_edge, width=2 if layer["name"] == "outer" else 1)

    # 3) lighter bands toward the tip (medium red -> lighter red -> highlight)
    poly([S(p) for p in petal_outline(samples, 0.10, 1.0, 0.88)], fill=c_base)
    poly([S(p) for p in petal_outline(samples, 0.28, 0.98, 0.64, True, 0.18 * side)],
         fill=c_light)
    if layer["bands"] >= 3:
        poly([S(p) for p in petal_outline(samples, 0.52, 0.95, 0.34, True, 0.30 * side)],
             fill=c_high)

    # 4) fine veins running along the petal (velvet texture)
    for j in range(layer["veins"]):
        frac = (-0.30, 0.30)[j % 2] if layer["veins"] > 1 else 0.0
        vein = []
        for i in range(2, len(samples) - 2):
            cx, cy, hd, hf = samples[i]
            vein.append(S((cx - math.sin(hd) * hf * frac,
                           cy + math.cos(hd) * hf * frac)))
        line(vein, shade(c_shadow, 0.82), 1)

    # 5) rim light: a thin bright line on the lit edge near the tip
    if layer["rim"]:
        rim = []
        for i in range(int(len(samples) * 0.55), len(samples) - 1):
            cx, cy, hd, hf = samples[i]
            rim.append(S((cx - math.sin(hd) * hf * 0.94 * side,
                          cy + math.cos(hd) * hf * 0.94 * side)))
        if len(rim) > 1:
            line(rim, mix(c_high, (255, 225, 225), 0.35 * lit), 2)

    rose.count += 1


# --- one function per layer (they only choose the right layer settings) ---
def draw_outer_petal(rose, theta):
    draw_petal(rose, LAYERS[0], theta)


def draw_middle_petal(rose, theta):
    draw_petal(rose, LAYERS[1], theta)


def draw_inner_petal(rose, theta):
    draw_petal(rose, LAYERS[2], theta)


def draw_center_petal(rose, theta):
    draw_petal(rose, LAYERS[3], theta)


def layer_angles(rose, layer_index):
    """Directions of the petals of one layer, spread round the flower with a
    little randomness. Petals at the back of the flower come first so the
    ones at the front overlap them correctly."""
    layer = LAYERS[layer_index]
    n = layer["count"]
    start = rose.phase + layer_index * 0.62 + rose.rng.uniform(-0.1, 0.1)
    angles = [start + i * 2 * math.pi / n + rose.rng.uniform(-rose.jitter, rose.jitter)
              for i in range(n)]
    angles.sort(key=lambda a: -math.sin(a + rose.tilt))      # back to front
    return angles


def draw_sepals(rose):
    """Five green sepals under the bloom (they peek out below the petals)."""
    for deg in (-65, -33, 0, 33, 65):
        draw_leaf(rose.x, rose.y - rose.radius * 0.22, rose.radius * 0.95,
                  rose.radius * 0.13, math.radians(-90 + deg), SEPAL_GREEN,
                  serrate=False)


def draw_rose_throat(rose):
    """Very dark red hollow in the middle that shows between the small petals."""
    c = rose.to_screen((rose.center_off[0] * rose.R, rose.center_off[1] * rose.R),
                       LAYERS[3]["lift"] * rose.cup)
    poly(ellipse_pts(c[0], c[1], rose.R * 0.34 * rose.stretch, rose.R * 0.34 * rose.squash, 22),
         fill=mix(rose.color, (10, 0, 2), 0.88))


def draw_rose(rose):
    """Draw one complete rose: exactly 40 petals in four layers."""
    draw_rose_throat(rose)
    draw_sepals(rose)
    layer_functions = (draw_outer_petal, draw_middle_petal,
                       draw_inner_petal, draw_center_petal)
    for index, draw_layer_petal in enumerate(layer_functions):
        for theta in layer_angles(rose, index):
            draw_layer_petal(rose, theta)
    assert rose.count == 40, f"{rose.name} has {rose.count} petals instead of 40"


# =====================================================================
#  THE GLASS (drawn last - it is transparent, so only edges and reflections)
# =====================================================================
def draw_vase():
    glass, thin = (214, 236, 250), (140, 176, 202)
    hw = vase_half_width
    ys = list(range(VASE_TOP_Y, VASE_BOTTOM_Y - 1, -54)) + [VASE_BOTTOM_Y]
    line([(-hw(y), y) for y in ys], glass, 3)                    # outer walls
    line([(hw(y), y) for y in ys], glass, 3)
    line([(-hw(y) + 6, y) for y in ys[:-1]], thin, 1)            # inner wall (glass thickness)
    line([(hw(y) - 6, y) for y in ys[:-1]], thin, 1)

    # thick glass base
    bw = hw(VASE_BOTTOM_Y)
    poly(ellipse_pts(0, VASE_BOTTOM_Y, bw, 12, 30),
         fill=mix(WATER, (225, 242, 250), 0.38), outline=glass, width=2)
    poly(ellipse_pts(0, VASE_BOTTOM_Y + 3, bw - 12, 7, 24),
         fill=mix(WATER, (225, 242, 250), 0.20), outline=thin, width=1)

    # circular opening: outer rim, inner rim, bright glint on the front edge
    tw = hw(VASE_TOP_Y)
    rim_ry = max(8, tw * 0.15)
    rim = ellipse_pts(0, VASE_TOP_Y, tw, rim_ry, 36)
    line(rim + [rim[0]], (242, 250, 255), 3)
    inner = ellipse_pts(0, VASE_TOP_Y, tw - 6, rim_ry - 2.5, 32)
    line(inner + [inner[0]], thin, 1)
    line(arc_pts(0, VASE_TOP_Y, tw, rim_ry, math.pi * 1.10, math.pi * 1.90),
         (255, 255, 255), 4)

    # subtle white reflections on the glass
    streak(lambda y: -hw(y) + 14, VASE_TOP_Y - 12, VASE_BOTTOM_Y + 24, 11, 3,
           (244, 250, 255))                                      # long left reflection
    streak(lambda y: -hw(y) + 26, VASE_TOP_Y - 30, water_surface_y() + 20, 4, 1,
           (222, 238, 250), 4)
    streak(lambda y: hw(y) - 12, VASE_TOP_Y - 40, VASE_BOTTOM_Y + 60, 5, 1,
           (186, 214, 234), 5)                                   # thin right reflection
    poly(ellipse_pts(hw(VASE_BOTTOM_Y + 40) - 24, VASE_BOTTOM_Y + 36, 7, 3, 12, 0.5),
         fill=(220, 238, 250))                                   # glare near the base

    # a few air bubbles on the glass in the water
    wy = water_surface_y()
    for bx, by, br in ((-52, wy - 20, 4), (50, wy - 52, 3), (-38, wy - 96, 3.5),
                       (56, wy - 120, 4.5), (18, wy - 150, 3), (-14, VASE_BOTTOM_Y + 40, 3)):
        poly(ellipse_pts(bx, by, br, br, 12), fill=mix(WATER, (240, 250, 255), 0.30),
             outline=(226, 244, 255), width=1)
        poly(ellipse_pts(bx - br * 0.3, by + br * 0.3, br * 0.3, br * 0.3, 6),
             fill=(255, 255, 255))


# =====================================================================
#  MAIN
# =====================================================================
def main():
    roses = [Rose(spec) for spec in ROSES]
    build_stems(roses)

    draw_background()                 # calm wall + table
    draw_water()                      # water inside the vase
    draw_plants(below=True)           # stems and leaves seen through the water
    draw_plants(below=False)          # stems and leaves above the water
    for index in DRAW_ORDER:          # the roses (the one behind first)
        draw_rose(roses[index])
    draw_vase()                       # transparent glass with reflections on top

    if not ANIMATE:
        screen.update()
    print("Done - petals per rose:", [r.count for r in roses])
    turtle.done()


if __name__ == "__main__":
    main()