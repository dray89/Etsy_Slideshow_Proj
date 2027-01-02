from enum import Enum
from pathlib import Path
from typing import Dict, Optional, Tuple
from PIL import Image, ImageOps
import gl_wrapper as gl
from helpers import (
    calculate_text_width,
    draw_3d_bg_cutout_circle_button,
    draw_rect,
    draw_rect_outline,
    draw_texture,
)
from render_text import TextRenderer
from slideshow_constants import SlideshowConstants
from view_constants import ViewConstants


class ReorderButtons(Enum):
    BACK = "back"


class ReorderConstants(Enum):
    """Layout constants for the reorder photos thumbnail grid."""
    THUMB_W = 160
    THUMB_H = 160
    GAP_X = 24
    GAP_Y = 48
    COLS = 6
    GRID_TOP_OFFSET = 155
    BOTTOM_PADDING = 40
    LABEL_SIZE = 12
    BACK_RADIUS = 30


class ReorderPhotosView:
    """View showing photo thumbnails in a grid with drag-and-drop reordering."""

    def __init__(self, background=None, image_loader=None):
        """Initialize the reorder photos view."""
        self.background = background
        self.image_loader = image_loader
        self.text_renderer = TextRenderer()
        self.pressed_btn = None
        self.button_coordinates = {}

        # Thumbnail cache: {str(path): (texture_id, thumb_w, thumb_h)}
        self.thumb_cache: Dict[str, Tuple[int, int, int]] = {}

        # Drag-and-drop state
        self.dragging_index: Optional[int] = None
        self.drag_target_index: Optional[int] = None
        self.drag_x: float = 0.0
        self.drag_y: float = 0.0
        self.drag_offset_x: float = 0.0
        self.drag_offset_y: float = 0.0

    def set_circle_button_coordinates(self, key: str, cx: float, cy: float, radius: float):
        self.button_coordinates[key] = {"cx": cx, "cy": cy, "r": radius}

    def _is_in_circle(self, coords, x: float, y: float) -> bool:
        if not coords:
            return False
        dx = x - coords["cx"]
        dy = y - coords["cy"]
        return (dx * dx + dy * dy) <= (coords["r"] * coords["r"])

    def _get_image_paths(self):
        if not self.image_loader:
            return []
        return self.image_loader.image_paths

    def _get_or_load_thumbnail(self, path: Path) -> Optional[Tuple[int, int, int]]:
        """Load and cache a resized OpenGL thumbnail texture for the given path."""
        key = str(path)
        if key in self.thumb_cache:
            return self.thumb_cache[key]

        try:
            img = Image.open(path)
            img = ImageOps.exif_transpose(img)
            img = img.convert("RGBA")
            img.thumbnail(
                (ReorderConstants.THUMB_W.value - 12, ReorderConstants.THUMB_H.value - 12),
                Image.Resampling.LANCZOS,
            )

            texture_id = gl.gen_texture()
            gl.bind_texture(gl.GLConstants.TEXTURE_2D, texture_id)
            gl.tex_image_2d(
                gl.GLConstants.TEXTURE_2D,
                0,
                gl.GLConstants.RGBA,
                img.width,
                img.height,
                0,
                gl.GLConstants.RGBA,
                gl.GLConstants.UNSIGNED_BYTE,
                img.tobytes(),
            )
            gl.tex_parameter_i(gl.GLConstants.TEXTURE_2D, gl.GLConstants.TEXTURE_MIN_FILTER, gl.GLConstants.LINEAR)
            gl.tex_parameter_i(gl.GLConstants.TEXTURE_2D, gl.GLConstants.TEXTURE_MAG_FILTER, gl.GLConstants.LINEAR)

            entry = (texture_id, img.width, img.height)
            self.thumb_cache[key] = entry
            return entry
        except Exception:
            return None

    def _grid_origin(self) -> Tuple[float, float]:
        """Compute centered top-left origin for the thumbnail grid."""
        cols = ReorderConstants.COLS.value
        tw = ReorderConstants.THUMB_W.value
        gx = ReorderConstants.GAP_X.value
        grid_width = cols * tw + (cols - 1) * gx
        start_x = ViewConstants.CARD_X.value + (ViewConstants.CARD_WIDTH.value - grid_width) // 2
        start_y = ViewConstants.CARD_Y.value + ReorderConstants.GRID_TOP_OFFSET.value
        return start_x, start_y

    def _slot_rect(self, index: int) -> Tuple[float, float, int, int]:
        """Return (x, y, w, h) for the thumbnail card at the given index."""
        cols = ReorderConstants.COLS.value
        tw = ReorderConstants.THUMB_W.value
        th = ReorderConstants.THUMB_H.value
        gx = ReorderConstants.GAP_X.value
        gy = ReorderConstants.GAP_Y.value
        start_x, start_y = self._grid_origin()

        row = index // cols
        col = index % cols
        return (start_x + col * (tw + gx), start_y + row * (th + gy), tw, th)

    def _hit_test_thumbnail(self, x: float, y: float) -> Optional[int]:
        """Return the thumbnail index containing (x, y), or None."""
        count = len(self._get_image_paths())
        for i in range(count):
            sx, sy, sw, sh = self._slot_rect(i)
            if sx <= x <= sx + sw and sy <= y <= sy + sh:
                return i
        return None

    def _nearest_slot_index(self, x: float, y: float) -> int:
        """Find the closest grid slot index for a dragged cursor position."""
        count = len(self._get_image_paths())
        if count <= 1:
            return 0

        best_idx = 0
        best_dist = float("inf")
        for i in range(count):
            sx, sy, sw, sh = self._slot_rect(i)
            cx = sx + sw / 2.0
            cy = sy + sh / 2.0
            dist = (x - cx) ** 2 + (y - cy) ** 2
            if dist < best_dist:
                best_dist = dist
                best_idx = i
        return best_idx

    def _draw_circle_cutout_button(self, key: str, label: str, cx: float, cy: float, radius: float, depth: int = 4):
        """Draw a circular 3D background-cutout button with centered white label text."""
        is_pressed = self.pressed_btn == key
        draw_3d_bg_cutout_circle_button(
            self.background,
            cx, cy, radius,
            depth=depth,
            pressed=is_pressed,
        )
        self.set_circle_button_coordinates(key, cx, cy, radius)

        text_size = SlideshowConstants.SMALL_TEXT.value
        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, text_size)
        text_width = calculate_text_width(label, text_size, self.text_renderer.font)

        press_offset = (depth - 1) if is_pressed else 0
        text_x = cx - (text_width // 2) + press_offset
        text_y = cy - (text_size // 2) + press_offset

        self.text_renderer.draw_text_over_image(
            text=label,
            x_px=text_x,
            y_px=text_y,
            screen_w=ViewConstants.WINDOW_WIDTH.value,
            screen_h=ViewConstants.WINDOW_HEIGHT.value,
            color=(255, 255, 255),
        )

    def draw_header(self):
        """Draw the circular Back button and a short instruction label."""
        radius = ReorderConstants.BACK_RADIUS.value
        cx = ViewConstants.CARD_X.value + 20 + radius
        cy = ViewConstants.CARD_Y.value + 70 + radius
        self._draw_circle_cutout_button(ReorderButtons.BACK.name, "Back", cx, cy, radius)

        hint = "Drag and drop photos to reorder"
        text_size = SlideshowConstants.TEXT_SIZE.value
        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, text_size)
        text_color = tuple(int(c * 255) for c in SlideshowConstants.TEXT_COLOR.value)
        self.text_renderer.draw_text_over_image(
            text=hint,
            x_px=cx + radius + 24,
            y_px=cy - (text_size // 2),
            screen_w=ViewConstants.WINDOW_WIDTH.value,
            screen_h=ViewConstants.WINDOW_HEIGHT.value,
            color=text_color,
        )

    def _draw_thumbnail_card(
        self,
        path: Path,
        index: int,
        x: float,
        y: float,
        w: int,
        h: int,
        is_floating: bool = False,
        is_target: bool = False,
    ):
        """Draw a single thumbnail card with drop shadow, border, image, and label."""
        gl.enable(cap=gl.GLConstants.BLEND)
        gl.blend(sfactor=gl.GLConstants.SRC_ALPHA, dfactor=gl.GLConstants.ONE_MINUS_SRC_ALPHA)
        shadow_shift = 8 if is_floating else 4
        shadow_alpha = 0.28 if is_floating else 0.14
        draw_rect(x + shadow_shift, y + shadow_shift, w, h, (0.0, 0.0, 0.0, shadow_alpha))
        gl.disable(cap=gl.GLConstants.BLEND)

        # Card background & border
        draw_rect(x, y, w, h, (0.98, 0.98, 0.98, 1.0))
        border_color = (0.15, 0.45, 0.85, 1.0) if is_target else (0.78, 0.78, 0.78, 1.0)
        border_width = 3 if is_target else 1
        draw_rect_outline(x, y, w, h, border_width, border_color)

        # Thumbnail image centered inside the card
        thumb = self._get_or_load_thumbnail(path)
        if thumb:
            tex_id, tw, th = thumb
            tx = x + (w - tw) / 2.0
            ty = y + (h - th) / 2.0
            draw_texture(tex_id, tx, ty, tw, th)

        # Index + short filename label beneath the card
        label_size = ReorderConstants.LABEL_SIZE.value
        name = path.name
        if len(name) > 16:
            name = name[:13] + "..."
        label = f"{index + 1}. {name}"
        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, label_size)
        label_w = calculate_text_width(label, label_size, self.text_renderer.font)
        text_color = tuple(int(c * 255) for c in SlideshowConstants.TEXT_COLOR.value)
        self.text_renderer.draw_text_over_image(
            text=label,
            x_px=x + (w - label_w) // 2,
            y_px=y + h + 8,
            screen_w=ViewConstants.WINDOW_WIDTH.value,
            screen_h=ViewConstants.WINDOW_HEIGHT.value,
            color=text_color,
        )

    def draw_thumbnails(self):
        """Draw the thumbnail grid, target highlight, and dragged ghost card."""
        paths = self._get_image_paths()
        if not paths:
            return

        # Draw all non-dragged thumbnails first
        for i, path in enumerate(paths):
            sx, sy, sw, sh = self._slot_rect(i)
            if i == self.dragging_index:
                # Subtle empty slot placeholder while dragging
                gl.enable(cap=gl.GLConstants.BLEND)
                gl.blend(sfactor=gl.GLConstants.SRC_ALPHA, dfactor=gl.GLConstants.ONE_MINUS_SRC_ALPHA)
                draw_rect(sx, sy, sw, sh, (0.9, 0.9, 0.9, 0.5))
                gl.disable(cap=gl.GLConstants.BLEND)
                draw_rect_outline(sx, sy, sw, sh, 2, (0.65, 0.65, 0.65, 1.0))
                continue

            is_target = (
                self.dragging_index is not None
                and self.drag_target_index == i
                and self.drag_target_index != self.dragging_index
            )
            self._draw_thumbnail_card(path, i, sx, sy, sw, sh, is_target=is_target)

        # Draw vertical drop bar at target slot when hovering a different slot
        if (
            self.dragging_index is not None
            and self.drag_target_index is not None
            and self.drag_target_index != self.dragging_index
        ):
            tx, ty, tw, th = self._slot_rect(self.drag_target_index)
            bar_x = (tx - ReorderConstants.GAP_X.value // 2 - 2) if self.drag_target_index < self.dragging_index else (tx + tw + ReorderConstants.GAP_X.value // 2 - 2)
            draw_rect(bar_x, ty, 4, th, (0.15, 0.45, 0.85, 1.0))

        # Draw dragged thumbnail floating under cursor
        if self.dragging_index is not None and 0 <= self.dragging_index < len(paths):
            i = self.dragging_index
            fx = self.drag_x - self.drag_offset_x
            fy = self.drag_y - self.drag_offset_y
            self._draw_thumbnail_card(
                paths[i],
                i,
                fx,
                fy,
                ReorderConstants.THUMB_W.value,
                ReorderConstants.THUMB_H.value,
                is_floating=True,
            )

    def draw(self):
        """Draw the reorder photos view."""
        self.draw_header()
        self.draw_thumbnails()

    def get_content_height(self) -> int:
        """Return total scrollable content height for this view."""
        count = len(self._get_image_paths())
        if count == 0:
            return ViewConstants.CARD_HEIGHT.value

        cols = ReorderConstants.COLS.value
        rows = (count + cols - 1) // cols
        total_h = (
            ReorderConstants.GRID_TOP_OFFSET.value
            + rows * (ReorderConstants.THUMB_H.value + ReorderConstants.GAP_Y.value)
            + ReorderConstants.BOTTOM_PADDING.value
        )
        return max(ViewConstants.CARD_HEIGHT.value, total_h)

    def handle_click(self, x: int, y: int):
        """Handle mouse press events."""
        coords = self.button_coordinates.get(ReorderButtons.BACK.name)
        if self._is_in_circle(coords, x, y):
            self.pressed_btn = ReorderButtons.BACK.name
            return None

        idx = self._hit_test_thumbnail(x, y)
        if idx is not None:
            sx, sy, _, _ = self._slot_rect(idx)
            self.dragging_index = idx
            self.drag_target_index = idx
            self.drag_x = x
            self.drag_y = y
            self.drag_offset_x = x - sx
            self.drag_offset_y = y - sy
        return None

    def handle_mouse_move(self, x: int, y: int):
        """Handle mouse movement for drag-and-drop reordering."""
        if self.dragging_index is None:
            return
        self.drag_x = x
        self.drag_y = y
        self.drag_target_index = self._nearest_slot_index(x, y)

    def handle_mouse_release(self, x: int, y: int):
        """Handle mouse release events."""
        if self.dragging_index is not None:
            paths = self._get_image_paths()
            src = self.dragging_index
            dst = self.drag_target_index if self.drag_target_index is not None else src

            if 0 <= src < len(paths) and 0 <= dst < len(paths) and src != dst:
                current_path = self.image_loader.get_current_image() if self.image_loader else None
                moved = paths.pop(src)
                paths.insert(dst, moved)
                if current_path is not None and current_path in paths:
                    self.image_loader.current_index = paths.index(current_path)

            self.dragging_index = None
            self.drag_target_index = None
            return None

        if self.pressed_btn is None:
            return None

        key = self.pressed_btn
        self.pressed_btn = None

        coords = self.button_coordinates.get(key)
        if not self._is_in_circle(coords, x, y):
            return None

        if key == ReorderButtons.BACK.name:
            return "SLIDESHOW"
        return None

    def handle_scroll(self, x: int, y: int, scroll_y: float):
        """Handle scroll events."""
        pass

    def handle_key(self, key, scancode, action, mods, window):
        """Handle keyboard input."""
        pass
