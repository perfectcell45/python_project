import tkinter as tk
import random

# إعدادات الشاشة
CELL_SIZE = 20  # حجم المربع (أكبر ليكون واضحاً)
GRID_W = 30     # عرض الشاشة
GRID_H = 20     # ارتفاع الشاشة
WIDTH = GRID_W * CELL_SIZE
HEIGHT = GRID_H * CELL_SIZE
SPEED = 150

# ألوان نوكيا 3310
BG_COLOR = "#9bbc0f"      # خلفية الشاشة الخضراء
SNAKE_COLOR = "#0f380f"   # لون الثعبان (أسود/أخضر داكن)
FOOD_COLOR = "#0f380f"    # لون الطعام

class NokiaSnake:
    def __init__(self, root):
        self.root = root
        self.root.title("Nokia 3310 Snake")
        self.root.resizable(False, False)
        self.root.configure(bg="#2b2b2b") # لون إطار الهاتف

        # إطار الشاشة
        frame = tk.Frame(root, bg=BG_COLOR, bd=15, relief=tk.SUNKEN)
        frame.pack(padx=10, pady=10)

        self.canvas = tk.Canvas(frame, width=WIDTH, height=HEIGHT, 
                                bg=BG_COLOR, highlightthickness=0)
        self.canvas.pack()

        self.score_label = tk.Label(root, text="0036", font=("Courier New", 24, "bold"),
                                    bg=BG_COLOR, fg=SNAKE_COLOR)
        self.score_label.place(x=25, y=5)

        self.root.bind("<KeyPress>", self.change_direction)
        self.root.focus_set()

        self.reset_game()
        self.game_loop()

    def reset_game(self):
        self.direction = "Right"
        self.next_direction = "Right"
        # البداية من المنتصف
        self.snake = [(15, 10), (14, 10), (13, 10)]
        self.food = self.spawn_food()
        self.score = 36
        self.game_over = False
        self.update_score()
        self.canvas.delete("all")

    def update_score(self):
        self.score_label.config(text=f"{self.score:04d}")

    def spawn_food(self):
        while True:
            x = random.randint(0, GRID_W - 1)
            y = random.randint(0, GRID_H - 1)
            if (x, y) not in self.snake:
                return (x, y)

    def change_direction(self, event):
        key = event.keysym
        opposite = {"Up": "Down", "Down": "Up", "Left": "Right", "Right": "Left"}
        if key in ["Up", "Down", "Left", "Right"]:
            if key != opposite.get(self.direction):
                self.next_direction = key

    def move_snake(self):
        self.direction = self.next_direction
        head_x, head_y = self.snake[0]

        if self.direction == "Up":
            head_y -= 1
        elif self.direction == "Down":
            head_y += 1
        elif self.direction == "Left":
            head_x -= 1
        elif self.direction == "Right":
            head_x += 1

        # الالتفاف (الخروج من الجهة المعاكسة)
        if head_x < 0: head_x = GRID_W - 1
        elif head_x >= GRID_W: head_x = 0
        if head_y < 0: head_y = GRID_H - 1
        elif head_y >= GRID_H: head_y = 0

        new_head = (head_x, head_y)

        # الخسارة عند الاصطدام بالجسم
        body_to_check = self.snake if new_head == self.food else self.snake[:-1]
        if new_head in body_to_check:
            self.game_over = True
            return

        self.snake.insert(0, new_head)

        if new_head == self.food:
            self.score += 1
            self.update_score()
            self.food = self.spawn_food()
        else:
            self.snake.pop()

    def draw(self):
        self.canvas.delete("all")

        # 1. رسم الطعام (نقطة صغيرة)
        fx, fy = self.food
        fx1 = fx * CELL_SIZE + 6
        fy1 = fy * CELL_SIZE + 6
        fx2 = fx * CELL_SIZE + CELL_SIZE - 6
        fy2 = fy * CELL_SIZE + CELL_SIZE - 6
        self.canvas.create_rectangle(fx1, fy1, fx2, fy2, fill=FOOD_COLOR, outline=FOOD_COLOR)

        # 2. رسم الثعبان (مربعات مصمتة متصلة)
        for i, (x, y) in enumerate(self.snake):
            x1 = x * CELL_SIZE
            y1 = y * CELL_SIZE
            x2 = x1 + CELL_SIZE
            y2 = y1 + CELL_SIZE
            
            # السر هنا: رسم المربع بحدود (Outline) لها نفس لون التعبئة (Fill)
            # هذا يمنع Tkinter من دمج المربعات بخطوط مائلة، ويعطيك زوايا قائمة تماماً مثل نوكيا
            self.canvas.create_rectangle(x1, y1, x2, y2, 
                                         fill=SNAKE_COLOR, outline=SNAKE_COLOR)

        # 3. شاشة النهاية
        if self.game_over:
            box_w, box_h = 250, 80
            cx, cy = WIDTH // 2, HEIGHT // 2
            self.canvas.create_rectangle(cx - box_w//2, cy - box_h//2, 
                                         cx + box_w//2, cy + box_h//2, 
                                         fill=BG_COLOR, outline=SNAKE_COLOR, width=2)
            self.canvas.create_text(cx, cy - 15, text="GAME OVER", 
                                    fill=SNAKE_COLOR, font=("Courier New", 16, "bold"))
            self.canvas.create_text(cx, cy + 15, text="PRESS SPACE", 
                                    fill=SNAKE_COLOR, font=("Courier New", 10, "bold"))

    def restart(self):
        self.reset_game()

    def game_loop(self):
        if not self.game_over:
            self.move_snake()
        self.draw()

        if self.game_over:
            self.root.bind("<space>", lambda e: self.restart())
            self.root.after(SPEED, self.game_loop)
        else:
            self.root.after(SPEED, self.game_loop)

if __name__ == "__main__":
    root = tk.Tk()
    game = NokiaSnake(root)
    root.mainloop()