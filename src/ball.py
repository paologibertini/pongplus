import arcade
import random

class Ball:
    def __init__(self, x, y, radius, speed_x, speed_y, color=arcade.color.WHITE):
        self.center_x = x
        self.center_y = y
        self.radius = radius
        self.speed_x = speed_x
        self.speed_y = speed_y
        self.color = color
        self.last_hit_by = 0 # 0=None, 1=Player1, 2=Player2
        self.mass = 6

    @property
    def left(self): return self.center_x - self.radius
    @left.setter
    def left(self, value): self.center_x = value + self.radius
    
    @property
    def right(self): return self.center_x + self.radius
    @right.setter
    def right(self, value): self.center_x = value - self.radius
    
    @property
    def top(self): return self.center_y + self.radius
    @top.setter
    def top(self, value): self.center_y = value - self.radius
    
    @property
    def bottom(self): return self.center_y - self.radius
    @bottom.setter
    def bottom(self, value): self.center_y = value + self.radius

    def move(self):
        self.center_x += self.speed_x
        self.center_y += self.speed_y

    def bounce_y(self):
        self.speed_y *= -1

    def bounce_x(self):
        self.speed_x *= -1
        # Add slight random y variation to prevent infinite loops
        self.speed_y += random.uniform(-0.5, 0.5)

    def draw(self):
        arcade.draw_circle_filled(self.center_x, self.center_y, self.radius, self.color)

    def reset(self, x, y, speed_max):
        self.center_x = x
        self.center_y = y
        self.speed_x = speed_max if random.randint(0, 1) else -speed_max
        self.speed_y = random.uniform(-speed_max*0.8, speed_max*0.8)
