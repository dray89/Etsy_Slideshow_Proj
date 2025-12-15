from view_constants import ViewConstants, AppConstants
from helpers import draw_rect


class ScrollBar:
    """Manages scrollbar rendering and scroll state for views."""

    def __init__(self, view):
        """Initialize the scrollbar.

        Parameters
        ----------
        view : Any
            The view instance that contains scrollable content.
        """
        self.view = view
        self.scroll_offset = 0
        self.max_scroll = 0
        self.content_height = 0

    def get_content_height(self) -> float:
        """Calculate total content height for scroll calculation.

        Returns
        -------
        float
            Total height of all content in pixels.
        """
        total_height = 60  # Title
        total_height += 40  # Subtitle

        # Check if view has search bar
        if hasattr(self.view, 'SEARCH_BAR_HEIGHT'):
            total_height += self.view.SEARCH_BAR_HEIGHT + 20  # Search bar + spacing

        if not hasattr(self.view, 'history_entries') or not self.view.history_entries:
            return total_height + 60  # "No history" message

        # Detail table
        if hasattr(self.view, 'DETAIL_TABLE_Y_SPACING'):
            total_height += self.view.DETAIL_TABLE_Y_SPACING
        if hasattr(self.view, 'filtered_file_moves') and hasattr(self.view, 'detail_rows_to_show'):
            num_detail_rows = len(self.view.filtered_file_moves[:self.view.detail_rows_to_show])
            if hasattr(self.view, 'TABLE_HEADER_HEIGHT') and hasattr(self.view, 'TABLE_ROW_HEIGHT'):
                detail_height = self.view.TABLE_HEADER_HEIGHT + (num_detail_rows * self.view.TABLE_ROW_HEIGHT)
                total_height += detail_height

        # Load more button if visible
        if hasattr(self.view, 'detail_rows_to_show') and hasattr(self.view, 'filtered_file_moves'):
            if self.view.detail_rows_to_show < len(self.view.filtered_file_moves):
                if hasattr(self.view, 'LOAD_MORE_BTN_HEIGHT') and hasattr(self.view, 'LOAD_BTN_OFFSET'):
                    total_height += self.view.LOAD_MORE_BTN_HEIGHT + self.view.LOAD_BTN_OFFSET

        # Lifetime stats (bulleted list only)
        if hasattr(self.view, 'LIFETIME_TO_SUMMARY_SPACING'):
            total_height += self.view.LIFETIME_TO_SUMMARY_SPACING
        if hasattr(self.view, 'db'):
            lifetime_stats = self.view.db.get_lifetime_stats()
            if lifetime_stats:
                # Each bullet line
                num_lifetime_items = len(lifetime_stats)
                if hasattr(self.view, 'TEXT_SIZE') and hasattr(self.view, 'BULLET_LINE_SPACING'):
                    lifetime_height = num_lifetime_items * (self.view.TEXT_SIZE + self.view.BULLET_LINE_SPACING)
                    total_height += lifetime_height

        # Summary table
        if hasattr(self.view, 'LIFETIME_TO_SUMMARY_SPACING'):
            total_height += self.view.LIFETIME_TO_SUMMARY_SPACING
        if hasattr(self.view, 'MAX_SUMMARY_ROWS') and hasattr(self.view, 'history_entries'):
            num_summary_rows = min(self.view.MAX_SUMMARY_ROWS, len(self.view.history_entries))
            if hasattr(self.view, 'TABLE_HEADER_HEIGHT') and hasattr(self.view, 'TABLE_ROW_HEIGHT'):
                summary_height = self.view.TABLE_HEADER_HEIGHT + (num_summary_rows * self.view.TABLE_ROW_HEIGHT)
                total_height += summary_height

        return total_height

    def draw_scrollbar(self, scroll_offset, max_scroll, content_height):
        """Draw vertical scrollbar on the right side of content area.

        Parameters
        ----------
        scroll_offset : float
            Current scroll offset in pixels.
        max_scroll : float
            Maximum scroll offset allowed.
        content_height : float
            Total height of scrollable content.
        """
        # Store current scroll state
        self.scroll_offset = scroll_offset
        self.max_scroll = max_scroll
        self.content_height = content_height

        # Scrollbar dimensions
        scrollbar_width = AppConstants.SCROLLBAR_WIDTH.value
        scrollbar_x = ViewConstants.CARD_X.value + ViewConstants.CARD_WIDTH.value - scrollbar_width - AppConstants.SCROLLBAR_MARGIN.value
        scrollbar_y = ViewConstants.CARD_Y.value + AppConstants.SCROLLBAR_MARGIN.value
        scrollbar_track_height = ViewConstants.CARD_HEIGHT.value - AppConstants.SCROLLBAR_VERTICAL_MARGIN.value

        # Calculate thumb size and position
        # Thumb size is proportional to visible vs total content
        visible_ratio = min(1.0, ViewConstants.CARD_HEIGHT.value / self.content_height)
        thumb_height = max(AppConstants.SCROLLBAR_MIN_THUMB_HEIGHT.value, scrollbar_track_height * visible_ratio)

        # Thumb position based on scroll offset
        scroll_ratio = self.scroll_offset / self.max_scroll if self.max_scroll > 0 else 0
        thumb_y = scrollbar_y + (scrollbar_track_height - thumb_height) * scroll_ratio

        # Draw scrollbar track
        draw_rect(scrollbar_x, scrollbar_y, scrollbar_width, scrollbar_track_height, AppConstants.SCROLLBAR_TRACK_COLOR.value)

        # Draw scrollbar thumb
        draw_rect(scrollbar_x, thumb_y, scrollbar_width, thumb_height, AppConstants.SCROLLBAR_THUMB_COLOR.value)
