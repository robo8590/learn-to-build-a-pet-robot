"""Robot face display (GTK 4 + Cairo/Pango, own thread).

Shows the face states from ARCHITECTURE.md section 8.3 plus wrapped
caption text, drawn natively at the panel resolution (1024x600 on the
Pi's 7" LCD) instead of rendering small and scaling the bitmap.
Rendering runs in a daemon thread fed by a queue so it never blocks the
voice loop. If there is no display, GTK is unavailable, or the window
is closed, the thread logs and exits; ``show()`` becomes a no-op and
the voice loop carries on without a face.

Preview with ``python -m sparky.display.face`` on a machine with a local
Wayland or X11 session (it cycles through every state).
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

# Native design size of the 7" panel; coordinates are drawn in real pixels
# and only scale as vectors if the window ends up a different size.
WIDTH, HEIGHT = 1024, 600
BG = (18, 20, 38)
FACE = (32, 36, 58)
FACE_EDGE = (90, 120, 180)
EYE = (120, 220, 255)
TEXT = (235, 240, 255)
ERROR_BG = (48, 22, 22)


def _rounded_rect(cr, x, y, w, h, r):
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    cr.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    cr.close_path()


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
            import gi

            gi.require_version("Gtk", "4.0")
            gi.require_version("Gdk", "4.0")
            from gi.repository import Gdk, GLib, Gtk
        except (ImportError, ValueError):
            logger.warning("GTK 4 not available; face display disabled.")
            return

        try:
            Gtk.init_check()
            # get_default() can be None even when init_check() succeeds
            # (GTK 4 opens the display lazily), so ask for it explicitly.
            if Gdk.Display.open(None) is None:
                raise RuntimeError("no default display")
        except Exception:
            logger.warning("No display available; face display disabled.", exc_info=True)
            return

        fullscreen = self._want_fullscreen()
        current = ["idle", "Say Hey Sparky to talk."]
        start = time.monotonic()
        loop = GLib.MainLoop()
        source = [0]

        window = Gtk.Window()
        window.set_title("Sparky")
        window.set_default_size(WIDTH, HEIGHT)
        if fullscreen:
            window.set_decorated(False)
        area = Gtk.DrawingArea()
        area.set_hexpand(True)
        area.set_vexpand(True)

        def on_draw(_area, cr, width, height):
            FaceDisplay._draw(
                cr, width, height, current[0], current[1], time.monotonic() - start
            )

        def on_close(_window):
            logger.info("Face window closed; continuing headless.")
            loop.quit()
            return False

        area.set_draw_func(on_draw)
        window.set_child(area)
        window.connect("close-request", on_close)
        if fullscreen:
            try:
                window.set_cursor_from_name("none")
            except Exception:
                pass

        def tick():
            try:
                while True:
                    current[0], current[1] = self._queue.get_nowait()
            except queue.Empty:
                pass
            area.queue_draw()
            if self._stop.is_set():
                source[0] = 0
                loop.quit()
                return GLib.SOURCE_REMOVE
            return GLib.SOURCE_CONTINUE

        try:
            window.present()
            if fullscreen:
                window.fullscreen()
            source[0] = GLib.timeout_add(33, tick)
            loop.run()
        finally:
            if source[0]:
                GLib.source_remove(source[0])
            try:
                window.destroy()
            except Exception:
                pass

    @staticmethod
    def _want_fullscreen():
        """Fullscreen under the local Wayland kiosk; windowed on X11/dev."""
        override = os.environ.get("ROBOT_FACE_FULLSCREEN")
        if override is not None:
            return override.strip().lower() not in ("", "0", "false", "no", "off")
        return bool(os.environ.get("WAYLAND_DISPLAY"))

    @staticmethod
    def _draw(cr, w, h, state, text, t):
        """Paint one native frame at ``w`` x ``h`` on a Cairo context."""
        import cairo
        import gi

        gi.require_version("Pango", "1.0")
        gi.require_version("PangoCairo", "1.0")
        from gi.repository import Pango, PangoCairo

        def rgb(color):
            cr.set_source_rgb(color[0] / 255.0, color[1] / 255.0, color[2] / 255.0)

        # Vector scale from the 1024x600 design grid. The kiosk draws 1:1;
        # other window sizes re-layout instead of scaling a bitmap.
        k = min(w / WIDTH, h / HEIGHT)
        cx = w / 2.0
        cy = h / 2.0 - 85.0 * k
        lw = 9.0 * k

        rgb(ERROR_BG if state == "error" else BG)
        cr.paint()

        def line(x1, y1, x2, y2, width=lw):
            cr.set_line_width(width)
            cr.set_line_cap(cairo.LINE_CAP_ROUND)
            cr.move_to(x1, y1)
            cr.line_to(x2, y2)
            cr.stroke()

        def circle(x, y, r):
            cr.arc(x, y, r, 0, 2 * math.pi)
            cr.fill()

        # Rounded head
        hw, hh, hr = 215.0 * k, 180.0 * k, 68.0 * k
        _rounded_rect(cr, cx - hw, cy - hh, 2 * hw, 2 * hh, hr)
        rgb(FACE)
        cr.fill()
        _rounded_rect(cr, cx - hw, cy - hh, 2 * hw, 2 * hh, hr)
        cr.set_line_width(6.0 * k)
        rgb(FACE_EDGE)
        cr.stroke()

        blink = (t % 4.0) > 3.85
        eye_y = cy - 42.0 * k
        lx, rx = cx - 90.0 * k, cx + 90.0 * k
        mouth_y = cy + 92.0 * k

        rgb(EYE)

        def eye(x, r, look=(0.0, 0.0)):
            if blink or state in ("waking", "error"):
                line(x - r, eye_y, x + r, eye_y)
            else:
                circle(x + look[0], eye_y + look[1], r)

        def arc_mouth(r, start_angle, end_angle, width=lw):
            cr.set_line_width(width)
            cr.set_line_cap(cairo.LINE_CAP_ROUND)
            cr.arc(cx, cy + 24.0 * k, r, start_angle, end_angle)
            cr.stroke()

        def line_mouth(half):
            line(cx - half, mouth_y, cx + half, mouth_y)

        if state == "idle":
            eye(lx, 19 * k)
            eye(rx, 19 * k)
            arc_mouth(58 * k, math.pi * 0.15, math.pi * 0.85)
        elif state == "listening":
            eye(lx, 31 * k)
            eye(rx, 31 * k)
            circle(cx, mouth_y, 15 * k)
        elif state == "thinking":
            ox = 12 * k * math.sin(t * 2)
            eye(lx, 25 * k, (ox, -10 * k))
            eye(rx, 25 * k, (ox, -10 * k))
            line_mouth(58 * k)
        elif state == "waking":
            eye(lx, 25 * k)
            eye(rx, 25 * k)
            for i in range(3):
                phase = (t * 2 + i / 3) % 1.0
                circle(
                    cx + (i - 1) * 58 * k,
                    mouth_y,
                    (7 + 9 * phase) * k,
                )
        elif state == "speaking":
            eye(lx, 26 * k)
            eye(rx, 26 * k)
            open_r = (19 + 17 * abs(math.sin(t * 9))) * k
            cr.save()
            cr.translate(cx, mouth_y)
            cr.scale(44 * k, open_r)
            cr.arc(0, 0, 1, 0, 2 * math.pi)
            cr.restore()
            cr.fill()
        elif state == "happy":
            for x in (lx, rx):
                cr.set_line_width(lw)
                cr.set_line_cap(cairo.LINE_CAP_ROUND)
                cr.arc(x, eye_y + 12 * k, 33 * k, math.pi, 2 * math.pi)
                cr.stroke()
            arc_mouth(80 * k, math.pi * 0.15, math.pi * 0.85)
        elif state == "encouraging":
            eye(lx, 26 * k)
            eye(rx, 26 * k)
            line(lx - 40 * k, eye_y - 56 * k, lx + 40 * k, eye_y - 68 * k)
            line(rx - 40 * k, eye_y - 68 * k, rx + 40 * k, eye_y - 56 * k)
            arc_mouth(72 * k, math.pi * 0.2, math.pi * 0.8)
        elif state == "curious":
            eye(lx, 21 * k)
            eye(rx, 35 * k)
            line(lx - 36 * k, eye_y - 56 * k, lx + 36 * k, eye_y - 66 * k)
            arc_mouth(50 * k, math.pi * 0.2, math.pi * 0.8)
        else:  # error
            for x in (lx, rx):
                line(x - 26 * k, eye_y - 26 * k, x + 26 * k, eye_y + 26 * k)
                line(x - 26 * k, eye_y + 26 * k, x + 26 * k, eye_y - 26 * k)
            line_mouth(58 * k)

        # Caption: Pango-measured word wrap, last three lines, bottom aligned.
        font_size = 34.0 * k
        desc = Pango.FontDescription("DejaVu Sans")
        desc.set_weight(Pango.Weight.BOLD)
        desc.set_absolute_size(font_size * Pango.SCALE)
        layout = PangoCairo.create_layout(cr)
        layout.set_font_description(desc)
        max_width = w - 120.0 * k
        lines, current_line = [], ""
        for word in text.split():
            trial = f"{current_line} {word}".strip()
            layout.set_text(trial, -1)
            if layout.get_pixel_size()[0] <= max_width or not current_line:
                current_line = trial
            else:
                lines.append(current_line)
                current_line = word
        if current_line:
            lines.append(current_line)
        lines = lines[-3:]

        line_h = font_size * 1.3
        block_y = h - 42.0 * k - len(lines) * line_h
        rgb(TEXT)
        for i, caption in enumerate(lines):
            layout.set_text(caption, -1)
            line_w = layout.get_pixel_size()[0]
            cr.move_to((w - line_w) / 2.0, block_y + i * line_h)
            PangoCairo.show_layout(cr, layout)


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
