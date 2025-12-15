import glfw_wrapper as glfw
import gl_wrapper as gl
from pathlib import Path
from gui import AppWindow
from slideshow_view import SlideshowView
from icon import Icon
from background import Background
from async_logger import AsyncLogger
import logging

class App:
    """Main application coordinator that handles all business logic and view management."""

    def __init__(self):
        """Initialize and wire up all application components.

        Raises
        ------
        RuntimeError
            If initialization fails at any stage.
        """
        self.logger = AsyncLogger(
            app_name="Art Slideshow Studio",
            log_level=logging.INFO,
            enable_console=False,
            enable_file=True,
            enable_json_format=False
        )

        self.window = None
        self.icon = None
        self.background = None
        self.slideshow_view = None

        try:
            self.window = AppWindow()

            self.icon = Icon()

            background_path = Path(__file__).resolve().parent / "assets" / "background.png"
            if background_path.exists():
                self.background = Background(str(background_path))
            else:
                self.background = None

            self.slideshow_view = SlideshowView()

            glfw.set_mouse_button_callback(self.window.window, self._on_mouse_button)
            glfw.set_key_callback(self.window.window, self._on_key)
            glfw.set_drop_callback(self.window.window, self._on_file_drop)
            glfw.set_scroll_callback(self.window.window, self._on_scroll)

            self.run()

        except Exception as e:
            self.logger.critical("Application initialization failed", exception=e)
            raise RuntimeError(f"Failed to initialize application: {e}") from e

        finally:
            self._cleanup()

    def _cleanup(self):
        """Clean up all resources (called on exit or failure)."""
        try:
            if self.icon and self.icon.texture_id is not None:
                gl.delete_textures(1, [self.icon.texture_id])
        except Exception as e:
            self.logger.warning("Failed to cleanup icon texture", exception=e)

        try:
            glfw.terminate()
        except Exception as e:
            self.logger.warning("Failed to terminate GLFW", exception=e)

        if hasattr(self, 'logger') and hasattr(self.logger, 'queue_listener'):
            self.logger.queue_listener.stop()

    def run(self):
        """Run the main application loop."""
        icon_set = False
        while not glfw.window_should_close(self.window.window):
            self.draw()
            if not icon_set:
                self.icon.set_window_icon(self.window.window)
                icon_set = True
            glfw.poll_events()

    def draw(self):
        """Render background and current view."""
        if not self.window.prepare_frame():
            return

        if self.background:
            self.background.draw()

        self.slideshow_view.draw()

        glfw.swap_buffers(self.window.window)

    def _on_mouse_button(self, window, button, action, mods):
        """Handle mouse button clicks."""
        if button == 0 and action == 1:
            x, y = glfw.get_cursor_pos(window)
            self.slideshow_view.handle_click(int(x), int(y))

    def _on_key(self, window, key, scancode, action, mods):
        """Handle keyboard input."""
        if action == glfw.GLFWConstants.PRESS:
            if key == glfw.GLFWConstants.KEY_ESCAPE:
                glfw.window_should_close(window)

            elif key == ord('N'):
                self.slideshow_view.image_loader.next_image()

            elif key == ord('B'):
                self.slideshow_view.image_loader.previous_image()

            elif key == ord('S'):
                self.slideshow_view.image_loader.toggle_shuffle()

            elif key == ord('L'):
                self.slideshow_view.image_loader.toggle_loop()

            elif key == ord('=') or key == ord('+'):
                self.slideshow_view.adjust_fps(1)

            elif key == ord('-') or key == ord('_'):
                self.slideshow_view.adjust_fps(-1)

    def _on_file_drop(self, window, paths):
        """Handle file drop events."""
        self.slideshow_view.handle_file_drop(paths)

    def _on_scroll(self, window, xoffset, yoffset):
        """Handle scroll events."""
        x, y = glfw.get_cursor_pos(window)
        self.slideshow_view.handle_scroll(int(x), int(y), yoffset)

def main():
    """Entry point for the application."""
    app = App()


if __name__ == "__main__":
    main()
