from render_text import TextRenderer
from view_constants import ViewConstants
from helpers import draw_rect, draw_rect_outline


class SaveProgressView:
    """Save progress overlay view."""

    def __init__(self):
        """Initialize the save progress view."""
        self.text_renderer = TextRenderer()
        self.save_progress = 0
        self.save_message = ""

    def draw(self):
        """Draw save progress overlay."""
        overlay_color = (0, 0, 0, 0.8)
        draw_rect(0, 0, ViewConstants.WINDOW_WIDTH.value, ViewConstants.WINDOW_HEIGHT.value, overlay_color)

        text_color_255 = (255, 255, 255, 255)

        msg_y = ViewConstants.WINDOW_HEIGHT.value // 2 - 60
        msg_x = ViewConstants.WINDOW_WIDTH.value // 2 - 150

        self.text_renderer.draw_text_over_image(
            text=self.save_message,
            x_px=msg_x,
            y_px=msg_y,
            screen_w=ViewConstants.WINDOW_WIDTH.value,
            screen_h=ViewConstants.WINDOW_HEIGHT.value,
            color=text_color_255
        )

        bar_width = 400
        bar_height = 30
        bar_x = (ViewConstants.WINDOW_WIDTH.value - bar_width) // 2
        bar_y = msg_y + 40

        bar_bg = (0.3, 0.3, 0.3, 1)
        draw_rect(bar_x, bar_y, bar_width, bar_height, bar_bg)

        progress_width = int((self.save_progress / 100.0) * bar_width)
        bar_fill = (0.3, 0.7, 0.6, 1)
        draw_rect(bar_x, bar_y, progress_width, bar_height, bar_fill)

        border_color = (0.7, 0.7, 0.7, 1)
        draw_rect_outline(bar_x, bar_y, bar_width, bar_height, 2, border_color)

        percent_text = f"{int(self.save_progress)}%"
        percent_x = bar_x + bar_width // 2 - 20
        percent_y = bar_y + 5

        self.text_renderer.draw_text_over_image(
            text=percent_text,
            x_px=percent_x,
            y_px=percent_y,
            screen_w=ViewConstants.WINDOW_WIDTH.value,
            screen_h=ViewConstants.WINDOW_HEIGHT.value,
            color=text_color_255
        )

    def update_progress(self, message, progress):
        """Update save progress."""
        self.save_message = message
        self.save_progress = progress
