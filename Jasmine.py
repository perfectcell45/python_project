import turtle
import math
import random

# ---------------------------------------------------------
#  Jasmine Flower Branch - animated drawing with Python turtle
# ---------------------------------------------------------

random.seed(7)       # change the number for a different random look

# ---------- Animation settings ----------
SPEED = 8            # 1 = slow, 10 = fast
BRANCH_DELAY = 40    # milliseconds per point on branches: bigger = slower
SHOW_TURTLE = True   # True = you see the turtle moving while it draws

# ---------- Setup (window sized to fit your screen, centered) ----------
screen = turtle.Screen()

screen_h = screen.getcanvas().winfo_screenheight()
size = min(800, screen_h - 150)          # square window that always fits

screen.setup(size, size)                 # no x/y given = centered on screen
screen.setworldcoordinates(-450, -450, 450, 450)  # drawing scales to any window size
screen.bgcolor("black")
screen.title("Jasmine Flower")
screen.tracer(SPEED, 0)

t = turtle.Turtle()
t.speed(0)
t.shape("turtle")
if SHOW_TURTLE:
    t.showturtle()
else:
    t.hideturtle()


# ---------- Helpers ----------
def jump(x, y):
    """Move without drawing."""
    t.penup()
    t.goto(x, y)
    t.pendown()


def lens(length, arc, fill, outline, width=1):
    """Draw a pointed, symmetric petal/leaf shape along the current heading."""
    h = t.heading()
    r = length / (2 * math.sin(math.radians(arc / 2)))
    t.setheading(h - arc / 2)
    t.color(outline, fill)
    t.pensize(width)
    t.begin_fill()
    for _ in range(2):
        t.circle(r, arc)
        t.left(180 - arc)
    t.end_fill()
    t.setheading(h)


def bezier(p0, p1, p2, steps=45):
    """Quadratic Bezier curve -> list of points."""
    pts = []
    for i in range(steps + 1):
        s = i / steps
        x = (1 - s) ** 2 * p0[0] + 2 * (1 - s) * s * p1[0] + s ** 2 * p2[0]
        y = (1 - s) ** 2 * p0[1] + 2 * (1 - s) * s * p1[1] + s ** 2 * p2[1]
        pts.append((x, y))
    return pts


def direction(pts, i):
    """Heading (degrees) of the branch at index i."""
    x1, y1 = pts[i]
    x2, y2 = pts[min(i + 1, len(pts) - 1)]
    return math.degrees(math.atan2(y2 - y1, x2 - x1))


# ---------- Background (black with small glowing dots) ----------
def draw_background():
    for _ in range(60):
        x = random.randint(-430, 430)
        y = random.randint(-430, 430)
        dot_size = random.choice([2, 3, 3, 4, 5])
        jump(x, y)
        t.dot(dot_size, random.choice(["#f4f1c1", "#cfe8d5", "#ffffff"]))


# ---------- Branch (slow drawing) ----------
def draw_branch(pts, width, color="#4a7a3c"):
    screen.tracer(1, BRANCH_DELAY)   # update every step, with a delay
    jump(*pts[0])
    t.pencolor(color)
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        t.pensize(max(1.5, width * (1 - 0.65 * i / n)))
        t.goto(x, y)
    screen.tracer(SPEED, 0)          # back to the normal speed


# ---------- Leaf ----------
def leaf(x, y, heading, leaf_size):
    jump(x, y)
    t.setheading(heading)
    lens(leaf_size, 65, "#2f7d4e", "#1a4d31", 2)
    # midrib
    jump(x, y)
    t.setheading(heading)
    t.pencolor("#8fd19e")
    t.pensize(1.5)
    t.forward(leaf_size * 0.92)


def leaves_along(pts, start, stop, step, leaf_size):
    side = 1
    for i in range(start, stop, step):
        x, y = pts[i]
        ang = direction(pts, i)
        leaf(x, y, ang + side * 55, leaf_size * random.uniform(0.85, 1.15))
        side *= -1


# ---------- Bud ----------
def bud(x, y, heading, bud_size=45):
    # green calyx
    for off in (-12, 0, 12):
        jump(x, y)
        t.setheading(heading + off)
        lens(bud_size * 0.45, 40, "#3a8a55", "#1f5a38", 1)
    # petals (white with a pink blush)
    jump(x, y)
    t.setheading(heading)
    lens(bud_size, 38, "#fff6f6", "#e8c9d0", 2)
    jump(x, y)
    t.setheading(heading)
    lens(bud_size * 0.6, 28, "#fbe3e8", "#fbe3e8", 1)


# ---------- Flower ----------
def flower(x, y, flower_size, rot=0, petals=6):
    step = 360 / petals

    # green sepals behind the petals
    for i in range(petals):
        jump(x, y)
        t.setheading(rot + step / 2 + i * step)
        lens(flower_size * 0.45, 35, "#3a8a55", "#1f5a38", 1)

    # back layer of petals
    for i in range(petals):
        jump(x, y)
        t.setheading(rot + step / 2 + i * step)
        lens(flower_size * 0.9, 42, "#e9efe3", "#c5d1bf", 1)

    # front layer of petals
    for i in range(petals):
        jump(x, y)
        t.setheading(rot + i * step)
        lens(flower_size, 46, "#ffffff", "#cdd8c8", 2)

    # petal centre veins
    for i in range(petals):
        jump(x, y)
        t.setheading(rot + i * step)
        t.pencolor("#e3e9dc")
        t.pensize(1)
        t.forward(flower_size * 0.75)

    # centre
    jump(x, y)
    t.dot(flower_size * 0.28, "#e9d96a")
    t.dot(flower_size * 0.16, "#d9a93a")
    for i in range(petals):
        jump(x + math.cos(math.radians(rot + i * step)) * flower_size * 0.1,
             y + math.sin(math.radians(rot + i * step)) * flower_size * 0.1)
        t.dot(flower_size * 0.05, "#fff3a8")


# ---------- Build the plant (drawn live, step by step) ----------
draw_background()

# main stem and side branches
main = bezier((0, -420), (-70, -120), (-20, 150))
b2 = bezier(main[22], (110, -90), (200, 60))
b3 = bezier(main[30], (-120, -20), (-230, 90))
b4 = bezier(main[38], (60, 70), (95, 230))
b5 = bezier(main[12], (-100, -250), (-190, -170))
b6 = bezier(main[16], (110, -280), (170, -190))

draw_branch(main, 9)
draw_branch(b2, 5)
draw_branch(b3, 5)
draw_branch(b4, 4)
draw_branch(b5, 4)
draw_branch(b6, 4)

# leaves
leaves_along(main, 4, 36, 5, 70)
leaves_along(b2, 8, 40, 7, 55)
leaves_along(b3, 8, 40, 7, 55)
leaves_along(b4, 8, 36, 7, 48)
leaves_along(b5, 6, 40, 8, 50)
leaves_along(b6, 6, 40, 8, 50)

# buds
bud(*b5[-1], direction(b5, -2), 48)
bud(*b6[-1], direction(b6, -2), 48)
bud(b4[30][0], b4[30][1], direction(b4, 30) + 35, 38)
bud(b2[30][0], b2[30][1], direction(b2, 30) - 40, 36)

# flowers (drawn last so they sit on top)
flower(main[-1][0], main[-1][1], 95, rot=15, petals=6)
flower(b2[-1][0], b2[-1][1], 75, rot=40, petals=6)
flower(b3[-1][0], b3[-1][1], 70, rot=5, petals=5)
flower(b4[-1][0], b4[-1][1], 62, rot=28, petals=6)

# title
jump(0, -440)
t.pencolor("#e8f1e4")
t.write("Jasmine", align="center", font=("Georgia", 22, "italic"))

t.hideturtle()
screen.update()
turtle.done()