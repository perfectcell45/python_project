import tkinter as tk
import random

# إعدادات اللعبة
WIDTH = 600
HEIGHT = 700
STAR_COUNT = 80
PLAYER_SPEED = 20
BULLET_SPEED = 15
ENEMY_SPEED = 3
FPS_DELAY = 30

class SpaceShooter:
    def __init__(self, root):
        self.root = root
        self.root.title("🚀 لعبة الفضاء - Space Shooter")
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="#000010")
        self.canvas.pack()

        self.hud = tk.Label(root, text="النقاط: 0   |   الأرواح: ❤❤❤",
                            font=("Arial", 13, "bold"), bg="#000010", fg="white")
        self.hud.pack(fill=tk.X)

        # النجوم (خلفية متحركة)
        self.stars = [(random.randint(0, WIDTH), random.randint(0, HEIGHT),
                       random.choice([1, 1, 2, 3])) for _ in range(STAR_COUNT)]

        self.keys = set()
        self.root.bind("<KeyPress>", self.on_key_press)
        self.root.bind("<KeyRelease>", self.on_key_release)
        self.root.focus_set()

        self.reset_game()
        self.game_loop()

    def reset_game(self):
        self.score = 0
        self.lives = 3
        self.game_over = False
        self.player_x = WIDTH // 2
        self.player_y = HEIGHT - 60
        self.bullets = []          # قائمة [x, y]
        self.enemies = []          # قائمة [x, y]
        self.enemy_bullets = []    # قائمة [x, y]
        self.frame = 0
        self.cooldown = 0
        self.enemy_spawn_timer = 0
        self.update_hud()
        self.canvas.delete("all")

    def update_hud(self):
        hearts = "❤" * max(0, self.lives)
        self.hud.config(text=f"النقاط: {self.score}   |   الأرواح: {hearts}")

    # ============ التحكم ============
    def on_key_press(self, event):
        self.keys.add(event.keysym)
        if event.keysym == "space" and self.game_over:
            self.reset_game()

    def on_key_release(self, event):
        self.keys.discard(event.keysym)

    # ============ التحديث ============
    def update(self):
        if self.game_over:
            return

        self.frame += 1

        # حركة اللاعب
        if "Left" in self.keys or "a" in self.keys:
            self.player_x -= PLAYER_SPEED
        if "Right" in self.keys or "d" in self.keys:
            self.player_x += PLAYER_SPEED
        if "Up" in self.keys or "w" in self.keys:
            self.player_y -= PLAYER_SPEED
        if "Down" in self.keys or "s" in self.keys:
            self.player_y += PLAYER_SPEED

        self.player_x = max(30, min(WIDTH - 30, self.player_x))
        self.player_y = max(HEIGHT // 2, min(HEIGHT - 40, self.player_y))

        # إطلاق النار
        if self.cooldown > 0:
            self.cooldown -= 1
        if "space" in self.keys and self.cooldown == 0:
            self.bullets.append([self.player_x, self.player_y - 25])
            self.cooldown = 8  # تبريد بسيط

        # تحديث النجوم
        new_stars = []
        for sx, sy, speed in self.stars:
            sy += speed
            if sy > HEIGHT:
                sy = 0
                sx = random.randint(0, WIDTH)
            new_stars.append((sx, sy, speed))
        self.stars = new_stars

        # تحديث الرصاصات
        self.bullets = [[x, y - BULLET_SPEED] for x, y in self.bullets if y > -10]

        # توليد الأعداء
        self.enemy_spawn_timer += 1
        spawn_interval = max(25, 60 - self.score // 50)
        if self.enemy_spawn_timer >= spawn_interval:
            self.enemy_spawn_timer = 0
            ex = random.randint(30, WIDTH - 30)
            self.enemies.append([ex, -30])

        # حركة الأعداء
        speed_bonus = min(3, self.score // 200)
        new_enemies = []
        for ex, ey in self.enemies:
            ey += ENEMY_SPEED + speed_bonus
            if ey > HEIGHT + 30:
                continue  # خرج من الشاشة
            new_enemies.append([ex, ey])
            # إطلاق نار من العدو (احتمال بسيط)
            if random.random() < 0.008:
                self.enemy_bullets.append([ex, ey + 20])
        self.enemies = new_enemies

        # تحديث رصاصات الأعداء
        self.enemy_bullets = [[x, y + 7] for x, y in self.enemy_bullets if y < HEIGHT + 10]

        # اصطدام رصاصات اللاعب بالأعداء
        remaining_enemies = []
        for ex, ey in self.enemies:
            hit = False
            for i, (bx, by) in enumerate(self.bullets):
                if abs(bx - ex) < 20 and abs(by - ey) < 20:
                    hit = True
                    self.bullets.pop(i)
                    self.score += 10
                    self.update_hud()
                    break
            if not hit:
                remaining_enemies.append([ex, ey])
        self.enemies = remaining_enemies

        # اصطدام رصاصات الأعداء باللاعب
        surviving_enemy_bullets = []
        for bx, by in self.enemy_bullets:
            if abs(bx - self.player_x) < 20 and abs(by - self.player_y) < 20:
                self.lives -= 1
                self.update_hud()
                if self.lives <= 0:
                    self.game_over = True
            else:
                surviving_enemy_bullets.append([bx, by])
        self.enemy_bullets = surviving_enemy_bullets

        # اصطدام الأعداء باللاعب
        for ex, ey in list(self.enemies):
            if abs(ex - self.player_x) < 28 and abs(ey - self.player_y) < 28:
                self.enemies.remove([ex, ey])
                self.lives -= 1
                self.update_hud()
                if self.lives <= 0:
                    self.game_over = True

    # ============ الرسم ============
    def draw(self):
        self.canvas.delete("all")

        # النجوم
        for sx, sy, speed in self.stars:
            color = "#ffffff" if speed >= 3 else "#8888aa" if speed == 2 else "#444466"
            self.canvas.create_oval(sx, sy, sx + speed, sy + speed, fill=color, outline="")

        # رصاصات اللاعب
        for bx, by in self.bullets:
            self.canvas.create_rectangle(bx - 2, by - 8, bx + 2, by + 8,
                                         fill="#00ffff", outline="")

        # رصاصات الأعداء
        for bx, by in self.enemy_bullets:
            self.canvas.create_oval(bx - 4, by - 4, bx + 4, by + 4,
                                    fill="#ff4444", outline="")

        # الأعداء
        for ex, ey in self.enemies:
            self.canvas.create_polygon(
                ex, ey + 15, ex - 15, ey - 10, ex, ey - 4, ex + 15, ey - 10,
                fill="#ff3333", outline="#ffaaaa"
            )

        # اللاعب (سفينة فضائية)
        px, py = self.player_x, self.player_y
        self.canvas.create_polygon(
            px, py - 22, px - 18, py + 15, px - 8, py + 10, px + 8, py + 10,
            px + 18, py + 15, fill="#00ff88", outline="#aaffcc"
        )
        # لهب المحرك
        flame_len = 10 + random.randint(0, 6)
        self.canvas.create_polygon(
            px - 6, py + 12, px + 6, py + 12, px, py + 12 + flame_len,
            fill="#ffaa00", outline=""
        )

        # شاشة النهاية
        if self.game_over:
            self.canvas.create_rectangle(0, HEIGHT // 2 - 100, WIDTH, HEIGHT // 2 + 100,
                                         fill="black", outline="")
            self.canvas.create_text(WIDTH // 2, HEIGHT // 2 - 40,
                                    text="💥 انتهت اللعبة!",
                                    fill="red", font=("Arial", 30, "bold"))
            self.canvas.create_text(WIDTH // 2, HEIGHT // 2,
                                    text=f"نقاطك: {self.score}",
                                    fill="white", font=("Arial", 20, "bold"))
            self.canvas.create_text(WIDTH // 2, HEIGHT // 2 + 45,
                                    text="اضغط SPACE للعب من جديد",
                                    fill="yellow", font=("Arial", 15))

    # ============ حلقة اللعبة ============
    def game_loop(self):
        self.update()
        self.draw()
        self.root.after(FPS_DELAY, self.game_loop)


if __name__ == "__main__":
    root = tk.Tk()
    game = SpaceShooter(root)
    root.mainloop()