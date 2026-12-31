import turtle
import math
import random

random.seed(7)

screen = turtle.Screen()
screen.setup(800, 480)
# لون خلفية أغمق قليلاً ليتطابق مع الصورة
screen.bgcolor("#0d001a") 

t = turtle.Turtle()
t.speed(0)

def stars():
    t.penup()
    for _ in range(100): # زيادة عدد النجوم
        x = random.randint(-390, 390)
        y = random.randint(-230, 230)
        t.goto(x, y)
        # نجوم أصغر حجماً
        t.dot(random.choice([1, 1.5, 2]), "yellow")

def stem():
    t.penup()
    t.goto(0, 60)
    t.setheading(-72)
    t.color("#1e5c2e") # أخضر أغمق
    t.pensize(7)
    t.pendown()
    t.circle(-420, 34)

def leaf(x, y, angle):
    t.penup()
    t.goto(x, y)
    t.setheading(angle)
    t.color("#1e5c2e", "#2e9e5b") # أخضر غامق للحدود وأفتح للتعبئة
    t.pensize(2)
    t.pendown()
    t.begin_fill()
    t.circle(95, 60)
    t.left(120)
    t.circle(95, 60)
    t.end_fill()

def petal(size, edge, fill):
    # تعديل شكل البتلة لتبدو مدببة أكثر
    t.color(edge, fill)
    t.pensize(1.5) # خطوط حدود أنحف
    t.begin_fill()
    t.circle(size, 70) # زاوية مختلفة
    t.left(110)
    t.circle(size, 70)
    t.left(110)
    t.end_fill()

def bloom():
    # ألوان ودرجات مستوحاة من الصورة
    rings = [
        (8, 130, "#7a113a", "#c2185b"), # الطبقة الخارجية: حدود غامقة، تعبئة حمراء
        (8, 110, "#8e1345", "#d81b60"),
        (7, 90,  "#a31450", "#e91e63"),
        (6, 70,  "#b3165a", "#f06292"),
        (5, 50,  "#c2185b", "#f48fb1"),
        (4, 30,  "#d81b60", "#f8bbd0"),
    ]
    
    for count, size, edge, fill in rings:
        shift = random.randint(0, 40)
        for i in range(count):
            t.penup()
            t.goto(0, 60)
            a = shift + i * 360 / count
            t.setheading(a + random.uniform(-3, 3))
            t.pendown()
            s = size * random.uniform(0.96, 1.04)
            petal(s, edge, fill)

def center():
    t.penup()
    t.goto(0, 60)
    
    # 1. الدائرة الكبيرة في المنتصف (أصفر ذهبي فاتح)
    t.dot(20, "#FFD700") 
    
    # 2. حبات الرحيق المحيطة (ذهبي برتقالي)
    for i in range(12):
        a = math.radians(i * 360 / 12)
        x = math.cos(a) * 15
        y = 60 + math.sin(a) * 15
        t.goto(x, y)
        t.dot(5, "#FFA500") # لون برتقالي ذهبي
# تشغيل رسم الزهرة
stars()
stem()
leaf(12, -40, 15)
leaf(13, -110, 165)
bloom()
center()
t.hideturtle()
turtle.done()