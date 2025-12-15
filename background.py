from enum import Enum
import gl_wrapper as gl
from helpers import draw_texture, draw_card_with_shadow, resource_path
from menu import MenuConstants
from gui import AppWindowConstants
from PIL import Image

class BackgroundConstants(Enum):
    """Background configuration constants."""
    # Layout
    SIDEBAR_WIDTH = MenuConstants.WIDTH.value
    WINDOW_WIDTH = AppWindowConstants.WINDOW_WIDTH.value
    WINDOW_HEIGHT = AppWindowConstants.WINDOW_HEIGHT.value
    BG_WIDTH = WINDOW_WIDTH - SIDEBAR_WIDTH

    # Card layout (white card on top of background)
    BORDER_SIZE = 20  # Border around the white card
    CARD_X = SIDEBAR_WIDTH + BORDER_SIZE
    CARD_Y = BORDER_SIZE
    CARD_WIDTH = BG_WIDTH - (BORDER_SIZE * 2)
    CARD_HEIGHT = WINDOW_HEIGHT - (BORDER_SIZE * 2)

    # Card appearance
    CARD_BG = (1, 1, 1, 1)  # White
    SHADOW_LAYERS = 3
    SHADOW_COLOR = (32/255, 160/255, 140/255, 1.0)  # Teal shadow
    EDGE_PIXELS = .5

class Background:
    """Manages the textured background and white card that appears behind all views."""

    def __init__(self, background_image: str = 'background_8.png'):
        """Initialize background with specified texture.

        Parameters
        ----------
        background_image : str
            Filename of the background image to use.

        Raises
        ------
        FileNotFoundError
            If the background image file does not exist.
        RuntimeError
            If texture loading fails.
        """
        # background_image should already be resolved via resource_path() by caller
        try:
            self.texture_id, img = gl.load_texture(background_image, transpose=True)
            # Load and store PIL image for color sampling
            self.image = img.convert('RGB')
        except FileNotFoundError as e:
            raise FileNotFoundError(f"Background image not found: {background_image}") from e
        except Exception as e:
            raise RuntimeError(f"Failed to load background texture from {background_image}") from e

    def draw(self):
        """Draw the background texture and white card."""
        # Draw textured background
        draw_texture(
            self.texture_id,
            BackgroundConstants.SIDEBAR_WIDTH.value,
            0,
            BackgroundConstants.BG_WIDTH.value,
            BackgroundConstants.WINDOW_HEIGHT.value
        )

        # Draw white card with shadow on top of background
        draw_card_with_shadow(
            BackgroundConstants.SHADOW_COLOR.value,
            BackgroundConstants.CARD_X.value,
            BackgroundConstants.CARD_Y.value,
            BackgroundConstants.CARD_WIDTH.value,
            BackgroundConstants.CARD_HEIGHT.value,
            BackgroundConstants.CARD_BG.value,
            BackgroundConstants.SHADOW_LAYERS.value
        )

    def draw_text_cutout(self, text_renderer, text: str, x: float, y: float, size: int,
                         thickness: int = 1, letter_spacing: int = 0, supersample: bool = True):
        """Draw text by punching through the white card to reveal live background.

        This creates a true knockout effect where text acts as a window to see the
        actual background texture. As the background changes, the text updates automatically.

        Parameters
        ----------
        text_renderer : TextRenderer
            The text renderer to use for getting text shape.
        text : str
            The text to render as cutout.
        x : float
            X position to draw text.
        y : float
            Y position to draw text.
        size : int
            Font size in pixels.
        thickness : int
            Number of times to render text with offset for thicker appearance (default: 1).
        letter_spacing : int
            Extra pixels between each letter (default: 0).
        """
        # Delegate to the cutout effect class
        self.cutout_effect.draw_cutout_text(
            text_renderer=text_renderer,
            text=text,
            x=x,
            y=y,
            size=size,
            thickness=thickness,
            letter_spacing=letter_spacing
        )

    def sample_color_at(self, x: int, y: int) -> tuple:
        """Sample the background color at a specific pixel position.

        Parameters
        ----------
        x : int
            X coordinate in screen space.
        y : int
            Y coordinate in screen space.

        Returns
        -------
        tuple
            RGB color tuple (0-255 range) with alpha=255, e.g. (r, g, b, 255).
        """
        # Convert screen coordinates to image coordinates
        # Screen x is offset by sidebar width
        img_x = int((x - BackgroundConstants.SIDEBAR_WIDTH.value) * (self.image.width / BackgroundConstants.BG_WIDTH.value))
        img_y = int(y * (self.image.height / BackgroundConstants.WINDOW_HEIGHT.value))

        # Clamp to image bounds
        img_x = max(0, min(img_x, self.image.width - 1))
        img_y = max(0, min(img_y, self.image.height - 1))

        # Sample pixel color
        r, g, b = self.image.getpixel((img_x, img_y))
        return (r, g, b, 255)
