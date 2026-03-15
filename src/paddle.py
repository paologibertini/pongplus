import arcade

class Paddle:
    def __init__(self, center_x, center_y, width, height, speed, color=arcade.color.WHITE):
        self.center_x = center_x
        self.center_y = center_y
        self.width = width
        self.height = height
        self.speed = speed
        self.color = color
        self.base_width = width
        self.base_height = height
        self.active_events = []

    def move(self, up, down, min_y, max_y):
        if up and self.top < max_y:
            self.center_y += self.speed
        if down and self.bottom > min_y:
            self.center_y -= self.speed
            
        # Ensure we stay strictly within bounds
        if self.top > max_y:
            self.top = max_y
        if self.bottom < min_y:
            self.bottom = min_y

    @property
    def left(self): return self.center_x - self.width / 2
    @property
    def right(self): return self.center_x + self.width / 2
    @property
    def top(self): return self.center_y + self.height / 2
    @top.setter
    def top(self, value): self.center_y = value - self.height / 2
    @property
    def bottom(self): return self.center_y - self.height / 2
    @bottom.setter
    def bottom(self, value): self.center_y = value + self.height / 2

    def draw(self, is_player1):
        # Draw main paddle body
        arcade.draw_lrbt_rectangle_filled(self.left, self.right, self.bottom, self.top, self.color)
        
        # Draw cannons if powerup is active
        if "Gun" in self.active_events:
            cannon_width = 10
            cannon_height = 4
            color = arcade.color.DARK_GRAY
            
            # Decide cannon offset based on player side
            cannon_x = self.right + cannon_width/2 if is_player1 else self.left - cannon_width/2
            
            # Top cannon
            arcade.draw_lrbt_rectangle_filled(cannon_x - cannon_width/2, cannon_x + cannon_width/2, self.top - 10 - cannon_height/2, self.top - 10 + cannon_height/2, color)
            # Bottom cannon
            arcade.draw_lrbt_rectangle_filled(cannon_x - cannon_width/2, cannon_x + cannon_width/2, self.bottom + 10 - cannon_height/2, self.bottom + 10 + cannon_height/2, color)

    def check_collision(self, ball):
        # Simple AABB collision
        return (self.left < ball.right and
                self.right > ball.left and
                self.bottom < ball.top and
                self.top > ball.bottom)
