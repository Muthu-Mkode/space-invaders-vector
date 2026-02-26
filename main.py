"""Space Invaders: Vector.

A classic arcade-style shooter built entirely with Python's standard turtle module,
utilizing vector-based geometric graphics. Features include multiple scaling levels,
persistent high score and best time tracking, destructible defensive bunkers,
and a secret algorithmic auto-pilot mode.
"""

import turtle
import time
import random
import os

WIDTH, HEIGHT = 800, 600
FPS = 0.01
MAX_LEVEL = 5


class GameObject(turtle.Turtle):
    """Base class for all renderable game entities.

    Inherits from turtle.Turtle and sets up default rendering properties
    such as animation speed, shape, color, and initial positioning.
    """

    def __init__(self, color, shape, x, y):
        super().__init__()
        self.penup()
        self.speed(0)
        self.color(color)
        self.shape(shape)
        self.goto(x, y)


class Player(GameObject):
    """Represents the user-controlled spaceship."""

    def __init__(self):
        super().__init__("#00FF00", "triangle", 0, -240)
        self.setheading(90)
        self.shapesize(1.2, 1.8)
        self.move_dir = 0
        self.speed_val = 7
        self.lives = 3
        self.auto_pilot = False

    def update(self, enemies, bullet, fire_func):
        """Updates the player's position based on input or auto-pilot logic.

        Args:
            enemies (list): The list of current active enemies.
            bullet (Projectile): The player's assigned projectile.
            fire_func (function): The callback function to fire the projectile.
        """
        if self.auto_pilot and enemies:
            target_enemy = min(enemies, key=lambda e: e.ycor())
            target_x = target_enemy.xcor()

            if self.xcor() < target_x:
                self.setx(self.xcor() + self.speed_val)
            elif self.xcor() > target_x:
                self.setx(self.xcor() - self.speed_val)

            bullet.vel = 25
            if bullet.state == "ready":
                fire_func()
        else:
            bullet.vel = 14
            new_x = self.xcor() + (self.move_dir * self.speed_val)
            if -370 < new_x < 370:
                self.setx(new_x)


class Enemy(GameObject):
    """Represents an alien invader."""

    def __init__(self, x, y, color="red"):
        super().__init__(color, "square", x, y)
        self.shapesize(1.1, 1.1)
        self.direction = 1


class Projectile(GameObject):
    """Represents a bullet fired by the player or an enemy."""

    def __init__(self, color, speed, direction):
        super().__init__(color, "square", 0, -1000)
        self.shapesize(0.2, 0.8)
        self.setheading(direction)
        self.state = "ready"
        self.vel = speed
        self.hideturtle()

    def fire(self, x, y):
        """Fires the projectile from the specified coordinates."""
        if self.state == "ready":
            self.goto(x, y)
            self.showturtle()
            self.state = "fire"

    def update(self):
        """Moves the projectile forward if it is in the active firing state."""
        if self.state == "fire":
            self.forward(self.vel)
            if abs(self.ycor()) > 280:
                self.reset_pos()

    def reset_pos(self):
        """Resets the projectile back to its hidden, ready state."""
        self.hideturtle()
        self.goto(0, -1000)
        self.state = "ready"


class Bunker(GameObject):
    """Represents a defensive shield that degrades upon taking hits."""

    def __init__(self, x, y):
        super().__init__("#555555", "square", x, y)
        self.health = 3
        self.shapesize(1.5, 2.5)

    def hit(self):
        """Processes a hit on the bunker, reducing its health and altering its color.

        Returns:
            bool: True if the bunker is completely destroyed, False otherwise.
        """
        self.health -= 1

        if self.health == 2:
            self.color("#333333")
        elif self.health == 1:
            self.color("#1a1a1a")

        if self.health <= 0:
            self.goto(2000, 2000)
            return True

        return False


class GameManager:
    """Orchestrates the game states, rendering loop, collision detection, and stats."""

    def __init__(self):
        self.screen = turtle.Screen()
        self.screen.bgcolor("#050505")
        self.screen.title("SPACE INVADERS: VECTOR")
        self.screen.setup(WIDTH, HEIGHT)
        self.screen.tracer(0)

        self.player = Player()
        self.player_bullet = Projectile("yellow", 14, 90)
        self.enemy_bullets = [Projectile("white", 5, 270) for _ in range(3)]

        self.enemies = []
        self.bunkers = []

        self.score = 0
        self.level = 1
        self.start_time = 0
        self.high_score = self.load_stat("highscore.txt")
        self.best_time = self.load_stat("best_time.txt", is_time=True)
        self.game_running = False

        self.ui_pen = turtle.Turtle()
        self.ui_pen.hideturtle()
        self.ui_pen.penup()
        self.ui_pen.color("white")

        self.setup_controls()
        self.show_start_menu()

    def load_stat(self, filename, is_time=False):
        """Loads a tracked statistic from a local file.

        Args:
            filename (str): The name of the file to read.
            is_time (bool): Modifies the default return value for time-based stats.

        Returns:
            int: The loaded integer value, or a default fallback if the file is missing.
        """
        if not os.path.exists(filename):
            return 9999 if is_time else 0

        with open(filename, "r") as f:
            try:
                return int(f.read())
            except ValueError:
                return 9999 if is_time else 0

    def save_stats(self, duration, won):
        """Saves high scores and best completion times to local files."""
        if self.score > self.high_score:
            self.high_score = self.score
            with open("highscore.txt", "w") as f:
                f.write(str(self.score))

        if won and duration < self.best_time:
            self.best_time = duration
            with open("best_time.txt", "w") as f:
                f.write(str(duration))

    def setup_controls(self):
        """Binds keyboard inputs to specific game actions."""
        self.screen.listen()
        self.screen.onkeypress(lambda: setattr(self.player, 'move_dir', -1), "Left")
        self.screen.onkeypress(lambda: setattr(self.player, 'move_dir', 1), "Right")
        self.screen.onkeyrelease(lambda: setattr(self.player, 'move_dir', 0), "Left")
        self.screen.onkeyrelease(lambda: setattr(self.player, 'move_dir', 0), "Right")
        self.screen.onkeypress(lambda: self.player_bullet.fire(self.player.xcor(), self.player.ycor() + 20), "space")
        self.screen.onkeypress(self.start_game, "Return")

        # Access the underlying Tkinter canvas to bind complex modifiers like Ctrl+Shift+A
        # In Tkinter, <Control-A> specifically requires Control + Shift + a (because of the capital A)
        canvas = self.screen.getcanvas()
        canvas.bind("<Control-A>", lambda event: self.toggle_secret())

    def toggle_secret(self):
        """Toggles the secret auto-pilot mode for the player."""
        self.player.auto_pilot = not self.player.auto_pilot

    def clear_screen_for_card(self):
        """Hides all game entities to display full-screen UI cards."""
        self.player.hideturtle()
        self.player_bullet.hideturtle()

        for eb in self.enemy_bullets:
            eb.hideturtle()
        for e in self.enemies:
            e.hideturtle()
        for b in self.bunkers:
            b.hideturtle()

        self.screen.update()

    def create_world(self):
        """Generates the enemies and bunkers for the current level."""
        self.player.showturtle()

        for e in self.enemies:
            e.goto(2000, 2000)
        for b in self.bunkers:
            b.goto(2000, 2000)

        self.enemies.clear()
        self.bunkers.clear()

        colors = ["red", "orange", "yellow", "cyan"]
        for row in range(4):
            for col in range(10):
                x = -300 + (col * 65)
                y = 180 - (row * 45)
                self.enemies.append(Enemy(x, y, colors[row % 4]))

        for i in range(4):
            bx = -300 + (i * 200)
            self.bunkers.append(Bunker(bx, -170))

    def show_start_menu(self):
        """Renders the initial start screen with high scores and instructions."""
        self.ui_pen.clear()
        self.ui_pen.goto(0, 50)
        self.ui_pen.write("SPACE INVADERS: VECTOR", align="center", font=("Courier", 32, "bold"))
        self.ui_pen.goto(0, -40)

        best_t_str = f"{self.best_time}s" if self.best_time != 9999 else "N/A"
        self.ui_pen.write(f"BEST TIME: {best_t_str} | HIGH SCORE: {self.high_score}", align="center",
                          font=("Courier", 14, "normal"))

        self.ui_pen.goto(0, -80)
        self.ui_pen.write("Press ENTER to Begin", align="center", font=("Courier", 16, "normal"))
        self.screen.update()

    def start_game(self):
        """Initializes game variables and starts the main game loop."""
        if not self.game_running:
            self.score = 0
            self.level = 1
            self.player.lives = 3
            self.player.goto(0, -240)
            self.start_time = time.time()
            self.create_world()
            self.game_running = True
            self.run_loop()

    def update_hud(self):
        """Refreshes the heads-up display showing score, level, and lives."""
        self.ui_pen.clear()
        self.ui_pen.goto(-380, 260)
        self.ui_pen.write(
            f"SCORE: {self.score}  LVL: {self.level}/{MAX_LEVEL}  LIVES: {self.player.lives}",
            align="left",
            font=("Courier", 12, "bold")
        )

    def run_loop(self):
        """Executes the main game loop, handling movement, collisions, and state changes."""
        while self.game_running:
            time.sleep(FPS)
            self.screen.update()

            self.player.update(
                self.enemies,
                self.player_bullet,
                lambda: self.player_bullet.fire(self.player.xcor(), self.player.ycor() + 20)
            )
            self.player_bullet.update()
            self.update_hud()

            display_lvl = min(self.level, 5)
            base_speed = 0.8 + (display_lvl * 0.3)
            move_down = False

            for enemy in self.enemies:
                enemy.setx(enemy.xcor() + (base_speed * enemy.direction))
                if abs(enemy.xcor()) > 370:
                    move_down = True

                if self.player_bullet.state == "fire" and self.player_bullet.distance(enemy) < 25:
                    self.player_bullet.reset_pos()
                    enemy.goto(2000, 2000)
                    enemy.hideturtle()
                    self.enemies.remove(enemy)
                    self.score += 100
                    break

            if move_down:
                for enemy in self.enemies:
                    enemy.direction *= -1
                    enemy.sety(enemy.ycor() - 25)

            if random.random() < 0.01 + (display_lvl * 0.005):
                if self.enemies:
                    firing_enemy = random.choice(self.enemies)
                    for eb in self.enemy_bullets:
                        if eb.state == "ready":
                            eb.fire(firing_enemy.xcor(), firing_enemy.ycor())
                            break

            for eb in self.enemy_bullets:
                eb.update()
                if eb.distance(self.player) < 25:
                    eb.reset_pos()
                    if not self.player.auto_pilot:
                        self.player.lives -= 1
                        if self.player.lives <= 0:
                            self.end_game("MISSION FAILED", "red", False)

                for b in self.bunkers:
                    if eb.distance(b) < 30:
                        eb.reset_pos()
                        b.hit()
                    if self.player_bullet.distance(b) < 30:
                        self.player_bullet.reset_pos()
                        b.hit()

            if not self.enemies:
                if self.level >= MAX_LEVEL:
                    self.end_game("VICTORY! EARTH SAVED", "#00FF00", True)
                else:
                    self.level += 1
                    self.create_world()

            for enemy in self.enemies:
                if enemy.ycor() < -220:
                    self.end_game("INVASION SUCCESSFUL", "red", False)

    def end_game(self, status, color, won):
        """Halts the game loop, saves stats, and displays the end-game screen."""
        self.game_running = False
        duration = int(time.time() - self.start_time)
        self.save_stats(duration, won)
        self.clear_screen_for_card()

        self.ui_pen.clear()
        self.ui_pen.goto(0, 80)
        self.ui_pen.color(color)
        self.ui_pen.write(status, align="center", font=("Courier", 32, "bold"))
        self.ui_pen.color("white")

        self.ui_pen.goto(0, -40)
        best_t_disp = f"{self.best_time}s" if self.best_time != 9999 else "N/A"
        stats = f"SCORE: {self.score} | BEST: {self.high_score}\nTIME: {duration}s | BEST TIME: {best_t_disp}"
        self.ui_pen.write(stats, align="center", font=("Courier", 18, "normal"))

        self.ui_pen.goto(0, -120)
        self.ui_pen.write("PRESS ENTER TO RESTART", align="center", font=("Courier", 14, "italic"))
        self.screen.update()


if __name__ == "__main__":
    GameManager()
    turtle.done()
