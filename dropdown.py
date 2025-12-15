from enum import Enum
from helpers import draw_rect, draw_border, calculate_text_width
from render_text import TextRenderer
from view_constants import ViewConstants


class DropdownConstants(Enum):
    """Dropdown menu configuration constants."""

    DROPDOWN_HEIGHT = 40
    DROPDOWN_ITEM_HEIGHT = 30
    DROPDOWN_MAX_VISIBLE_ITEMS = 10
    DROPDOWN_PADDING = 10

    # Colors
    DROPDOWN_BG = (1, 1, 1, 1)
    DROPDOWN_BORDER = (0.7, 0.7, 0.7, 1)
    DROPDOWN_HOVER_BG = (0.9, 0.95, 1, 1)
    TEXT_COLOR = (45, 55, 72, 255)

    TEXT_SIZE = 13
    BORDER_WIDTH = 2


class Dropdown:
    """Dropdown menu component."""

    def __init__(self, x, y, width, options, selected_index=0, height=None, text_size=None):
        """Initialize dropdown.

        Args:
            x: X position
            y: Y position
            width: Width of dropdown
            options: List of option strings
            selected_index: Initially selected option index
            height: Optional custom height (defaults to DROPDOWN_HEIGHT constant)
            text_size: Optional custom text size (defaults to TEXT_SIZE constant)
        """
        self.x = x
        self.y = y
        self.width = width
        self.options = options
        self.selected_index = selected_index
        self.is_open = False
        self.hover_index = -1
        self.scroll_offset = 0
        self.scroll_accumulator = 0.0
        self.text_renderer = TextRenderer()
        self.height = height if height is not None else DropdownConstants.DROPDOWN_HEIGHT.value
        self.text_size = text_size if text_size is not None else DropdownConstants.TEXT_SIZE.value

    def draw(self):
        """Draw the dropdown."""
        # Draw main dropdown box
        draw_rect(
            self.x,
            self.y,
            self.width,
            self.height,
            DropdownConstants.DROPDOWN_BG.value
        )

        # Draw border
        draw_border(
            self.x,
            self.y,
            self.width,
            self.height,
            DropdownConstants.DROPDOWN_BORDER.value,
            DropdownConstants.BORDER_WIDTH.value
        )

        # Draw selected text
        if self.selected_index < len(self.options):
            selected_text = self.options[self.selected_index]
            self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, self.text_size)
            self.text_renderer.draw_text_over_image(
                selected_text,
                self.x + DropdownConstants.DROPDOWN_PADDING.value,
                self.y + DropdownConstants.DROPDOWN_PADDING.value,
                ViewConstants.WINDOW_WIDTH.value,
                ViewConstants.WINDOW_HEIGHT.value,
                DropdownConstants.TEXT_COLOR.value
            )

        # Draw dropdown arrow
        arrow_text = "▼"
        self.text_renderer.draw_text_over_image(
            arrow_text,
            self.x + self.width - 25,
            self.y + DropdownConstants.DROPDOWN_PADDING.value,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            DropdownConstants.TEXT_COLOR.value
        )

    def draw_list(self):
        """Draw the dropdown list (should be called last to render on top)."""
        if self.is_open:
            self._draw_dropdown_list()

    def _draw_dropdown_list(self):
        """Draw the expanded dropdown list."""
        list_y = self.y + self.height

        # Calculate visible items
        visible_items = min(len(self.options), DropdownConstants.DROPDOWN_MAX_VISIBLE_ITEMS.value)
        list_height = visible_items * DropdownConstants.DROPDOWN_ITEM_HEIGHT.value

        # Draw list background
        draw_rect(
            self.x,
            list_y,
            self.width,
            list_height,
            DropdownConstants.DROPDOWN_BG.value
        )

        # Draw border around list
        draw_border(self.x, list_y, self.width, list_height, DropdownConstants.DROPDOWN_BORDER.value, DropdownConstants.BORDER_WIDTH.value)

        # Draw each visible option with scroll offset
        max_scroll = max(0, len(self.options) - visible_items)
        self.scroll_offset = max(0, min(self.scroll_offset, max_scroll))

        for i in range(visible_items):
            option_index = i + self.scroll_offset
            if option_index >= len(self.options):
                break

            option = self.options[option_index]
            item_y = list_y + (i * DropdownConstants.DROPDOWN_ITEM_HEIGHT.value)

            # Draw hover background
            if option_index == self.hover_index:
                draw_rect(
                    self.x,
                    item_y,
                    self.width,
                    DropdownConstants.DROPDOWN_ITEM_HEIGHT.value,
                    DropdownConstants.DROPDOWN_HOVER_BG.value
                )

            # Draw option text
            self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, self.text_size)
            self.text_renderer.draw_text_over_image(
                option,
                self.x + DropdownConstants.DROPDOWN_PADDING.value,
                item_y + 5,
                ViewConstants.WINDOW_WIDTH.value,
                ViewConstants.WINDOW_HEIGHT.value,
                DropdownConstants.TEXT_COLOR.value
            )

    def handle_click(self, x, y):
        """Handle click on dropdown.

        Args:
            x: Click x position
            y: Click y position

        Returns:
            True if selection changed, False otherwise
        """
        # Check if clicking main dropdown box
        if (self.x <= x <= self.x + self.width and
            self.y <= y <= self.y + self.height):
            self.is_open = not self.is_open
            if self.is_open:
                self.scroll_offset = 0
                self.scroll_accumulator = 0.0
            return False

        # Check if clicking dropdown list items
        if self.is_open:
            list_y = self.y + self.height
            visible_items = min(len(self.options), DropdownConstants.DROPDOWN_MAX_VISIBLE_ITEMS.value)
            list_height = visible_items * DropdownConstants.DROPDOWN_ITEM_HEIGHT.value

            if (self.x <= x <= self.x + self.width and
                list_y <= y <= list_y + list_height):
                # Calculate which item was clicked (accounting for scroll)
                visible_item_index = int((y - list_y) / DropdownConstants.DROPDOWN_ITEM_HEIGHT.value)
                actual_item_index = visible_item_index + self.scroll_offset
                if 0 <= actual_item_index < len(self.options):
                    self.selected_index = actual_item_index
                    self.is_open = False
                    self.scroll_offset = 0
                    self.scroll_accumulator = 0.0
                    return True

        # Click outside - close dropdown
        if self.is_open:
            self.is_open = False
            self.scroll_accumulator = 0.0

        return False

    def handle_mouse_move(self, x, y):
        """Handle mouse movement over dropdown.

        Args:
            x: Mouse x position
            y: Mouse y position
        """
        if not self.is_open:
            self.hover_index = -1
            return

        list_y = self.y + DropdownConstants.DROPDOWN_HEIGHT.value
        visible_items = min(len(self.options), DropdownConstants.DROPDOWN_MAX_VISIBLE_ITEMS.value)
        list_height = visible_items * DropdownConstants.DROPDOWN_ITEM_HEIGHT.value

        if (self.x <= x <= self.x + self.width and
            list_y <= y <= list_y + list_height):
            # Calculate which item is being hovered (accounting for scroll)
            visible_item_index = int((y - list_y) / DropdownConstants.DROPDOWN_ITEM_HEIGHT.value)
            actual_item_index = visible_item_index + self.scroll_offset
            if 0 <= actual_item_index < len(self.options):
                self.hover_index = actual_item_index
            else:
                self.hover_index = -1
        else:
            self.hover_index = -1

    def handle_scroll(self, x, y, scroll_y):
        """Handle mouse scroll events.

        Args:
            x: Mouse x position
            y: Mouse y position
            scroll_y: Scroll amount (positive = scroll up, negative = scroll down)

        Returns:
            True if scroll was handled, False otherwise
        """
        if not self.is_open:
            return False

        list_y = self.y + self.height
        visible_items = min(len(self.options), DropdownConstants.DROPDOWN_MAX_VISIBLE_ITEMS.value)
        list_height = visible_items * DropdownConstants.DROPDOWN_ITEM_HEIGHT.value

        if (self.x <= x <= self.x + self.width and
            list_y <= y <= list_y + list_height):
            # Accumulate scroll events (requires 1.5 scroll events to move 1 item)
            self.scroll_accumulator += scroll_y

            max_scroll = max(0, len(self.options) - visible_items)

            # Only scroll when accumulator reaches threshold
            if abs(self.scroll_accumulator) >= 1.5:
                if self.scroll_accumulator > 0:
                    self.scroll_offset = max(0, self.scroll_offset - 1)
                else:
                    self.scroll_offset = min(max_scroll, self.scroll_offset + 1)
                self.scroll_accumulator = 0.0

            return True

        return False

    def get_selected_value(self):
        """Get the currently selected option value.

        Returns:
            Selected option string
        """
        if 0 <= self.selected_index < len(self.options):
            return self.options[self.selected_index]
        return None

    def get_value(self):
        """Get the currently selected option value.

        Returns:
            Selected option string
        """
        return self.get_selected_value()
