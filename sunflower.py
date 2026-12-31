import turtle
import math
import random

# إعدادات الشاشة
screen = turtle.Screen()
screen.setup(800, 600)
screen.bgcolor("#0a1128") # خلفية زرقاء داكنة (سماء ليل)
screen.title("Realistic Sunflower")

t = turtle.Turtle()
t.speed(0)
t.hideturtle()

def draw_stars():
    t.penup()
    for _ in range(100):
        x = random.randint(-390, 390)
        y = random.randint(-280, 280)
        t.goto(x, y)
        t.dot(random.randint(1, 2), "#ffffff")

def draw_petal(start_x, start_y, size, angle, color_edge, color_fill):
    t.penup()
    t.goto(start_x, start_y)
    t.setheading(angle)
    t.color(color_edge, color_fill)
    t.pensize(1)
    t.pendown()
    t.begin_fill()
    t.circle(size, 60)
    t.left(120)
    t.circle(size, 60)
    t.left(120)
    t.end_fill()

def draw_sunflower():
    # 1. رسم الساق
    t.penup()
    t.goto(0, 0)
    t.setheading(270)
    t.color("#1b4d22") 
    t.pensize(10)
    t.pendown()
    t.forward(220)
    
    # 2. رسم الأوراق
    t.penup()
    t.goto(0, -120)
    t.setheading(45)
    t.color("#1b4d22", "#2e8b57")
    t.pensize(2)
    t.pendown()
    t.begin_fill()
    t.circle(70, 70)
    t.left(110)
    t.circle(70, 70)
    t.end_fill()
    
    t.penup()
    t.goto(0, -170)
    t.setheading(135)
    t.color("#1b4d22", "#2e8b57")
    t.pendown()
    t.begin_fill()
    t.circle(60, 70)
    t.left(110)
    t.circle(60, 70)
    t.end_fill()

    # إحداثيات مركز الزهرة
    center_x = 0
    center_y = 100
    center_radius = 65
    
    # 3. رسم الطبقات الثلاث للبتلات
    # الطبقة 1
    for i in range(28):
        t.penup()
        t.goto(center_x, center_y)
        angle = i * (360 / 28)
        t.setheading(angle)
        t.forward(center_radius - 20) 
        draw_petal(t.xcor(), t.ycor(), 110, angle, "#D35400", "#F39C12") 

    # الطبقة 2
    for i in range(28):
        t.penup()
        t.goto(center_x, center_y)
        angle = (i * (360 / 28)) + (360 / 56)
        t.setheading(angle)
        t.forward(center_radius - 10)
        draw_petal(t.xcor(), t.ycor(), 95, angle, "#F39C12", "#F1C40F") 

    # الطبقة 3
    for i in range(28):
        t.penup()
        t.goto(center_x, center_y)
        angle = i * (360 / 28)
        t.setheading(angle)
        t.forward(center_radius)
        draw_petal(t.xcor(), t.ycor(), 80, angle, "#F1C40F", "#F9E79F") 

    # 4. رسم المركز البني الداكن
    t.penup()
    t.goto(center_x, center_y - center_radius) 
    t.setheading(0)
    t.color("#2C1E16", "#3E2723") 
    t.pensize(2)
    t.pendown()
    t.begin_fill()
    t.circle(center_radius)
    t.end_fill()
    
    # 5. إضافة البذور السوداء الكثيفة
    for _ in range(1000): # زيادة العدد
        t.penup()
        
        angle = random.uniform(0, 2 * math.pi)
        radius = random.uniform(0, center_radius * 0.95) 
        
        x = center_x + radius * math.cos(angle)
        y = center_y + radius * math.sin(angle)
        t.goto(x, y)
        
        # ألوان سوداء فقط (أسود صريح وأسود داكن جداً)
        color = random.choice(["#000000", "#0A0A0A", "#111111"])
        
        # أحجام متغيرة للبذور لتبدو كالبطانة
        t.dot(random.uniform(2.5, 4.5), color) 

# تشغيل الرسم
draw_stars()
draw_sunflower()

# إبقاء النافذة مفتوحة
turtle.done()