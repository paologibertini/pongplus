import arcade

class UI:
    def __init__(self, font_name="Arial", size=36):
        self.font_name = font_name
        self.size = size
        self.small_size = size // 2

    def draw_text(self, text, x, y, color=arcade.color.WHITE, center=True):
        if center:
            arcade.Text(text, x, y, color, font_size=self.size, font_name=self.font_name, anchor_x="center", anchor_y="center").draw()
        else:
            arcade.Text(text, x, y, color, font_size=self.size, font_name=self.font_name, anchor_x="left", anchor_y="top").draw()

    def draw_score_bar(self, score1, score2, width, y_pos, color=(200, 200, 200)):
        # Calculate segments for both players (10 segments each)
        segment_width = (width // 3) // 12
        segment_height = 10
        gap = 5
        
        # Player 1 (Left, building from right to left from center)
        center_x = width // 2
        for i in range(10):
            seg_color = arcade.color.GREEN if i < score1 else (50, 50, 50)
            x = center_x - 20 - (i * (segment_width + gap)) - segment_width / 2
            arcade.draw_lrbt_rectangle_filled(x - segment_width/2, x + segment_width/2, y_pos - segment_height/2, y_pos + segment_height/2, seg_color)

        # Player 2 (Right, building from left to right from center)
        for i in range(10):
            seg_color = arcade.color.GREEN if i < score2 else (50, 50, 50)
            x = center_x + 20 + (i * (segment_width + gap)) + segment_width / 2
            arcade.draw_lrbt_rectangle_filled(x - segment_width/2, x + segment_width/2, y_pos - segment_height/2, y_pos + segment_height/2, seg_color)
            
    def draw_event_queue(self, p1_events, p2_events, rect_left, rect_right, rect_bottom, rect_top):
        # Fill background
        arcade.draw_lrbt_rectangle_filled(rect_left, rect_right, rect_bottom, rect_top, (20, 20, 20))
        
        center_x = (rect_left + rect_right) / 2
        y_title = rect_top - 20
        
        # Player 1 Events (Left)
        self.draw_text("P1 EVENTS", center_x - 200, y_title, arcade.color.WHITE, center=True)
        y_offset_p1 = y_title - 30
        for ev in p1_events:
            self.draw_text(f"- {ev}", rect_left + 20, y_offset_p1, (100, 200, 255), center=False)
            y_offset_p1 -= 25

        # Player 2 Events (Right)
        self.draw_text("P2 EVENTS", center_x + 200, y_title, arcade.color.WHITE, center=True)
        y_offset_p2 = y_title - 30
        for ev in p2_events:
            self.draw_text(f"- {ev}", center_x + 20, y_offset_p2, (255, 100, 100), center=False)
            y_offset_p2 -= 25

