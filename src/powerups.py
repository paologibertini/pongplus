import arcade

class GunPowerup:
    def __init__(self, center_x, center_y):
        self.center_x = center_x
        self.center_y = center_y
        self.width = 40
        self.height = 40
        self.color = arcade.color.BLUE
        self.active = True

    @property
    def left(self): return self.center_x - self.width / 2
    @property
    def right(self): return self.center_x + self.width / 2
    @property
    def top(self): return self.center_y + self.height / 2
    @property
    def bottom(self): return self.center_y - self.height / 2

    def draw(self):
        if not self.active:
            return
            
        # Draw blue sign
        arcade.draw_lrbt_rectangle_filled(self.left, self.right, self.bottom, self.top, self.color)
        
        # Draw a simple gun icon inside (white)
        # Handle of the gun
        arcade.draw_lrbt_rectangle_filled(self.center_x - 5 - 4, self.center_x - 5 + 4, self.center_y - 5 - 7.5, self.center_y - 5 + 7.5, arcade.color.WHITE)
        # Barrel of the gun
        arcade.draw_lrbt_rectangle_filled(self.center_x + 5 - 10, self.center_x + 5 + 10, self.center_y + 5 - 4, self.center_y + 5 + 4, arcade.color.WHITE)

    def check_collision(self, ball):
        if not self.active:
            return False
        # AABB collision check
        return (self.left < ball.right and
                self.right > ball.left and
                self.bottom < ball.top and
                self.top > ball.bottom)


class SizePowerup:
    def __init__(self, center_x, center_y):
        self.center_x = center_x
        self.center_y = center_y
        self.width = 40
        self.height = 40
        self.color = arcade.color.PURPLE
        self.active = True

    @property
    def left(self): return self.center_x - self.width / 2
    @property
    def right(self): return self.center_x + self.width / 2
    @property
    def top(self): return self.center_y + self.height / 2
    @property
    def bottom(self): return self.center_y - self.height / 2

    def draw(self):
        if not self.active:
            return
            
        # Draw purple sign
        arcade.draw_lrbt_rectangle_filled(self.left, self.right, self.bottom, self.top, self.color)
        
        # Draw text "x2" inside
        arcade.Text("x2", self.center_x, self.center_y, arcade.color.WHITE, font_size=16, font_name="Arial", anchor_x="center", anchor_y="center", bold=True).draw()

    def check_collision(self, ball):
        if not self.active:
            return False
        # AABB collision check
        return (self.left < ball.right and
                self.right > ball.left and
                self.bottom < ball.top and
                self.top > ball.bottom)


class SizeDownPowerup:
    def __init__(self, center_x, center_y):
        self.center_x = center_x
        self.center_y = center_y
        self.width = 40
        self.height = 40
        self.color = arcade.color.ORANGE
        self.active = True

    @property
    def left(self): return self.center_x - self.width / 2
    @property
    def right(self): return self.center_x + self.width / 2
    @property
    def top(self): return self.center_y + self.height / 2
    @property
    def bottom(self): return self.center_y - self.height / 2

    def draw(self):
        if not self.active:
            return
            
        # Draw orange sign
        arcade.draw_lrbt_rectangle_filled(self.left, self.right, self.bottom, self.top, self.color)
        
        # Draw text "/2" inside
        arcade.Text("/2", self.center_x, self.center_y, arcade.color.WHITE, font_size=16, font_name="Arial", anchor_x="center", anchor_y="center", bold=True).draw()

    def check_collision(self, ball):
        if not self.active:
            return False
        # AABB collision check
        return (self.left < ball.right and
                self.right > ball.left and
                self.bottom < ball.top and
                self.top > ball.bottom)


class Ammunition:
    def __init__(self, x, y, speed_x, speed_y):
        self.center_x = x
        self.center_y = y
        self.radius = 4
        self.speed_x = speed_x
        self.speed_y = speed_y
        self.color = arcade.color.RED
        self.mass = 1
        self.falling = False
        self.active = True
        self.gravity = 0.5 # downward acceleration when falling

    @property
    def left(self): return self.center_x - self.radius
    @property
    def right(self): return self.center_x + self.radius
    @property
    def top(self): return self.center_y + self.radius
    @property
    def bottom(self): return self.center_y - self.radius

    def move(self):
        if not self.active:
            return
            
        if self.falling:
            # apply gravity, remove horizontal movement
            self.speed_y -= self.gravity
            self.speed_x = 0
            
        self.center_x += self.speed_x
        self.center_y += self.speed_y

    def draw(self):
        if not self.active:
            return
        arcade.draw_circle_filled(self.center_x, self.center_y, self.radius, self.color)

    def check_collision_with_ball(self, ball):
        if not self.active or self.falling:
            return False
            
        # Simple Circle-Circle collision detection
        dx = self.center_x - ball.center_x
        dy = self.center_y - ball.center_y
        distance_squared = dx**2 + dy**2
        
        min_distance = self.radius + ball.radius
        if distance_squared < min_distance**2:
            return True
        return False
