import arcade
import os
import wave
import struct
import math
import random
from src.paddle import Paddle
from src.ball import Ball
from src.events import FutureEvents
from src.ui import UI
from src.powerups import GunPowerup, Ammunition, SizePowerup, SizeDownPowerup

class Game(arcade.Window):
    def __init__(self):
        super().__init__(800, 600, "Pong Plus")
        self.WIDTH = 800
        self.HEIGHT = 600
        
        # Coordinate system is bottom-left (0,0)
        # Top 1/3: UI/Scores (500 to 600)
        # Middle 1/3: Play Area (100 to 500)
        # Bottom 1/3: Events/Queue (0 to 100)
        self.PLAY_AREA_BOTTOM = self.HEIGHT // 6
        self.PLAY_AREA_TOP = self.HEIGHT - self.HEIGHT // 6
        
        self.score1 = 0
        self.score2 = 0
        self.MAX_SCORE = 10
        
        self.events = FutureEvents()
        self.ui = UI("Arial", 36)
        
        self.state = "START"
        self.winner = None
        
        self.sounds = self._load_sounds()
        
        # Track keys
        self.up_pressed = False
        self.down_pressed = False
        self.w_pressed = False
        self.s_pressed = False
        self.d_pressed = False
        self.left_pressed = False
        self.num_add_pressed = False
        
        # Timers/State
        self.powerup = None
        self.powerup_timer = 0
        self.ammunitions = []
        
        # Elements initialized in setup
        self.player1 = None
        self.player2 = None
        self.ball = None

    def setup(self):
        paddle_w, paddle_h = 15, 60
        self.player1 = Paddle(30 + paddle_w/2, self.HEIGHT//2, paddle_w, paddle_h, 8)
        self.player2 = Paddle(self.WIDTH - 30 - paddle_w/2, self.HEIGHT//2, paddle_w, paddle_h, 8)
        self.ball = Ball(self.WIDTH//2, self.HEIGHT//2, 8, 5, 5)
        
        self.score1 = 0
        self.score2 = 0
        self.MAX_SCORE = 10
        
        self.events = FutureEvents()
        self.powerup = None
        self.powerup_timer = random.uniform(5, 15)  # Spawn first powerup in 5-15s
        self.ammunitions = []
        
        self.state = "START"
        self.winner = None
        
        # Track keys
        self.up_pressed = False
        self.down_pressed = False
        self.w_pressed = False
        self.s_pressed = False
        self.d_pressed = False
        self.left_pressed = False
        self.num_add_pressed = False

    def _load_sounds(self):
        sounds = {}
        sound_dir = "sounds"
        if not os.path.exists(sound_dir):
            os.makedirs(sound_dir)

        def create_beep_wav(filename, freq, duration):
            filepath = os.path.join(sound_dir, filename)
            if not os.path.exists(filepath):
                sample_rate = 44100
                n_samples = int(duration * sample_rate)
                with wave.open(filepath, 'w') as wav_file:
                    wav_file.setnchannels(1)
                    wav_file.setsampwidth(2)
                    wav_file.setframerate(sample_rate)
                    max_amplitude = 32767
                    for i in range(n_samples):
                        t = float(i) / sample_rate
                        val = int(max_amplitude * math.sin(2 * math.pi * freq * t))
                        data = struct.pack('<h', val)
                        wav_file.writeframesraw(data)
            try:
                snd = arcade.Sound(filepath)
                return snd
            except Exception:
                return None

        sounds['paddle'] = create_beep_wav("paddle.wav", 440, 0.1)
        sounds['wall'] = create_beep_wav("wall.wav", 220, 0.1)
        sounds['score'] = create_beep_wav("score.wav", 880, 0.3)
        sounds['end'] = create_beep_wav("end.wav", 220, 1.0)
        sounds['gun_pickup'] = create_beep_wav("pickup.wav", 600, 0.2)
        sounds['shoot'] = create_beep_wav("shoot.wav", 300, 0.1)
        sounds['hit_ball'] = create_beep_wav("hitball.wav", 150, 0.1)
        sounds['size_pickup'] = create_beep_wav("sizepic.wav", 700, 0.2)
        sounds['size_down_pickup'] = create_beep_wav("sizedown.wav", 200, 0.2)
        return sounds
        
    def on_key_press(self, key, modifiers):
        if key == arcade.key.ENTER and self.state == "START":
            self.start_game()
        elif key == arcade.key.ESCAPE:
            if self.state == "PLAY":
                self.pause_game()
            elif self.state == "PAUSE":
                self.resume_game()
        elif key == arcade.key.R and self.state == "END":
            self.restart_game()
            
        if key == arcade.key.W:
            self.w_pressed = True
        elif key == arcade.key.S:
            self.s_pressed = True
        elif key == arcade.key.UP:
            self.up_pressed = True
        elif key == arcade.key.DOWN:
            self.down_pressed = True
            
        if self.state == "PLAY":
            if key == arcade.key.NUM_ADD:
                self.num_add_pressed = True
                
            elif self.num_add_pressed:
                # GOD MODE SHORTCUTS
                target_player = self.ball.last_hit_by if self.ball.last_hit_by != 0 else 1
                
                if key == arcade.key.NUM_1:
                    # Give Gun
                    if target_player == 1:
                        if "Gun" not in self.player1.active_events:
                            self.player1.active_events.append("Gun")
                    else:
                        if "Gun" not in self.player2.active_events:
                            self.player2.active_events.append("Gun")
                    if self.sounds['gun_pickup']: self.sounds['gun_pickup'].play()
                    
                elif key == arcade.key.NUM_2:
                    # Give Size x2
                    self.ball.radius *= 2
                    self.ball.mass *= 2
                    if target_player == 1:
                        self.player1.active_events.append("Ball x2")
                    else:
                        self.player2.active_events.append("Ball x2")
                    if self.sounds['size_pickup']: self.sounds['size_pickup'].play()
                    
                elif key == arcade.key.NUM_3:
                    # Give Size /2
                    self.ball.radius = max(2.0, self.ball.radius / 2.0)
                    self.ball.mass = max(1.5, self.ball.mass / 2.0)
                    if target_player == 1:
                        self.player1.active_events.append("Ball /2")
                    else:
                        self.player2.active_events.append("Ball /2")
                    if self.sounds['size_down_pickup']: self.sounds['size_down_pickup'].play()

            if key == arcade.key.D and not self.d_pressed:
                self.d_pressed = True
                if "Gun" in self.player1.active_events:
                    self.shoot_ammunition(is_player1=True)
            elif key == arcade.key.LEFT and not self.left_pressed:
                self.left_pressed = True
                if "Gun" in self.player2.active_events:
                    self.shoot_ammunition(is_player1=False)

    def shoot_ammunition(self, is_player1):
        if self.sounds['shoot']:
            self.sounds['shoot'].play()
            
        paddle = self.player1 if is_player1 else self.player2
        # speed is 3x standard ball speed. Approx ball max speed is 5.
        speed_x = 15 if is_player1 else -15
        
        # Shoot from top and bottom cannons
        ammo1 = Ammunition(paddle.right if is_player1 else paddle.left, paddle.top - 10, speed_x, 0)
        ammo2 = Ammunition(paddle.right if is_player1 else paddle.left, paddle.bottom + 10, speed_x, 0)
        self.ammunitions.extend([ammo1, ammo2])

    def on_key_release(self, key, modifiers):
        if key == arcade.key.W:
            self.w_pressed = False
        elif key == arcade.key.S:
            self.s_pressed = False
        elif key == arcade.key.UP:
            self.up_pressed = False
        elif key == arcade.key.DOWN:
            self.down_pressed = False
        elif key == arcade.key.NUM_ADD:
            self.num_add_pressed = False
        elif key == arcade.key.D:
            self.d_pressed = False
        elif key == arcade.key.LEFT:
            self.left_pressed = False

    def on_update(self, delta_time):
        if self.state != "PLAY":
            return

        self.player1.move(self.w_pressed, self.s_pressed, self.PLAY_AREA_BOTTOM, self.PLAY_AREA_TOP)
        self.player2.move(self.up_pressed, self.down_pressed, self.PLAY_AREA_BOTTOM, self.PLAY_AREA_TOP)

        self.ball.move()
        
        # Update Ammunitions
        for ammo in list(self.ammunitions):
            ammo.move()
            # Remove if out of bounds (bottom or sides)
            if ammo.top < 0 or ammo.right < 0 or ammo.left > self.WIDTH:
                self.ammunitions.remove(ammo)
                continue
                
            # Check collisions with ball
            if ammo.check_collision_with_ball(self.ball):
                ammo.falling = True
                if self.sounds['hit_ball']:
                    self.sounds['hit_ball'].play()
                
                # Conservation of Momentum setup (2D Tangent Math)
                dx = self.ball.center_x - ammo.center_x
                dy = self.ball.center_y - ammo.center_y
                distance = math.hypot(dx, dy)
                
                if distance == 0:
                    distance = 1 # avoid ZeroDivisionError
                
                # Normal vector components
                nx = dx / distance
                ny = dy / distance
                
                # Tangent vector components
                tx = -ny
                ty = nx
                
                # Current velocities
                v1x = self.ball.speed_x
                v1y = self.ball.speed_y
                v2x = ammo.speed_x
                v2y = ammo.speed_y
                
                # Dot Product: Velocity along normal and tangent
                dp_norm1 = v1x * nx + v1y * ny
                dp_tan1 = v1x * tx + v1y * ty
                dp_norm2 = v2x * nx + v2y * ny
                dp_tan2 = v2x * tx + v2y * ty
                
                # 1D Elastic Collision on Normal components
                m1 = self.ball.mass
                m2 = ammo.mass
                
                final_dp_norm1 = (dp_norm1 * (m1 - m2) + 2 * m2 * dp_norm2) / (m1 + m2)
                # We intentionally don't update ammo normal velocity since it falls to gravity
                
                # Convert back to Cartesian velocities
                self.ball.speed_x = (tx * dp_tan1) + (nx * final_dp_norm1)
                self.ball.speed_y = (ty * dp_tan1) + (ny * final_dp_norm1)

        # Powerup Spawning
        if self.powerup is None:
            self.powerup_timer -= delta_time
            if self.powerup_timer <= 0:
                spawn_x = random.randint(self.WIDTH // 4, 3 * self.WIDTH // 4)
                spawn_y = random.randint(self.PLAY_AREA_BOTTOM + 50, self.PLAY_AREA_TOP - 50)
                powerup_choice = random.choice([0, 1, 2])
                if powerup_choice == 0:
                    self.powerup = GunPowerup(spawn_x, spawn_y)
                elif powerup_choice == 1:
                    self.powerup = SizePowerup(spawn_x, spawn_y)
                else:
                    self.powerup = SizeDownPowerup(spawn_x, spawn_y)
                
        # Powerup Collision
        if self.powerup and self.powerup.active:
            if self.powerup.check_collision(self.ball):
                is_gun = isinstance(self.powerup, GunPowerup)
                is_size_up = isinstance(self.powerup, SizePowerup)
                is_size_down = isinstance(self.powerup, SizeDownPowerup)
                
                self.powerup.active = False
                self.powerup = None # consume powerup
                self.powerup_timer = random.uniform(20, 30) # time to next spawn
                
                if is_gun and self.sounds['gun_pickup']:
                    self.sounds['gun_pickup'].play()
                elif is_size_up and self.sounds['size_pickup']:
                    self.sounds['size_pickup'].play()
                elif is_size_down and self.sounds['size_down_pickup']:
                    self.sounds['size_down_pickup'].play()
                
                # Apply Powerup Effects
                if is_gun:
                    if self.ball.last_hit_by == 1:
                        if "Gun" not in self.player1.active_events:
                            self.player1.active_events.append("Gun")
                    elif self.ball.last_hit_by == 2:
                        if "Gun" not in self.player2.active_events:
                            self.player2.active_events.append("Gun")
                elif is_size_up:
                    # Size powerup effect
                    self.ball.radius *= 2
                    self.ball.mass *= 2
                    if self.ball.last_hit_by == 1:
                        self.player1.active_events.append("Ball x2")
                    elif self.ball.last_hit_by == 2:
                        self.player2.active_events.append("Ball x2")
                elif is_size_down:
                    # Size down effect (with minimums)
                    self.ball.radius = max(2.0, self.ball.radius / 2.0)
                    self.ball.mass = max(1.5, self.ball.mass / 2.0)
                    if self.ball.last_hit_by == 1:
                        self.player1.active_events.append("Ball /2")
                    elif self.ball.last_hit_by == 2:
                        self.player2.active_events.append("Ball /2")

        # Wall collisions (Top/Bottom of play area)
        if self.ball.top >= self.PLAY_AREA_TOP:
            self.ball.top = self.PLAY_AREA_TOP
            self.ball.bounce_y()
            if self.sounds['wall']:
                self.sounds['wall'].play()
        elif self.ball.bottom <= self.PLAY_AREA_BOTTOM:
            self.ball.bottom = self.PLAY_AREA_BOTTOM
            self.ball.bounce_y()
            if self.sounds['wall']:
                self.sounds['wall'].play()

        # Score calculations
        if self.ball.left < 0:
            self.score2 += 1
            if self.sounds['score']:
                self.sounds['score'].play()
            self._handle_score()
        elif self.ball.right > self.WIDTH:
            self.score1 += 1
            if self.sounds['score']:
                self.sounds['score'].play()
            self._handle_score()

        # Paddle collisions
        if self.player1.check_collision(self.ball) and self.ball.speed_x < 0:
            self.ball.left = self.player1.right
            self.ball.bounce_x()
            self.ball.last_hit_by = 1
            if self.sounds['paddle']:
                self.sounds['paddle'].play()
            
        if self.player2.check_collision(self.ball) and self.ball.speed_x > 0:
            self.ball.right = self.player2.left
            self.ball.bounce_x()
            self.ball.last_hit_by = 2
            if self.sounds['paddle']:
                self.sounds['paddle'].play()

        # Event update
        self.events.check_events(delta_time)

    def _handle_score(self):
        if self.score1 >= self.MAX_SCORE or self.score2 >= self.MAX_SCORE:
            self.end_game()
        else:
            self.ball.reset(self.WIDTH//2, self.HEIGHT//2, 5)
            self.ball.radius = 8  # Reset radius to normal
            self.ball.mass = 6    # Reset mass to normal
            self.ball.last_hit_by = 0 # reset last hitter
            # Intentionally NOT resetting players' active events
            self.ammunitions = []

    def on_draw(self):
        self.clear()
        
        # Draw bounds guidelines
        arcade.draw_line(0, self.PLAY_AREA_TOP, self.WIDTH, self.PLAY_AREA_TOP, arcade.color.GRAY, 1)
        arcade.draw_line(0, self.PLAY_AREA_BOTTOM, self.WIDTH, self.PLAY_AREA_BOTTOM, arcade.color.GRAY, 1)

        if self.state == "START":
            self.ui.draw_text("PONG PLUS", self.WIDTH//2, 400)
            self.ui.draw_text("Press ENTER to Start", self.WIDTH//2, 550)
        elif self.state == "PLAY" or self.state == "PAUSE":
            self.player1.draw(is_player1=True)
            self.player2.draw(is_player1=False)
            
            if self.powerup and self.powerup.active:
                self.powerup.draw()
                
            for ammo in self.ammunitions:
                ammo.draw()
                
            self.ball.draw()
            
            # Use top area for score UI
            self.ui.draw_score_bar(self.score1, self.score2, self.WIDTH, 550)
            
            # Use bottom area for event UI (0 to 100 approx)
            self.ui.draw_event_queue(self.player1.active_events, self.player2.active_events, 0, self.WIDTH, 0, self.PLAY_AREA_BOTTOM)

            if self.state == "PAUSE":
                self.ui.draw_text("PAUSED", self.WIDTH//2, self.HEIGHT//2)
                
        elif self.state == "END":
            self.ui.draw_text("GAME OVER", self.WIDTH//2, 400)
            winner_text = f"Player {'1' if self.score1 >= self.MAX_SCORE else '2'} Wins!"
            self.ui.draw_text(winner_text, self.WIDTH//2, 300)
            self.ui.draw_text("Press R to Restart", self.WIDTH//2, 200)

    def start_game(self): self.state = "PLAY"
    def end_game(self):
        self.state = "END"
        if self.sounds['end']:
            self.sounds['end'].play()
    def pause_game(self): self.state = "PAUSE"
    def resume_game(self): self.state = "PLAY"
    def reset_game(self):
        self.score1 = 0
        self.score2 = 0
        self.ball.reset(self.WIDTH//2, self.HEIGHT//2, 5)
        self.ball.radius = 8
        self.ball.mass = 6
        self.ball.last_hit_by = 0
        self.player1.active_events = []
        self.player2.active_events = []
        self.ammunitions = []
        self.powerup = None
        self.powerup_timer = random.uniform(5, 15)
        self.events = FutureEvents()
    def restart_game(self):
        self.reset_game()
        self.start_game()

