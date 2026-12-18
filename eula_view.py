from enum import Enum
from helpers import draw_rect, draw_texture, resource_path
from view_constants import ViewConstants
from render_text import TextRenderer
import gl_wrapper as gl


class EulaConstants(Enum):
    """EULA view configuration constants."""
    START_X_OFFSET = 150
    CONTENT_WIDTH = 1100
    TITLE_Y = 80
    CONTENT_START_Y = 140
    LINE_HEIGHT = 25
    TEXT_SIZE = 14
    TITLE_SIZE = 24
    BACK_BTN_X_OFFSET = 20
    BACK_BTN_Y_OFFSET = 70
    BACK_BTN_WIDTH = 80
    BACK_BTN_HEIGHT = 75
    BACK_BTN_ICON = "assets/left_arrow.png"
    TEXT_COLOR = (60, 60, 60, 255)
    TITLE_COLOR = (21, 101, 192, 255)


class EulaView:
    """EULA view displaying End User License Agreement."""

    def __init__(self):
        """Initialize the EULA view."""
        self.text_renderer = TextRenderer()
        self.back_btn_texture = gl.load_texture(resource_path(EulaConstants.BACK_BTN_ICON.value), transpose=False)
        self.back_btn_x = ViewConstants.CARD_X.value + EulaConstants.BACK_BTN_X_OFFSET.value
        self.back_btn_y = ViewConstants.CARD_Y.value + EulaConstants.BACK_BTN_Y_OFFSET.value

        self.eula_text = [
            ("END USER LICENSE AGREEMENT", True),
            ("", False),
            ("By using Art Slideshow Studio, you agree to the following terms:", False),
            ("", False),
            ("1. License Grant", True),
            ("You are granted a non-exclusive, non-transferable license to use this software for personal or commercial purposes.", False),
            ("", False),
            ("2. Restrictions", True),
            ("You may not reverse engineer, decompile, or disassemble the software. You may not rent, lease, or lend the software.", False),
            ("", False),
            ("3. Content Ownership", True),
            ("You retain all rights to images and videos you create using this software. The software does not claim any ownership of your content.", False),
            ("", False),
            ("4. Warranty Disclaimer", True),
            ("This software is provided 'as is' without warranty of any kind. We do not guarantee uninterrupted or error-free operation.", False),
            ("", False),
            ("5. Limitation of Liability", True),
            ("In no event shall we be liable for any damages arising from the use or inability to use this software.", False),
            ("", False),
            ("6. Updates", True),
            ("We may provide updates or modifications to the software at our discretion. Updates may be automatic or require user action.", False),
            ("", False),
            ("For support, contact: raydebra89@gmail.com.", False),
            ("This software uses libraries from the FFmpeg project under the LGPLv2.1 license. I do not own any rights to the FFmpeg libraries.", False), 
            ("For more information, see: https://www.ffmpeg.org/.", False),
        ]

    def draw_back_button(self):
        """Draw the back button."""
        draw_texture(
            self.back_btn_texture[0],
            self.back_btn_x,
            self.back_btn_y,
            EulaConstants.BACK_BTN_WIDTH.value,
            EulaConstants.BACK_BTN_HEIGHT.value
        )

    def draw_content(self):
        """Draw EULA text content."""
        x = ViewConstants.CARD_X.value + EulaConstants.START_X_OFFSET.value
        y = ViewConstants.CARD_Y.value + EulaConstants.TITLE_Y.value

        for text, is_heading in self.eula_text:
            if not text:
                y += EulaConstants.LINE_HEIGHT.value // 2
                continue

            size = EulaConstants.TITLE_SIZE.value if is_heading else EulaConstants.TEXT_SIZE.value
            color = EulaConstants.TITLE_COLOR.value if is_heading else EulaConstants.TEXT_COLOR.value

            self.text_renderer.draw_text_over_image(
                text=text,
                x_px=x,
                y_px=y,
                screen_w=ViewConstants.WINDOW_WIDTH.value,
                screen_h=ViewConstants.WINDOW_HEIGHT.value,
                color=color
            )

            y += EulaConstants.LINE_HEIGHT.value

    def draw(self):
        """Draw the EULA view."""
        self.draw_back_button()
        self.draw_content()

    def handle_click(self, x: int, y: int):
        """Handle click events."""
        if (self.back_btn_x <= x <= self.back_btn_x + EulaConstants.BACK_BTN_WIDTH.value and
            self.back_btn_y <= y <= self.back_btn_y + EulaConstants.BACK_BTN_HEIGHT.value):
            return "SLIDESHOW"
        return None

    def handle_mouse_move(self, x: int, y: int):
        """Handle mouse movement."""
        pass

    def handle_key(self, key, scancode, action, mods, window):
        """Handle keyboard input."""
        pass
