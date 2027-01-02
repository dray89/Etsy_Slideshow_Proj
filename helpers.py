from typing import Tuple
import gl_wrapper as gl
from gl_wrapper import GLConstants
from PIL import Image
from collections import Counter
from typing import List, Tuple, Dict, Any
from PIL import ImageFont
import sys
import os
from view_constants import ViewConstants

def resource_path(relative_path: str) -> str:
    """Get absolute path to resource, works for dev and PyInstaller.

    Parameters
    ----------
    relative_path : str
        Relative path to the resource file (e.g., 'icons/app.png')
        Can also be an absolute path, which will be returned as-is.

    Returns
    -------
    str
        Absolute path to the resource file

    Notes
    -----
    When running in development, returns path relative to script directory.
    When running as PyInstaller bundle, returns path to extracted temp directory.
    If path is already absolute, returns it unchanged.
    """
    # Convert to string if it's a Path object
    path_str = str(relative_path)

    # If already absolute, return as-is
    if os.path.isabs(path_str):
        return path_str

    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except AttributeError:
        # Development mode - use script directory
        base_path = os.path.abspath(".")

    return os.path.join(base_path, path_str)


def calculate_text_width(text: str, font_size: float, font_type: str, letter_spacing: float = 0) -> float:
    """Calculate exact text width including custom letter spacing (positive or negative)."""
    if type(font_type) == str:
        font = ImageFont.truetype(resource_path(font_type), int(font_size))
    else:
        font = font_type
    # Custom spacing case (handles negative, zero, positive)
    if letter_spacing != 0:
        char_advances = []
        get_length = getattr(font, "getlength", None)
        for char in text:
            if get_length is not None:
                advance = get_length(char)
            else:
                advance = font.getsize(char)[0]
            char_advances.append(advance)
        total_advance = sum(char_advances)
        total_spacing = letter_spacing * max(0, len(text) - 1)
        return float(total_advance + total_spacing)

    # Zero-spacing case
    get_length = getattr(font, "getlength", None)
    if get_length is not None:
        return float(get_length(text))
    else:
        return float(font.getsize(text)[0])

def calculate_text_size_for_width(text: str, max_width: float, font_type: str, min_size: float = 8, max_size: float = 20, letter_spacing: float = 0) -> float:
    """Calculate optimal text size to fit within max_width."""
    if hasattr(font_type, 'path'):
        font_type = str(font_type.path)

    width = 0
    font_size = min_size
    sizes = []

    while width < max_width:
        width = calculate_text_width(text, font_size, font_type, letter_spacing)
        if width >= max_width:
            break
        else:
            sizes.append(font_size)
            font_size += 1

    best_size = max(sizes)
    return best_size

def calculate_column_widths(headers: List[str], data: List[List[str]], font_size: float, padding: float, font_type: str) -> List[float]:
    """Calculate optimal column widths based on content.

    Parameters
    ----------
    headers : List[str]
        Column header texts.
    data : List[List[str]]
        Row data (list of rows, each row is list of cells).
    font_size : float
        Font size for text.
    padding : float
        Padding to add to each side.

    Returns
    -------
    List[float]
        Column widths (cumulative).
    """
    num_cols = len(headers)
    col_widths = [0] * num_cols

    # Check header widths
    for i, header in enumerate(headers):
        col_widths[i] = calculate_text_width(header, font_size, font_type)

    # Check data widths
    for row in data:
        for i, cell in enumerate(row):
            if i < num_cols:
                width = calculate_text_width(str(cell), font_size, font_type)
                col_widths[i] = max(col_widths[i], width)

    # Add padding to each column width for spacing
    col_widths = [w + (padding * 2) for w in col_widths]

    # Calculate cumulative start positions
    cumulative = [0]
    for w in col_widths:
        cumulative.append(cumulative[-1] + w)
    return cumulative


def draw_rect(x: float, y: float, w: float, h: float, rgba: Tuple[float, float, float, float]):
    """Draw a filled rectangle on the screen.

    Args:
        x: How far from left edge to start the rectangle
        y: How far from top edge to start the rectangle
        w: How wide to make the rectangle
        h: How tall to make the rectangle
        rgba: What color to make it (red, green, blue, see-through - each 0 to 1)
    """
    # Set the color for drawing
    gl.color_4f(*rgba)

    # Start drawing a rectangle shape
    gl.begin(mode=GLConstants.QUADS)

    # Draw the four corners of the rectangle
    gl.vertex_2f(x, y)          # Top-left corner
    gl.vertex_2f(x + w, y)      # Top-right corner
    gl.vertex_2f(x + w, y + h)  # Bottom-right corner
    gl.vertex_2f(x, y + h)      # Bottom-left corner

    # Finish drawing
    gl.end()


def draw_bg_cutout_rect(background, x: float, y: float, w: float, h: float):
    """Draw a rectangle showing the matching slice of the live background texture."""
    screen_w = ViewConstants.WINDOW_WIDTH.value
    screen_h = ViewConstants.WINDOW_HEIGHT.value

    u0 = x / screen_w
    u1 = (x + w) / screen_w
    v0 = y / screen_h
    v1 = (y + h) / screen_h

    gl.enable(cap=GLConstants.TEXTURE_2D)
    gl.bind_texture(target=GLConstants.TEXTURE_2D, texture=background.texture_id)
    gl.color_4f(1.0, 1.0, 1.0, 1.0)

    draw_textured_rect(
        x, y, w, h,
        ((u0, v0), (u1, v0), (u1, v1), (u0, v1))
    )

    gl.disable(cap=GLConstants.TEXTURE_2D)


def draw_3d_bg_cutout_button(
    background,
    x: float,
    y: float,
    w: float,
    h: float,
    depth: int = 4,
    pressed: bool = False,
):
    """Draw a background-cutout button with drop shadow, extruded lip, and bevels."""
    press_offset = (depth - 1) if pressed else 0
    fx = x + press_offset
    fy = y + press_offset

    gl.enable(cap=GLConstants.BLEND)
    gl.blend(
        sfactor=GLConstants.SRC_ALPHA,
        dfactor=GLConstants.ONE_MINUS_SRC_ALPHA,
    )

    if not pressed:
        # Soft drop shadow + solid-looking 3D bottom/right thickness lip
        draw_rect(x + depth + 2, y + depth + 2, w, h, (0.0, 0.0, 0.0, 0.14))
        draw_rect(x + depth, y + depth, w, h, (0.0, 0.0, 0.0, 0.35))

    gl.disable(cap=GLConstants.BLEND)

    # Textured cutout face
    draw_bg_cutout_rect(background, fx, fy, w, h)

    # Bevel highlights (flip light/dark when pressed so it looks inset)
    gl.enable(cap=GLConstants.BLEND)
    gl.blend(
        sfactor=GLConstants.SRC_ALPHA,
        dfactor=GLConstants.ONE_MINUS_SRC_ALPHA,
    )

    bevel = 2
    top_color = (0.0, 0.0, 0.0, 0.35) if pressed else (1.0, 1.0, 1.0, 0.38)
    bot_color = (1.0, 1.0, 1.0, 0.25) if pressed else (0.0, 0.0, 0.0, 0.38)

    draw_rect(fx, fy, w, bevel, top_color)
    draw_rect(fx, fy, bevel, h, top_color)
    draw_rect(fx, fy + h - bevel, w, bevel, bot_color)
    draw_rect(fx + w - bevel, fy, bevel, h, bot_color)

    gl.disable(cap=GLConstants.BLEND)


def draw_3d_bg_cutout_arrow(
    background,
    x: float,
    y: float,
    w: float,
    h: float,
    direction: str = "right",
    depth: int = 4,
    pressed: bool = False,
):
    """Draw a 3D background-cutout full-shaft + arrowhead arrow button (zero PNGs)."""
    screen_w = ViewConstants.WINDOW_WIDTH.value
    screen_h = ViewConstants.WINDOW_HEIGHT.value

    def map_pt(ox: float, oy: float, dx: float, dy: float):
        if direction == "left":
            return (ox + w - dx, oy + dy)
        return (ox + dx, oy + dy)

    def arrow_geometry(ox: float, oy: float):
        shaft_end = w * 0.52
        head_base = w * 0.50
        shaft_top = h * 0.30
        shaft_bot = h * 0.70
        head_top = h * 0.08
        head_bot = h * 0.92
        mid_y = h * 0.50

        # Shaft quad
        shaft = [
            map_pt(ox, oy, 0, shaft_top),
            map_pt(ox, oy, shaft_end, shaft_top),
            map_pt(ox, oy, shaft_end, shaft_bot),
            map_pt(ox, oy, 0, shaft_bot),
        ]
        # Arrowhead triangle (slight overlap with shaft to avoid seam gap)
        head = [
            map_pt(ox, oy, head_base, head_top),
            map_pt(ox, oy, w, mid_y),
            map_pt(ox, oy, head_base, head_bot),
        ]
        # 7-point perimeter (starting at tip)
        outline = [
            map_pt(ox, oy, w, mid_y),
            map_pt(ox, oy, head_base, head_bot),
            map_pt(ox, oy, head_base, shaft_bot),
            map_pt(ox, oy, 0, shaft_bot),
            map_pt(ox, oy, 0, shaft_top),
            map_pt(ox, oy, head_base, shaft_top),
            map_pt(ox, oy, head_base, head_top),
        ]
        return shaft, head, outline

    # 1. Soft drop shadow + 3D thickness lip when not pressed
    if not pressed:
        gl.enable(cap=GLConstants.BLEND)
        gl.blend(sfactor=GLConstants.SRC_ALPHA, dfactor=GLConstants.ONE_MINUS_SRC_ALPHA)
        for shift, alpha in ((depth + 2, 0.14), (depth, 0.35)):
            shaft, head, _ = arrow_geometry(x + shift, y + shift)
            gl.color_4f(0.0, 0.0, 0.0, alpha)
            gl.begin(mode=GLConstants.QUADS)
            for vx, vy in shaft:
                gl.vertex_2f(vx, vy)
            gl.end()
            gl.begin(mode=GLConstants.TRIANGLES)
            for vx, vy in head:
                gl.vertex_2f(vx, vy)
            gl.end()
        gl.disable(cap=GLConstants.BLEND)

    # 2. Textured background cutout face
    press_offset = (depth - 1) if pressed else 0
    shaft, head, outline = arrow_geometry(x + press_offset, y + press_offset)

    gl.enable(cap=GLConstants.TEXTURE_2D)
    gl.bind_texture(target=GLConstants.TEXTURE_2D, texture=background.texture_id)
    gl.color_4f(1.0, 1.0, 1.0, 1.0)
    gl.begin(mode=GLConstants.QUADS)
    for vx, vy in shaft:
        gl.tex_coord_2f(vx / screen_w, vy / screen_h)
        gl.vertex_2f(vx, vy)
    gl.end()
    gl.begin(mode=GLConstants.TRIANGLES)
    for vx, vy in head:
        gl.tex_coord_2f(vx / screen_w, vy / screen_h)
        gl.vertex_2f(vx, vy)
    gl.end()
    gl.disable(cap=GLConstants.TEXTURE_2D)

    # 3. Bevel outline (flips when pressed)
    gl.enable(cap=GLConstants.BLEND)
    gl.blend(sfactor=GLConstants.SRC_ALPHA, dfactor=GLConstants.ONE_MINUS_SRC_ALPHA)
    gl.line_width(2.0)
    top_color = (0.0, 0.0, 0.0, 0.35) if pressed else (1.0, 1.0, 1.0, 0.45)
    bot_color = (1.0, 1.0, 1.0, 0.25) if pressed else (0.0, 0.0, 0.0, 0.40)

    # Edges: tip->h_bot, h_bot->s_bot_r, s_bot_r->s_bot_l, s_bot_l->s_top_l,
    #        s_top_l->s_top_r, s_top_r->h_top, h_top->tip
    if direction == "right":
        edge_colors = [bot_color, bot_color, bot_color, top_color, top_color, top_color, top_color]
    else:
        edge_colors = [bot_color, top_color, bot_color, bot_color, top_color, bot_color, top_color]

    gl.begin(mode=GLConstants.LINES)
    n = len(outline)
    for i in range(n):
        gl.color_4f(*edge_colors[i])
        gl.vertex_2f(*outline[i])
        gl.vertex_2f(*outline[(i + 1) % n])
    gl.end()
    gl.disable(cap=GLConstants.BLEND)


def draw_3d_bg_cutout_symbol(
    background,
    x: float,
    y: float,
    size: float,
    symbol: str = "plus",
    depth: int = 4,
    pressed: bool = False,
):
    """Draw a 3D background-cutout plus or minus symbol button (zero PNGs)."""
    screen_w = ViewConstants.WINDOW_WIDTH.value
    screen_h = ViewConstants.WINDOW_HEIGHT.value
    bar = max(6, round(size * 0.24))
    half_diff = (size - bar) / 2.0

    def rects_for(ox: float, oy: float):
        h_bar = [
            (ox, oy + half_diff),
            (ox + size, oy + half_diff),
            (ox + size, oy + half_diff + bar),
            (ox, oy + half_diff + bar),
        ]
        if symbol == "minus":
            return [h_bar]
        v_bar = [
            (ox + half_diff, oy),
            (ox + half_diff + bar, oy),
            (ox + half_diff + bar, oy + size),
            (ox + half_diff, oy + size),
        ]
        return [h_bar, v_bar]

    # 1. Soft drop shadow + 3D thickness lip when not pressed
    if not pressed:
        gl.enable(cap=GLConstants.BLEND)
        gl.blend(sfactor=GLConstants.SRC_ALPHA, dfactor=GLConstants.ONE_MINUS_SRC_ALPHA)
        for shift, alpha in ((depth + 2, 0.14), (depth, 0.35)):
            gl.color_4f(0.0, 0.0, 0.0, alpha)
            gl.begin(mode=GLConstants.QUADS)
            for quad in rects_for(x + shift, y + shift):
                for vx, vy in quad:
                    gl.vertex_2f(vx, vy)
            gl.end()
        gl.disable(cap=GLConstants.BLEND)

    # 2. Textured background cutout face
    press_offset = (depth - 1) if pressed else 0
    fx = x + press_offset
    fy = y + press_offset

    gl.enable(cap=GLConstants.TEXTURE_2D)
    gl.bind_texture(target=GLConstants.TEXTURE_2D, texture=background.texture_id)
    gl.color_4f(1.0, 1.0, 1.0, 1.0)
    gl.begin(mode=GLConstants.QUADS)
    for quad in rects_for(fx, fy):
        for vx, vy in quad:
            gl.tex_coord_2f(vx / screen_w, vy / screen_h)
            gl.vertex_2f(vx, vy)
    gl.end()
    gl.disable(cap=GLConstants.TEXTURE_2D)

    # 3. Bevel outline around the outer perimeter (flips when pressed)
    gl.enable(cap=GLConstants.BLEND)
    gl.blend(sfactor=GLConstants.SRC_ALPHA, dfactor=GLConstants.ONE_MINUS_SRC_ALPHA)
    gl.line_width(2.0)
    top_color = (0.0, 0.0, 0.0, 0.35) if pressed else (1.0, 1.0, 1.0, 0.45)
    bot_color = (1.0, 1.0, 1.0, 0.25) if pressed else (0.0, 0.0, 0.0, 0.40)

    if symbol == "minus":
        outline = [
            (fx, fy + half_diff),
            (fx + size, fy + half_diff),
            (fx + size, fy + half_diff + bar),
            (fx, fy + half_diff + bar),
        ]
        edge_colors = [top_color, bot_color, bot_color, top_color]
    else:
        a = half_diff
        b = half_diff + bar
        # 12-point outer perimeter of the plus sign (clockwise from top-left of top arm)
        outline = [
            (fx + a, fy),
            (fx + b, fy),
            (fx + b, fy + a),
            (fx + size, fy + a),
            (fx + size, fy + b),
            (fx + b, fy + b),
            (fx + b, fy + size),
            (fx + a, fy + size),
            (fx + a, fy + b),
            (fx, fy + b),
            (fx, fy + a),
            (fx + a, fy + a),
        ]
        edge_colors = [
            top_color,  # top arm top
            bot_color,  # top arm right
            top_color,  # right arm top
            bot_color,  # right arm right
            bot_color,  # right arm bottom
            bot_color,  # bottom arm right
            bot_color,  # bottom arm bottom
            top_color,  # bottom arm left
            bot_color,  # left arm bottom
            top_color,  # left arm left
            top_color,  # left arm top
            top_color,  # top arm left
        ]

    gl.begin(mode=GLConstants.LINES)
    n = len(outline)
    for i in range(n):
        gl.color_4f(*edge_colors[i])
        gl.vertex_2f(*outline[i])
        gl.vertex_2f(*outline[(i + 1) % n])
    gl.end()
    gl.disable(cap=GLConstants.BLEND)


def draw_3d_bg_cutout_circle_button(
    background,
    cx: float,
    cy: float,
    radius: float,
    depth: int = 4,
    pressed: bool = False,
    segments: int = 48,
):
    """Draw a circular 3D background-cutout button with shadow, lip, and bevel (zero PNGs)."""
    import math

    screen_w = ViewConstants.WINDOW_WIDTH.value
    screen_h = ViewConstants.WINDOW_HEIGHT.value

    def circle_points(ox: float, oy: float):
        return [
            (
                ox + math.cos(2 * math.pi * i / segments) * radius,
                oy + math.sin(2 * math.pi * i / segments) * radius,
            )
            for i in range(segments)
        ]

    # 1. Soft drop shadow + 3D thickness lip when not pressed
    if not pressed:
        gl.enable(cap=GLConstants.BLEND)
        gl.blend(sfactor=GLConstants.SRC_ALPHA, dfactor=GLConstants.ONE_MINUS_SRC_ALPHA)
        for shift, alpha in ((depth + 2, 0.14), (depth, 0.35)):
            sx, sy = cx + shift, cy + shift
            pts = circle_points(sx, sy)
            gl.color_4f(0.0, 0.0, 0.0, alpha)
            gl.begin(mode=GLConstants.TRIANGLES)
            for i in range(segments):
                gl.vertex_2f(sx, sy)
                gl.vertex_2f(*pts[i])
                gl.vertex_2f(*pts[(i + 1) % segments])
            gl.end()
        gl.disable(cap=GLConstants.BLEND)

    # 2. Textured background cutout face
    press_offset = (depth - 1) if pressed else 0
    fx, fy = cx + press_offset, cy + press_offset
    pts = circle_points(fx, fy)

    gl.enable(cap=GLConstants.TEXTURE_2D)
    gl.bind_texture(target=GLConstants.TEXTURE_2D, texture=background.texture_id)
    gl.color_4f(1.0, 1.0, 1.0, 1.0)
    gl.begin(mode=GLConstants.TRIANGLES)
    for i in range(segments):
        p1 = pts[i]
        p2 = pts[(i + 1) % segments]
        gl.tex_coord_2f(fx / screen_w, fy / screen_h)
        gl.vertex_2f(fx, fy)
        gl.tex_coord_2f(p1[0] / screen_w, p1[1] / screen_h)
        gl.vertex_2f(*p1)
        gl.tex_coord_2f(p2[0] / screen_w, p2[1] / screen_h)
        gl.vertex_2f(*p2)
    gl.end()
    gl.disable(cap=GLConstants.TEXTURE_2D)

    # 3. Circular bevel rim (top-left highlight, bottom-right shadow; flips when pressed)
    gl.enable(cap=GLConstants.BLEND)
    gl.blend(sfactor=GLConstants.SRC_ALPHA, dfactor=GLConstants.ONE_MINUS_SRC_ALPHA)
    gl.line_width(2.0)
    top_color = (0.0, 0.0, 0.0, 0.35) if pressed else (1.0, 1.0, 1.0, 0.45)
    bot_color = (1.0, 1.0, 1.0, 0.25) if pressed else (0.0, 0.0, 0.0, 0.40)

    gl.begin(mode=GLConstants.LINES)
    for i in range(segments):
        p1 = pts[i]
        p2 = pts[(i + 1) % segments]
        mid_x = (p1[0] + p2[0]) * 0.5 - fx
        mid_y = (p1[1] + p2[1]) * 0.5 - fy
        # Highlight upper-left arc, shade lower-right arc
        gl.color_4f(*(top_color if (mid_x + mid_y) < 0 else bot_color))
        gl.vertex_2f(*p1)
        gl.vertex_2f(*p2)
    gl.end()
    gl.disable(cap=GLConstants.BLEND)


def draw_textured_rect(x: float, y: float, w: float, h: float,
                       tex_coords: Tuple[Tuple[float, float], Tuple[float, float],
                                        Tuple[float, float], Tuple[float, float]]):
    """Draw a rectangle with a picture on it.

    Args:
        x: How far from left edge to start the rectangle
        y: How far from top edge to start the rectangle
        w: How wide to make the rectangle
        h: How tall to make the rectangle
        tex_coords: Four pairs of numbers telling which parts of the picture to use
                   (top-left, top-right, bottom-right, bottom-left)
    """
    # Start drawing a rectangle shape
    gl.begin(mode=GLConstants.QUADS)

    # Draw the four corners with picture parts attached
    gl.tex_coord_2f(*tex_coords[0]); gl.vertex_2f(x, y)          # Top-left corner
    gl.tex_coord_2f(*tex_coords[1]); gl.vertex_2f(x + w, y)      # Top-right corner
    gl.tex_coord_2f(*tex_coords[2]); gl.vertex_2f(x + w, y + h)  # Bottom-right corner
    gl.tex_coord_2f(*tex_coords[3]); gl.vertex_2f(x, y + h)      # Bottom-left corner

    # Finish drawing
    gl.end()

def draw_textured_rect_simple(x: float, y: float, w: float, h: float):
    """Draw a rectangle with a picture on it (using the whole picture).

    This is the easy version where we use the entire picture without cutting parts.

    Args:
        x: How far from left edge to start the rectangle
        y: How far from top edge to start the rectangle
        w: How wide to make the rectangle
        h: How tall to make the rectangle
    """
    # Start drawing a rectangle shape
    gl.begin(mode=GLConstants.QUADS)

    # Draw the four corners using the whole picture
    gl.tex_coord_2f(0, 0); gl.vertex_2f(x, y)          # Top-left corner (top-left of picture)
    gl.tex_coord_2f(1, 0); gl.vertex_2f(x + w, y)      # Top-right corner (top-right of picture)
    gl.tex_coord_2f(1, 1); gl.vertex_2f(x + w, y + h)  # Bottom-right corner (bottom-right of picture)
    gl.tex_coord_2f(0, 1); gl.vertex_2f(x, y + h)      # Bottom-left corner (bottom-left of picture)

    # Finish drawing
    gl.end()

def draw_texture(texture_id: int, x: float, y: float, width: float, height: float) -> None:
    """Draw a texture (image) at the specified position and size.

    Parameters
    ----------
    texture_id : int
        OpenGL texture ID to draw.
    x : float
        X position (left edge).
    y : float
        Y position (top edge).
    width : float
        Width of the texture rectangle.
    height : float
        Height of the texture rectangle.
    """
    gl.color_4f(1, 1, 1, 1)  # Reset color to white so texture renders with correct colors
    gl.enable(gl.GLConstants.TEXTURE_2D)
    gl.enable(gl.GLConstants.BLEND)
    gl.blend(sfactor=gl.GLConstants.SRC_ALPHA, dfactor=gl.GLConstants.ONE_MINUS_SRC_ALPHA)
    gl.bind_texture(gl.GLConstants.TEXTURE_2D, texture_id)
    gl.begin(gl.GLConstants.QUADS)
    gl.tex_coord_2f(0, 0); gl.vertex_2f(x, y)
    gl.tex_coord_2f(1, 0); gl.vertex_2f(x + width, y)
    gl.tex_coord_2f(1, 1); gl.vertex_2f(x + width, y + height)
    gl.tex_coord_2f(0, 1); gl.vertex_2f(x, y + height)
    gl.end()
    gl.disable(gl.GLConstants.BLEND)
    gl.disable(gl.GLConstants.TEXTURE_2D)

def draw_gradient_rect(x: float, y: float, w: float, h: float,
                       color_top: Tuple[float, float, float, float],
                       color_bottom: Tuple[float, float, float, float]) -> None:
    """Draw a rectangle with a vertical gradient.

    Parameters
    ----------
    x : float
        X position (left edge).
    y : float
        Y position (top edge).
    w : float
        Width of the rectangle.
    h : float
        Height of the rectangle.
    color_top : Tuple[float, float, float, float]
        RGBA color at the top (0-1 range).
    color_bottom : Tuple[float, float, float, float]
        RGBA color at the bottom (0-1 range).
    """
    gl.begin(mode=GLConstants.QUADS)

    # Top-left and top-right vertices use top color
    gl.color_4f(*color_top)
    gl.vertex_2f(x, y)          # Top-left
    gl.vertex_2f(x + w, y)      # Top-right

    # Bottom-right and bottom-left vertices use bottom color
    gl.color_4f(*color_bottom)
    gl.vertex_2f(x + w, y + h)  # Bottom-right
    gl.vertex_2f(x, y + h)      # Bottom-left

    gl.end()

def draw_card_with_shadow(shadow_color: Tuple[float, float, float, float], x: float, y: float, width: float, height: float,
                          card_color: Tuple[float, float, float, float] = (1, 1, 1, 1),
                          shadow_layers: int = 3) -> None:
    """Draw a white card with shadow effect.

    Parameters
    ----------
    shadow_color : Tuple[float, float, float, float]
        RGBA color of the shadow.
    x : float
        X position of card.
    y : float
        Y position of card.
    width : float
        Width of card.
    height : float
        Height of card.
    card_color : Tuple[float, float, float, float]
        RGBA color of the card (default: white).
    shadow_layers : int
        Number of shadow layers for depth effect (default: 3).
    """
    # Draw shadow layers with alpha blending for a soft 3D popout effect
    gl.enable(cap=GLConstants.BLEND)
    gl.blend(
        sfactor=GLConstants.SRC_ALPHA,
        dfactor=GLConstants.ONE_MINUS_SRC_ALPHA,
    )
    for i in range(shadow_layers):
        offset = (shadow_layers - i) * 2
        draw_rect(
            x + offset,
            y + offset,
            width,
            height,
            shadow_color
        )
    gl.disable(cap=GLConstants.BLEND)

    # Draw main card
    draw_rect(x, y, width, height, card_color)

def draw_card_with_knockout_text(shadow_color: Tuple[float, float, float, float], x: float, y: float, width: float, height: float,
                                  card_color: Tuple[float, float, float, float] = (1, 1, 1, 1),
                                  shadow_layers: int = 3) -> None:
    """Draw a white card with shadow effect and text knockouts.

    This function draws the card but avoids drawing where stencil buffer = 1
    (where text masks have been set). This creates true knockout text that shows
    the background through text-shaped holes.

    IMPORTANT: Call draw_text_knockout_mask() BEFORE calling this function to
    set up the text masks in the stencil buffer.

    Parameters
    ----------
    shadow_color : Tuple[float, float, float, float]
        RGBA color of the shadow.
    x : float
        X position of card.
    y : float
        Y position of card.
    width : float
        Width of card.
    height : float
        Height of card.
    card_color : Tuple[float, float, float, float]
        RGBA color of the card (default: white).
    shadow_layers : int
        Number of shadow layers for depth effect (default: 3).
    """
    # Step 1: Draw shadow layers with stencil test (avoid text areas)
    gl.enable(gl.GLConstants.STENCIL_TEST)
    gl.stencil_func(gl.GLConstants.EQUAL, 0, 0xFF)
    gl.stencil_mask(0x00)  # Don't modify stencil

    for i in range(shadow_layers):
        offset = (shadow_layers - i) * 2
        draw_rect(
            x + offset,
            y + offset,
            width,
            height,
            shadow_color
        )

    # Step 2: Draw main card (also avoiding text areas)
    # stencil test still enabled, still drawing where stencil = 0
    draw_rect(x, y, width, height, card_color)

    # Step 3: Disable stencil test and reset
    gl.disable(gl.GLConstants.STENCIL_TEST)
    gl.stencil_mask(0xFF)
    gl.stencil_func(gl.GLConstants.ALWAYS, 0, 0xFF)

def get_offsets(thickness: int):
    # Create offset pattern based on thickness (same as cutout text)
    offsets = []
    if thickness <= 1:
        offsets = [(0, 0)]
    elif thickness == 2:
        offsets = [(0, 0), (0.5, 0.5), (1, 1)]
    elif thickness >= 3:
        offsets = [(0, 0), (0.5, 0), (1, 0), (0, 0.5), (0.5, 0.5), (1, 0.5), (0, 1), (0.5, 1), (1, 1)]
    return offsets

def draw_text_knockout_mask(text_renderer, text: str, x: float, y: float, w: float, size: int, font,
                            thickness: int = 1, letter_spacing: int = 0) -> Tuple[float, float]:
    """Create a stencil mask for text that will create a knockout effect.

    This marks text areas in the stencil buffer. After calling this, draw your
    card/surface and it will have holes where the text is, showing the background.

    Parameters
    ----------
    text_renderer : TextRenderer
        The text renderer to use for getting text shape.
    text : str
        The text to render as knockout mask.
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

    Returns
    -------
    Tuple[float, float]
        Width and height of the rendered text.
    """
    # Enable stencil test
    gl.enable(gl.GLConstants.STENCIL_TEST)

    # Configure stencil: write 1 where we draw text
    gl.stencil_func(gl.GLConstants.ALWAYS, 1, 0xFF)
    gl.stencil_op(gl.GLConstants.KEEP, gl.GLConstants.KEEP, gl.GLConstants.REPLACE)
    gl.stencil_mask(0xFF)

    # Enable alpha testing to discard transparent pixels
    gl.enable(gl.GLConstants.ALPHA_TEST)
    gl.alpha_func(gl.GLConstants.GREATER, 0.5)

    # Disable color writing - we only want to write to stencil
    gl.color_mask(False, False, False, False)

    # Draw text shape to stencil buffer
    offsets = get_offsets(thickness)
    for dx, dy in offsets:
        text_renderer.draw_text_over_image(
            text = text,
            x_px = x + dx,
            y_px = y + dy,
            screen_w = ViewConstants.WINDOW_WIDTH.value,
            screen_h = ViewConstants.WINDOW_HEIGHT.value,
            color = (255, 255, 255, 255)
        )

    # Re-enable color writing
    gl.color_mask(True, True, True, True)

    # Disable alpha testing
    gl.disable(gl.GLConstants.ALPHA_TEST)

    # Calculate text dimensions
    text_width = len(text) * size * 0.6 + (letter_spacing * max(0, len(text) - 1))
    text_height = size

    return text_width, text_height

def draw_text_cutout(text_renderer, text: str, x: float, y: float, size: int,
                     background_texture_id: int, bg_x: float, bg_y: float, w, font, 
                     bg_width: float, bg_height: float, thickness: int = 1, letter_spacing: int = 0) -> Tuple[float, float]:
    """Draw text by punching through the white card to reveal live background beneath.

    This creates a true knockout effect where text acts as a window to see the
    actual background layer (not a static texture copy). As the background changes,
    the text appearance updates automatically.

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
    background_texture_id : int
        OpenGL texture ID of the background to show through cutout.
    bg_x : float
        X position of background region.
    bg_y : float
        Y position of background region.
    bg_width : float
        Width of background region.
    bg_height : float
        Height of background region.
    thickness : int
        Number of times to render text with offset for thicker appearance (default: 1).
    letter_spacing : int
        Extra pixels between each letter (default: 0).

    Returns
    -------
    Tuple[float, float]
        Width and height of the rendered text.
    """
    # Step 1: Create stencil mask where text will be
    gl.enable(gl.GLConstants.STENCIL_TEST)
    gl.clear_stencil(0)
    gl.clear(gl.GLConstants.STENCIL_BUFFER_BIT)

    # Write 1 to stencil where we draw text
    gl.stencil_func(gl.GLConstants.ALWAYS, 1, 0xFF)
    gl.stencil_op(gl.GLConstants.KEEP, gl.GLConstants.KEEP, gl.GLConstants.REPLACE)
    gl.stencil_mask(0xFF)

    # Disable color writing - only write to stencil buffer
    gl.color_mask(False, False, False, False)

    # Enable alpha test to discard transparent pixels (only opaque letter shapes write to stencil)
    gl.enable(gl.GLConstants.ALPHA_TEST)
    gl.alpha_func(gl.GLConstants.GREATER, 0.5)

    # Draw text shape to stencil with thickness offsets
    offsets = get_offsets(thickness)
    for dx, dy in offsets:
        text_renderer.draw_text_over_image(
            text = text,
            x_px = x + dx,
            y_px = y + dy,
            screen_w = ViewConstants.WINDOW_WIDTH.value,
            screen_h = ViewConstants.WINDOW_HEIGHT.value,
            color = (255, 255, 255, 255)
        )

    # Disable alpha test and re-enable color writing
    gl.disable(gl.GLConstants.ALPHA_TEST)
    gl.color_mask(True, True, True, True)

    # Step 2: Redraw background texture ONLY where stencil == 1 (text areas)
    # This "punches holes" in the white card, revealing live background
    gl.stencil_func(gl.GLConstants.EQUAL, 1, 0xFF)
    gl.stencil_mask(0x00)  # Don't modify stencil anymore

    # Draw the entire background region - stencil ensures it only shows through text
    draw_texture(background_texture_id, bg_x, bg_y, bg_width, bg_height)

    # Step 3: Clean up stencil state
    gl.disable(gl.GLConstants.STENCIL_TEST)
    gl.stencil_mask(0xFF)
    gl.stencil_func(gl.GLConstants.ALWAYS, 0, 0xFF)

    # Calculate text dimensions
    text_width = len(text) * size * 0.6 + (letter_spacing * max(0, len(text) - 1))
    text_height = size

    return text_width, text_height

def draw_button_cutout(text_renderer, background_texture_id: int, btn_x: float, btn_y: float,
                       btn_width: float, btn_height: float, btn_text: str, w, font, 
                       text_offset_x: float, text_offset_y: float, text_size: float,
                       text_thickness: int, text_color: Tuple[int, int, int, int],
                       shadow_color: Tuple[int, int, int, int]) -> None:
    """Draw a button with background texture cutout and 3D text effect.

    This creates a button by cutting out a rectangle of the background texture
    and overlaying text with shadow layers for a 3D effect.

    Parameters
    ----------
    text_renderer : TextRenderer
        The text renderer to use for drawing text.
    background_texture_id : int
        OpenGL texture ID of the background to use for button.
    btn_x : float
        X position of button.
    btn_y : float
        Y position of button.
    btn_width : float
        Width of button.
    btn_height : float
        Height of button.
    btn_text : str
        Text to display on button.
    text_offset_x : float
        X offset for text positioning within button.
    text_offset_y : float
        Y offset for text positioning within button.
    text_size : float
        Font size for button text.
    text_thickness : int
        Thickness for 3D text effect (number of shadow layers).
    text_color : Tuple[int, int, int, int]
        RGBA color for main text (0-255 range).
    shadow_color : Tuple[int, int, int, int]
        RGBA color for text shadow (0-255 range).
    """
    # Draw button background using background texture
    draw_texture(
        background_texture_id,
        btn_x,
        btn_y,
        btn_width,
        btn_height
    )

    font_type = text_renderer.get_font(ViewConstants.FONT_TYPE.value, text_size)
    text_width = calculate_text_width(btn_text, text_size, font_type)
    # Draw button text with 3D effect
    base_x = btn_x + btn_width /2 - text_width/2
    base_y = btn_y + btn_height/2 - text_size/2 

    offsets = get_offsets(text_thickness)

    # First, draw shadow layers for depth (all offsets except the first one)
    for dx, dy in offsets[1:]:  # Skip first offset (0, 0)
        text_renderer.draw_text_over_image(
            text = btn_text,
            x_px = base_x + dx,
            y_px = base_y + dy,
            screen_w = ViewConstants.WINDOW_WIDTH.value,
            screen_h = ViewConstants.WINDOW_HEIGHT.value,
            color = shadow_color
        )

    # Then draw main text on top (at 0, 0 offset)
    text_renderer.draw_text_over_image(
        text = btn_text,
        x_px = base_x,
        y_px = base_y,
        screen_w = ViewConstants.WINDOW_WIDTH.value,
        screen_h = ViewConstants.WINDOW_HEIGHT.value,
        color = text_color
    )

def get_color_name(r: int, g: int, b: int) -> str:
    """Convert RGB values to human-readable color name.

    Parameters
    ----------
    r : int
        Red channel (0-255).
    g : int
        Green channel (0-255).
    b : int
        Blue channel (0-255).

    Returns
    -------
    str
        Human-readable color name.
    """
    # Check for grayscale first (when all channels are similar)
    max_channel = max(r, g, b)
    min_channel = min(r, g, b)
    diff = max_channel - min_channel

    if diff < 15:  # Low saturation = grayscale (stricter threshold)
        if max_channel < 50:
            return "Black"
        elif max_channel < 100:
            return "Dark Gray"
        elif max_channel < 160:
            return "Gray"
        elif max_channel < 220:
            return "Light Gray"
        else:
            return "White"

    # Check for light/pastel colors (all channels are high but slightly different)
    if min_channel > 180:
        # All channels are high = light/pastel color
        if r > g and r > b:
            if g > b + 20:
                return "Cream"
            elif b > g:
                return "Light Pink"
            else:
                return "Light Peach"
        elif g > r and g > b:
            return "Light Yellow"
        else:
            return "Light Blue"

    # Check for cream/beige/tan (moderate saturation warm colors)
    if r > 180 and g > 150 and b > 120 and r > b and g > b:
        if r - b < 50:
            return "Beige"
        elif g > r - 20:
            return "Tan"
        else:
            return "Cream"

    # Determine dominant channel and color family
    if r > g and r > b:
        # Red is dominant
        if g > b + 30:
            # More green than blue
            if r > 180 and g > 100:
                return "Orange"
            elif r > 140 and g > 80 and g < 140:
                return "Brown"
            elif r < 100:
                return "Dark Orange"
            else:
                return "Red-Orange"
        elif b > g + 30:
            # More blue than green
            if b > 180:
                return "Magenta"
            elif b > 100:
                return "Purple"
            else:
                return "Pink"
        else:
            # Pure red family
            if r > 200 and g < 100 and b < 100:
                return "Bright Red"
            elif r > 150:
                return "Red"
            elif r < 100:
                return "Dark Red"
            else:
                return "Burgundy"

    elif g > r and g > b:
        # Green is dominant
        if r > b + 30:
            # More red than blue
            if r > 200 and g > 200:
                return "Yellow"
            elif r > 150:
                return "Yellow-Green"
            elif r < 100:
                return "Dark Green"
            else:
                return "Olive"
        elif b > r + 30:
            # More blue than red
            if b > 180:
                return "Cyan"
            elif b > 100:
                return "Teal"
            else:
                return "Sea Green"
        else:
            # Pure green family
            if g > 200:
                return "Bright Green"
            elif g > 150:
                return "Green"
            else:
                return "Dark Green"

    else:  # b is dominant
        # Blue is dominant
        if r > g + 30:
            # More red than green
            if r > 180:
                return "Magenta"
            elif r > 100:
                return "Purple"
            else:
                return "Dark Purple"
        elif g > r + 30:
            # More green than red
            if g > 180:
                return "Cyan"
            elif g > 100:
                return "Sky Blue"
            else:
                return "Teal"
        else:
            # Pure blue family
            if b > 200:
                return "Bright Blue"
            elif b > 150:
                return "Blue"
            else:
                return "Dark Blue"

def get_color_from_image(image_path: str, x: int = None, y: int = None, num_colors: int = 5) -> Tuple[int, int, int, int]:
    """Extract color from an image at specific coordinates or find dominant colors.

    Parameters
    ----------
    image_path : str
        Path to the image file.
    x : int, optional
        X coordinate of pixel to sample (if None, returns dominant colors).
    y : int, optional
        Y coordinate of pixel to sample (if None, returns dominant colors).
    num_colors : int
        Number of dominant colors to display if x,y not specified (default: 5).

    Returns
    -------
    Tuple[int, int, int, int]
        RGBA color tuple (0-255 range) if coordinates specified.
        If coordinates not specified, prints dominant colors and returns most dominant.

    Examples
    --------
    # Get color at specific pixel
    color = get_color_from_image('Assets/background.png', x=100, y=50)

    # Find dominant colors in image
    color = get_color_from_image('Assets/background.png')  # Prints top 5 colors
    """


    img = Image.open(image_path)
    img = img.convert('RGBA')

    if x is not None and y is not None:
        # Get color at specific coordinates
        pixel = img.getpixel((x, y))
        return pixel
    else:
        # Find dominant colors
        # Get all pixels
        pixels = list(img.getdata())

        # Count color frequencies
        color_counts = Counter(pixels)

        # Get most common colors
        most_common = color_counts.most_common(num_colors)

        # Return most dominant color
        return most_common[0][0]

def find_colors_by_name(image_path: str, color_name_filter: str = None, num_colors: int = 20) -> list:
    """Find all colors in an image, optionally filtered by color name.

    Parameters
    ----------
    image_path : str
        Path to the image file.
    color_name_filter : str, optional
        Filter to show only colors containing this string (e.g., "Red", "Brown", "Burgundy").
    num_colors : int
        Number of colors to analyze (default: 20).

    Returns
    -------
    list
        List of tuples (color_rgba, color_name, percentage).
    """


    img = Image.open(image_path)
    img = img.convert('RGBA')

    # Get all pixels
    pixels = list(img.getdata())

    # Count color frequencies
    color_counts = Counter(pixels)

    # Get most common colors
    most_common = color_counts.most_common(num_colors)

    results = []
    for color, pixel_count in most_common:
        percentage = (pixel_count / len(pixels)) * 100
        color_name = get_color_name(color[0], color[1], color[2])

        if color_name_filter is None or color_name_filter.lower() in color_name.lower():
            results.append((color, color_name, percentage))

    return results


def draw_table_shadow(x: float, y: float, width: float, height: float,
                     shadow_layers: int, shadow_color: Tuple[float, float, float, float]) -> None:
    """Draw 3D shadow layers behind a table.

    Parameters
    ----------
    x : float
        Table X position.
    y : float
        Table Y position.
    width : float
        Table width.
    height : float
        Table height.
    shadow_layers : int
        Number of shadow layers to draw.
    shadow_color : Tuple[float, float, float, float]
        RGBA color for shadows.
    """
    for i in range(shadow_layers, 0, -1):
        offset = i * 2
        draw_rect(
            x + offset,
            y + offset,
            width,
            height,
            shadow_color
        )


def draw_table_background(x: float, y: float, width: float, height: float,
                         bg_color: Tuple[float, float, float, float]) -> None:
    """Draw main table background.

    Parameters
    ----------
    x : float
        Table X position.
    y : float
        Table Y position.
    width : float
        Table width.
    height : float
        Table height.
    bg_color : Tuple[float, float, float, float]
        RGBA background color.
    """
    draw_rect(x, y, width, height, bg_color)


def draw_table_header(text_renderer: Any, x: float, y: float, width: float,
                     header_height: float, padding: float, headers: List[str],
                     column_widths: List[float], header_bg: Tuple[float, float, float, float],
                     text_size: float, text_color: Tuple[int, int, int, int]) -> None:
    """Draw table header row with column headers.

    Parameters
    ----------
    text_renderer : Any
        TextRenderer instance for drawing text.
    x : float
        Table X position.
    y : float
        Table Y position.
    width : float
        Table width.
    header_height : float
        Height of header row.
    padding : float
        Padding inside cells.
    headers : List[str]
        List of header text for each column.
    column_widths : List[float]
        List of widths for each column (cumulative).
    header_bg : Tuple[float, float, float, float]
        RGBA background color for header.
    text_size : float
        Font size for header text.
    text_color : Tuple[int, int, int, int]
        RGBA color for text (0-255).
    """
    # Draw header background
    draw_rect(x, y, width, header_height, header_bg)

    # Draw header text
    for i, header_text in enumerate(headers):
        if i < len(column_widths):
            current_x = x + column_widths[i]
        else:
            current_x = x

        text_renderer.draw_text_over_image(
            text = header_text,
            x_px = current_x + padding,
            y_px = y + padding,
            screen_w = ViewConstants.WINDOW_WIDTH.value,
            screen_h = ViewConstants.WINDOW_HEIGHT.value,
            color = text_color
        )


def draw_table_row(text_renderer: Any, x: float, y: float, row_height: float,
                  padding: float, row_data: List[str], column_widths: List[float],
                  text_size: float, text_color: Tuple[int, int, int, int],
                  bg_color: Tuple[float, float, float, float] = None) -> None:
    """Draw a single table row with data.

    Parameters
    ----------
    text_renderer : Any
        TextRenderer instance for drawing text.
    x : float
        Row X position.
    y : float
        Row Y position.
    row_height : float
        Height of the row.
    padding : float
        Padding inside cells.
    row_data : List[str]
        List of text for each column in this row.
    column_widths : List[float]
        List of widths for each column (cumulative).
    text_size : float
        Font size for row text.
    text_color : Tuple[int, int, int, int]
        RGBA color for text (0-255).
    bg_color : Tuple[float, float, float, float], optional
        RGBA background color for row. If None, no background is drawn.
    """
    # Draw row background if specified
    if bg_color:
        # Calculate total width based on last column width
        total_width = column_widths[-1] if column_widths else 0
        draw_rect(x, y, total_width, row_height, bg_color)

    # Draw row text
    for i, cell_text in enumerate(row_data):
        if i < len(column_widths):
            current_x = x + column_widths[i]
        else:
            current_x = x

        text_renderer.draw_text_over_image(
            text = cell_text,
            x_px = current_x + padding,
            y_px = y + padding,
            screen_w = ViewConstants.WINDOW_WIDTH.value,
            screen_h = ViewConstants.WINDOW_HEIGHT.value,
            color = text_color
        )


def draw_table_borders(x: float, y: float, width: float, height: float,
                      border_width: float, border_color: Tuple[float, float, float, float],
                      header_height: float = None, column_widths: List[float] = None,
                      row_positions: List[float] = None) -> None:
    """Draw table borders including outer frame and optional internal lines.

    Parameters
    ----------
    x : float
        Table X position.
    y : float
        Table Y position.
    width : float
        Table width.
    height : float
        Table height.
    border_width : float
        Thickness of borders.
    border_color : Tuple[float, float, float, float]
        RGBA color for borders.
    header_height : float, optional
        If provided, draws horizontal line after header.
    column_widths : List[float], optional
        If provided, draws vertical lines between columns.
    row_positions : List[float], optional
        If provided, draws horizontal lines at these Y positions.
    """
    # Outer borders
    draw_rect(x, y, width, border_width, border_color)  # Top
    draw_rect(x, y + height - border_width, width, border_width, border_color)  # Bottom
    draw_rect(x, y, border_width, height, border_color)  # Left
    draw_rect(x + width - border_width, y, border_width, height, border_color)  # Right

    # Header separator
    if header_height is not None:
        draw_rect(x, y + header_height, width, border_width, border_color)

    # Column separators
    if column_widths:
        for col_x in column_widths[:-1]:  # Don't draw after last column
            draw_rect(x + col_x, y, border_width, height, border_color)

    # Row separators
    if row_positions:
        for row_y in row_positions:
            draw_rect(x, row_y, width, border_width, border_color)

def draw_data_row_backgrounds(num_rows: int, start_y: float, start_x: float,
                             row_height: float, content_width: float,
                             even_color: Tuple[float, float, float, float],
                             odd_color: Tuple[float, float, float, float]) -> None:
    """Draw alternating row backgrounds for data tables.

    Parameters
    ----------
    num_rows : int
        Number of rows to draw
    start_y : float
        Y position to start drawing rows
    start_x : float
        X position for row backgrounds
    row_height : float
        Height of each row
    content_width : float
        Width of the content area
    even_color : Tuple[float, float, float, float]
        Background color for even rows
    odd_color : Tuple[float, float, float, float]
        Background color for odd rows
    """
    for idx in range(num_rows):
        row_y = start_y + (idx * row_height)
        bg_color = even_color if idx % 2 == 0 else odd_color
        draw_rect(start_x, row_y, content_width, row_height, bg_color)


def draw_border(x: float, y: float, width: float, height: float,
                border_color: Tuple[float, float, float, float],
                border_width: float = 2) -> None:
    """Draw border around rectangle.

    Parameters
    ----------
    x : float
        X position
    y : float
        Y position
    width : float
        Width of bordered area
    height : float
        Height of bordered area
    border_color : Tuple[float, float, float, float]
        RGBA border color
    border_width : float
        Border thickness (default: 2)
    """
    # Top
    draw_rect(x, y, width, border_width, border_color)
    # Bottom
    draw_rect(x, y + height - border_width, width, border_width, border_color)
    # Left
    draw_rect(x, y, border_width, height, border_color)
    # Right
    draw_rect(x + width - border_width, y, border_width, height, border_color)


def draw_rect_outline(x: float, y: float, width: float, height: float,
                      border_width: float, border_color: Tuple[float, float, float, float]) -> None:
    """Draw rectangle outline (border only).

    Parameters
    ----------
    x : float
        X position
    y : float
        Y position
    width : float
        Width of rectangle
    height : float
        Height of rectangle
    border_width : float
        Border thickness
    border_color : Tuple[float, float, float, float]
        RGBA border color
    """
    draw_border(x, y, width, height, border_color, border_width)


'''
def sample_background_color(self, x: int, y: int):
    # Sample background colors once for all text elements
    if self.background:
        # Title color
        title_x = self.TITLE_X
        title_y = ViewConstants.CARD_Y.value + WelcomeConstants.TITLE_Y_OFFSET.value
        self.title_color = self.background.sample_color_at(int(title_x), int(title_y))

        # Subtitle color
        subtitle_x = self.SUBTITLE_X
        subtitle_y = ViewConstants.CARD_Y.value + WelcomeConstants.SUBTITLE_Y_OFFSET.value
        self.subtitle_color = self.background.sample_color_at(int(subtitle_x), int(subtitle_y))

        # Feature card title colors (sample for each feature position)
        self.feature_title_colors = []
        features = self.icon_textures.keys()
        card_width = WelcomeConstants.FEATURE_CARD_WIDTH.value
        card_height = WelcomeConstants.FEATURE_CARD_HEIGHT.value
        gap = WelcomeConstants.FEATURE_CARD_GAP.value
        grid_width = (card_width * 3) + (gap * 2)
        start_x = ViewConstants.CARD_X.value + (ViewConstants.CARD_WIDTH.value - grid_width) // 2
        start_y = ViewConstants.CARD_Y.value + WelcomeConstants.FEATURES_START_Y.value

        for idx in range(len(features)):
            row = idx // 3
            col = idx % 3
            x = start_x + (col * (card_width + gap))
            y = start_y + (row * (card_height + gap))
            # Sample at feature title position (above card)
            feature_title_y = y - 18
            feature_color = self.background.sample_color_at(int(x + card_width // 2), int(feature_title_y))
            self.feature_title_colors.append(feature_color)

        # EULA color
        eula_width = calculate_text_width(WelcomeConstants.EULA_TEXT.value, WelcomeConstants.EULA_SIZE.value, self.eula_font, 0)
        eula_x = ViewConstants.CARD_X.value + (ViewConstants.CARD_WIDTH.value - eula_width) // 2
        eula_y = ViewConstants.CARD_Y.value + WelcomeConstants.EULA_Y_OFFSET.value
        self.eula_color = self.background.sample_color_at(int(eula_x), int(eula_y))
    else:
        # Fallback colors
        self.title_color = WelcomeConstants.TEXT_TITLE.value
        self.subtitle_color = WelcomeConstants.TEXT_SUBTITLE.value
        self.feature_title_colors = [WelcomeConstants.TEXT_BODY.value] * 6
        self.eula_color = WelcomeConstants.TEXT_BODY.value

'''
