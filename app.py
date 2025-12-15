import sys
from pathlib import Path
import glfw_wrapper as glfw
import gl_wrapper as gl
from gui import AppWindow
from slideshow_view import SlideshowView
from icon import Icon
from background import Background
from async_logger import AsyncLogger

logger = AsyncLogger(app_name="Art Slideshow Studio")


class SlideshowApp:
    """Main application class for Art Slideshow Studio."""

    def __init__(self):
        """Initialize the application."""
        self.window = AppWindow()

        background_path = Path(__file__).resolve().parent / "assets" / "background.png"
        if background_path.exists():
            self.background = Background(str(background_path))
        else:
            self.background = None

        self.slideshow_view = SlideshowView()
        self.setup_callbacks()

        icon_path = Path(__file__).resolve().parent / "icon.png"
        if icon_path.exists():
            self.icon = Icon(str(icon_path))

    def setup_callbacks(self):
        """Set up GLFW callbacks."""
        glfw.set_mouse_button_callback(self.window.window, self.on_mouse_button)
        glfw.set_key_callback(self.window.window, self.on_key)
        glfw.set_drop_callback(self.window.window, self.on_file_drop)
        glfw.set_scroll_callback(self.window.window, self.on_scroll)

    def on_mouse_button(self, window, button, action, mods):
        """Handle mouse button events."""
        if action == glfw.GLFWConstants.PRESS:
            x, y = glfw.get_cursor_pos(window)
            self.slideshow_view.handle_click(int(x), int(y))

    def on_key(self, window, key, scancode, action, mods):
        """Handle keyboard events."""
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

    def on_file_drop(self, window, paths):
        """Handle file drop events."""
        self.slideshow_view.handle_file_drop(paths)

    def on_scroll(self, window, xoffset, yoffset):
        """Handle scroll events."""
        x, y = glfw.get_cursor_pos(window)
        self.slideshow_view.handle_scroll(int(x), int(y), yoffset)

    def draw(self):
        """Draw the application."""
        if not self.window.prepare_frame():
            return

        if self.background:
            self.background.draw()

        self.slideshow_view.draw()
        glfw.swap_buffers(self.window.window)

    def run(self):
        """Run the main application loop."""
        while not glfw.window_should_close(self.window.window):
            if hasattr(self, 'icon'):
                self.icon.set_window_icon(self.window.window)

            self.draw()
            glfw.poll_events()

        glfw.terminate()


def main():
    """Entry point for the application."""
    try:
        app = SlideshowApp()
        app.run()
    except Exception as e:
        logger.error(f"Application error", exception=e)
        sys.exit(1)


if __name__ == "__main__":
    main()
