from enum import Enum


class ViewConstants(Enum):
    """Standard constants for all views with card layout."""
    # Application
    APP_NAME = "Art Slideshow Studio"
    BACKGROUND_PATH = "assets/background.png"

    # Window dimensions (source of truth)
    WINDOW_WIDTH = 1300
    WINDOW_HEIGHT = 700
    SIDEBAR_WIDTH = 0

    # Layout calculations
    BORDER_SIZE = 40
    BG_WIDTH = WINDOW_WIDTH - SIDEBAR_WIDTH

    # Card dimensions (same calculation for all views)
    CARD_X = SIDEBAR_WIDTH + BORDER_SIZE
    CARD_Y = BORDER_SIZE
    CARD_WIDTH = BG_WIDTH - (BORDER_SIZE * 2)
    CARD_HEIGHT = WINDOW_HEIGHT - (BORDER_SIZE * 2)

    # Card appearance
    CARD_BG = (1, 1, 1, 1)

    # Typography
    FONT_TYPE = "verdana.ttf"

    # App title logo
    TITLE_X_OFFSET = 20
    TITLE_Y_OFFSET = 20
    TITLE_WIDTH_MULTIPLE = 0.75
    TITLE_HEIGHT_MULTIPLE = 0.75

class AppConstants(Enum):
    """Application-wide configuration constants."""
    # Scrolling
    SCROLL_SPEED = 30  # Pixels per scroll tick

    # Scrollbar styling
    SCROLLBAR_WIDTH = 12
    SCROLLBAR_MARGIN = 5  # Margin from card edge
    SCROLLBAR_MIN_THUMB_HEIGHT = 30  # Minimum thumb height in pixels
    SCROLLBAR_VERTICAL_MARGIN = 10  # Top and bottom margin for scrollbar track
    SCROLLBAR_TRACK_COLOR = (0.9, 0.9, 0.9, 0.5)  # Light gray
    SCROLLBAR_THUMB_COLOR = (0.6, 0.6, 0.6, 0.8)  # Darker gray
