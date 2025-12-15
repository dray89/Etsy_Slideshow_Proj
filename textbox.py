from enum import Enum
from helpers import draw_rect, draw_border
from render_text import TextRenderer
from view_constants import ViewConstants
from glfw_wrapper import GLFWConstants


class TextBoxConstants(Enum):
    """Textbox configuration constants."""

    TEXTBOX_HEIGHT = 40
    TEXTBOX_PADDING = 10

    # Colors
    TEXTBOX_BG = (1, 1, 1, 1)
    TEXTBOX_BORDER = (0.7, 0.7, 0.7, 1)
    TEXTBOX_BORDER_FOCUSED = (0.13, 0.4, 0.75, 1)
    TEXT_COLOR = (45, 55, 72, 255)
    PLACEHOLDER_COLOR = (160, 174, 192, 255)

    TEXT_SIZE = 13
    BORDER_WIDTH = 2


class TextBox:
    """Textbox input component."""

    def __init__(self, x, y, width, placeholder="", initial_value="", height=None, text_size=None):
        """Initialize textbox.

        Args:
            x: X position
            y: Y position
            width: Width of textbox
            placeholder: Placeholder text when empty
            initial_value: Initial text value
            height: Optional custom height (defaults to TEXTBOX_HEIGHT constant)
            text_size: Optional custom text size (defaults to TEXT_SIZE constant)
        """
        self.x = x
        self.y = y
        self.width = width
        self.placeholder = placeholder
        self.value = initial_value
        self.is_focused = False
        self.text_renderer = TextRenderer()
        self.height = height if height is not None else TextBoxConstants.TEXTBOX_HEIGHT.value
        self.text_size = text_size if text_size is not None else TextBoxConstants.TEXT_SIZE.value

    def draw(self):
        """Draw the textbox."""
        # Custom logging logic: Drawing textbox
        # Draw textbox background
        draw_rect(
            self.x,
            self.y,
            self.width,
            self.height,
            TextBoxConstants.TEXTBOX_BG.value
        )

        # Draw border
        border_color = TextBoxConstants.TEXTBOX_BORDER_FOCUSED.value if self.is_focused else TextBoxConstants.TEXTBOX_BORDER.value
        draw_border(
            self.x,
            self.y,
            self.width,
            self.height,
            border_color,
            TextBoxConstants.BORDER_WIDTH.value
        )

        # Draw text or placeholder
        text_y = self.y + TextBoxConstants.TEXTBOX_PADDING.value
        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, self.text_size)

        if self.value:
            self.text_renderer.draw_text_over_image(
                self.value,
                self.x + TextBoxConstants.TEXTBOX_PADDING.value,
                text_y,
                ViewConstants.WINDOW_WIDTH.value,
                ViewConstants.WINDOW_HEIGHT.value,
                TextBoxConstants.TEXT_COLOR.value
            )
        elif self.placeholder and not self.is_focused:
            self.text_renderer.draw_text_over_image(
                self.placeholder,
                self.x + TextBoxConstants.TEXTBOX_PADDING.value,
                text_y,
                ViewConstants.WINDOW_WIDTH.value,
                ViewConstants.WINDOW_HEIGHT.value,
                TextBoxConstants.PLACEHOLDER_COLOR.value
            )

    def handle_click(self, x, y):
        """Handle click on textbox.

        Args:
            x: Click x position
            y: Click y position

        Returns:
            True if textbox was clicked, False otherwise
        """
        # Custom logging logic: Handling click on textbox
        if (self.x <= x <= self.x + self.width and
            self.y <= y <= self.y + self.height):
            self.is_focused = True
            return True
        else:
            self.is_focused = False
            return False

    def handle_key(self, key, action):
        """Handle keyboard input for textbox.

        Args:
            key: Key code
            action: Key action (press, release, etc.)

        Returns:
            True if key was handled, False otherwise
        """
        if not self.is_focused:
            return False

        # Custom logging logic: Handling keyboard input

        # Only process key press and repeat events
        if action not in [GLFWConstants.PRESS, GLFWConstants.REPEAT]:
            return False

        # Handle backspace
        if key == GLFWConstants.KEY_BACKSPACE:
            if len(self.value) > 0:
                self.value = self.value[:-1]
            return True

        # Handle numpad keys
        numpad_map = {
            GLFWConstants.KEY_KP_0: '0',
            GLFWConstants.KEY_KP_1: '1',
            GLFWConstants.KEY_KP_2: '2',
            GLFWConstants.KEY_KP_3: '3',
            GLFWConstants.KEY_KP_4: '4',
            GLFWConstants.KEY_KP_5: '5',
            GLFWConstants.KEY_KP_6: '6',
            GLFWConstants.KEY_KP_7: '7',
            GLFWConstants.KEY_KP_8: '8',
            GLFWConstants.KEY_KP_9: '9',
            GLFWConstants.KEY_KP_DECIMAL: '.'
        }

        if key in numpad_map:
            self.value += numpad_map[key]
            return True

        # Handle printable characters
        if 32 <= key <= 126:  # Printable ASCII range
            char = chr(key)
            self.value += char
            return True

        return False

    def handle_char(self, codepoint):
        """Handle character input (for text entry).

        Args:
            codepoint: Unicode code point of character

        Returns:
            True if character was handled, False otherwise
        """
        if not self.is_focused:
            return False

        # Custom logging logic: Handling character input

        # Add character to value
        char = chr(codepoint)
        self.value += char
        return True

    def get_value(self):
        """Get the current textbox value.

        Returns:
            Current text value
        """
        return self.value

    def set_value(self, value):
        """Set the textbox value.

        Args:
            value: New text value
        """
        self.value = str(value)

    def clear(self):
        """Clear the textbox value."""
        self.value = ""
