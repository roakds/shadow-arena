"""Player character: committed attacks, directional dodge and precision parry."""
import pygame
import settings as cfg

def _pressed(keys, group):
    return any(keys[key] for key in group)

class Player(pygame.sprite.Sprite):
    def __init__(self, position):
        super().__init__()
        self.image = pygame.Surface(cfg.PLAYER_SIZE, pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=position)
        self.pos = pygame.Vector2(position)
        self.facing = pygame.Vector2(1, 0)
        self.max_hp, self.hp = cfg.PLAYER_MAX_HP, cfg.PLAYER_MAX_HP
        self.attack_timer = self.attack_cooldown = 0.0
        self.parry_timer = self.parry_cooldown = 0.0
        self.dodge_timer = self.dodge_cooldown = 0.0
        self.invulnerable_timer = 0.0
        self._dodge_direction = pygame.Vector2()
        self._hit_targets = set()
        self.last_action = ""
        self.action_flash = 0.0

    @property
    def is_attacking(self): return self.attack_timer > 0
    @property
    def is_parrying(self): return self.parry_timer > 0
    @property
    def is_dodging(self): return self.dodge_timer > 0
    @property
    def is_invulnerable(self): return self.is_dodging or self.invulnerable_timer > 0

    def start_attack(self):
        if self.attack_cooldown > 0 or self.is_dodging or self.is_parrying: return False
        self.attack_timer, self.attack_cooldown = cfg.ATTACK_DURATION, cfg.ATTACK_COOLDOWN
        self._hit_targets.clear(); self.last_action = "STRIKE"; self.action_flash = .12
        return True

    def start_parry(self):
        if self.parry_cooldown > 0 or self.is_dodging or self.is_attacking: return False
        self.parry_timer, self.parry_cooldown = cfg.PARRY_WINDOW, cfg.PARRY_COOLDOWN
        self.last_action = "READ THE SIGNAL"; self.action_flash = .12
        return True

    def start_dodge(self):
        if self.dodge_cooldown > 0 or self.is_parrying: return False
        direction = self._read_direction()
        if direction.length_squared() == 0:
            direction = -self.facing
        self._dodge_direction = direction
        self.dodge_timer, self.dodge_cooldown = cfg.DODGE_DURATION, cfg.DODGE_COOLDOWN
        self.attack_timer = self.parry_timer = 0.0
        self.last_action = "PHASE SHIFT"; self.action_flash = .12
        return True

    def hits(self, enemy):
        if not self.is_attacking or enemy in self._hit_targets: return False
        offset, distance = enemy.pos - self.pos, self.pos.distance_to(enemy.pos)
        if distance > cfg.ATTACK_RANGE: return False
        if distance and self.facing.dot(offset / distance) < cfg.ATTACK_ARC_DOT: return False
        self._hit_targets.add(enemy); return True

    def take_damage(self, amount):
        if self.is_invulnerable: return False
        self.hp -= amount; self.invulnerable_timer = cfg.HIT_INVULNERABLE_TIME
        self.last_action, self.action_flash = "SYSTEM DAMAGE", .22
        return True

    def heal(self, amount): self.hp = min(self.max_hp, self.hp + amount)

    def update(self, dt):
        self._tick_timers(dt); self._update_facing(); self._move(dt); self._update_image()

    def draw_effects(self, screen):
        if self.is_attacking:
            for angle in cfg.SLASH_ANGLES:
                pygame.draw.line(screen, cfg.COLOR_SLASH, self.pos, self.pos + self.facing.rotate(angle) * cfg.ATTACK_RANGE, cfg.SLASH_WIDTH)
        if self.is_parrying:
            pygame.draw.circle(screen, cfg.COLOR_PARRY, self.pos, cfg.PARRY_RING_RADIUS, cfg.PARRY_RING_WIDTH)
        if self.is_dodging:
            pygame.draw.circle(screen, cfg.COLOR_PLAYER_DODGE, self.pos, 25, 2)

    @staticmethod
    def _read_direction():
        keys = pygame.key.get_pressed()
        direction = pygame.Vector2(_pressed(keys, cfg.KEYS_RIGHT) - _pressed(keys, cfg.KEYS_LEFT), _pressed(keys, cfg.KEYS_DOWN) - _pressed(keys, cfg.KEYS_UP))
        if direction.length_squared(): direction.normalize_ip()
        return direction

    def _tick_timers(self, dt):
        for name in ("attack_timer", "attack_cooldown", "parry_timer", "parry_cooldown", "dodge_timer", "dodge_cooldown", "invulnerable_timer", "action_flash"):
            setattr(self, name, max(0.0, getattr(self, name) - dt))

    def _update_facing(self):
        if self.is_attacking: return
        to_mouse = pygame.Vector2(pygame.mouse.get_pos()) - self.pos
        if to_mouse.length_squared(): self.facing = to_mouse.normalize()

    def _move(self, dt):
        if self.is_dodging: velocity = self._dodge_direction * cfg.DODGE_SPEED
        else:
            speed = cfg.PLAYER_SPEED * (cfg.ATTACK_MOVE_FACTOR if self.is_attacking else 1)
            velocity = self._read_direction() * speed
        self.pos += velocity * dt; self.rect.center = self.pos
        if not cfg.ARENA_RECT.contains(self.rect): self.rect.clamp_ip(cfg.ARENA_RECT); self.pos.update(self.rect.center)

    def _update_image(self):
        color = cfg.COLOR_PLAYER_DODGE if self.is_dodging else cfg.COLOR_PLAYER_HURT if self._is_blinking() else cfg.COLOR_PLAYER
        self.image.fill((0, 0, 0, 0)); pygame.draw.polygon(self.image, color, [(14, 1), (27, 14), (14, 27), (1, 14)])
        pygame.draw.circle(self.image, cfg.COLOR_BACKGROUND, (14, 14), 4)

    def _is_blinking(self):
        return self.invulnerable_timer > 0 and int(self.invulnerable_timer / cfg.HURT_BLINK_INTERVAL) % 2 == 0
