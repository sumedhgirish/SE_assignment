import array
import math

import pygame

from .ball import Ball
from .brick import Brick
from .paddle import Paddle

# Game Engine

WHITE = (255, 255, 255)
BG = (15, 15, 25)
BRICK_COLORS = [
    (200, 60, 60),
    (200, 140, 60),
    (200, 200, 60),
    (80, 180, 80),
    (80, 140, 200),
]
# name: (ball speed, paddle width)
DIFFICULTIES = {"Easy": (3, 140), "Medium": (4, 100), "Hard": (6, 70)}
DIFF_KEYS = {pygame.K_1: "Easy", pygame.K_2: "Medium", pygame.K_3: "Hard"}


def _tone(freq, ms):
    # Square-wave beep generated in memory (no asset files needed).
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init(22050, -16, 1)
        rate, _, ch = pygame.mixer.get_init()
        n = rate * ms // 1000
        buf = array.array(
            "h", (6000 if math.sin(2 * math.pi * freq * i / rate) > 0 else -6000
                  for i in range(n) for _ in range(ch))
        )
        return pygame.mixer.Sound(buffer=buf.tobytes())
    except pygame.error:
        return None


class GameEngine:
    def __init__(self, width, height, difficulty="Medium"):
        self.width = width
        self.height = height
        self.speed, paddle_w = DIFFICULTIES[difficulty]
        self.sounds = {
            "brick": _tone(660, 60),
            "paddle": _tone(440, 50),
            "wall": _tone(330, 30),
            "win": _tone(880, 400),
            "lose": _tone(150, 500),
        }

        self.paddle = Paddle(width // 2 - paddle_w // 2, height - 30, paddle_w, 14)

        self.ball = Ball(width // 2, height - 50, radius=8)
        self._reset_ball()

        self.rows, self.cols = 5, 8
        self.bricks = self._build_bricks(self.rows, self.cols)

        self.lives = 3
        self.score = 0
        self.font = pygame.font.SysFont("Arial", 28)
        self.game_over = False
        self.result = None  # "win" or "lose"

    def _build_bricks(self, rows, cols):
        bricks = []
        margin, gap, top = 30, 6, 60
        brick_w = (self.width - margin * 2 - gap * (cols - 1)) // cols
        brick_h = 22
        for r in range(rows):
            for c in range(cols):
                x = margin + c * (brick_w + gap)
                y = top + r * (brick_h + gap)
                bricks.append(Brick(x, y, brick_w, brick_h))
        return bricks

    def _play(self, name):
        if self.sounds.get(name):
            self.sounds[name].play()

    def handle_event(self, event):
        if not self.game_over or event.type != pygame.KEYDOWN:
            return
        if event.key in DIFF_KEYS:
            self.__init__(self.width, self.height, DIFF_KEYS[event.key])
        elif event.key in (pygame.K_ESCAPE, pygame.K_q):
            pygame.event.post(pygame.event.Event(pygame.QUIT))

    @staticmethod
    def _bounce(ball, rect):
        # Push the ball out along the axis of least overlap and reflect
        # the matching velocity component, so side hits bounce sideways.
        br = ball.rect()
        dx = min(br.right - rect.left, rect.right - br.left)
        dy = min(br.bottom - rect.top, rect.bottom - br.top)
        if dx < dy:
            ball.vx = -abs(ball.vx) if ball.x < rect.centerx else abs(ball.vx)
        else:
            ball.vy = -abs(ball.vy) if ball.y < rect.centery else abs(ball.vy)

    def handle_input(self):
        if self.game_over:
            return
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.paddle.move(-self.paddle.speed, self.width)
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.paddle.move(self.paddle.speed, self.width)

    def update(self):
        if self.game_over:
            return

        self.ball.move()

        if self.ball.x - self.ball.radius <= 0:
            self.ball.vx = abs(self.ball.vx)
            self._play("wall")
        elif self.ball.x + self.ball.radius >= self.width:
            self.ball.vx = -abs(self.ball.vx)
            self._play("wall")
        if self.ball.y - self.ball.radius <= 0:
            self.ball.vy = abs(self.ball.vy)
            self._play("wall")

        if self.ball.rect().colliderect(self.paddle.rect()):
            self._bounce(self.ball, self.paddle.rect())
            self._play("paddle")

        for brick in self.bricks:
            if brick.alive and self.ball.rect().colliderect(brick.rect()):
                brick.alive = False
                self.score += 1
                self._bounce(self.ball, brick.rect())
                self._play("brick")
                break

        if self.ball.y - self.ball.radius > self.height:
            self.lives -= 1
            if self.lives <= 0:
                self.game_over = True
                self.result = "lose"
                self._play("lose")
            else:
                self._reset_ball()

        if all(not b.alive for b in self.bricks):
            self.game_over = True
            self.result = "win"
            self._play("win")

    def _reset_ball(self):
        self.ball.x, self.ball.y = self.width // 2, self.height - 50
        self.ball.vx, self.ball.vy = self.speed, -self.speed

    def render(self, screen):
        screen.fill(BG)

        pygame.draw.rect(screen, WHITE, self.paddle.rect())
        pygame.draw.circle(
            screen, WHITE, (int(self.ball.x), int(self.ball.y)), self.ball.radius
        )

        for i, brick in enumerate(self.bricks):
            if brick.alive:
                row = i // self.cols
                color = BRICK_COLORS[row % len(BRICK_COLORS)]
                pygame.draw.rect(screen, color, brick.rect())

        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        screen.blit(score_text, (10, 10))
        lives_text = self.font.render(f"Lives: {self.lives}", True, WHITE)
        screen.blit(lives_text, (self.width - 130, 10))

        if self.game_over:
            overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))
            lines = [
                "You win!" if self.result == "win" else "Game over!",
                f"Final score: {self.score}",
                "Play again: 1 Easy  2 Medium  3 Hard",
                "Esc / Q to quit",
            ]
            for n, line in enumerate(lines):
                text = self.font.render(line, True, WHITE)
                y = self.height // 2 - 70 + n * 40
                screen.blit(text, text.get_rect(center=(self.width // 2, y)))
