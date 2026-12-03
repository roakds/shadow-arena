"""Menu, settings, controls, pause and game-over states."""
import pygame
import settings as cfg
from state_manager import BaseState, StateId
from ui import MenuList, draw_text

def _center(y): return (cfg.SCREEN_CENTER_X, y)

class MenuState(BaseState):
    def __init__(self, game):
        super().__init__(game); self.game.sounds.set_music("menu")
        self.menu = MenuList(game.fonts["medium"], [("ИГРАТЬ", self._play), ("УПРАВЛЕНИЕ", self._show_controls), ("НАСТРОЙКИ", self._settings), ("ВЫХОД", game.quit)], cfg.SCREEN_CENTER_X, cfg.MENU_TOP)
    def _play(self): self.game.states.change(StateId.PLAY)
    def _show_controls(self): self.game.states.push(StateId.CONTROLS)
    def _settings(self): self.game.states.push(StateId.SETTINGS)
    def handle_event(self, event): self.menu.handle_event(event)
    def draw(self, screen):
        draw_cyber_background(screen)
        draw_text(screen, cfg.TITLE, self.game.fonts["large"], cfg.COLOR_ACCENT, center=_center(cfg.TITLE_Y))
        draw_text(screen, "NEON DOJO // TIMING COMBAT PROTOTYPE", self.game.fonts["small"], cfg.COLOR_TEXT_DIM, center=_center(cfg.INFO_Y))
        draw_text(screen, f"РЕКОРД: {self.game.high_score}", self.game.fonts["small"], cfg.COLOR_TEXT, center=_center(cfg.INFO_Y + 34))
        self.menu.draw(screen)

class ControlsState(BaseState):
    def __init__(self, game): super().__init__(game); self.game.sounds.set_music("settings")
    def handle_event(self, event):
        if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN): self.game.states.pop()
    def draw(self, screen):
        draw_cyber_background(screen); draw_text(screen, "УПРАВЛЕНИЕ", self.game.fonts["large"], cfg.COLOR_SELECTED, center=_center(cfg.TITLE_Y))
        for i, line in enumerate(cfg.CONTROLS_LINES): draw_text(screen, line, self.game.fonts["small"], cfg.COLOR_TEXT, center=_center(cfg.CONTROLS_TOP + i * cfg.LINE_SPACING))
        draw_text(screen, cfg.CONTROLS_HINT, self.game.fonts["small"], cfg.COLOR_TEXT_DIM, center=_center(cfg.CONTROLS_TOP + len(cfg.CONTROLS_LINES) * cfg.LINE_SPACING + 24))

class SettingsState(BaseState):
    def __init__(self, game):
        super().__init__(game); self.game.sounds.set_music("settings")
        self.menu = MenuList(game.fonts["medium"], [("МУЗЫКА", self._music), ("SFX", self._sfx), ("СЛОЖНОСТЬ", self._difficulty), ("НАЗАД", self._back)], cfg.SCREEN_CENTER_X, 230)
    def _music(self): self.game.sounds.toggle_music()
    def _sfx(self): self.game.sounds.toggle_sfx()
    def _difficulty(self): self.game.difficulty = "nightmare" if getattr(self.game, "difficulty", "normal") == "normal" else "normal"
    def _back(self): self.game.states.pop()
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE: self._back()
        else: self.menu.handle_event(event)
    def draw(self, screen):
        draw_cyber_background(screen); draw_text(screen, "НАСТРОЙКИ", self.game.fonts["large"], cfg.COLOR_SELECTED, center=_center(cfg.TITLE_Y))
        draw_text(screen, f"МУЗЫКА: {'ON' if self.game.sounds.music_enabled else 'OFF'}   //   SFX: {'ON' if self.game.sounds.sfx_enabled else 'OFF'}", self.game.fonts["small"], cfg.COLOR_TEXT_DIM, center=_center(150))
        self.menu.draw(screen)
        mode = "NIGHTMARE" if getattr(self.game, "difficulty", "normal") == "nightmare" else "NORMAL"
        draw_text(screen, f"ACTIVE PROFILE // {mode}", self.game.fonts["small"], cfg.COLOR_ACCENT, center=_center(405))

class PauseState(BaseState):
    is_overlay = True
    def __init__(self, game):
        super().__init__(game); self.overlay = pygame.Surface((cfg.SCREEN_WIDTH, cfg.SCREEN_HEIGHT), pygame.SRCALPHA); self.overlay.fill(cfg.OVERLAY_COLOR)
        self.menu = MenuList(game.fonts["medium"], [("ПРОДОЛЖИТЬ", self._resume), ("В МЕНЮ", self._to_menu)], cfg.SCREEN_CENTER_X, cfg.MENU_TOP)
    def _resume(self): self.game.states.pop()
    def _to_menu(self): self.game.states.change(StateId.MENU)
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key in cfg.KEYS_PAUSE: self._resume()
        else: self.menu.handle_event(event)
    def draw(self, screen): screen.blit(self.overlay, (0, 0)); draw_text(screen, "ПАУЗА", self.game.fonts["large"], cfg.COLOR_TEXT, center=_center(cfg.TITLE_Y)); self.menu.draw(screen)

class GameOverState(BaseState):
    def __init__(self, game, score=0, wave=1, won=False):
        super().__init__(game); self.game.sounds.set_music("menu"); self.score, self.wave, self.won = score, wave, won; self.is_record = game.submit_score(score)
        self.menu = MenuList(game.fonts["medium"], [("ИГРАТЬ СНОВА", self._restart), ("В МЕНЮ", self._to_menu)], cfg.SCREEN_CENTER_X, cfg.MENU_TOP)
    def _restart(self): self.game.states.change(StateId.PLAY)
    def _to_menu(self): self.game.states.change(StateId.MENU)
    def handle_event(self, event): self.menu.handle_event(event)
    def draw(self, screen):
        draw_cyber_background(screen); title = "THE STRATEGY BROKEN" if self.won else "SIGNAL LOST"; color = cfg.COLOR_SELECTED if self.won else cfg.COLOR_ACCENT
        draw_text(screen, title, self.game.fonts["large"], color, center=_center(cfg.TITLE_Y))
        for i, line in enumerate((f"СЧЁТ: {self.score}", f"ЭТАП: {self.wave}/{cfg.FINAL_WAVE}", f"РЕКОРД: {self.game.high_score}")): draw_text(screen, line, self.game.fonts["small"], cfg.COLOR_TEXT, center=_center(cfg.INFO_Y + i * cfg.LINE_SPACING))
        self.menu.draw(screen)

def draw_cyber_background(screen):
    screen.fill(cfg.COLOR_BACKGROUND)
    for y in range(0, cfg.SCREEN_HEIGHT, 36): pygame.draw.line(screen, (8, 30 + y // 30, 46), (0, y), (cfg.SCREEN_WIDTH, y), 1)
    for x in range(0, cfg.SCREEN_WIDTH, 48): pygame.draw.line(screen, (10, 42, 60), (x, 0), (x, cfg.SCREEN_HEIGHT), 1)
    pygame.draw.line(screen, cfg.COLOR_ACCENT, (34, 40), (210, 40), 2); pygame.draw.line(screen, cfg.COLOR_SELECTED, (750, 500), (930, 500), 2)
