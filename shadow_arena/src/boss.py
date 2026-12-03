"""THE FINAL STRATEGY: a readable but punishing two-phase cyberpunk boss."""
from enum import Enum, auto
import random
import pygame
import settings as cfg

class BossState(Enum):
    CHASE = auto()
    WINDUP = auto()
    RECOVER = auto()
    STAGGERED = auto()

class Boss(pygame.sprite.Sprite):
    def __init__(self, position):
        super().__init__()
        self.image = pygame.Surface(cfg.BOSS_SIZE, pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=position)
        self.pos = pygame.Vector2(position)
        self.hp = cfg.BOSS_MAX_HP
        self.max_hp = cfg.BOSS_MAX_HP
        self.posture = 0.0
        self.max_posture = cfg.BOSS_MAX_POSTURE
        self.phase = 1
        self.state = BossState.CHASE
        self.state_timer = 0.0
        self._strike_pending = False
        self._attack_kind = "blade"
        self._telegraph_direction = pygame.Vector2(1, 0)
        self._flash = 0.0
        self._rng = random.Random(7)

    @property
    def is_staggered(self):
        return self.state is BossState.STAGGERED

    @property
    def is_winding_up(self):
        return self.state is BossState.WINDUP

    def update(self, dt, target_pos):
        self._flash = max(0.0, self._flash - dt)
        if self.phase == 1 and self.hp <= self.max_hp * cfg.BOSS_PHASE2_AT:
            self.phase = 2
            self.posture = 0
            self._set_state(BossState.RECOVER, 0.45)
        if self.state is BossState.CHASE:
            self._chase(dt, target_pos)
        else:
            self.state_timer -= dt
            if self.state_timer <= 0:
                self._finish_state()
        self.posture = max(0.0, self.posture - dt * (7 if not self.is_staggered else 0))
        self.rect.center = self.pos
        self._draw_image()

    def consume_strike(self):
        pending = self._strike_pending
        self._strike_pending = False
        return pending

    def stagger(self):
        self._strike_pending = False
        self.posture = 0
        self._set_state(BossState.STAGGERED, cfg.BOSS_STAGGER_TIME)
        self._flash = 0.3

    def parry(self):
        """Apply posture damage from a precise parry; stagger only at the limit."""
        self.posture = min(self.max_posture, self.posture + cfg.BOSS_PARRY_POSTURE)
        if self.posture >= self.max_posture:
            self.stagger()
        else:
            self._strike_pending = False
            self._set_state(BossState.RECOVER, cfg.BOSS_RECOVER_TIME)
            self._flash = 0.18

    def take_damage(self, amount):
        self.hp -= amount
        self.posture = min(self.max_posture, self.posture + cfg.BOSS_HIT_POSTURE)
        if self.posture >= self.max_posture:
            self.stagger()
        self._flash = 0.12
        return self.hp <= 0

    def _chase(self, dt, target_pos):
        offset = target_pos - self.pos
        distance = offset.length()
        if distance:
            self._telegraph_direction = offset.normalize()
        if distance <= cfg.BOSS_ATTACK_RANGE:
            self._attack_kind = "dash" if self.phase == 2 and self._rng.random() < .45 else "blade"
            self._set_state(BossState.WINDUP, cfg.BOSS_WINDUP_TIME * (0.78 if self.phase == 2 else 1))
            return
        if distance:
            self.pos += offset / distance * cfg.BOSS_SPEED * (1.18 if self.phase == 2 else 1) * dt

    def _finish_state(self):
        if self.state is BossState.WINDUP:
            self._strike_pending = True
            self._set_state(BossState.RECOVER, cfg.BOSS_RECOVER_TIME * (0.72 if self.phase == 2 else 1))
        else:
            self._set_state(BossState.CHASE, 0)

    def _set_state(self, state, duration):
        self.state, self.state_timer = state, duration

    def _draw_image(self):
        self.image.fill((0, 0, 0, 0))
        if self.is_staggered:
            color = cfg.COLOR_BOSS_STAGGER
        elif self._flash > 0:
            color = cfg.COLOR_TEXT
        elif self.is_winding_up:
            color = cfg.COLOR_BOSS_WINDUP
        else:
            color = cfg.COLOR_BOSS
        center = self.image.get_rect().center
        pygame.draw.circle(self.image, color, center, 32)
        pygame.draw.circle(self.image, cfg.COLOR_BACKGROUND, center, 23)
        pygame.draw.circle(self.image, cfg.COLOR_SELECTED, center, 10, 3)
        pygame.draw.line(self.image, color, (12, 12), (62, 62), 4)
        pygame.draw.line(self.image, color, (62, 12), (12, 62), 4)

    def draw_telegraph(self, screen):
        if not self.is_winding_up:
            return
        radius = cfg.BOSS_ATTACK_RANGE + (18 if self._attack_kind == "dash" else 0)
        color = cfg.COLOR_BOSS_WINDUP
        pygame.draw.circle(screen, color, self.pos, radius, 3)
        if self._attack_kind == "dash":
            pygame.draw.line(screen, color, self.pos, self.pos + self._telegraph_direction * 150, 6)
