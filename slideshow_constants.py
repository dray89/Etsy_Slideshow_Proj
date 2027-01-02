from enum import Enum
from view_constants import ViewConstants

class SlideshowConstants(Enum):
    """Constants for slideshow functionality."""
    MIN_FPS = 0.5
    MAX_FPS = 30
    DEFAULT_FPS = 5

    DEFAULT_BG_COLOR = (1, 1, 1, 1)
    ALT_BG_COLOR = (0, 0, 0, 1)

    PREVIEW_WIDTH = 800
    PREVIEW_HEIGHT = 800
    PREVIEW_IMAGE_PADDING = 20

    EXPORT_1_1_WIDTH = 1080
    EXPORT_1_1_HEIGHT = 1080

    EXPORT_16_9_WIDTH = 1920
    EXPORT_16_9_HEIGHT = 1080

    EXPORT_4_3_WIDTH = 1440
    EXPORT_4_3_HEIGHT = 1080

    EXPORT_4_5_WIDTH = 1080
    EXPORT_4_5_HEIGHT = 1350

    EXPORT_2_3_WIDTH = 1080
    EXPORT_2_3_HEIGHT = 1620

    EXPORT_9_16_WIDTH = 1080
    EXPORT_9_16_HEIGHT = 1920

    CONTROL_PANEL_HEIGHT = 150
    CONTROL_PANEL_Y_OFFSET = 20
    BUTTON_Y_OFFSET = 25
    BUTTON_WIDTH = 120
    BUTTON_HEIGHT = 40
    CUTOUT_BUTTON_WIDTH = 107   # matches 214 * 0.5
    CUTOUT_BUTTON_HEIGHT = 44   # matches 88 * 0.5
    FPS_BUTTON_WIDTH = 59       # matches CUTOUT_BUTTON_HEIGHT + 15
    ARROW_BUTTON_WIDTH = 46     # ~half of 91
    ARROW_BUTTON_HEIGHT = 45    # ~half of 89
    FPS_SYMBOL_SIZE = 20        # cutout plus/minus symbol size
    BUTTON_MARGIN = 10
    SMALL_BUTTON_WIDTH = 40
    FPS_BUTTON_MARGIN = 5
    FPS_LABEL_WIDTH = 75

    SLIDER_WIDTH = 200
    SLIDER_HEIGHT = 30
    SLIDER_THUMB_SIZE = 20
    SMALL_TEXT = 12
    TEXT_SIZE = 16
    TITLE_SIZE = 24

    TEXT_COLOR = (0.2, 0.2, 0.2, 1)

    # Info text
    FILENAME_MAX_CHARS = 80
    COUNTER_FILENAME_SPACING = 15

    # No images loaded message
    NO_IMAGES_WIDTH_MULTIPLE = 0.6
    NO_IMAGES_HEIGHT_MULTIPLE = 0.6

    # Navigation arrows
    ARROW_ALPHA = 0.7
    ARROW_COLOR = (1, 1, 1)
    ARROW_IMAGE_SCALE = .5

    # FPS button icons
    FPS_SCALE = 0.2
    GENERAL_SCALE = .5
    
    BUTTON_COLOR = (0.95, 0.95, 0.95, 1)
    BUTTON_HOVER_COLOR = (0.85, 0.85, 0.85, 1)
    BUTTON_TEXT_COLOR = (0.2, 0.2, 0.2, 1)

    SLIDER_TRACK_COLOR = (0.8, 0.8, 0.8, 1)
    SLIDER_THUMB_COLOR = (0.3, 0.7, 0.6, 1)

    IMAGE_EXTENSIONS = ['.jpg', '.jpeg', '.png', '.bmp']
    TITLE_X = ViewConstants.CARD_X.value + ViewConstants.TITLE_X_OFFSET.value
    CENTER_START_OFFSET = 29


class ExportFormat(Enum):
    """Video export format options."""
    SQUARE_1_1 = "1:1 (1080x1080)"
    WIDESCREEN_16_9 = "16:9 (1920x1080)"
    STANDARD_4_3 = "4:3 (1440x1080)"
    PORTRAIT_4_5 = "4:5 (1080x1350)"
    VERTICAL_2_3 = "2:3 (1080x1620)"
    VERTICAL_9_16 = "9:16 (1080x1920)"


class BackgroundMode(Enum):
    """Background color mode options."""
    WHITE = "White"
    BLACK = "Black"


class TransitionType(Enum):
    """Transition effect options."""
    NONE = "None"
    FADE = "Fade"
    CROSSFADE = "Crossfade"
    SLIDE_LEFT = "Slide Left"
    SLIDE_RIGHT = "Slide Right"
    SLIDE_UP = "Slide Up"
    SLIDE_DOWN = "Slide Down"
    PUSH_LEFT = "Push Left"
    PUSH_RIGHT = "Push Right"
    PUSH_UP = "Push Up"
    PUSH_DOWN = "Push Down"
    WIPE_LEFT = "Wipe Left"
    WIPE_RIGHT = "Wipe Right"
    WIPE_UP = "Wipe Up"
    WIPE_DOWN = "Wipe Down"
    ZOOM_IN = "Zoom In"
    ZOOM_OUT = "Zoom Out"


class TransitionConstants(Enum):
    """Constants for transition effects."""
    DEFAULT_DURATION = 0.5
    MIN_DURATION = 0.1
    MAX_DURATION = 2.0
