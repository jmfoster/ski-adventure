"""
Ski Adventure: Jonah & James
A SkiFree-style cooperative skiing game

Controls:
- James (Dad): WASD to move, W=fast (french fries), S=slow (pizza), E to jump/trick
- Jonah: Arrow keys to move, UP=fast, DOWN=slow (pizza), Space to jump/trick

Progress through Green Circle, Blue Square, and Black Diamond runs together!
"""

import pygame
import random
import math
from enum import Enum
from dataclasses import dataclass
from typing import List, Optional, Tuple

# Initialize Pygame
pygame.init()
pygame.mixer.init()

# Screen settings
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
FPS = 60

# Colors
WHITE = (255, 255, 255)
SNOW_WHITE = (250, 250, 255)
LIGHT_BLUE = (200, 220, 255)
SKY_BLUE = (135, 206, 235)
DARK_BLUE = (25, 25, 112)
GREEN = (34, 139, 34)
DARK_GREEN = (0, 100, 0)
BROWN = (139, 69, 19)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
RED = (255, 0, 0)
ORANGE = (255, 165, 0)
YELLOW = (255, 215, 0)
GOLD = (255, 215, 0)
BLACK = (0, 0, 0)
LIGHT_GRAY = (200, 200, 200)

# Difficulty settings
class Difficulty(Enum):
    GREEN_CIRCLE = 1
    BLUE_SQUARE = 2
    BLACK_DIAMOND = 3
    DOUBLE_BLACK_DIAMOND = 4
    TRIPLE_BLACK_DIAMOND = 5

DIFFICULTY_SETTINGS = {
    Difficulty.GREEN_CIRCLE: {
        "name": "Green Circle",
        "color": GREEN,
        "symbol": "●",
        "speed_multiplier": 0.6,
        "obstacle_frequency": 0.012,
        "collectible_frequency": 0.02,
        "jump_frequency": 0.006,
        "run_length": 15000,
        "unlock_score": 0,
        "description": "Beginner - Nice and easy!"
    },
    Difficulty.BLUE_SQUARE: {
        "name": "Blue Square",
        "color": DARK_BLUE,
        "symbol": "■",
        "speed_multiplier": 0.85,
        "obstacle_frequency": 0.018,
        "collectible_frequency": 0.018,
        "jump_frequency": 0.01,
        "run_length": 20000,
        "unlock_score": 500,
        "description": "Intermediate - Getting steeper!"
    },
    Difficulty.BLACK_DIAMOND: {
        "name": "Black Diamond",
        "color": BLACK,
        "symbol": "◆",
        "speed_multiplier": 1.1,
        "obstacle_frequency": 0.025,
        "collectible_frequency": 0.015,
        "jump_frequency": 0.012,
        "run_length": 25000,
        "unlock_score": 1500,
        "description": "Expert - Hold on tight!"
    },
    Difficulty.DOUBLE_BLACK_DIAMOND: {
        "name": "Double Black Diamond",
        "color": BLACK,
        "symbol": "◆◆",
        "speed_multiplier": 4.0,
        "obstacle_frequency": 0.06,
        "collectible_frequency": 0.025,
        "jump_frequency": 0.02,
        "run_length": 30000,
        "unlock_score": 3000,
        "description": "INSANE - Blink and you'll miss it!"
    },
    Difficulty.TRIPLE_BLACK_DIAMOND: {
        "name": "Triple Black Diamond",
        "color": BLACK,
        "symbol": "◆◆◆",
        "speed_multiplier": 144.0,
        "obstacle_frequency": 0.18,
        "collectible_frequency": 0.08,
        "jump_frequency": 0.06,
        "run_length": float('inf'),
        "unlock_score": 5000,
        "description": "ENDLESS CHAOS - ESC to survive!"
    }
}


class Skier:
    """Represents a skier (Jonah or James)"""

    def __init__(self, name: str, x: int, color: Tuple[int, int, int],
                 controls: dict, is_child: bool = False):
        self.name = name
        self.x = x
        self.y = SCREEN_HEIGHT * 2 // 3
        self.color = color
        self.controls = controls
        self.is_child = is_child

        # Movement
        self.vx = 0
        self.vy = 0
        self.speed = 5
        self.max_speed = 8 if not is_child else 7

        # State
        self.is_jumping = False
        self.jump_height = 0
        self.jump_velocity = 0
        self.is_crashed = False
        self.crash_timer = 0
        self.invincible = False
        self.invincible_timer = 0

        # Pizza/French fries (stance)
        self.pizza = False  # Snowplow stance
        self.french_fries = False  # Parallel stance - tucking

        # Tricks
        self.doing_trick = False
        self.trick_rotation = 0
        self.trick_type = None
        self.tricks_landed = 0

        # Stats
        self.score = 0
        self.coins_collected = 0
        self.flags_collected = 0
        self.distance = 0

        # Size
        self.width = 20 if not is_child else 16
        self.height = 30 if not is_child else 24

    def handle_input(self, keys):
        """Handle keyboard input for this skier"""
        if self.is_crashed:
            return

        # Horizontal movement
        if keys[self.controls['left']]:
            self.vx = max(self.vx - 0.5, -self.max_speed)
        elif keys[self.controls['right']]:
            self.vx = min(self.vx + 0.5, self.max_speed)
        else:
            # Friction
            self.vx *= 0.92

        # Pizza (move back/down) / French fries (move forward/up)
        if keys[self.controls['down']]:
            self.pizza = True
            self.french_fries = False
            # Move skier down (back) on screen
            self.y = min(SCREEN_HEIGHT - 80, self.y + 3)
        elif keys[self.controls['up']]:
            self.french_fries = True
            self.pizza = False
            # Move skier up (forward) on screen
            self.y = max(100, self.y - 3)
        else:
            self.pizza = False
            self.french_fries = False

        # Jump
        if keys[self.controls['jump']] and not self.is_jumping:
            self.start_jump()

    def start_jump(self):
        """Start a jump"""
        self.is_jumping = True
        self.jump_velocity = 12
        self.jump_height = 0

    def do_trick(self):
        """Perform a trick while in the air"""
        if self.is_jumping and not self.doing_trick and self.jump_height > 20:
            self.doing_trick = True
            self.trick_type = random.choice(["360 Spin", "Backflip", "Helicopter", "Spread Eagle"])
            self.trick_rotation = 0

    def update(self, speed_multiplier: float):
        """Update skier position and state"""
        # Handle crash recovery
        if self.is_crashed:
            self.crash_timer -= 1
            if self.crash_timer <= 0:
                self.is_crashed = False
                self.invincible = True
                self.invincible_timer = 120  # 2 seconds of invincibility
            return

        # Handle invincibility
        if self.invincible:
            self.invincible_timer -= 1
            if self.invincible_timer <= 0:
                self.invincible = False

        # Apply horizontal movement with boundaries
        self.x += self.vx
        self.x = max(50, min(SCREEN_WIDTH - 50, self.x))

        # Handle jumping
        if self.is_jumping:
            self.jump_height += self.jump_velocity
            self.jump_velocity -= 0.8  # Gravity

            # Handle tricks
            if self.doing_trick:
                self.trick_rotation += 15
                if self.trick_rotation >= 360:
                    self.doing_trick = False
                    self.tricks_landed += 1
                    self.score += 100  # Trick bonus

            # Land
            if self.jump_height <= 0:
                self.jump_height = 0
                self.is_jumping = False
                if self.doing_trick:
                    # Failed trick - crash!
                    self.crash()
                self.doing_trick = False
                self.trick_rotation = 0

        # Update distance
        self.distance += 2 * speed_multiplier

    def crash(self):
        """Handle crashing"""
        if not self.invincible:
            self.is_crashed = True
            self.crash_timer = 90  # 1.5 seconds
            self.vx = 0

    def draw(self, screen):
        """Draw the skier"""
        # Calculate actual y position (accounting for jump)
        draw_y = self.y - self.jump_height

        # Flicker when invincible
        if self.invincible and pygame.time.get_ticks() % 100 < 50:
            return

        if self.is_crashed:
            # Draw crashed skier (lying down)
            self._draw_crashed(screen, draw_y)
        else:
            # Draw normal skier
            self._draw_normal(screen, draw_y)

        # Draw name tag
        font = pygame.font.Font(None, 20)
        name_text = font.render(self.name, True, self.color)
        name_rect = name_text.get_rect(center=(self.x, draw_y - self.height - 10))
        screen.blit(name_text, name_rect)

        # Draw trick name if doing trick
        if self.doing_trick and self.trick_type:
            trick_font = pygame.font.Font(None, 24)
            trick_text = trick_font.render(self.trick_type + "!", True, GOLD)
            trick_rect = trick_text.get_rect(center=(self.x, draw_y - self.height - 30))
            screen.blit(trick_text, trick_rect)

    def _draw_normal(self, screen, draw_y):
        """Draw skier in normal skiing pose"""
        # Apply rotation for tricks
        if self.doing_trick:
            # Draw spinning skier
            angle = self.trick_rotation
            center = (self.x, draw_y - self.height // 2)

            # Body (rotated rectangle approximation)
            body_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            pygame.draw.ellipse(body_surf, self.color, (0, 0, self.width, self.height))
            rotated = pygame.transform.rotate(body_surf, angle)
            rect = rotated.get_rect(center=center)
            screen.blit(rotated, rect)
        else:
            # Head
            head_radius = 6 if not self.is_child else 5
            pygame.draw.circle(screen, (255, 220, 177),
                             (self.x, int(draw_y - self.height + head_radius)), head_radius)

            # Helmet
            pygame.draw.arc(screen, self.color,
                          (self.x - head_radius, int(draw_y - self.height),
                           head_radius * 2, head_radius * 2),
                          math.pi, 2 * math.pi, 3)

            # Body
            body_color = self.color
            pygame.draw.rect(screen, body_color,
                           (self.x - self.width // 4, int(draw_y - self.height + head_radius * 2),
                            self.width // 2, self.height // 2))

            # Legs (in skiing stance)
            leg_y = int(draw_y - self.height // 3)
            pygame.draw.line(screen, DARK_GRAY,
                           (self.x - 2, leg_y), (self.x - 6, int(draw_y)), 3)
            pygame.draw.line(screen, DARK_GRAY,
                           (self.x + 2, leg_y), (self.x + 6, int(draw_y)), 3)

            # Skis - pointed forward (up) and angling with movement
            ski_length = 25 if not self.is_child else 20
            ski_spacing = 6 if not self.is_child else 5
            ski_y_bottom = int(draw_y + 2)

            # Angle skis based on horizontal movement (-1 to 1 range, scaled)
            angle = self.vx / self.max_speed * 0.6  # Max ~35 degree turn

            # Calculate ski tip offset based on angle
            tip_offset_x = int(ski_length * angle)

            if self.pizza:
                # Pizza wedge - tips together, tails apart (snowplow)
                pizza_spread = 12 if not self.is_child else 10
                # Left ski angles inward
                pygame.draw.line(screen, DARK_BLUE,
                               (self.x - 2 + tip_offset_x, ski_y_bottom - ski_length),
                               (self.x - pizza_spread, ski_y_bottom), 4)
                # Right ski angles inward
                pygame.draw.line(screen, DARK_BLUE,
                               (self.x + 2 + tip_offset_x, ski_y_bottom - ski_length),
                               (self.x + pizza_spread, ski_y_bottom), 4)
            else:
                # French fries - parallel skis
                # Left ski
                pygame.draw.line(screen, DARK_BLUE,
                               (self.x - ski_spacing + tip_offset_x, ski_y_bottom - ski_length),
                               (self.x - ski_spacing, ski_y_bottom), 3)
                # Right ski
                pygame.draw.line(screen, DARK_BLUE,
                               (self.x + ski_spacing + tip_offset_x, ski_y_bottom - ski_length),
                               (self.x + ski_spacing, ski_y_bottom), 3)

            # Poles
            if not self.is_jumping:
                pygame.draw.line(screen, GRAY,
                               (self.x - self.width // 2, int(draw_y - self.height // 2)),
                               (self.x - self.width, int(draw_y)), 2)
                pygame.draw.line(screen, GRAY,
                               (self.x + self.width // 2, int(draw_y - self.height // 2)),
                               (self.x + self.width, int(draw_y)), 2)

    def _draw_crashed(self, screen, draw_y):
        """Draw crashed skier"""
        # Draw lying down
        pygame.draw.ellipse(screen, self.color,
                          (self.x - self.height // 2, int(draw_y - 10),
                           self.height, self.width // 2))
        # Stars above head
        for i in range(3):
            star_x = self.x - 15 + i * 15
            star_y = draw_y - 30 + math.sin(pygame.time.get_ticks() / 100 + i) * 5
            pygame.draw.polygon(screen, YELLOW,
                              self._star_points(star_x, star_y, 5, 2))

    def _star_points(self, cx, cy, outer_r, inner_r):
        """Generate star polygon points"""
        points = []
        for i in range(10):
            angle = i * math.pi / 5 - math.pi / 2
            r = outer_r if i % 2 == 0 else inner_r
            points.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
        return points

    def get_rect(self):
        """Get collision rectangle"""
        return pygame.Rect(self.x - self.width // 2,
                          self.y - self.jump_height - self.height,
                          self.width, self.height)


class Obstacle:
    """Base class for obstacles"""

    def __init__(self, x: int, y: int, obstacle_type: str):
        self.x = x
        self.y = y
        self.type = obstacle_type
        self.active = True

    def update(self, scroll_speed: float):
        """Move obstacle down the screen"""
        self.y += scroll_speed
        if self.y > SCREEN_HEIGHT + 100:
            self.active = False

    def draw(self, screen):
        """Draw the obstacle"""
        pass

    def get_rect(self):
        """Get collision rectangle"""
        return pygame.Rect(self.x - 15, self.y - 15, 30, 30)


class Tree(Obstacle):
    """Pine tree obstacle"""

    def __init__(self, x: int, y: int, size: str = "medium"):
        super().__init__(x, y, "tree")
        self.size = size
        sizes = {"small": 0.7, "medium": 1.0, "large": 1.3}
        self.scale = sizes.get(size, 1.0)

    def draw(self, screen):
        # Tree trunk
        trunk_width = int(8 * self.scale)
        trunk_height = int(15 * self.scale)
        pygame.draw.rect(screen, BROWN,
                        (self.x - trunk_width // 2, int(self.y - trunk_height),
                         trunk_width, trunk_height))

        # Tree layers (triangles)
        for i in range(3):
            layer_y = self.y - trunk_height - i * int(20 * self.scale)
            layer_width = int((40 - i * 10) * self.scale)
            layer_height = int(25 * self.scale)
            points = [
                (self.x, layer_y - layer_height),
                (self.x - layer_width // 2, layer_y),
                (self.x + layer_width // 2, layer_y)
            ]
            pygame.draw.polygon(screen, DARK_GREEN, points)
            pygame.draw.polygon(screen, GREEN, points, 2)

        # Snow on top
        pygame.draw.circle(screen, WHITE, (self.x, int(self.y - trunk_height - 55 * self.scale)), int(5 * self.scale))

    def get_rect(self):
        return pygame.Rect(self.x - int(15 * self.scale),
                          int(self.y - 60 * self.scale),
                          int(30 * self.scale), int(60 * self.scale))


class Rock(Obstacle):
    """Rock obstacle"""

    def __init__(self, x: int, y: int):
        super().__init__(x, y, "rock")
        self.shape = random.randint(0, 2)

    def draw(self, screen):
        if self.shape == 0:
            # Round rock
            pygame.draw.ellipse(screen, GRAY, (self.x - 20, self.y - 15, 40, 30))
            pygame.draw.ellipse(screen, DARK_GRAY, (self.x - 20, self.y - 15, 40, 30), 2)
            # Snow cap
            pygame.draw.arc(screen, WHITE, (self.x - 15, self.y - 18, 30, 20),
                          math.pi * 0.8, math.pi * 2.2, 3)
        elif self.shape == 1:
            # Jagged rock
            points = [(self.x - 20, self.y), (self.x - 10, self.y - 25),
                     (self.x + 5, self.y - 15), (self.x + 20, self.y - 20),
                     (self.x + 15, self.y)]
            pygame.draw.polygon(screen, GRAY, points)
            pygame.draw.polygon(screen, DARK_GRAY, points, 2)
        else:
            # Boulder cluster
            pygame.draw.circle(screen, GRAY, (self.x - 10, self.y - 10), 15)
            pygame.draw.circle(screen, GRAY, (self.x + 10, self.y - 8), 12)
            pygame.draw.circle(screen, DARK_GRAY, (self.x - 10, self.y - 10), 15, 2)

    def get_rect(self):
        return pygame.Rect(self.x - 20, self.y - 25, 40, 25)


class Mogul(Obstacle):
    """Snow mogul - slows down but doesn't crash"""

    def __init__(self, x: int, y: int):
        super().__init__(x, y, "mogul")

    def draw(self, screen):
        # Draw bumpy snow mound
        pygame.draw.ellipse(screen, LIGHT_BLUE, (self.x - 25, self.y - 10, 50, 20))
        pygame.draw.ellipse(screen, WHITE, (self.x - 20, self.y - 8, 40, 15))
        # Highlight
        pygame.draw.arc(screen, SNOW_WHITE, (self.x - 15, self.y - 12, 30, 15),
                       math.pi, 2 * math.pi, 2)

    def get_rect(self):
        return pygame.Rect(self.x - 25, self.y - 10, 50, 20)


class JumpRamp(Obstacle):
    """Jump ramp for tricks"""

    def __init__(self, x: int, y: int):
        super().__init__(x, y, "ramp")

    def draw(self, screen):
        # Ramp shape
        points = [(self.x - 30, self.y),
                 (self.x - 30, self.y - 5),
                 (self.x + 20, self.y - 25),
                 (self.x + 30, self.y - 25),
                 (self.x + 30, self.y)]
        pygame.draw.polygon(screen, LIGHT_BLUE, points)
        pygame.draw.polygon(screen, DARK_BLUE, points, 2)

        # Snow texture
        pygame.draw.line(screen, WHITE, (self.x - 20, self.y - 5), (self.x + 25, self.y - 23), 2)

        # Jump indicator
        font = pygame.font.Font(None, 20)
        text = font.render("JUMP!", True, ORANGE)
        screen.blit(text, (self.x - 20, self.y - 45))

    def get_rect(self):
        return pygame.Rect(self.x - 30, self.y - 25, 60, 25)


class Collectible:
    """Base class for collectibles"""

    def __init__(self, x: int, y: int, collectible_type: str, value: int):
        self.x = x
        self.y = y
        self.type = collectible_type
        self.value = value
        self.active = True
        self.bob_offset = random.random() * math.pi * 2

    def update(self, scroll_speed: float):
        self.y += scroll_speed
        if self.y > SCREEN_HEIGHT + 100:
            self.active = False

    def draw(self, screen):
        pass

    def get_rect(self):
        return pygame.Rect(self.x - 12, self.y - 12, 24, 24)


class Coin(Collectible):
    """Coin collectible"""

    def __init__(self, x: int, y: int):
        super().__init__(x, y, "coin", 10)

    def draw(self, screen):
        # Bobbing animation
        bob = math.sin(pygame.time.get_ticks() / 200 + self.bob_offset) * 3
        y = self.y + bob

        # Gold coin
        pygame.draw.circle(screen, GOLD, (self.x, int(y)), 12)
        pygame.draw.circle(screen, YELLOW, (self.x, int(y)), 12, 2)
        pygame.draw.circle(screen, ORANGE, (self.x - 2, int(y - 2)), 8, 1)

        # Dollar sign
        font = pygame.font.Font(None, 18)
        text = font.render("$", True, ORANGE)
        text_rect = text.get_rect(center=(self.x, int(y)))
        screen.blit(text, text_rect)


class Flag(Collectible):
    """Slalom flag collectible"""

    def __init__(self, x: int, y: int, color: Tuple[int, int, int] = RED):
        super().__init__(x, y, "flag", 25)
        self.flag_color = color

    def draw(self, screen):
        # Pole
        pygame.draw.line(screen, DARK_GRAY, (self.x, self.y), (self.x, self.y - 40), 3)

        # Flag waving
        wave = math.sin(pygame.time.get_ticks() / 150 + self.bob_offset) * 3
        flag_points = [
            (self.x, self.y - 40),
            (self.x + 20 + wave, self.y - 35),
            (self.x + 18 + wave, self.y - 25),
            (self.x, self.y - 20)
        ]
        pygame.draw.polygon(screen, self.flag_color, flag_points)


class PowerUp(Collectible):
    """Special power-up items"""

    def __init__(self, x: int, y: int, power_type: str):
        values = {"shield": 0, "speed": 0, "magnet": 0}
        super().__init__(x, y, power_type, values.get(power_type, 0))
        self.power_type = power_type

    def draw(self, screen):
        bob = math.sin(pygame.time.get_ticks() / 200 + self.bob_offset) * 3
        y = self.y + bob

        # Draw based on type
        if self.power_type == "shield":
            # Blue shield icon
            pygame.draw.circle(screen, LIGHT_BLUE, (self.x, int(y)), 15)
            pygame.draw.circle(screen, DARK_BLUE, (self.x, int(y)), 15, 3)
            pygame.draw.polygon(screen, DARK_BLUE, [
                (self.x, int(y - 8)),
                (self.x - 6, int(y + 2)),
                (self.x, int(y + 8)),
                (self.x + 6, int(y + 2))
            ])
        elif self.power_type == "speed":
            # Yellow lightning bolt
            pygame.draw.circle(screen, YELLOW, (self.x, int(y)), 15)
            pygame.draw.polygon(screen, ORANGE, [
                (self.x - 2, int(y - 10)),
                (self.x + 6, int(y - 2)),
                (self.x, int(y)),
                (self.x + 2, int(y + 10)),
                (self.x - 6, int(y + 2)),
                (self.x, int(y))
            ])


class CoopBonus:
    """Bonus area that requires both skiers"""

    def __init__(self, x: int, y: int, width: int = 150):
        self.x = x
        self.y = y
        self.width = width
        self.height = 60
        self.active = True
        self.james_inside = False
        self.jonah_inside = False
        self.triggered = False
        self.bonus_value = 200

    def update(self, scroll_speed: float):
        self.y += scroll_speed
        if self.y > SCREEN_HEIGHT + 100:
            self.active = False

    def check_skiers(self, james_rect, jonah_rect):
        """Check if both skiers are in the bonus zone"""
        zone_rect = self.get_rect()
        self.james_inside = zone_rect.colliderect(james_rect)
        self.jonah_inside = zone_rect.colliderect(jonah_rect)

        if self.james_inside and self.jonah_inside and not self.triggered:
            self.triggered = True
            return self.bonus_value
        return 0

    def draw(self, screen):
        # Draw co-op zone
        color = GREEN if (self.james_inside and self.jonah_inside) else GOLD if (self.james_inside or self.jonah_inside) else ORANGE

        # Zone outline
        pygame.draw.rect(screen, color,
                        (self.x - self.width // 2, self.y - self.height // 2,
                         self.width, self.height), 3)

        # Dashed lines
        dash_length = 10
        for i in range(0, self.width, dash_length * 2):
            pygame.draw.line(screen, color,
                           (self.x - self.width // 2 + i, self.y),
                           (self.x - self.width // 2 + i + dash_length, self.y), 2)

        # Label
        font = pygame.font.Font(None, 24)
        if not self.triggered:
            label = "TEAM BONUS!" if not (self.james_inside and self.jonah_inside) else "GOT IT!"
            text = font.render(label, True, color)
        else:
            text = font.render(f"+{self.bonus_value}!", True, GREEN)
        text_rect = text.get_rect(center=(self.x, self.y - self.height // 2 - 15))
        screen.blit(text, text_rect)

        # Show who's inside
        indicator_font = pygame.font.Font(None, 18)
        if self.james_inside:
            james_text = indicator_font.render("James ✓", True, GREEN)
            screen.blit(james_text, (self.x - self.width // 2 + 5, self.y + 5))
        if self.jonah_inside:
            jonah_text = indicator_font.render("Jonah ✓", True, GREEN)
            screen.blit(jonah_text, (self.x + self.width // 2 - 55, self.y + 5))

    def get_rect(self):
        return pygame.Rect(self.x - self.width // 2, self.y - self.height // 2,
                          self.width, self.height)


class SkiGame:
    """Main game class"""

    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Ski Adventure: Jonah & James")
        self.clock = pygame.time.Clock()

        # Game state
        self.state = "menu"  # menu, playing, paused, level_complete, game_over
        self.difficulty = Difficulty.GREEN_CIRCLE
        self.unlocked_difficulties = set(Difficulty)

        # High scores
        self.high_scores = {d: 0 for d in Difficulty}
        self.total_score = 0

        # Create skiers
        self.james = Skier(
            "James",
            SCREEN_WIDTH // 2 - 60,
            (30, 100, 200),  # Blue jacket
            {
                'left': pygame.K_a,
                'right': pygame.K_d,
                'up': pygame.K_w,
                'down': pygame.K_s,
                'jump': pygame.K_e
            },
            is_child=False
        )

        self.jonah = Skier(
            "Jonah",
            SCREEN_WIDTH // 2 + 60,
            (200, 50, 50),  # Red jacket
            {
                'left': pygame.K_LEFT,
                'right': pygame.K_RIGHT,
                'up': pygame.K_UP,
                'down': pygame.K_DOWN,
                'jump': pygame.K_SPACE
            },
            is_child=True
        )

        # Game objects
        self.obstacles: List[Obstacle] = []
        self.collectibles: List[Collectible] = []
        self.coop_zones: List[CoopBonus] = []

        # Scroll and progress
        self.scroll_speed = 5
        self.distance_traveled = 0
        self.run_length = 3000

        # Visual effects
        self.snow_particles = []
        self.score_popups = []

        # Initialize snow
        self._init_snow()

    def _init_snow(self):
        """Initialize snow particles"""
        for _ in range(50):
            self.snow_particles.append({
                'x': random.randint(0, SCREEN_WIDTH),
                'y': random.randint(0, SCREEN_HEIGHT),
                'speed': random.uniform(1, 3),
                'size': random.randint(2, 4)
            })

    def reset_run(self):
        """Reset for a new run"""
        self.james.score = 0
        self.james.coins_collected = 0
        self.james.flags_collected = 0
        self.james.distance = 0
        self.james.x = SCREEN_WIDTH // 2 - 60
        self.james.is_crashed = False
        self.james.is_jumping = False

        self.jonah.score = 0
        self.jonah.coins_collected = 0
        self.jonah.flags_collected = 0
        self.jonah.distance = 0
        self.jonah.x = SCREEN_WIDTH // 2 + 60
        self.jonah.is_crashed = False
        self.jonah.is_jumping = False

        self.obstacles.clear()
        self.collectibles.clear()
        self.coop_zones.clear()
        self.score_popups.clear()

        settings = DIFFICULTY_SETTINGS[self.difficulty]
        self.scroll_speed = 5 * settings["speed_multiplier"]
        self.run_length = settings["run_length"]
        self.distance_traveled = 0

    def spawn_objects(self):
        """Spawn obstacles and collectibles"""
        settings = DIFFICULTY_SETTINGS[self.difficulty]

        # Spawn obstacles
        if random.random() < settings["obstacle_frequency"]:
            x = random.randint(100, SCREEN_WIDTH - 100)
            obstacle_type = random.choices(
                ["tree", "rock", "mogul"],
                weights=[0.5, 0.3, 0.2]
            )[0]

            if obstacle_type == "tree":
                size = random.choice(["small", "medium", "large"])
                self.obstacles.append(Tree(x, -100, size))
            elif obstacle_type == "rock":
                self.obstacles.append(Rock(x, -50))
            else:
                self.obstacles.append(Mogul(x, -50))

        # Spawn jump ramps
        if random.random() < settings["jump_frequency"]:
            x = random.randint(150, SCREEN_WIDTH - 150)
            self.obstacles.append(JumpRamp(x, -50))

        # Spawn collectibles
        if random.random() < settings["collectible_frequency"]:
            x = random.randint(100, SCREEN_WIDTH - 100)
            if random.random() < 0.7:
                self.collectibles.append(Coin(x, -50))
            else:
                color = random.choice([RED, DARK_BLUE, GREEN])
                self.collectibles.append(Flag(x, -80, color))

        # Spawn co-op zones (less frequently)
        if random.random() < 0.003:
            x = random.randint(200, SCREEN_WIDTH - 200)
            self.coop_zones.append(CoopBonus(x, -100))

    def check_collisions(self):
        """Check collisions between skiers and objects"""
        for skier in [self.james, self.jonah]:
            if skier.is_crashed or skier.is_jumping:
                continue

            skier_rect = skier.get_rect()

            # Check obstacles
            for obstacle in self.obstacles:
                if not obstacle.active:
                    continue

                if skier_rect.colliderect(obstacle.get_rect()):
                    if isinstance(obstacle, JumpRamp):
                        # Hit a ramp - auto jump!
                        if not skier.is_jumping:
                            skier.start_jump()
                            skier.jump_velocity = 15  # Bigger jump from ramp
                    elif isinstance(obstacle, Mogul):
                        # Moguls slow you down
                        skier.vx *= 0.5
                    else:
                        # Crash into tree or rock
                        skier.crash()
                        self.add_score_popup(skier.x, skier.y, "CRASH!", RED)

            # Check collectibles
            for collectible in self.collectibles:
                if not collectible.active:
                    continue

                if skier_rect.colliderect(collectible.get_rect()):
                    collectible.active = False
                    skier.score += collectible.value

                    if isinstance(collectible, Coin):
                        skier.coins_collected += 1
                        self.add_score_popup(collectible.x, collectible.y, f"+{collectible.value}", GOLD)
                    elif isinstance(collectible, Flag):
                        skier.flags_collected += 1
                        self.add_score_popup(collectible.x, collectible.y, f"+{collectible.value}", GREEN)

        # Check co-op zones
        for zone in self.coop_zones:
            if zone.active and not zone.triggered:
                bonus = zone.check_skiers(self.james.get_rect(), self.jonah.get_rect())
                if bonus > 0:
                    self.james.score += bonus // 2
                    self.jonah.score += bonus // 2
                    self.add_score_popup(zone.x, zone.y, f"TEAMWORK +{bonus}!", GREEN)

    def add_score_popup(self, x: int, y: int, text: str, color):
        """Add a floating score popup"""
        self.score_popups.append({
            'x': x, 'y': y, 'text': text, 'color': color,
            'timer': 60, 'vy': -2
        })

    def update(self):
        """Update game state"""
        if self.state != "playing":
            return

        keys = pygame.key.get_pressed()

        # Handle input
        self.james.handle_input(keys)
        self.jonah.handle_input(keys)

        # Check for trick input
        if keys[pygame.K_e] and self.james.is_jumping:
            self.james.do_trick()
        if keys[pygame.K_SPACE] and self.jonah.is_jumping:
            self.jonah.do_trick()

        settings = DIFFICULTY_SETTINGS[self.difficulty]

        # Update skiers
        self.james.update(settings["speed_multiplier"])
        self.jonah.update(settings["speed_multiplier"])

        # Update objects
        for obstacle in self.obstacles:
            obstacle.update(self.scroll_speed)
        for collectible in self.collectibles:
            collectible.update(self.scroll_speed)
        for zone in self.coop_zones:
            zone.update(self.scroll_speed)

        # Remove inactive objects
        self.obstacles = [o for o in self.obstacles if o.active]
        self.collectibles = [c for c in self.collectibles if c.active]
        self.coop_zones = [z for z in self.coop_zones if z.active]

        # Update score popups
        for popup in self.score_popups:
            popup['y'] += popup['vy']
            popup['timer'] -= 1
        self.score_popups = [p for p in self.score_popups if p['timer'] > 0]

        # Update snow
        for particle in self.snow_particles:
            particle['y'] += self.scroll_speed * 0.5
            particle['x'] += random.uniform(-0.5, 0.5)
            if particle['y'] > SCREEN_HEIGHT:
                particle['y'] = 0
                particle['x'] = random.randint(0, SCREEN_WIDTH)

        # Spawn new objects
        self.spawn_objects()

        # Check collisions
        self.check_collisions()

        # Update distance
        self.distance_traveled += self.scroll_speed

        # Check for level complete
        if self.distance_traveled >= self.run_length:
            self.complete_level()

    def complete_level(self):
        """Handle level completion"""
        self.state = "level_complete"

        # Calculate final score
        combined_score = self.james.score + self.jonah.score

        # Update high score
        if combined_score > self.high_scores[self.difficulty]:
            self.high_scores[self.difficulty] = combined_score

        # Update total score for unlocking
        self.total_score += combined_score

        # Check for unlocks
        for diff in Difficulty:
            if self.total_score >= DIFFICULTY_SETTINGS[diff]["unlock_score"]:
                self.unlocked_difficulties.add(diff)

    def draw_background(self):
        """Draw the ski slope background"""
        # Gradient sky to snow
        for y in range(SCREEN_HEIGHT):
            ratio = y / SCREEN_HEIGHT
            color = (
                int(SKY_BLUE[0] * (1 - ratio) + SNOW_WHITE[0] * ratio),
                int(SKY_BLUE[1] * (1 - ratio) + SNOW_WHITE[1] * ratio),
                int(SKY_BLUE[2] * (1 - ratio) + SNOW_WHITE[2] * ratio)
            )
            pygame.draw.line(self.screen, color, (0, y), (SCREEN_WIDTH, y))

        # Snow texture lines
        for i in range(0, SCREEN_HEIGHT, 50):
            offset = (pygame.time.get_ticks() // 50 + i) % 100
            pygame.draw.line(self.screen, LIGHT_BLUE,
                           (0, i + offset), (SCREEN_WIDTH, i + offset), 1)

        # Draw snow particles
        for particle in self.snow_particles:
            pygame.draw.circle(self.screen, WHITE,
                             (int(particle['x']), int(particle['y'])),
                             particle['size'])

        # Trail markers on sides
        for y in range(0, SCREEN_HEIGHT, 100):
            offset = (pygame.time.get_ticks() // 30) % 100
            marker_y = (y + offset) % SCREEN_HEIGHT
            # Left markers
            pygame.draw.rect(self.screen, ORANGE, (20, marker_y, 10, 30))
            # Right markers
            pygame.draw.rect(self.screen, ORANGE, (SCREEN_WIDTH - 30, marker_y, 10, 30))

    def draw_hud(self):
        """Draw the heads-up display"""
        font = pygame.font.Font(None, 28)
        small_font = pygame.font.Font(None, 22)

        # Draw difficulty indicator
        settings = DIFFICULTY_SETTINGS[self.difficulty]
        diff_text = font.render(f"{settings['symbol']} {settings['name']}", True, settings['color'])
        self.screen.blit(diff_text, (SCREEN_WIDTH // 2 - diff_text.get_width() // 2, 10))

        # Progress bar
        progress = min(1.0, self.distance_traveled / self.run_length)
        bar_width = 200
        bar_height = 15
        bar_x = SCREEN_WIDTH // 2 - bar_width // 2
        bar_y = 40
        pygame.draw.rect(self.screen, DARK_GRAY, (bar_x, bar_y, bar_width, bar_height))
        pygame.draw.rect(self.screen, GREEN, (bar_x, bar_y, int(bar_width * progress), bar_height))
        pygame.draw.rect(self.screen, BLACK, (bar_x, bar_y, bar_width, bar_height), 2)

        # Finish flag at end
        pygame.draw.polygon(self.screen, RED, [
            (bar_x + bar_width + 5, bar_y),
            (bar_x + bar_width + 20, bar_y + 5),
            (bar_x + bar_width + 5, bar_y + 10)
        ])
        pygame.draw.line(self.screen, BLACK,
                        (bar_x + bar_width + 5, bar_y),
                        (bar_x + bar_width + 5, bar_y + bar_height), 2)

        # James stats (left side)
        pygame.draw.rect(self.screen, (0, 0, 0, 128), (10, 70, 150, 100))
        james_title = font.render("James (Dad)", True, self.james.color)
        self.screen.blit(james_title, (15, 75))

        james_score = small_font.render(f"Score: {self.james.score}", True, WHITE)
        james_coins = small_font.render(f"Coins: {self.james.coins_collected}", True, GOLD)
        james_flags = small_font.render(f"Flags: {self.james.flags_collected}", True, RED)
        james_tricks = small_font.render(f"Tricks: {self.james.tricks_landed}", True, ORANGE)

        self.screen.blit(james_score, (15, 100))
        self.screen.blit(james_coins, (15, 120))
        self.screen.blit(james_flags, (85, 120))
        self.screen.blit(james_tricks, (15, 140))

        # Jonah stats (right side)
        pygame.draw.rect(self.screen, (0, 0, 0, 128), (SCREEN_WIDTH - 160, 70, 150, 100))
        jonah_title = font.render("Jonah (6)", True, self.jonah.color)
        self.screen.blit(jonah_title, (SCREEN_WIDTH - 155, 75))

        jonah_score = small_font.render(f"Score: {self.jonah.score}", True, WHITE)
        jonah_coins = small_font.render(f"Coins: {self.jonah.coins_collected}", True, GOLD)
        jonah_flags = small_font.render(f"Flags: {self.jonah.flags_collected}", True, RED)
        jonah_tricks = small_font.render(f"Tricks: {self.jonah.tricks_landed}", True, ORANGE)

        self.screen.blit(jonah_score, (SCREEN_WIDTH - 155, 100))
        self.screen.blit(jonah_coins, (SCREEN_WIDTH - 155, 120))
        self.screen.blit(jonah_flags, (SCREEN_WIDTH - 85, 120))
        self.screen.blit(jonah_tricks, (SCREEN_WIDTH - 155, 140))

        # Combined score
        combined = self.james.score + self.jonah.score
        combined_text = font.render(f"Team Score: {combined}", True, GOLD)
        combined_rect = combined_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30))
        pygame.draw.rect(self.screen, (0, 0, 0, 180), combined_rect.inflate(20, 10))
        self.screen.blit(combined_text, combined_rect)

        # Controls reminder
        controls_font = pygame.font.Font(None, 18)
        james_controls = controls_font.render("James: WASD + E", True, LIGHT_GRAY)
        jonah_controls = controls_font.render("Jonah: Arrows + SPACE", True, LIGHT_GRAY)
        self.screen.blit(james_controls, (10, SCREEN_HEIGHT - 40))
        self.screen.blit(jonah_controls, (SCREEN_WIDTH - 145, SCREEN_HEIGHT - 40))

    def draw_score_popups(self):
        """Draw floating score popups"""
        font = pygame.font.Font(None, 24)
        for popup in self.score_popups:
            alpha = min(255, popup['timer'] * 4)
            text = font.render(popup['text'], True, popup['color'])
            self.screen.blit(text, (popup['x'] - text.get_width() // 2, popup['y']))

    def draw_menu(self):
        """Draw the main menu"""
        self.screen.fill(SKY_BLUE)

        # Title
        title_font = pygame.font.Font(None, 56)
        title = title_font.render("SKI ADVENTURE", True, WHITE)
        subtitle_font = pygame.font.Font(None, 36)
        subtitle = subtitle_font.render("Jonah & James", True, GOLD)

        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 20))
        self.screen.blit(subtitle, (SCREEN_WIDTH // 2 - subtitle.get_width() // 2, 65))

        # Difficulty selection - compact layout
        font = pygame.font.Font(None, 28)
        desc_font = pygame.font.Font(None, 18)

        y_start = 110
        box_height = 50
        box_spacing = 55

        for i, diff in enumerate(Difficulty):
            settings = DIFFICULTY_SETTINGS[diff]
            unlocked = diff in self.unlocked_difficulties

            y = y_start + i * box_spacing

            # Box
            box_color = settings['color'] if unlocked else DARK_GRAY
            pygame.draw.rect(self.screen, box_color,
                           (SCREEN_WIDTH // 2 - 180, y, 360, box_height),
                           0 if diff == self.difficulty else 2)

            if diff == self.difficulty:
                pygame.draw.rect(self.screen, WHITE,
                               (SCREEN_WIDTH // 2 - 180, y, 360, box_height), 3)

            # Text
            text_color = WHITE if unlocked else GRAY
            name_text = font.render(f"{settings['symbol']} {settings['name']}", True, text_color)
            self.screen.blit(name_text, (SCREEN_WIDTH // 2 - name_text.get_width() // 2, y + 5))

            if unlocked:
                desc_text = desc_font.render(settings['description'], True, LIGHT_GRAY)
                self.screen.blit(desc_text, (SCREEN_WIDTH // 2 - desc_text.get_width() // 2, y + 30))
            else:
                lock_text = desc_font.render(f"Unlock at {settings['unlock_score']} pts", True, GRAY)
                self.screen.blit(lock_text, (SCREEN_WIDTH // 2 - lock_text.get_width() // 2, y + 30))

        # Instructions at bottom
        inst_font = pygame.font.Font(None, 24)
        instructions = [
            "UP/DOWN = select    ENTER = start    ESC = quit",
            "James: A/D + W/S + E    Jonah: Arrows + SPACE"
        ]

        for i, line in enumerate(instructions):
            text = inst_font.render(line, True, WHITE)
            self.screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, SCREEN_HEIGHT - 60 + i * 25))

        # High score for selected difficulty
        high = self.high_scores[self.difficulty]
        if high > 0:
            high_font = pygame.font.Font(None, 24)
            high_text = high_font.render(f"High Score: {high}", True, GOLD)
            self.screen.blit(high_text, (SCREEN_WIDTH // 2 - high_text.get_width() // 2, SCREEN_HEIGHT - 85))

    def _draw_menu_skiers(self):
        """Draw decorative skiers on menu"""
        # James (left)
        pygame.draw.circle(self.screen, (255, 220, 177), (200, 200), 15)  # Head
        pygame.draw.rect(self.screen, (30, 100, 200), (185, 215, 30, 40))  # Body
        # Skis pointing forward (up)
        pygame.draw.line(self.screen, DARK_BLUE, (194, 230), (194, 260), 3)
        pygame.draw.line(self.screen, DARK_BLUE, (206, 230), (206, 260), 3)

        # Jonah (right)
        pygame.draw.circle(self.screen, (255, 220, 177), (800, 210), 12)  # Head
        pygame.draw.rect(self.screen, (200, 50, 50), (788, 222, 24, 32))  # Body
        # Skis pointing forward (up)
        pygame.draw.line(self.screen, DARK_BLUE, (795, 232), (795, 258), 3)
        pygame.draw.line(self.screen, DARK_BLUE, (805, 232), (805, 258), 3)

    def draw_level_complete(self):
        """Draw level complete screen"""
        # Darken background
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill((0, 0, 0))
        overlay.set_alpha(180)
        self.screen.blit(overlay, (0, 0))

        # Victory text
        title_font = pygame.font.Font(None, 64)
        title = title_font.render("RUN COMPLETE!", True, GOLD)
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 100))

        # Stats
        font = pygame.font.Font(None, 36)
        settings = DIFFICULTY_SETTINGS[self.difficulty]

        diff_text = font.render(f"{settings['symbol']} {settings['name']}", True, settings['color'])
        self.screen.blit(diff_text, (SCREEN_WIDTH // 2 - diff_text.get_width() // 2, 170))

        # Individual scores
        y = 220
        james_header = font.render("James (Dad)", True, self.james.color)
        self.screen.blit(james_header, (200, y))

        jonah_header = font.render("Jonah", True, self.jonah.color)
        self.screen.blit(jonah_header, (600, y))

        small_font = pygame.font.Font(None, 28)
        stats = [
            ("Score", self.james.score, self.jonah.score),
            ("Coins", self.james.coins_collected, self.jonah.coins_collected),
            ("Flags", self.james.flags_collected, self.jonah.flags_collected),
            ("Tricks", self.james.tricks_landed, self.jonah.tricks_landed),
        ]

        for i, (label, j_val, jo_val) in enumerate(stats):
            y_pos = 260 + i * 35
            label_text = small_font.render(f"{label}:", True, WHITE)
            j_text = small_font.render(str(j_val), True, WHITE)
            jo_text = small_font.render(str(jo_val), True, WHITE)

            self.screen.blit(label_text, (300, y_pos))
            self.screen.blit(j_text, (250, y_pos))
            self.screen.blit(jo_text, (650, y_pos))

        # Combined score
        combined = self.james.score + self.jonah.score
        combined_font = pygame.font.Font(None, 48)
        combined_text = combined_font.render(f"TEAM TOTAL: {combined}", True, GOLD)
        self.screen.blit(combined_text, (SCREEN_WIDTH // 2 - combined_text.get_width() // 2, 430))

        # Check for new unlock
        newly_unlocked = None
        for diff in Difficulty:
            if diff not in self.unlocked_difficulties:
                if self.total_score >= DIFFICULTY_SETTINGS[diff]["unlock_score"]:
                    newly_unlocked = diff
                    break

        if newly_unlocked:
            unlock_text = font.render(f"NEW: {DIFFICULTY_SETTINGS[newly_unlocked]['name']} UNLOCKED!", True, GREEN)
            self.screen.blit(unlock_text, (SCREEN_WIDTH // 2 - unlock_text.get_width() // 2, 490))

        # Instructions
        inst_text = font.render("Press ENTER to continue", True, WHITE)
        self.screen.blit(inst_text, (SCREEN_WIDTH // 2 - inst_text.get_width() // 2, 550))

    def draw(self):
        """Draw everything"""
        if self.state == "menu":
            self.draw_menu()
        elif self.state == "playing":
            self.draw_background()

            # Draw co-op zones (behind skiers)
            for zone in self.coop_zones:
                zone.draw(self.screen)

            # Draw obstacles
            for obstacle in self.obstacles:
                obstacle.draw(self.screen)

            # Draw collectibles
            for collectible in self.collectibles:
                collectible.draw(self.screen)

            # Draw skiers
            self.james.draw(self.screen)
            self.jonah.draw(self.screen)

            # Draw popups
            self.draw_score_popups()

            # Draw HUD
            self.draw_hud()

        elif self.state == "level_complete":
            self.draw_background()
            self.draw_level_complete()

        pygame.display.flip()

    def handle_events(self):
        """Handle pygame events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            if event.type == pygame.KEYDOWN:
                if self.state == "menu":
                    if event.key == pygame.K_UP:
                        # Select previous difficulty
                        diffs = list(Difficulty)
                        current_idx = diffs.index(self.difficulty)
                        for i in range(current_idx - 1, -1, -1):
                            if diffs[i] in self.unlocked_difficulties:
                                self.difficulty = diffs[i]
                                break
                    elif event.key == pygame.K_DOWN:
                        # Select next difficulty
                        diffs = list(Difficulty)
                        current_idx = diffs.index(self.difficulty)
                        for i in range(current_idx + 1, len(diffs)):
                            if diffs[i] in self.unlocked_difficulties:
                                self.difficulty = diffs[i]
                                break
                    elif event.key == pygame.K_RETURN:
                        self.reset_run()
                        self.state = "playing"

                elif self.state == "playing":
                    if event.key == pygame.K_ESCAPE:
                        self.state = "menu"

                elif self.state == "level_complete":
                    if event.key == pygame.K_RETURN:
                        self.state = "menu"

        return True

    def run(self):
        """Main game loop"""
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

        pygame.quit()


def main():
    """Entry point"""
    game = SkiGame()
    game.run()


if __name__ == "__main__":
    main()
