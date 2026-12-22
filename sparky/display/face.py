"""Robot face display (pygame, own thread).

Shows the face states from ARCHITECTURE.md section 8.3 plus wrapped
caption text. Rendering runs in a daemon thread fed by a queue so it
never blocks the voice loop. If there is no display (headless run),
the thread logs a warning and exits; ``show()`` becomes a no-op and
the voice loop carries on without a face.

Preview with ``python -m sparky.display.face``, which cycles through
every state.
"""

import logging
import math
import os
import queue
import threading
import time

logger = logging.getLogger(__name__)

STATES = (
    "idle",
    "listening",
    "thinking",
    "waking",
    "speaking",
    "happy",
    "encouraging",
    "curious",
    "error",
)

WIDTH, HEIGHT = 480, 320
BG = (18, 20, 38)
FACE = (32, 36, 58)
FACE_EDGE = (90, 120, 180)
EYE = (120, 220, 255)
TEXT = (235, 240, 255)
ERROR_BG = (48, 22, 22)


def _wrap(font, text, max_width):
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if font.size(trial)[0] <= max_width or not line:
            line = trial
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines[-3:]


class FaceDisplay:
    """Face + caption window; call ``show(state, text)`` from any thread."""

    def __init__(self):
        self._queue = queue.Queue()
        self._stop = threading.Event()
        self._thread = None
        self._current = None

    def start(self):
        self._thread = threading.Thread(
            target=self._run, name="face-display", daemon=True
        )
        self._thread.start()
        return self

    def show(self, state, text=""):
        item = (state, text or "")
        if item == self._current:
            return
        self._current = item
        self._queue.put(item)

    def stop(self):
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=2)

    # -- rendering thread -------------------------------------------------

    def _run(self):
        try:
            import pygame
        except ImportError:
            logger.warning("pygame not installed; face display disabled.")
            return
        # Display+font only, NOT pygame.init(): full init brings up SDL
        # audio, which grabs the (exclusive) ALSA playback device and
        # makes every sounddevice playback fail with PaErrorCode -9985.
        try:
            pygame.display.init()
            pygame.font.init()
            if self._want_fullscreen(pygame):
                # (0, 0) asks SDL for the current output size, so the face
                # fills the 1024x600 LCD under the kiosk compositor.
                try:
                    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                except pygame.error:
                    logger.warning(
                        "Fullscreen unavailable; using a window.", exc_info=True
                    )
                    screen = pygame.display.set_mode((WIDTH, HEIGHT))
                else:
                    pygame.mouse.set_visible(False)
            else:
                screen = pygame.display.set_mode((WIDTH, HEIGHT))
            pygame.display.set_caption("Sparky")
            font = pygame.font.Font(None, 26)
        except Exception:
            logger.warning("No display available; face display disabled.", exc_info=True)
            return

        # Draw at the original 480x320 resolution, then scale the finished
        # frame up. This keeps the existing face art and caption layout while
        # filling modern screens without a rewrite.
        scene = pygame.Surface((WIDTH, HEIGHT))
        state, text = "idle", "Say Hey Sparky to talk."
        clock = pygame.time.Clock()
        start = time.monotonic()
        try:
            while not self._stop.is_set():
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        logger.info("Face window closed; continuing headless.")
                        return
                try:
                    state, text = self._queue.get_nowait()
                except queue.Empty:
                    pass
                self._draw(pygame, scene, font, state, text, time.monotonic() - start)
                self._present(pygame, scene, screen)
                pygame.display.flip()
                clock.tick(30)
        finally:
            pygame.display.quit()

    @staticmethod
    def _want_fullscreen(pygame):
        """Fullscreen on the local Wayland kiosk; windowed over ssh -Y."""
        override = os.environ.get("ROBOT_FACE_FULLSCREEN")
        if override is not None:
            return override.strip().lower() not in ("", "0", "false", "no", "off")
        return pygame.display.get_driver() == "wayland"

    @staticmethod
    def _present(pygame, scene, screen):
        """Scale the 480x320 scene to the screen, preserving aspect ratio."""
        screen_w, screen_h = screen.get_size()
        if (screen_w, screen_h) == (WIDTH, HEIGHT):
            screen.blit(scene, (0, 0))
            return
        scale = min(screen_w / WIDTH, screen_h / HEIGHT)
        size = (max(1, round(WIDTH * scale)), max(1, round(HEIGHT * scale)))
        scaled = (
            scene
            if size == (WIDTH, HEIGHT)
            else pygame.transform.smoothscale(scene, size)
        )
        # Match the letterbox to the scene background (BG or ERROR_BG) so the
        # side bars blend into the face instead of looking like black borders.
        screen.fill(scene.get_at((0, 0)))
        screen.blit(
            scaled,
            ((screen_w - size[0]) // 2, (screen_h - size[1]) // 2),
        )

    def _draw(self, pg, screen, font, state, text, t):
        screen.fill(ERROR_BG if state == "error" else BG)
        cx, cy = WIDTH // 2, HEIGHT // 2 - 30
        # Rounded head: inset rect + corner circles (no rounded_rect in pygame 2.6).
        r = 36
        pg.draw.rect(screen, FACE, (cx - 130, cy - 110 + r, 260, 220 - 2 * r))
        pg.draw.rect(screen, FACE, (cx - 130 + r, cy - 110, 260 - 2 * r, 220))
        for px, py in ((cx - 130 + r, cy - 110 + r), (cx + 130 - r, cy - 110 + r),
                       (cx - 130 + r, cy + 110 - r), (cx + 130 - r, cy + 110 - r)):
            pg.draw.circle(screen, FACE, (px, py), r)
        pg.draw.rect(screen, FACE_EDGE, (cx - 130, cy - 110, 260, 220), 3)

        blink = (t % 4.0) > 3.85
        eye_y = cy - 25
        lx, rx = cx - 55, cx + 55

        def eye(x, r, look=(0, 0)):
            if blink or state in ("waking", "error"):
                pg.draw.line(screen, EYE, (x - r, eye_y), (x + r, eye_y), 5)
            else:
                pg.draw.circle(screen, EYE, (x + look[0], eye_y + look[1]), r)

        def arc_mouth(r, start, end, width=5):
            pg.draw.arc(
                screen, EYE,
                (cx - r, cy + 10 - r, 2 * r, 2 * r), start, end, width,
            )

        if state == "idle":
            eye(lx, 10); eye(rx, 10)
            arc_mouth(28, math.pi * 1.15, math.pi * 1.85)
        elif state == "listening":
            eye(lx, 16); eye(rx, 16)
            pg.draw.circle(screen, EYE, (cx, cy + 45), 8)
        elif state == "thinking":
            ox = int(6 * math.sin(t * 2))
            eye(lx, 13, (ox, -5)); eye(rx, 13, (ox, -5))
            pg.draw.line(screen, EYE, (cx - 30, cy + 45), (cx + 30, cy + 45), 5)
        elif state == "waking":
            eye(lx, 13); eye(rx, 13)
            for i in range(3):
                phase = (t * 2 + i / 3) % 1.0
                pg.draw.circle(screen, EYE, (cx - 30 + i * 30, cy + 45), int(4 + 5 * phase))
        elif state == "speaking":
            eye(lx, 14); eye(rx, 14)
            open_r = int(10 + 9 * abs(math.sin(t * 9)))
            pg.draw.ellipse(screen, EYE, (cx - 22, cy + 30, 44, 2 * open_r))
        elif state == "happy":
            for x in (lx, rx):
                pg.draw.arc(screen, EYE, (x - 18, eye_y - 14, 36, 28), math.pi, 2 * math.pi, 6)
            arc_mouth(42, math.pi * 0.15, math.pi * 0.85)
        elif state == "encouraging":
            eye(lx, 14); eye(rx, 14)
            pg.draw.line(screen, EYE, (lx - 20, eye_y - 28), (lx + 20, eye_y - 34), 5)
            pg.draw.line(screen, EYE, (rx - 20, eye_y - 34), (rx + 20, eye_y - 28), 5)
            arc_mouth(38, math.pi * 0.2, math.pi * 0.8)
        elif state == "curious":
            eye(lx, 11); eye(rx, 19)
            pg.draw.line(screen, EYE, (lx - 18, eye_y - 26), (lx + 18, eye_y - 32), 5)
            arc_mouth(26, math.pi * 1.2, math.pi * 1.8)
        else:  # error
            for x in (lx, rx):
                pg.draw.line(screen, EYE, (x - 12, eye_y - 12), (x + 12, eye_y + 12), 5)
                pg.draw.line(screen, EYE, (x - 12, eye_y + 12), (x + 12, eye_y - 12), 5)
            pg.draw.line(screen, EYE, (cx - 30, cy + 45), (cx + 30, cy + 45), 5)

        for i, line in enumerate(_wrap(font, text, WIDTH - 60)):
            surf = font.render(line, True, TEXT)
            screen.blit(surf, ((WIDTH - surf.get_width()) // 2, HEIGHT - 58 + i * 24))


def demo():
    display = FaceDisplay().start()
    captions = {
        "idle": "Say Hey Sparky to talk.",
        "listening": "I'm listening...",
        "thinking": "Let me think...",
        "waking": "Waking up my thinking server...",
        "speaking": "Hello! I can talk and show text.",
        "happy": "Great job!",
        "encouraging": "You can do it!",
        "curious": "Hmm, interesting...",
        "error": "I can't reach my thinking server.",
    }
    try:
        for state in STATES:
            display.show(state, captions[state])
            time.sleep(1.5)
    except KeyboardInterrupt:
        pass
    finally:
        display.stop()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    demo()
