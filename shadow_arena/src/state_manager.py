"""State machine for menu, settings, gameplay and overlays."""
from enum import Enum, auto

class StateId(Enum):
    MENU = auto()
    CONTROLS = auto()
    SETTINGS = auto()
    PLAY = auto()
    PAUSE = auto()
    GAME_OVER = auto()

class BaseState:
    is_overlay = False
    def __init__(self, game): self.game = game
    def handle_event(self, event): pass
    def update(self, dt): pass
    def draw(self, screen): pass

class StateManager:
    def __init__(self, game): self._game, self._factories, self._stack = game, {}, []
    def register(self, state_id, state_class): self._factories[state_id] = state_class
    def change(self, state_id, **kwargs): self._stack.clear(); self.push(state_id, **kwargs)
    def push(self, state_id, **kwargs): self._stack.append(self._factories[state_id](self._game, **kwargs))
    def pop(self):
        if self._stack: return self._stack.pop()
    def handle_event(self, event):
        if self._stack: self._stack[-1].handle_event(event)
    def update(self, dt):
        if self._stack: self._stack[-1].update(dt)
    def draw(self, screen):
        start = len(self._stack) - 1
        while start > 0 and self._stack[start].is_overlay: start -= 1
        for state in self._stack[start:]: state.draw(screen)
