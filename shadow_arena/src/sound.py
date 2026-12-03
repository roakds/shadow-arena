"""Sound effects and context-aware music playback."""
import pygame
import settings as cfg

class SoundManager:
    def __init__(self):
        self._sounds = {}
        self._music_context = None
        self.music_enabled = True
        self.sfx_enabled = True
        self.enabled = self._init_mixer()
        if self.enabled: self._load_sounds()

    @staticmethod
    def _init_mixer():
        try:
            if not pygame.mixer.get_init(): pygame.mixer.init()
        except pygame.error: return False
        return True

    def _load_sounds(self):
        for name, filename in cfg.SFX_FILES.items():
            path = cfg.SOUNDS_DIR / filename
            if path.exists():
                sound = pygame.mixer.Sound(str(path)); sound.set_volume(cfg.SFX_VOLUME); self._sounds[name] = sound

    def play(self, name):
        if self.sfx_enabled and name in self._sounds: self._sounds[name].play()

    def set_music(self, context):
        if context == self._music_context: return
        self._music_context = context
        if not self.enabled or not self.music_enabled: return
        path = cfg.SOUNDS_DIR / cfg.MUSIC_FILES.get(context, "")
        if path.exists():
            pygame.mixer.music.load(str(path)); pygame.mixer.music.set_volume(cfg.MUSIC_VOLUME); pygame.mixer.music.play(loops=cfg.MUSIC_LOOPS)

    def toggle_music(self):
        self.music_enabled = not self.music_enabled
        if self.music_enabled:
            context = self._music_context or "menu"
            self._music_context = None
            self.set_music(context)
        else:
            if self.enabled: pygame.mixer.music.stop()
        return self.music_enabled

    def toggle_sfx(self):
        self.sfx_enabled = not self.sfx_enabled
        return self.sfx_enabled
