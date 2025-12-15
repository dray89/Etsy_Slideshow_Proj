from enum import Enum
from PIL import Image
import gl_wrapper as gl
from gl_wrapper import GLConstants
import glfw_wrapper as glfw
from pathlib import Path


class IconConstants(Enum):
    """Icon configuration constants for OpenGL texture rendering."""
    BASE_DIR = Path(__file__).resolve().parent
    ICON_PATH = BASE_DIR / "Assets" / "folder_cleaner_icon_3.png"
    ICON_WIDTH = 32  # Windows taskbar icon size
    ICON_HEIGHT = 32  # Windows taskbar icon size
    SMALL_ICON_SIZE = 16  # Small icon for title bar
    LARGE_ICON_SIZE = 32  # Large icon for taskbar
    TRANSPOSE = False
    CONVERT = "RGBA"
    ICON_SIZE = .2
    X_COORD = -1.0
    Y_COORD = 1.0 - ICON_SIZE
    MIPMAP_LEVEL = 0

    # Where to draw the icon corners on screen
    BOTTOM_LEFT_CORNER = (X_COORD, Y_COORD - ICON_SIZE)
    BOTTOM_RIGHT_CORNER = (X_COORD + ICON_SIZE, Y_COORD - ICON_SIZE)
    TOP_RIGHT_CORNER = (X_COORD + ICON_SIZE, Y_COORD)
    TOP_LEFT_CORNER = (X_COORD, Y_COORD)

    # Which part of the image to use for each corner
    IMAGE_BOTTOM_LEFT = (0, 0)
    IMAGE_BOTTOM_RIGHT = (1, 0)
    IMAGE_TOP_RIGHT = (1, 1)
    IMAGE_TOP_LEFT = (0, 1)

    # gl.enable(cap=...)
    cap_texture = GLConstants.TEXTURE_2D  # Options: [TEXTURE_2D, TEXTURE_CUBE_MAP_SEAMLESS]
    cap_blend = GLConstants.BLEND  # Options: [BLEND, DEPTH_TEST, STENCIL_TEST, SCISSOR_TEST, CULL_FACE]

    # gl.blend(sfactor=..., dfactor=...)
    sfactor = GLConstants.SRC_ALPHA  # Options: [ZERO, ONE, SRC_COLOR, SRC_ALPHA, DST_COLOR, DST_ALPHA, CONSTANT_COLOR, CONSTANT_ALPHA, SRC_ALPHA_SATURATE]
    dfactor = GLConstants.ONE_MINUS_SRC_ALPHA  # Options: [ZERO, ONE, ONE_MINUS_SRC_COLOR, ONE_MINUS_SRC_ALPHA, ONE_MINUS_DST_COLOR, ONE_MINUS_DST_ALPHA, ONE_MINUS_CONSTANT_COLOR, ONE_MINUS_CONSTANT_ALPHA]

    # gl.bind_texture(target=..., texture=...)
    target = GLConstants.TEXTURE_2D  # Options: [TEXTURE_2D]

    # gl.tex_image_2d(target=..., level=..., internalformat=..., width=..., height=..., border=..., format=..., type=..., data=...)
    internalformat = GLConstants.RGBA  # Options: [RGB, RGBA]
    format = GLConstants.RGBA  # Options: [RGB, RGBA]
    type = GLConstants.UNSIGNED_BYTE  # Options: [UNSIGNED_BYTE, UNSIGNED_INT]

    # gl.tex_parameteri(target=..., pname=..., param=...)
    pname_min = GLConstants.TEXTURE_MIN_FILTER  # Options: [TEXTURE_MIN_FILTER]
    min_filter = GLConstants.LINEAR_MIPMAP_LINEAR  # Options: [LINEAR, NEAREST, LINEAR_MIPMAP_LINEAR]
    pname_mag = GLConstants.TEXTURE_MAG_FILTER  # Options: [TEXTURE_MAG_FILTER]
    mag_filter = GLConstants.LINEAR  # Options: [LINEAR, NEAREST]

    # gl.begin(mode=...)
    mode = GLConstants.QUADS  # Options: [QUADS, TRIANGLES, LINES, POINTS]


class Icon:
    """Holds texture ID and dimensions for an icon."""

    def __init__(self):
        """Initialize icon by loading image.

        Raises
        ------
        FileNotFoundError
            If the icon image file does not exist.
        RuntimeError
            If image loading fails.
        """
        try:
            self.img_data = self.load_icon_from_file(IconConstants.ICON_PATH.value, IconConstants.TRANSPOSE.value)
        except FileNotFoundError as e:
            raise FileNotFoundError(f"Icon image not found: {IconConstants.ICON_PATH.value}") from e
        except Exception as e:
            raise RuntimeError(f"Failed to load icon from {IconConstants.ICON_PATH.value}") from e

        self.width = IconConstants.ICON_WIDTH.value
        self.height = IconConstants.ICON_HEIGHT.value
        self.texture_id = None  # Texture created later when needed

    def load_icon_from_file(self, file_path: str, transpose: bool = False) -> Image:
        """Load an icon from an image file, resized to 32x32 for Windows taskbar.

        Parameters
        ----------
        file_path : str
            Path to the image file.
        transpose : bool
            Whether to flip the image vertically.

        Returns
        -------
        Image
            PIL Image object with icon data in RGBA format, exactly 32x32 pixels.
        """
        img = Image.open(file_path)
        img = img.convert('RGBA')  # Ensure RGBA format for GLFW

        # Resize to exactly 32x32 for Windows taskbar
        img = img.resize((IconConstants.ICON_WIDTH.value, IconConstants.ICON_HEIGHT.value), Image.Resampling.LANCZOS)

        if transpose:
            img = img.transpose(Image.FLIP_TOP_BOTTOM)
        return img

    def create_texture(self, convert: str = "RGBA") -> int:
        """Create an OpenGL texture from the icon's image data and return its ID.

        Parameters
        ----------
        convert : str
            Image format to convert to (default: "RGBA").

        Returns
        -------
        int
            OpenGL texture ID.
        """
        # Convert Pillow image to bytes
        img = self.img_data.convert(convert)
        img_data = img.tobytes()

        # Enable texturing and blending
        gl.enable(cap=IconConstants.cap_texture.value)
        gl.enable(cap=IconConstants.cap_blend.value)
        gl.blend(sfactor=IconConstants.sfactor.value, dfactor=IconConstants.dfactor.value)

        # Generate texture ID and bind it
        texture_id = gl.gen_textures(1)
        gl.bind_texture(target=IconConstants.target.value, texture=texture_id)

        # Upload the image
        gl.tex_image_2d(
            target=IconConstants.target.value,
            level=IconConstants.MIPMAP_LEVEL.value,
            internalformat=IconConstants.internalformat.value,
            width=self.width,
            height=self.height,
            border=0,
            format=IconConstants.format.value,
            type=IconConstants.type.value,
            data=img_data,
        )

        # Filtering & mipmaps
        gl.tex_parameteri(target=IconConstants.target.value, pname=IconConstants.pname_min.value, param=IconConstants.min_filter.value)
        gl.tex_parameteri(target=IconConstants.target.value, pname=IconConstants.pname_mag.value, param=IconConstants.mag_filter.value)
        gl.generate_mipmap(target=IconConstants.target.value)

        return texture_id

    def set_window_icon(self, window):
        """Set this icon as the window icon for the given GLFW window.

        Provides both 16x16 (title bar) and 32x32 (taskbar) icon sizes
        for proper Windows display.

        Parameters
        ----------
        window : Any
            GLFW window handle.
        """

        large_icon = self.img_data.resize(
            (IconConstants.LARGE_ICON_SIZE.value, IconConstants.LARGE_ICON_SIZE.value),
            Image.Resampling.LANCZOS
        )

        glfw.set_window_icon(window, count=1, images=[self.img_data])
