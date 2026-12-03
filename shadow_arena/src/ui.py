"""UI helpers for cyberpunk HUD, bars, menus and text."""
import pygame
import settings as cfg

def load_fonts():
    path = str(cfg.FONT_FILE) if cfg.FONT_FILE.exists() else None
    return {name: pygame.font.Font(path, size) for name, size in cfg.FONT_SIZES.items()}

def draw_text(surface, text, font, color, **anchor):
    image = font.render(text, True, color); surface.blit(image, image.get_rect(**anchor))

def draw_bar(surface, rect, ratio, fill_color, back_color):
    pygame.draw.rect(surface, back_color, rect); fill = rect.copy(); fill.width = int(rect.width * max(0, min(1, ratio))); pygame.draw.rect(surface, fill_color, fill); pygame.draw.rect(surface, cfg.COLOR_TEXT, rect, cfg.BAR_BORDER_WIDTH)

def draw_hud(surface, fonts, player, score, wave, high_score, boss=None):
    pygame.draw.rect(surface, cfg.COLOR_HUD_BACK, (0, 0, cfg.SCREEN_WIDTH, cfg.HUD_HEIGHT))
    bar = pygame.Rect(cfg.HUD_PADDING, cfg.HUD_PADDING, cfg.HP_BAR_WIDTH, cfg.HP_BAR_HEIGHT); draw_bar(surface, bar, player.hp / player.max_hp, cfg.COLOR_HP, cfg.COLOR_HP_BACK)
    draw_text(surface, f"HP {player.hp}/{player.max_hp}", fonts["small"], cfg.COLOR_TEXT, center=bar.center)
    draw_text(surface, f"SCORE {score:05d}", fonts["small"], cfg.COLOR_TEXT, midleft=(cfg.HUD_SCORE_X, cfg.HUD_TEXT_Y))
    draw_text(surface, f"WAVE {min(wave, cfg.FINAL_WAVE)}/{cfg.FINAL_WAVE}", fonts["small"], cfg.COLOR_TEXT, midleft=(cfg.HUD_WAVE_X, cfg.HUD_TEXT_Y))
    draw_text(surface, f"BEST {high_score:05d}", fonts["small"], cfg.COLOR_TEXT_DIM, midright=(cfg.SCREEN_WIDTH - cfg.HUD_PADDING, cfg.HUD_TEXT_Y))
    if boss:
        boss_bar = pygame.Rect(240, 78, 480, 16); draw_bar(surface, boss_bar, boss.hp / boss.max_hp, cfg.COLOR_BOSS, (55, 12, 45))
        draw_text(surface, f"THE FINAL STRATEGY // PHASE {boss.phase}", fonts["small"], cfg.COLOR_BOSS, midbottom=(cfg.SCREEN_CENTER_X, boss_bar.top - 4))
        posture = pygame.Rect(350, 100, 260, 9); draw_bar(surface, posture, boss.posture / boss.max_posture, cfg.COLOR_POSTURE, (60, 42, 12))

def draw_menu_item(surface, font, label, selected, center): draw_text(surface, label, font, cfg.COLOR_SELECTED if selected else cfg.COLOR_TEXT, center=center)

class MenuList:
    def __init__(self, font, options, center_x, top):
        self._font, self._options, self._selected, self._rects = font, options, 0, []
        for i, (label, _) in enumerate(options):
            rect = pygame.Rect((0, 0), font.size(label)); rect.center = (center_x, top + i * cfg.MENU_ITEM_SPACING); self._rects.append(rect)
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in cfg.KEYS_UP: self._move(-1)
            elif event.key in cfg.KEYS_DOWN: self._move(1)
            elif event.key in cfg.KEYS_CONFIRM: self._activate()
        elif event.type == pygame.MOUSEMOTION:
            hovered = self._index_at(event.pos)
            if hovered is not None: self._selected = hovered
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == pygame.BUTTON_LEFT:
            hovered = self._index_at(event.pos)
            if hovered is not None: self._selected = hovered; self._activate()
    def draw(self, screen):
        for i, (label, _) in enumerate(self._options): draw_menu_item(screen, self._font, label, i == self._selected, self._rects[i].center)
    def _move(self, step): self._selected = (self._selected + step) % len(self._options)
    def _activate(self): self._options[self._selected][1]()
    def _index_at(self, pos):
        for i, rect in enumerate(self._rects):
            if rect.inflate(cfg.MENU_HIT_PADDING, cfg.MENU_HIT_PADDING).collidepoint(pos): return i
        return None
