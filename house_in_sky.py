"""
SAKURA SKY ISLAND  -  an original procedural voxel scene
A cherry-blossom tree on a floating island: lotus pond, glowing stone lantern,
hanging crystals, drifting petals, fireflies and a dusk sky with a moon.

Install:  py -m pip install pygame-ce PyOpenGL numpy
Run:      py sakura_island.py

Controls:
  Mouse drag  rotate         Scroll   zoom
  Space       pause spin     R        new random island
  1 / 2 / 3 / 4   blossoms: sakura / snow / wisteria / ember
  S           save PNG       Esc      quit
"""
import math

import numpy as np
import pygame
from OpenGL.GL import *


# ================================================================ palettes
def hexc(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)

def pool(s):
    return np.array([hexc(c) for c in s.split()], np.float32)

def mix(a, b, t):
    return a * (1 - t) + b * t

THEMES = [
    ("sakura",   pool("#ffe3ee #ffc8dc #ffc8dc #ffaccb #ffaccb #ff8fb8 #fff4f8 #f7a1c4")),
    ("snow",     pool("#ffffff #f4f8ff #e6f0ff #d6e6fb #fffdf6 #c9dcf5 #ffffff #eef4ff")),
    ("wisteria", pool("#e8dcff #cdb4ff #b99aff #a47cf0 #f4edff #d9c2ff #b08cf5 #c9a8ff")),
    ("ember",    pool("#ffd27a #ffb347 #ff8c42 #f4673a #ffe8a3 #d9482b #ffc15e #ff9d5c")),
]
BARK    = pool("#5b3a2e #6b4534 #4b2f27")
GRASS   = pool("#5fb85a #6cc562 #7ad06a #8fdc77")
DIRT    = pool("#8a5a3c #7a4e34 #6e4630")
STONES  = pool("#b4b8cc #a2a7bf #c4c8da #9094ad")
ROCK    = pool("#8a8fa8 #777c96 #9aa0b8")
FLAME   = pool("#ffd37a #ffe9a8 #ffc65c")
FLOWER  = pool("#ffffff #fff2a8 #ffb3d1 #c9b6ff #ffd7a0")
PAD     = pool("#3f9b4a #4fae55 #378a44")
LOTUS   = pool("#ffd1e3 #ffffff #ff9fc4")
CRYSTAL = pool("#8ff7ff #b79bff #ffffff #7ec8ff #d9b8ff")
ROOT    = pool("#6b4430 #5a3a28")
STONE_HI, STONE_LO = hexc("#9a9fb8"), hexc("#3b3f63")

N, NY, TOP, CEN = 104, 104, 40, 52          # grid size, island surface height, centre offset
rng = np.random.default_rng(1)              # scene generator (reseeded per island)
arng = np.random.default_rng()              # animation randomness


# ================================================================ voxel grid
class Grid:
    def __init__(s):
        s.occ = np.zeros((N, NY, N), bool)
        s.col = np.zeros((N, NY, N, 3), np.float32)
        s.glow = np.zeros((N, NY, N), bool)
        s.free = np.zeros((N, N), bool)      # grass cells still free for decoration

    @staticmethod
    def _idx(x, y, z):
        i = np.rint(np.atleast_1d(x)).astype(int) + CEN
        j = np.rint(np.atleast_1d(y)).astype(int)
        k = np.rint(np.atleast_1d(z)).astype(int) + CEN
        i, j, k = np.broadcast_arrays(i, j, k)
        ok = (i >= 0) & (i < N) & (j >= 0) & (j < NY) & (k >= 0) & (k < N)
        return i, j, k, ok

    def put(s, x, y, z, c, glow=False):
        i, j, k, ok = s._idx(x, y, z)
        c = np.broadcast_to(np.asarray(c, np.float32), (len(i), 3))
        s.occ[i[ok], j[ok], k[ok]] = True
        s.col[i[ok], j[ok], k[ok]] = np.clip(c[ok], 0, 1)
        s.glow[i[ok], j[ok], k[ok]] = glow

    def erase(s, x, y, z):
        i, j, k, ok = s._idx(x, y, z)
        s.occ[i[ok], j[ok], k[ok]] = False
        s.glow[i[ok], j[ok], k[ok]] = False

    def block(s, cx, cz, r):
        i, k = np.ogrid[:N, :N]
        s.free &= (i - CEN - cx) ** 2 + (k - CEN - cz) ** 2 > r * r


def ball(g, c, r, pal, p=1.0, shade=0.0, squash=1.0, glow=False):
    """Stamp a (possibly sparse, squashed) sphere of palette colours."""
    c = np.asarray(c, float)
    b = np.rint(c).astype(int)
    m = int(math.ceil(r)) + 1
    gx, gy, gz = np.mgrid[-m:m + 1, -m:m + 1, -m:m + 1]
    d2 = (gx + b[0] - c[0]) ** 2 + ((gy + b[1] - c[1]) / squash) ** 2 + (gz + b[2] - c[2]) ** 2
    mask = d2 <= r * r
    if p < 1:
        mask &= rng.random(mask.shape) < p
    n = int(mask.sum())
    if not n:
        return
    pal = np.asarray(pal, np.float32)
    cols = np.tile(pal, (n, 1)) if pal.ndim == 1 else pal[rng.integers(0, len(pal), n)]
    if shade:
        cols = cols * (1 + shade * (gy[mask] / m))[:, None]
    cols = cols * (1 + rng.uniform(-.035, .035, (n, 1)))
    g.put(gx[mask] + b[0], gy[mask] + b[1], gz[mask] + b[2], cols, glow)


def line(g, a, b, r0, r1, pal, glow=False):
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = max(2, int(np.linalg.norm(b - a) / .6))
    for i in range(n + 1):
        t = i / n
        ball(g, a + (b - a) * t, r0 + (r1 - r0) * t, pal, glow=glow)


def box(g, x0, x1, y0, y1, z0, z1, c, glow=False):
    x, y, z = np.mgrid[x0:x1 + 1, y0:y1 + 1, z0:z1 + 1]
    c = np.asarray(c, np.float32)
    cols = c[rng.integers(0, len(c), x.size)] if c.ndim == 2 else c
    g.put(x.ravel(), y.ravel(), z.ravel(), cols, glow)


# ================================================================ scene parts
def island(g):
    R = 28
    ax = np.arange(-R - 7, R + 8)
    X, Z = np.meshgrid(ax, ax, indexing="ij")
    d, a = np.hypot(X, Z), np.arctan2(Z, X)
    ph = rng.uniform(0, 6.28, 4)
    Re = R + 2.4 * np.sin(3 * a + ph[0]) + 1.8 * np.sin(5 * a + ph[1]) + 1.1 * np.sin(9 * a + ph[2])
    k = np.clip(1 - d / Re, 0, 1)
    wob = np.sin(X * .29 + ph[0]) * np.sin(Z * .31 + ph[1]) + .6 * np.sin(X * .11 - Z * .14 + ph[3])
    depth = (3 + 25 * k ** .75 + 3.2 * wob * np.sqrt(k)).astype(int)
    inside = d <= Re
    patch = np.sin(X * .55 + ph[2]) * np.sin(Z * .5 + ph[3])
    for dy in range(36):
        m = inside & (dy < depth)
        if not m.any():
            break
        n = int(m.sum())
        if dy == 0:                                          # grass with lighter rim
            cols = GRASS[np.clip(((patch[m] * .5 + .5) * 3.99).astype(int) + rng.integers(-1, 2, n), 0, 3)]
            rim = (d[m] > Re[m] - 1.8)[:, None]
            cols = np.where(rim, mix(cols, hexc("#c4f09a"), .5), cols)
        elif dy < 4:                                         # soil
            cols = DIRT[rng.integers(0, len(DIRT), n)]
        else:                                                # banded rock fading to violet
            t = (dy / np.maximum(depth[m], 1))[:, None]
            cols = mix(STONE_HI, STONE_LO, t) * (1 + .05 * np.sin(dy * 1.7 + X[m] * .15)[:, None])
        g.put(X[m], TOP - dy, Z[m], cols * (1 + rng.uniform(-.04, .04, (n, 1))))
    sel = inside & (d < Re - 2)
    g.free[(X + CEN)[sel], (Z + CEN)[sel]] = True


PCX, PCZ = 10, 7

def pond(g):
    ax = np.arange(-13, 14)
    X, Z = np.meshgrid(ax + PCX, ax + PCZ, indexing="ij")
    dx, dz = X - PCX, Z - PCZ
    d, a = np.hypot(dx, dz * 1.2), np.arctan2(dz, dx)
    r = 7.2 + 1.1 * np.sin(2 * a + .6) + .7 * np.sin(5 * a)
    solid = g.occ[X + CEN, TOP, Z + CEN]
    water, ring = (d < r) & solid, (d >= r) & (d < r + 1.7) & solid
    x, z = X[water], Z[water]
    g.erase(x, TOP, z)
    t = (d[water] / r[water])[:, None]
    cols = mix(hexc("#2a78bd"), hexc("#86e6f0"), t ** 2.2) + (rng.random((len(x), 1)) < .07) * .22
    g.put(x, TOP - 1, z, cols)
    g.free[(X + CEN)[water | ring], (Z + CEN)[water | ring]] = False
    rx, rz = X[ring], Z[ring]
    keep = rng.random(len(rx)) < .6
    for x_, z_ in zip(rx[keep], rz[keep]):                  # bank rocks
        box(g, x_, x_, TOP, TOP + int(rng.integers(1, 3)), z_, z_, ROCK)
    for ox, oz, rr in ((-2, 1, 2.3), (2, -3, 1.9), (3, 3, 1.6)):   # lily pads + lotus
        for dx_ in range(-3, 4):
            for dz_ in range(-3, 4):
                if dx_ * dx_ + dz_ * dz_ <= rr * rr and not (dz_ == 0 and dx_ > 0):
                    g.put(PCX + ox + dx_, TOP, PCZ + oz + dz_, PAD[rng.integers(0, 3)])
    for ox, oz in ((-2, 1), (3, 3)):
        ball(g, (PCX + ox, TOP + 1.2, PCZ + oz), 1.4, LOTUS, p=.9, squash=.8)
        g.put(PCX + ox, TOP + 1, PCZ + oz, hexc("#ffd23f"))


def stones(g):
    for t in np.linspace(0, 1, 6):
        cx, cz = -7 + 9 * t, 11 - 3 * t + 1.8 * math.sin(t * 6)
        r = rng.uniform(1.5, 2.2)
        ball(g, (cx, TOP + .8, cz), r, STONES, squash=.5)
        g.block(cx, cz, r + 1)


def lantern(g, bx, bz):
    g.block(bx, bz, 6)
    y = TOP + 1
    for hw, h, c, gl in ((3, 1, STONES, 0), (2, 1, STONES, 0), (1, 4, STONES, 0), (3, 1, STONES, 0), (2, 3, FLAME, 1)):
        box(g, bx - hw, bx + hw, y, y + h - 1, bz - hw, bz + hw, c, bool(gl))
        if gl:                                               # stone frame around the flame
            for sx in (-2, 2):
                for sz in (-2, 2):
                    box(g, bx + sx, bx + sx, y, y + h - 1, bz + sz, bz + sz, STONES)
        y += h
    for hw in (4, 3, 2, 1):                                  # stepped roof
        box(g, bx - hw, bx + hw, y, y, bz - hw, bz + hw, STONES)
        y += 1
    ball(g, (bx, y + .8, bz), 1.4, STONES)


def fallen_petals(g, tb, pal):
    p = np.rint(rng.normal(0, 8.5, (900, 2)) + [tb[0], tb[1]]).astype(int)
    p = p[g.free[p[:, 0] + CEN, p[:, 1] + CEN]]
    g.put(p[:, 0], TOP, p[:, 1], pal[rng.integers(0, len(pal), len(p))])


def underside(g):
    for i in range(14):
        a, q = rng.uniform(0, 6.283), rng.uniform(1, 12 if i < 6 else 22)
        x, z = int(q * math.cos(a)), int(q * math.sin(a))
        col = g.occ[x + CEN, :, z + CEN]
        if not col.any():
            continue
        yb = int(np.argmax(col))                             # lowest solid voxel in the column
        if i < 6:                                            # glowing crystals
            L, t = rng.uniform(6, 12), rng.normal(0, .35, 2)
            line(g, (x, yb + 1, z), (x + t[0] * L, yb - L, z + t[1] * L), 1.8, .3, CRYSTAL, glow=True)
        else:                                                # hanging roots
            L = rng.uniform(4, 9)
            line(g, (x, yb, z), (x + rng.normal(0, 1.5), yb - L, z + rng.normal(0, 1.5)), 1.0, .6, ROOT)


def meadow(g):
    pts = np.argwhere(g.free) - CEN
    for x, z in pts[rng.choice(len(pts), 380, replace=False)]:
        h = int(rng.integers(1, 4))
        g.put(np.full(h, x), TOP + 1 + np.arange(h), np.full(h, z), GRASS[rng.integers(0, 4, h)] * 1.05)
    for x, z in pts[rng.choice(len(pts), 120, replace=False)]:
        c = FLOWER[rng.integers(0, len(FLOWER))]
        g.put([x, x], [TOP + 1, TOP + 2], [z, z], [GRASS[1], c])
        if rng.random() < .5:
            g.put([x + 1, x - 1, x, x], [TOP + 2] * 4, [z, z, z + 1, z - 1], c)
            g.put(x, TOP + 2, z, hexc("#ffd23f"))


def tree(g, base, pal):
    canopy = []

    def blossom(p, r):
        ball(g, p, r, pal, p=.93, shade=.28, squash=.78)
        for _ in range(3):
            o = rng.normal(0, r * .5, 3)
            o[1] = abs(o[1]) * .35
            ball(g, p + o, r * .66, pal, p=.9, shade=.28, squash=.78)
        for _ in range(int(r * 1.4)):                        # hanging blossom strands
            a, q = rng.uniform(0, 6.283), rng.uniform(.3, .95) * r
            n = int(rng.integers(2, 6))
            y0 = p[1] - .78 * math.sqrt(max(r * r - q * q, 0)) + .5
            g.put(np.full(n, p[0] + math.cos(a) * q), y0 - np.arange(n), np.full(n, p[2] + math.sin(a) * q),
                  pal[rng.integers(0, len(pal), n)])
        canopy.append(p.copy())

    def grow(p, d, length, rad, depth):
        steps = max(2, int(length * 2))
        for i in range(steps):
            ball(g, p, max(rad * (1 - .5 * i / steps), .95), BARK)
            d = d + rng.normal(0, .09, 3)
            if depth == 3:                                   # gentle S-curve in the trunk
                d = d + [.05 * math.sin(i * .4), 0, .04 * math.cos(i * .33)]
            d /= np.linalg.norm(d)
            p = p + d * .5
        if depth == 0:
            blossom(p, rng.uniform(7.5, 10))
            return
        if depth == 1:
            blossom(p, 6)
        for _ in range(int(rng.integers(2, 4))):
            perp = rng.normal(size=3)
            perp -= d * perp.dot(d)
            perp /= np.linalg.norm(perp)
            nd = d * .55 + perp * rng.uniform(.6, 1.0)
            nd[1] = max(nd[1], .12) if depth > 1 else nd[1] + .1
            grow(p.copy(), nd / np.linalg.norm(nd), length * .74, rad * .6, depth - 1)

    base = np.array([base[0], TOP + 1.0, base[1]])
    ball(g, base, 4.4, BARK, squash=.6)                      # root flare
    grow(base.copy(), np.array([.18, 1, .08]) / 1.02, 17, 3.3, 3)
    return canopy


def ycenter(g):
    ys = np.flatnonzero(g.occ.any((0, 2)))
    return (ys[0] + ys[-1]) / 2


def generate(seed, theme):
    global rng
    rng = np.random.default_rng(seed)
    pal = THEMES[theme][1]
    g = Grid()
    tb = (-8, -4)
    island(g)
    pond(g)
    stones(g)
    lantern(g, -12, 14)
    fallen_petals(g, tb, pal)
    underside(g)
    meadow(g)
    return g, tree(g, tb, pal)


# ================================================================ meshing (visible faces + ambient occlusion)
AO, GAP = np.array([.45, .65, .83, 1.0], np.float32), .485
FACES = []
for _ax in range(3):
    for _sg in (-1, 1):
        _n, _u, _v = (np.zeros(3, int) for _ in range(3))
        _n[_ax], _u[(_ax + 1) % 3], _v[(_ax + 2) % 3] = _sg, 1, 1
        FACES.append((_n, _u, _v))


def build_mesh(g, sel, yc, flat=False):
    P = np.pad(g.occ, 1)
    sx, sy, sz = g.occ.shape
    V, C, Nn = [], [], []
    for n, u, v in FACES:
        hidden = P[1 + n[0]:1 + n[0] + sx, 1 + n[1]:1 + n[1] + sy, 1 + n[2]:1 + n[2] + sz]
        idx = np.argwhere(sel & ~hidden)
        if not len(idx):
            continue
        base = g.col[idx[:, 0], idx[:, 1], idx[:, 2]]
        qp, qc = [], []
        for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            def at(o):
                return P[idx[:, 0] + 1 + o[0], idx[:, 1] + 1 + o[1], idx[:, 2] + 1 + o[2]]
            s1, s2, cr = at(n + su * u), at(n + sv * v), at(n + su * u + sv * v)
            k = AO[np.where(s1 & s2, 0, 3 - (s1.astype(int) + s2 + cr))]
            if flat:
                k = .7 + .3 * k
            qp.append(idx + n * .5 + (su * u + sv * v) * GAP - [CEN, yc, CEN])
            qc.append(base * k[:, None])
        V.append(np.stack(qp, 1).reshape(-1, 3))
        C.append(np.stack(qc, 1).reshape(-1, 3))
        Nn.append(np.repeat(n[None, :], len(idx) * 4, 0))
    if not V:
        return tuple(np.zeros((0, 3), np.float32) for _ in range(3))
    return tuple(np.concatenate(a).astype(np.float32) for a in (V, C, Nn))


def compile_list(mesh, lit):
    v, c, n = mesh
    lst = glGenLists(1)
    glVertexPointer(3, GL_FLOAT, 0, v)
    glColorPointer(3, GL_FLOAT, 0, c)
    if lit:
        glEnableClientState(GL_NORMAL_ARRAY)
        glNormalPointer(GL_FLOAT, 0, n)
    else:
        glDisableClientState(GL_NORMAL_ARRAY)
    glNewList(lst, GL_COMPILE)
    glDrawArrays(GL_QUADS, 0, len(v))
    glEndList()
    return lst


# ================================================================ animated scene
class Scene:
    def __init__(s, seed, theme):
        s.lists = None
        s.build(seed, theme)

    def build(s, seed, theme):
        if s.lists:
            for lst in s.lists:
                glDeleteLists(lst, 1)
        g, canopy = generate(seed, theme)
        yc = ycenter(g)
        s.lists = (compile_list(build_mesh(g, g.occ & ~g.glow, yc), True),
                   compile_list(build_mesh(g, g.glow, yc, True), False))
        pal = THEMES[theme][1]
        s.canopy = np.array(canopy) - [0, yc, 0]
        n = 260
        s.pos = s.canopy[arng.integers(0, len(s.canopy), n)] + arng.normal(0, 5, (n, 3))
        s.pos[:, 1] -= arng.uniform(0, 75, n)
        s.ph, s.fall = arng.uniform(0, 6.28, n), arng.uniform(2.5, 5.5, n)
        s.sz, s.col = arng.uniform(.45, .8, n), pal[arng.integers(0, len(pal), n)]
        s.fly = arng.uniform([-42, -40, -42], [42, 45, 42], (70, 3))
        s.fph = arng.uniform(0, 6.28, 70)

    def update(s, dt, t):
        s.pos[:, 1] -= s.fall * dt
        s.pos[:, 0] += (np.sin(t * .9 + s.ph) * 1.6 + 1.2) * dt        # drifting wind
        s.pos[:, 2] += np.cos(t * .7 + s.ph * 1.3) * 1.4 * dt
        dead = s.pos[:, 1] < -55
        if dead.any():
            k = int(dead.sum())
            s.pos[dead] = s.canopy[arng.integers(0, len(s.canopy), k)] + arng.normal(0, 5, (k, 3))
        s.fly[:, 1] += .8 * dt
        s.fly[:, 0] += np.sin(t + s.fph) * .6 * dt
        s.fly[s.fly[:, 1] > 55, 1] = -40

    def draw_petals(s, t):
        a, b = s.ph * 3 + t * 2.2, t * 1.6 + s.ph
        ca, sa, cb, sb = np.cos(a), np.sin(a), np.cos(b), np.sin(b)
        u = np.stack([ca, np.zeros_like(a), sa], 1) * s.sz[:, None]
        v = np.stack([-sa * sb, cb, ca * sb], 1) * (s.sz * .62)[:, None]
        cn = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]], np.float32)
        verts = (s.pos[:, None, :] + cn[None, :, 0, None] * u[:, None, :]
                 + cn[None, :, 1, None] * v[:, None, :]).reshape(-1, 3).astype(np.float32)
        cols = np.repeat(s.col[:, None, :], 4, 1).reshape(-1, 3).astype(np.float32)
        glVertexPointer(3, GL_FLOAT, 0, verts)
        glColorPointer(3, GL_FLOAT, 0, cols)
        glDrawArrays(GL_QUADS, 0, len(verts))

    def draw(s, t):
        glEnable(GL_LIGHTING)
        glEnableClientState(GL_NORMAL_ARRAY)
        glCallList(s.lists[0])
        glDisable(GL_LIGHTING)
        glDisableClientState(GL_NORMAL_ARRAY)
        glCallList(s.lists[1])
        s.draw_petals(t)
        glEnable(GL_POINT_SMOOTH)
        glPointSize(5)
        glDisableClientState(GL_COLOR_ARRAY)
        glBegin(GL_POINTS)
        for p, ph in zip(s.fly, s.fph):
            glColor4f(1, .95, .6, .25 + .75 * max(0, math.sin(t * 2 + ph)))
            glVertex3f(*p)
        glEnd()
        glEnableClientState(GL_COLOR_ARRAY)


# ================================================================ sky + rendering
SKY = [(-1, (1.0, .72, .55)), (-.35, (.88, .48, .66)), (.15, (.45, .31, .66)), (1, (.08, .07, .2))]
_s = np.random.default_rng(5)
STARS = [(x, y, p) for x, y, p in zip(_s.uniform(-1, 1, 140), _s.uniform(-.1, 1, 140), _s.uniform(0, 6.28, 140))]


def disc(cx, cy, r, rgba, asp, n=48):
    glColor4f(*rgba)
    glBegin(GL_TRIANGLE_FAN)
    glVertex2f(cx, cy)
    for i in range(n + 1):
        a = 2 * math.pi * i / n
        glVertex2f(cx + r * math.cos(a) / asp, cy + r * math.sin(a))
    glEnd()


def sky(asp, t):
    glDisable(GL_DEPTH_TEST)
    glDisable(GL_LIGHTING)
    glMatrixMode(GL_PROJECTION); glPushMatrix(); glLoadIdentity()
    glMatrixMode(GL_MODELVIEW); glPushMatrix(); glLoadIdentity()
    glBegin(GL_QUADS)
    for (y0, c0), (y1, c1) in zip(SKY[:-1], SKY[1:]):
        glColor3f(*c0); glVertex2f(-1, y0); glVertex2f(1, y0)
        glColor3f(*c1); glVertex2f(1, y1); glVertex2f(-1, y1)
    glEnd()
    glPointSize(2)
    glBegin(GL_POINTS)
    for x, y, p in STARS:
        glColor4f(1, 1, 1, .15 + .6 * math.sin(t * 1.5 + p) ** 2 * (y + .2))
        glVertex2f(x, y)
    glEnd()
    for k in range(6):                                       # warm glow behind the island
        disc(0, -.05, .22 + k * .09, (1, .55, .72, .035), asp)
    mx, my = .55, .6
    for k in range(7):                                       # moon halo, disc, craters
        disc(mx, my, .09 * (1.25 + k * .35), (1, .93, .8, .045), asp)
    disc(mx, my, .09, (1, .96, .86, 1), asp)
    for dx, dy, r in ((-.025, .02, .018), (.03, -.025, .014), (.01, .04, .01)):
        disc(mx + dx / asp, my + dy, r, (.86, .8, .7, .5), asp, 24)
    glMatrixMode(GL_PROJECTION); glPopMatrix()
    glMatrixMode(GL_MODELVIEW); glPopMatrix()
    glEnable(GL_DEPTH_TEST)


def setup_gl(W, H):
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    try:
        glEnable(GL_MULTISAMPLE)
    except Exception:
        pass
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    near = 2.0
    t = math.tan(math.radians(34) / 2) * near
    glFrustum(-t * W / H, t * W / H, -t, t, near, 3000)
    glMatrixMode(GL_MODELVIEW)
    glEnable(GL_LIGHT0)
    glEnable(GL_LIGHT1)
    glEnable(GL_COLOR_MATERIAL)
    glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
    glLightModelfv(GL_LIGHT_MODEL_AMBIENT, (.48, .45, .52, 1))
    glLightfv(GL_LIGHT0, GL_DIFFUSE, (.85, .78, .76, 1))     # warm key
    glLightfv(GL_LIGHT0, GL_SPECULAR, (.25, .25, .25, 1))
    glLightfv(GL_LIGHT1, GL_DIFFUSE, (.22, .28, .45, 1))     # cool rim fill
    glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, (.25, .25, .25, 1))
    glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, 20)
    glEnableClientState(GL_VERTEX_ARRAY)
    glEnableClientState(GL_COLOR_ARRAY)


def screenshot(W, H, path):
    glPixelStorei(GL_PACK_ALIGNMENT, 1)
    data = glReadPixels(0, 0, W, H, GL_RGB, GL_UNSIGNED_BYTE)
    img = pygame.transform.flip(pygame.image.frombuffer(data, (W, H), "RGB"), False, True)
    pygame.image.save(img, path)
    print("saved", path)


def main():
    pygame.init()
    info = pygame.display.Info()
    H = int(info.current_h * .85)
    W = min(int(H * 1.1), int(info.current_w * .92))
    pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLEBUFFERS, 1)
    pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLESAMPLES, 4)
    try:
        pygame.display.set_mode((W, H), pygame.DOUBLEBUF | pygame.OPENGL)
    except pygame.error:
        pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLEBUFFERS, 0)
        pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLESAMPLES, 0)
        pygame.display.set_mode((W, H), pygame.DOUBLEBUF | pygame.OPENGL)
    pygame.display.set_caption("Sakura Sky Island")
    setup_gl(W, H)

    seed, theme = 11, 0
    scene = Scene(seed, theme)
    yaw, pitch, dist, t = 25.0, 12.0, 185.0, 0.0
    paused = dragging = False
    clock = pygame.time.Clock()
    running = True
    while running:
        dt = clock.tick(60) / 1000
        t += dt
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False
            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    running = False
                elif e.key == pygame.K_SPACE:
                    paused = not paused
                elif e.key == pygame.K_r:
                    seed = int(arng.integers(0, 10 ** 6))
                    scene.build(seed, theme)
                elif e.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4):
                    theme = e.key - pygame.K_1
                    scene.build(seed, theme)
                elif e.key == pygame.K_s:
                    screenshot(W, H, f"sakura_{THEMES[theme][0]}_{seed}.png")
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                dragging = True
            elif e.type == pygame.MOUSEBUTTONUP and e.button == 1:
                dragging = False
            elif e.type == pygame.MOUSEMOTION and dragging:
                yaw += e.rel[0] * .5
                pitch = max(-80, min(80, pitch + e.rel[1] * .5))
            elif e.type == pygame.MOUSEWHEEL:
                dist = max(70, min(420, dist - e.y * 10))
        if not paused and not dragging:
            yaw += 12 * dt
        scene.update(dt, t)

        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        sky(W / H, t)
        glLoadIdentity()
        glLightfv(GL_LIGHT0, GL_POSITION, (-.5, .8, 1, 0))   # lights stay fixed to the camera
        glLightfv(GL_LIGHT1, GL_POSITION, (.8, -.2, -.6, 0))
        glTranslatef(0, 0, -dist)
        glRotatef(pitch, 1, 0, 0)
        glRotatef(yaw, 0, 1, 0)
        glTranslatef(0, 1.2 * math.sin(t * 1.1), 0)          # the island gently bobs
        scene.draw(t)
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()