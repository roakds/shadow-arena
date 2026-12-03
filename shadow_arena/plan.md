# Shadow Arena — THE FINAL STRATEGY prototype

## Implementation

Extend the existing Python/Pygame architecture rather than introducing a new engine. Keep the state-machine structure and add a dedicated `Boss` entity plus explicit music context switching in `SoundManager`.

Required behavior:
- Preserve the existing wave arena and controls.
- Add a final multi-phase cyberpunk boss encounter named `THE FINAL STRATEGY`.
- Add readable attack telegraphs, a posture/stagger loop, and more demanding dodge/parry timing.
- Use the supplied music assets in menu, combat, settings, and boss contexts.
- Add a settings screen for music/SFX toggles and difficulty selection.
- Upgrade presentation with a neon cyberpunk palette, grid arena, scanlines, particles, boss HUD, and phase banners.

## Design

Three style directions: neon dojo HUD (0.06), rain-soaked megacity duel (0.04), brutal synthwave arena (0.08). Choose neon dojo HUD.

- **Design Movement:** cyberpunk combat UI fused with Sekiro-like warning signals and minimal arcade readability.
- **Core Principles:** telegraph before impact; neon contrast over dark space; every successful parry produces strong feedback; difficulty comes from timing, not visual noise.
- **Color Philosophy:** cyan is player/system clarity, magenta is boss pressure, amber is an imminent strike, and acid green marks a successful posture break.
- **Layout Paradigm:** top HUD as a thin tactical visor; arena framed by diagonal neon rails and an offset grid rather than centered panels.
- **Signature Elements:** scanline overlay, animated floor grid, magenta boss crest, cyan slash trails.
- **Interaction Philosophy:** attacks are committed, dodges have i-frames but a meaningful cooldown, and parries reward precision with posture damage.
- **Animation:** short squash/flash on hit, expanding rings on parry, phase transition pulse, and boss attack telegraphs that accelerate in phase 2.
- **Typography System:** use the project's font fallback; uppercase labels, compact numeric HUD, and high-contrast accent colors.
- **Brand Essence:** a compact cyberpunk duel prototype for players who want readable, punishing timing combat. Personality: surgical, hostile, electric.
- **Brand Voice:** short tactical messages such as “READ THE SIGNAL” and “THE FINAL STRATEGY // PHASE 2”.
- **Wordmark & Logo:** split “SHADOW // ARENA” wordmark with a diagonal slash.
- **Signature Brand Color:** electric cyan `#38F5FF`.
