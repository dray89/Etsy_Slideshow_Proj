import glfw_wrapper as glfw
import gl_wrapper as gl
from enum import Enum
from gui import AppWindow
from view_manager import ViewManager
from icon import Icon
from background import Background
from view_constants import ViewConstants, AppConstants
from gui import AppWindowConstants
from helpers import draw_rect, resource_path, draw_texture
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
        # Initialize logger first
        self.logger = AsyncLogger(
            app_name=ViewConstants.APP_NAME.value,
            log_level=logging.INFO,
            enable_console=False,
            enable_file=True,
            enable_json_format=False
        )

        self.window = None
        self.icon = None
        self.background = None
        self.view_manager = None
        self.sidebar = None

        self.scroll_offset = 0  # Current scroll position (pixels)
        self.max_scroll = 0  # Maximum scroll based on content height
        self.content_height = 0  # Total content height

        try:
            # Create the window (just handles OpenGL/GLFW)
            self.window = AppWindow()

            # Create the icon
            self.icon = Icon()

            # Create the background (shared by all views)
            self.background = Background(resource_path(ViewConstants.BACKGROUND_PATH.value))

            # Load app name logo
            self.app_name_texture, app_name_img = gl.load_texture(resource_path('assets/app_name.png'), transpose=False)
            self.app_name_width = int(app_name_img.width * ViewConstants.TITLE_WIDTH_MULTIPLE.value)
            self.app_name_height = int(app_name_img.height * ViewConstants.TITLE_HEIGHT_MULTIPLE.value)

            # Create the view manager with all screens (pass background reference)
            self.view_manager = ViewManager(self.background)

            # Set up event callbacks
            glfw.set_mouse_button_callback(self.window.window, self._on_mouse_button)
            glfw.set_cursor_pos_callback(self.window.window, self._on_mouse_move)
            
            glfw.set_key_callback(self.window.window, self._on_key)
            glfw.set_scroll_callback(self.window.window, self._on_scroll)

            # Run the application
            self.run()

        except Exception as e:
            self.logger.critical("Application initialization failed", exception=e)
            raise RuntimeError(f"Failed to initialize application: {e}") from e

        finally:
            # Cleanup resources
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

        # Stop logger queue listener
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

    def render_sidebar_and_background(self):
        """Render sidebar and background."""
        # Draw the background ONCE (shows as border around views)
        self.background.draw()

    def draw_title(self):
        """Draw the app name logo."""
        title_x = ViewConstants.CARD_X.value + ViewConstants.TITLE_X_OFFSET.value
        title_y = ViewConstants.CARD_Y.value + ViewConstants.TITLE_Y_OFFSET.value

        draw_texture(
            self.app_name_texture,
            title_x,
            title_y,
            self.app_name_width,
            self.app_name_height
        )

    def draw(self):
        """Render sidebar, background, and current view."""

        # Let AppWindow handle the OpenGL setup
        # Skip rendering if window is minimized
        if not self.window.prepare_frame():
            return

        self.render_sidebar_and_background()

        # Draw the app title
        self.draw_title()

        # Draw the current view (only card + content)
        current_view = self.view_manager.get_current_view()

        # Set up clipping region for scrollable content (card area only)
        gl.enable(cap=gl.GLConstants.SCISSOR_TEST)
        card_x = int(ViewConstants.CARD_X.value)
        card_y = int(ViewConstants.CARD_Y.value)
        card_width = int(ViewConstants.CARD_WIDTH.value)
        card_height = int(ViewConstants.CARD_HEIGHT.value)
        # Get content height from current view if available
        current_view = self.view_manager.get_current_view()
        if hasattr(current_view, "get_content_height"):
            self.content_height = current_view.get_content_height()   # Default to card height
        else:
            self.content_height = card_height

        # Set scissor box (origin is bottom-left in OpenGL)
        window_height = AppWindowConstants.WINDOW_HEIGHT.value
        gl.scissor(x=card_x, y=window_height - card_y - card_height,
                   width=card_width, height=card_height)

        # Save matrix state
        gl.push_matrix()

        # Apply scroll offset translation (rounded to prevent sub-pixel text distortion)
        gl.translate(tx=0, ty=-round(self.scroll_offset), tz=0)

        current_view.draw()

        # Restore matrix state
        gl.pop_matrix()

        # Disable clipping
        gl.disable(cap=gl.GLConstants.SCISSOR_TEST)

        # Draw scroll bar if needed
        if self.max_scroll > 0:
            self.draw_scrollbar()

        # Swap buffers
        glfw.swap_buffers(self.window.window)

    def _on_mouse_button(self, window, button, action, mods):
        """Handle mouse button clicks.

        Parameters
        ----------
        window : Any
            GLFW window handle.
        button : int
            Which mouse button (left, right, middle).
        action : int
            Press or release.
        mods : int
            Modifier keys (Ctrl, Shift, etc.).
        """
        # Only handle left mouse button press
        if button == 0 and action == 1:  # Left button, press
            # Get mouse position
            x, y = glfw.get_cursor_pos(window)

            # Adjust y coordinate for scroll offset (content is translated)
            # Elements inside scrolled area are shifted up by scroll_offset
            adjusted_y = y + self.scroll_offset

            # Otherwise let current view handle it with adjusted coordinates
            current_view = self.view_manager.get_current_view()
            result = current_view.handle_click(x, adjusted_y)
            if result: # If the view handled the click
                self.view_manager.switch_to(result)
                # Reset scroll when switching views
                self.scroll_offset = 0
                self.max_scroll = 0
        elif button == 0 and action == 0:  # Left button, release
            x, y = glfw.get_cursor_pos(window)
            adjusted_y = y + self.scroll_offset
            current_view = self.view_manager.get_current_view()
            if hasattr(current_view, "handle_mouse_release"):
                result = current_view.handle_mouse_release(x, adjusted_y)
                if result:
                    self.view_manager.switch_to(result)
                    self.scroll_offset = 0
                    self.max_scroll = 0

    def _on_mouse_move(self, window, xpos, ypos):
        """Handle mouse movement.

        Parameters
        ----------
        window : Any
            GLFW window handle.
        xpos : float
            Mouse X position.
        ypos : float
            Mouse Y position.
        """
        # Let current view handle mouse movement (adjusted for scroll offset)
        current_view = self.view_manager.get_current_view()
        current_view.handle_mouse_move(xpos, ypos + self.scroll_offset)

    def _on_key(self, window, key, scancode, action, mods):
        """Handle keyboard input.

        Parameters
        ----------
        window : Any
            GLFW window handle.
        key : int
            Key code.
        scancode : int
            System-specific scancode.
        action : int
            Key action (press, release, repeat).
        mods : int
            Modifier keys (Ctrl, Shift, etc.).
        """
        # Forward keyboard input to current view
        current_view = self.view_manager.get_current_view()
        current_view.handle_key(key, scancode, action, mods, self.window.window)

    def _on_scroll(self, window, xoffset, yoffset):
        """Handle mouse scroll wheel.

        Parameters
        ----------
        window : Any
            GLFW window handle.
        xoffset : float
            Horizontal scroll amount (usually 0).
        yoffset : float
            Vertical scroll amount (positive = scroll up, negative = scroll down).
        """
        # Get mouse position and forward to current view for dropdown scrolling
        x, y = glfw.get_cursor_pos(window)
        current_view = self.view_manager.get_current_view()
        if hasattr(current_view, "handle_scroll"):
            current_view.handle_scroll(int(x), int(y), yoffset)

        # Update scroll offset (inverted: positive yoffset = scroll up = decrease offset)
        self.scroll_offset -= yoffset * AppConstants.SCROLL_SPEED.value

        # Calculate max scroll based on content height
        card_height = ViewConstants.CARD_HEIGHT.value

        # Get content height from current view if available
        current_view = self.view_manager.get_current_view()
        if hasattr(current_view, "get_content_height"):
            self.content_height = current_view.get_content_height()   # Default to card height
        else:
            self.content_height = card_height
        # Max scroll is how much content extends beyond visible area
        self.max_scroll = max(0, self.content_height - card_height)

        # Clamp scroll offset to valid range
        self.scroll_offset = max(0, min(self.scroll_offset, self.max_scroll))

    def draw_scrollbar(self):
        """Draw vertical scrollbar on the right side of content area."""
        # Scrollbar dimensions
        scrollbar_width = AppConstants.SCROLLBAR_WIDTH.value
        scrollbar_x = ViewConstants.CARD_X.value + ViewConstants.CARD_WIDTH.value - scrollbar_width - AppConstants.SCROLLBAR_MARGIN.value
        scrollbar_y = ViewConstants.CARD_Y.value + AppConstants.SCROLLBAR_MARGIN.value
        scrollbar_track_height = ViewConstants.CARD_HEIGHT.value - AppConstants.SCROLLBAR_VERTICAL_MARGIN.value

        # Calculate thumb size and position
        visible_ratio = min(1.0, ViewConstants.CARD_HEIGHT.value / self.content_height)
        thumb_height = max(AppConstants.SCROLLBAR_MIN_THUMB_HEIGHT.value, scrollbar_track_height * visible_ratio)

        # Thumb position based on scroll offset
        scroll_ratio = self.scroll_offset / self.max_scroll if self.max_scroll > 0 else 0
        thumb_y = scrollbar_y + (scrollbar_track_height - thumb_height) * scroll_ratio

        # Draw scrollbar track
        draw_rect(scrollbar_x, scrollbar_y, scrollbar_width, scrollbar_track_height, AppConstants.SCROLLBAR_TRACK_COLOR.value)

        # Draw scrollbar thumb
        draw_rect(scrollbar_x, thumb_y, scrollbar_width, thumb_height, AppConstants.SCROLLBAR_THUMB_COLOR.value)

def main():
    """Entry point for the application."""
    app = App()


if __name__ == "__main__":
    main()
