"""Game window, loop and shared resources."""
import pygame
import settings as cfg
from menu_states import ControlsState, GameOverState, MenuState, PauseState, SettingsState
from play_state import PlayState
from sound import SoundManager
from state_manager import StateId, StateManager
from storage import load_high_score, save_high_score
from ui import load_fonts

class Game:
    def __init__(self):
        pygame.init(); self.screen = pygame.display.set_mode((cfg.SCREEN_WIDTH, cfg.SCREEN_HEIGHT)); pygame.display.set_caption(cfg.TITLE)
        self.clock, self.fonts, self.sounds = pygame.time.Clock(), load_fonts(), SoundManager()
        self.high_score, self.running, self.difficulty = load_high_score(), False, "normal"
        self.states = StateManager(self)
        self.states.register(StateId.MENU, MenuState); self.states.register(StateId.CONTROLS, ControlsState); self.states.register(StateId.SETTINGS, SettingsState)
        self.states.register(StateId.PLAY, PlayState); self.states.register(StateId.PAUSE, PauseState); self.states.register(StateId.GAME_OVER, GameOverState)
    def submit_score(self, score):
        if score <= self.high_score: return False
        self.high_score = score; save_high_score(score); return True
    def quit(self): self.running = False
    def run(self):
        self.running = True; self.states.change(StateId.MENU)
        while self.running:
            dt = min(self.clock.tick(cfg.FPS) / cfg.MS_PER_SECOND, cfg.MAX_FRAME_TIME)
            for event in pygame.event.get():
                if event.type == pygame.QUIT: self.quit()
                else: self.states.handle_event(event)
            self.states.update(dt); self.states.draw(self.screen); pygame.display.flip()
        pygame.quit()
