"""Arena combat, waves and THE FINAL STRATEGY boss."""
import random
import pygame
import settings as cfg
from boss import Boss
from enemy import Enemy
from pickup import HealPickup
from player import Player
from state_manager import BaseState, StateId
from ui import draw_bar, draw_hud, draw_text

class PlayState(BaseState):
    def __init__(self, game):
        super().__init__(game); self.game.sounds.set_music("combat")
        self.player = Player(cfg.ARENA_RECT.center); self.player_group = pygame.sprite.GroupSingle(self.player)
        self.enemies, self.pickups = pygame.sprite.Group(), pygame.sprite.Group()
        self.score, self.wave, self.enemies_to_spawn, self.spawn_timer = 0, 1, 0, 0.0
        self.break_timer, self.boss = cfg.WAVE_BREAK_TIME, None
        self.banner, self.banner_timer = "", 0.0
        self._boss_phase_seen = 0

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in cfg.KEYS_PAUSE: self.game.states.push(StateId.PAUSE)
            elif event.key == cfg.KEY_DODGE: self.player.start_dodge()
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == pygame.BUTTON_LEFT and self.player.start_attack(): self.game.sounds.play("attack")
            elif event.button == pygame.BUTTON_RIGHT: self.player.start_parry()

    def update(self, dt):
        self.banner_timer = max(0, self.banner_timer - dt)
        self.player.update(dt); self.enemies.update(dt, self.player.pos); self.pickups.update(dt)
        if self.boss: self.boss.update(dt, self.player.pos)
        if self.boss and self.boss.phase != self._boss_phase_seen:
            self._boss_phase_seen = self.boss.phase
            if self.boss.phase == 2:
                self.banner, self.banner_timer = "THE FINAL STRATEGY // PHASE 2", 2.2
                self.game.sounds.play("phase")
        self._resolve_player_attack(); self._resolve_enemy_strikes(); self._collect_pickups()
        if self.player.hp <= 0: self._finish(False)
        elif self.boss and self.boss.hp <= 0: self._finish(True)
        else: self._update_waves(dt)

    def draw(self, screen):
        self._draw_arena(screen); self.pickups.draw(screen); self.enemies.draw(screen)
        if self.boss: self.boss.draw_telegraph(screen); screen.blit(self.boss.image, self.boss.rect)
        self.player_group.draw(screen); self.player.draw_effects(screen)
        draw_hud(screen, self.game.fonts, self.player, self.score, self.wave, max(self.game.high_score, self.score), self.boss)
        if self.banner_timer > 0: draw_text(screen, self.banner, self.game.fonts["large"], cfg.COLOR_ACCENT, center=cfg.ARENA_RECT.center)

    def _draw_arena(self, screen):
        screen.fill(cfg.COLOR_BACKGROUND); pygame.draw.rect(screen, cfg.COLOR_ARENA, cfg.ARENA_RECT)
        for x in range(cfg.ARENA_RECT.left, cfg.ARENA_RECT.right, 42): pygame.draw.line(screen, cfg.COLOR_GRID, (x, cfg.ARENA_RECT.top), (x, cfg.ARENA_RECT.bottom), 1)
        for y in range(cfg.ARENA_RECT.top, cfg.ARENA_RECT.bottom, 42): pygame.draw.line(screen, cfg.COLOR_GRID, (cfg.ARENA_RECT.left, y), (cfg.ARENA_RECT.right, y), 1)
        pygame.draw.rect(screen, cfg.COLOR_ARENA_BORDER, cfg.ARENA_RECT, cfg.ARENA_BORDER_WIDTH)
        for i in range(0, cfg.SCREEN_WIDTH, 80): pygame.draw.line(screen, (8, 42, 62), (i, 0), (i + 80, cfg.HUD_HEIGHT), 1)

    def _resolve_player_attack(self):
        for enemy in self.enemies:
            if self.player.hits(enemy) and enemy.take_damage(cfg.PLAYER_ATTACK_DAMAGE): self._on_enemy_killed(enemy)
        if self.boss and self.player.hits(self.boss):
            if self.boss.take_damage(cfg.PLAYER_ATTACK_DAMAGE): self.score += cfg.SCORE_BOSS

    def _on_enemy_killed(self, enemy):
        self.score += cfg.SCORE_KILL
        if random.random() < cfg.PICKUP_DROP_CHANCE: self.pickups.add(HealPickup(enemy.pos))

    def _resolve_enemy_strikes(self):
        attackers = list(self.enemies) + ([self.boss] if self.boss else [])
        for enemy in attackers:
            if not enemy or not enemy.consume_strike(): continue
            if self.player.pos.distance_to(enemy.pos) > (cfg.BOSS_ATTACK_RANGE if enemy is self.boss else cfg.ENEMY_ATTACK_RANGE): continue
            if self.player.is_parrying:
                if enemy is self.boss:
                    enemy.parry()
                else:
                    enemy.stagger()
                self.score += cfg.SCORE_PARRY; self.game.sounds.play("parry")
            elif self.player.take_damage(cfg.BOSS_DAMAGE if enemy is self.boss else enemy.damage): self.game.sounds.play("hurt")

    def _collect_pickups(self):
        for _ in pygame.sprite.spritecollide(self.player, self.pickups, True): self.player.heal(cfg.PICKUP_HEAL); self.score += cfg.SCORE_PICKUP; self.game.sounds.play("pickup")

    def _update_waves(self, dt):
        if self.boss: return
        if self.break_timer > 0:
            self.break_timer -= dt
            if self.break_timer <= 0:
                if self.wave > cfg.FINAL_WAVE:
                    self._spawn_boss(); return
                self.enemies_to_spawn = cfg.WAVE_BASE_ENEMIES + (self.wave - 1) * cfg.WAVE_ENEMY_STEP + (2 if getattr(self.game, "difficulty", "normal") == "nightmare" else 0); self.spawn_timer = 0
        elif self.enemies_to_spawn > 0: self._spawn_step(dt)
        elif not self.enemies: self._complete_wave()

    def _spawn_step(self, dt):
        self.spawn_timer -= dt
        if self.spawn_timer > 0 or len(self.enemies) >= cfg.MAX_ENEMIES_ALIVE: return
        self.enemies.add(Enemy(self._pick_spawn_point(), self.wave)); self.enemies_to_spawn -= 1; self.spawn_timer = cfg.SPAWN_INTERVAL

    def _pick_spawn_point(self):
        rect, point = cfg.ARENA_RECT, pygame.Vector2(cfg.ARENA_RECT.topleft)
        for _ in range(cfg.SPAWN_ATTEMPTS):
            point = pygame.Vector2(random.choice([(random.randint(rect.left, rect.right), rect.top), (random.randint(rect.left, rect.right), rect.bottom), (rect.left, random.randint(rect.top, rect.bottom)), (rect.right, random.randint(rect.top, rect.bottom))]))
            if point.distance_to(self.player.pos) >= cfg.SPAWN_MIN_DISTANCE: break
        return point

    def _complete_wave(self):
        self.score += cfg.SCORE_WAVE_CLEAR
        if self.wave >= cfg.FINAL_WAVE: self.wave += 1; self.break_timer = cfg.WAVE_BREAK_TIME; return
        self.wave += 1; self.player.heal(cfg.WAVE_CLEAR_HEAL); self.break_timer = cfg.WAVE_BREAK_TIME

    def _spawn_boss(self):
        self.boss = Boss((cfg.ARENA_RECT.centerx, cfg.ARENA_RECT.top + 100)); self.game.sounds.set_music("boss"); self.banner, self.banner_timer = "THE FINAL STRATEGY // PHASE 1", 2.5

    def _finish(self, won): self.game.states.change(StateId.GAME_OVER, score=self.score, wave=self.wave, won=won)
