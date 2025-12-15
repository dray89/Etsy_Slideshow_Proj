import time
from pathlib import Path
from typing import Optional
import gl_wrapper as gl
from render_text import TextRenderer
from slideshow_constants import SlideshowConstants, ExportFormat, BackgroundMode, TransitionType, TransitionConstants
from image_loader import ImageLoader
from video_exporter import VideoExporter
from view_constants import ViewConstants
from async_logger import AsyncLogger
from helpers import draw_rect, draw_texture, draw_rect_outline
from dropdown import Dropdown

logger = AsyncLogger(app_name="Art Slideshow Studio")


class SlideshowView:
    """Main slideshow view with preview and controls."""

    def __init__(self):
        """Initialize the slideshow view."""
        self.text_renderer = TextRenderer()
        self.image_loader = ImageLoader()
        self.video_exporter = VideoExporter()

        self.is_playing = False
        self.current_fps = SlideshowConstants.DEFAULT_FPS.value
        self.background_mode = BackgroundMode.WHITE
        self.export_format = ExportFormat.SQUARE_1_1

        self.last_frame_time = time.time()

        self.preview_x = ViewConstants.CARD_X.value + 20
        self.preview_y = ViewConstants.CARD_Y.value + 60
        self.preview_width = ViewConstants.CARD_WIDTH.value - 40
        self.preview_height = ViewConstants.CARD_HEIGHT.value - SlideshowConstants.CONTROL_PANEL_HEIGHT.value - 80

        self.transition_type = TransitionType.NONE
        self.transition_duration = TransitionConstants.DEFAULT_DURATION.value
        self.in_transition = False
        self.transition_start_time = 0
        self.transition_from_index = 0
        self.transition_to_index = 0

        transition_options = ["Transition"] + [t.value for t in TransitionType]
        dropdown_x = self.preview_x + (5 * (SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value)) + 10
        dropdown_y = self.preview_y + self.preview_height + 30
        self.transition_dropdown = Dropdown(dropdown_x, dropdown_y, 150, transition_options, 0)

        self.export_progress = 0
        self.export_message = ""
        self.is_exporting = False

    def draw(self):
        """Draw the slideshow view."""
        self.draw_card()
        self.draw_title()
        self.draw_preview_area()
        self.draw_current_image()
        self.draw_controls()
        self.draw_info_text()
        self.draw_transition_selector()
        self.transition_dropdown.draw_list()

        if self.is_exporting:
            self.draw_export_progress()

        if self.is_playing:
            self.update_slideshow()

    def draw_card(self):
        """Draw the main card background."""
        card_x = ViewConstants.CARD_X.value
        card_y = ViewConstants.CARD_Y.value
        card_w = ViewConstants.CARD_WIDTH.value
        card_h = ViewConstants.CARD_HEIGHT.value

        for i in range(ViewConstants.SHADOW_LAYERS.value):
            offset = (ViewConstants.SHADOW_LAYERS.value - i) * 2
            shadow_color = ViewConstants.SHADOW_COLOR.value[:3] + (0.1 * (i + 1),)
            draw_rect(card_x + offset, card_y + offset, card_w, card_h, shadow_color)

        draw_rect(card_x, card_y, card_w, card_h, ViewConstants.CARD_BG.value)

    def draw_title(self):
        """Draw the title text."""
        title_x = ViewConstants.CARD_X.value + 20
        title_y = ViewConstants.CARD_Y.value + 20

        text_color_255 = tuple(int(c * 255) for c in SlideshowConstants.TEXT_COLOR.value)

        self.text_renderer.draw_text_over_image(
            text="Art Slideshow Studio",
            x_px=title_x,
            y_px=title_y,
            screen_w=ViewConstants.WINDOW_WIDTH.value,
            screen_h=ViewConstants.WINDOW_HEIGHT.value,
            color=text_color_255
        )

    def draw_preview_area(self):
        """Draw the preview area background."""
        bg_color = SlideshowConstants.DEFAULT_BG_COLOR.value if self.background_mode == BackgroundMode.WHITE else SlideshowConstants.ALT_BG_COLOR.value

        draw_rect(
            self.preview_x,
            self.preview_y,
            self.preview_width,
            self.preview_height,
            bg_color
        )

        border_color = (0.8, 0.8, 0.8, 1)
        draw_rect_outline(
            self.preview_x,
            self.preview_y,
            self.preview_width,
            self.preview_height,
            2,
            border_color
        )

    def draw_current_image(self):
        """Draw the current image in the preview area."""
        if self.in_transition and self.transition_type != TransitionType.NONE:
            self.draw_transition_images()
            return

        texture_id = self.image_loader.get_texture_for_current_image()
        if not texture_id:
            self.draw_no_image_message()
            return

        current_path = self.image_loader.get_current_image()
        if not current_path:
            return

        from PIL import Image
        try:
            img = Image.open(current_path)
            img_width, img_height = img.size

            # Add padding to ensure image doesn't touch edges
            padding = 20
            max_width = self.preview_width - (padding * 2)
            max_height = self.preview_height - (padding * 2)

            aspect_ratio = img_width / img_height
            preview_ratio = max_width / max_height

            if aspect_ratio > preview_ratio:
                # Image is wider - fit to width
                draw_width = max_width
                draw_height = int(max_width / aspect_ratio)
            else:
                # Image is taller - fit to height
                draw_height = max_height
                draw_width = int(max_height * aspect_ratio)

            # Center the image in the preview area
            x_offset = (self.preview_width - draw_width) // 2
            y_offset = (self.preview_height - draw_height) // 2

            draw_texture(
                texture_id,
                self.preview_x + x_offset,
                self.preview_y + y_offset,
                draw_width,
                draw_height
            )

        except Exception as e:
            logger.error(f"Error drawing image", exception=e)

    def draw_transition_images(self):
        """Draw images during transition."""
        if self.transition_from_index >= len(self.image_loader.image_paths):
            return
        if self.transition_to_index >= len(self.image_loader.image_paths):
            return

        from_path = self.image_loader.image_paths[self.transition_from_index]
        to_path = self.image_loader.image_paths[self.transition_to_index]

        from_texture = self.image_loader.loaded_textures.get(str(from_path))
        to_texture = self.image_loader.loaded_textures.get(str(to_path))

        if not from_texture:
            self.image_loader.current_index = self.transition_from_index
            from_texture = self.image_loader.get_texture_for_current_image()

        if not to_texture:
            self.image_loader.current_index = self.transition_to_index
            to_texture = self.image_loader.get_texture_for_current_image()

        if not from_texture or not to_texture:
            return

        from_params = self.get_image_draw_params(from_path)
        to_params = self.get_image_draw_params(to_path)

        if not from_params or not to_params:
            return

        current_time = time.time()
        elapsed = current_time - self.transition_start_time
        progress = min(1.0, elapsed / self.transition_duration)

        self.render_transition(from_texture, to_texture, progress, from_params, to_params)

        if progress >= 1.0:
            self.in_transition = False
            self.image_loader.current_index = self.transition_to_index

    def draw_no_image_message(self):
        """Draw message when no images are loaded."""
        msg1 = "No images loaded"
        msg2 = "All from Folder: Add all images from a folder"
        msg3 = "Pick Files: Add individual images (Ctrl+Click for multiple)"
        msg4 = "Tip: Both buttons ADD to your collection - use Clear All to start over"

        text_color_255 = tuple(int(c * 255) for c in SlideshowConstants.TEXT_COLOR.value)

        # Calculate center positions
        msg1_width = len(msg1) * SlideshowConstants.TEXT_SIZE.value * 0.6
        msg2_width = len(msg2) * (SlideshowConstants.TEXT_SIZE.value - 4) * 0.6
        msg3_width = len(msg3) * (SlideshowConstants.TEXT_SIZE.value - 4) * 0.6
        msg4_width = len(msg4) * (SlideshowConstants.TEXT_SIZE.value - 4) * 0.6

        x1 = self.preview_x + (self.preview_width - msg1_width) // 2
        x2 = self.preview_x + (self.preview_width - msg2_width) // 2
        x3 = self.preview_x + (self.preview_width - msg3_width) // 2
        x4 = self.preview_x + (self.preview_width - msg4_width) // 2

        y1 = self.preview_y + self.preview_height // 2 - 60
        y2 = y1 + 40
        y3 = y2 + 25
        y4 = y3 + 35

        # Draw main message
        self.text_renderer.draw_text_over_image(
            text=msg1,
            x_px=x1,
            y_px=y1,
            screen_w=ViewConstants.WINDOW_WIDTH.value,
            screen_h=ViewConstants.WINDOW_HEIGHT.value,
            color=text_color_255
        )

        # Draw helper text in lighter color
        helper_color = tuple(int(c * 255) for c in (0.5, 0.5, 0.5, 1))

        self.text_renderer.draw_text_over_image(
            text=msg2,
            x_px=x2,
            y_px=y2,
            screen_w=ViewConstants.WINDOW_WIDTH.value,
            screen_h=ViewConstants.WINDOW_HEIGHT.value,
            color=helper_color
        )

        self.text_renderer.draw_text_over_image(
            text=msg3,
            x_px=x3,
            y_px=y3,
            screen_w=ViewConstants.WINDOW_WIDTH.value,
            screen_h=ViewConstants.WINDOW_HEIGHT.value,
            color=helper_color
        )

        self.text_renderer.draw_text_over_image(
            text=msg4,
            x_px=x4,
            y_px=y4,
            screen_w=ViewConstants.WINDOW_WIDTH.value,
            screen_h=ViewConstants.WINDOW_HEIGHT.value,
            color=helper_color
        )

    def draw_controls(self):
        """Draw control panel."""
        panel_y = self.preview_y + self.preview_height + 20

        button_y = panel_y + 10
        button_x = self.preview_x

        self.draw_button("Play" if not self.is_playing else "Pause", button_x, button_y)
        button_x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value

        self.draw_button("Previous", button_x, button_y)
        button_x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value

        self.draw_button("Next", button_x, button_y)
        button_x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value

        self.draw_button(f"Shuffle: {'ON' if self.image_loader.shuffle_enabled else 'OFF'}", button_x, button_y)
        button_x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value

        self.draw_button(f"Loop: {'ON' if self.image_loader.loop_enabled else 'OFF'}", button_x, button_y)

        button_y += SlideshowConstants.BUTTON_HEIGHT.value + SlideshowConstants.BUTTON_MARGIN.value
        button_x = self.preview_x

        self.draw_button(f"BG: {self.background_mode.value}", button_x, button_y)
        button_x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value

        self.draw_button("All from Folder", button_x, button_y)
        button_x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value

        self.draw_button("Pick Files", button_x, button_y)
        button_x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value

        self.draw_button("Clear All", button_x, button_y)
        button_x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value

        self.draw_button("Export Video", button_x, button_y)

        button_x += SlideshowConstants.BUTTON_WIDTH.value + 20

        self.draw_small_button("-", button_x, button_y)
        button_x += 45

        fps_label_x = button_x
        fps_label_y = button_y + 12

        text_color_255 = tuple(int(c * 255) for c in SlideshowConstants.TEXT_COLOR.value)

        self.text_renderer.draw_text_over_image(
            text=f"FPS: {self.current_fps}",
            x_px=fps_label_x,
            y_px=fps_label_y,
            screen_w=ViewConstants.WINDOW_WIDTH.value,
            screen_h=ViewConstants.WINDOW_HEIGHT.value,
            color=text_color_255
        )

        button_x += 75
        self.draw_small_button("+", button_x, button_y)

    def draw_button(self, label: str, x: int, y: int):
        """Draw a button."""
        draw_rect(
            x,
            y,
            SlideshowConstants.BUTTON_WIDTH.value,
            SlideshowConstants.BUTTON_HEIGHT.value,
            SlideshowConstants.BUTTON_COLOR.value
        )

        border_color = (0.7, 0.7, 0.7, 1)
        draw_rect_outline(
            x,
            y,
            SlideshowConstants.BUTTON_WIDTH.value,
            SlideshowConstants.BUTTON_HEIGHT.value,
            1,
            border_color
        )

        text_x = x + 10
        text_y = y + 12

        button_text_color_255 = tuple(int(c * 255) for c in SlideshowConstants.BUTTON_TEXT_COLOR.value)

        self.text_renderer.draw_text_over_image(
            text=label,
            x_px=text_x,
            y_px=text_y,
            screen_w=ViewConstants.WINDOW_WIDTH.value,
            screen_h=ViewConstants.WINDOW_HEIGHT.value,
            color=button_text_color_255
        )

    def draw_small_button(self, label: str, x: int, y: int):
        """Draw a small button for FPS controls."""
        btn_width = 40
        btn_height = SlideshowConstants.BUTTON_HEIGHT.value

        draw_rect(x, y, btn_width, btn_height, SlideshowConstants.BUTTON_COLOR.value)

        border_color = (0.7, 0.7, 0.7, 1)
        draw_rect_outline(x, y, btn_width, btn_height, 1, border_color)

        text_x = x + 12
        text_y = y + 12

        button_text_color_255 = tuple(int(c * 255) for c in SlideshowConstants.BUTTON_TEXT_COLOR.value)

        self.text_renderer.draw_text_over_image(
            text=label,
            x_px=text_x,
            y_px=text_y,
            screen_w=ViewConstants.WINDOW_WIDTH.value,
            screen_h=ViewConstants.WINDOW_HEIGHT.value,
            color=button_text_color_255
        )

    def draw_info_text(self):
        """Draw information text."""
        if self.image_loader.get_image_count() == 0:
            return

        # Draw image counter in top right
        info_y = ViewConstants.CARD_Y.value + 20
        info_x = ViewConstants.CARD_X.value + ViewConstants.CARD_WIDTH.value - 200

        info_text = f"Image {self.image_loader.current_index + 1} / {self.image_loader.get_image_count()}"

        text_color_255 = tuple(int(c * 255) for c in SlideshowConstants.TEXT_COLOR.value)

        self.text_renderer.draw_text_over_image(
            text=info_text,
            x_px=info_x,
            y_px=info_y,
            screen_w=ViewConstants.WINDOW_WIDTH.value,
            screen_h=ViewConstants.WINDOW_HEIGHT.value,
            color=text_color_255
        )

        # Draw filename below preview area
        current_path = self.image_loader.get_current_image()
        if current_path:
            filename = current_path.name
            filename_y = self.preview_y + self.preview_height + 5
            filename_x = self.preview_x + 10

            # Truncate filename if too long
            max_chars = 80
            if len(filename) > max_chars:
                filename = filename[:max_chars-3] + "..."

            self.text_renderer.draw_text_over_image(
                text=filename,
                x_px=filename_x,
                y_px=filename_y,
                screen_w=ViewConstants.WINDOW_WIDTH.value,
                screen_h=ViewConstants.WINDOW_HEIGHT.value,
                color=text_color_255
            )

    def draw_transition_selector(self):
        """Draw transition selector dropdown."""
        self.transition_dropdown.draw()

    def draw_export_progress(self):
        """Draw export progress overlay."""
        overlay_color = (0, 0, 0, 0.8)
        draw_rect(0, 0, ViewConstants.WINDOW_WIDTH.value, ViewConstants.WINDOW_HEIGHT.value, overlay_color)

        text_color_255 = (255, 255, 255, 255)

        msg_y = ViewConstants.WINDOW_HEIGHT.value // 2 - 60
        msg_x = ViewConstants.WINDOW_WIDTH.value // 2 - 150

        self.text_renderer.draw_text_over_image(
            text=self.export_message,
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

        progress_width = int((self.export_progress / 100.0) * bar_width)
        bar_fill = (0.3, 0.7, 0.6, 1)
        draw_rect(bar_x, bar_y, progress_width, bar_height, bar_fill)

        border_color = (0.7, 0.7, 0.7, 1)
        draw_rect_outline(bar_x, bar_y, bar_width, bar_height, 2, border_color)

        percent_text = f"{int(self.export_progress)}%"
        percent_x = bar_x + bar_width // 2 - 20
        percent_y = bar_y + 7

        self.text_renderer.draw_text_over_image(
            text=percent_text,
            x_px=percent_x,
            y_px=percent_y,
            screen_w=ViewConstants.WINDOW_WIDTH.value,
            screen_h=ViewConstants.WINDOW_HEIGHT.value,
            color=text_color_255
        )

    def get_image_draw_params(self, img_path):
        """Calculate image draw parameters."""
        from PIL import Image
        try:
            img = Image.open(img_path)
            img_width, img_height = img.size

            padding = 20
            max_width = self.preview_width - (padding * 2)
            max_height = self.preview_height - (padding * 2)

            aspect_ratio = img_width / img_height
            preview_ratio = max_width / max_height

            if aspect_ratio > preview_ratio:
                draw_width = max_width
                draw_height = int(max_width / aspect_ratio)
            else:
                draw_height = max_height
                draw_width = int(max_height * aspect_ratio)

            x_offset = (self.preview_width - draw_width) // 2
            y_offset = (self.preview_height - draw_height) // 2

            return (self.preview_x + x_offset, self.preview_y + y_offset, draw_width, draw_height)

        except Exception as e:
            logger.error(f"Error calculating image params", exception=e)
            return None

    def render_transition(self, texture_from, texture_to, progress, params_from, params_to):
        """Render transition between two images."""
        if self.transition_type == TransitionType.FADE:
            self.render_fade(texture_from, texture_to, progress, params_from, params_to)
        elif self.transition_type == TransitionType.CROSSFADE:
            self.render_crossfade(texture_from, texture_to, progress, params_from, params_to)
        elif self.transition_type == TransitionType.SLIDE_LEFT:
            self.render_slide(texture_from, texture_to, progress, params_from, params_to, -1, 0)
        elif self.transition_type == TransitionType.SLIDE_RIGHT:
            self.render_slide(texture_from, texture_to, progress, params_from, params_to, 1, 0)
        elif self.transition_type == TransitionType.SLIDE_UP:
            self.render_slide(texture_from, texture_to, progress, params_from, params_to, 0, -1)
        elif self.transition_type == TransitionType.SLIDE_DOWN:
            self.render_slide(texture_from, texture_to, progress, params_from, params_to, 0, 1)
        elif self.transition_type == TransitionType.PUSH_LEFT:
            self.render_push(texture_from, texture_to, progress, params_from, params_to, -1, 0)
        elif self.transition_type == TransitionType.PUSH_RIGHT:
            self.render_push(texture_from, texture_to, progress, params_from, params_to, 1, 0)
        elif self.transition_type == TransitionType.PUSH_UP:
            self.render_push(texture_from, texture_to, progress, params_from, params_to, 0, -1)
        elif self.transition_type == TransitionType.PUSH_DOWN:
            self.render_push(texture_from, texture_to, progress, params_from, params_to, 0, 1)
        elif self.transition_type == TransitionType.WIPE_LEFT:
            self.render_wipe(texture_from, texture_to, progress, params_from, params_to, -1, 0)
        elif self.transition_type == TransitionType.WIPE_RIGHT:
            self.render_wipe(texture_from, texture_to, progress, params_from, params_to, 1, 0)
        elif self.transition_type == TransitionType.WIPE_UP:
            self.render_wipe(texture_from, texture_to, progress, params_from, params_to, 0, -1)
        elif self.transition_type == TransitionType.WIPE_DOWN:
            self.render_wipe(texture_from, texture_to, progress, params_from, params_to, 0, 1)
        elif self.transition_type == TransitionType.ZOOM_IN:
            self.render_zoom_in(texture_from, texture_to, progress, params_from, params_to)
        elif self.transition_type == TransitionType.ZOOM_OUT:
            self.render_zoom_out(texture_from, texture_to, progress, params_from, params_to)

    def render_fade(self, texture_from, texture_to, progress, params_from, params_to):
        """Render fade transition."""
        if progress < 0.5:
            alpha = 1.0 - (progress * 2)
            gl.color_4f(alpha, alpha, alpha, alpha)
            draw_texture(texture_from, *params_from)
        else:
            alpha = (progress - 0.5) * 2
            gl.color_4f(alpha, alpha, alpha, alpha)
            draw_texture(texture_to, *params_to)
        gl.color_4f(1, 1, 1, 1)

    def render_crossfade(self, texture_from, texture_to, progress, params_from, params_to):
        """Render crossfade transition."""
        alpha_from = 1.0 - progress
        gl.color_4f(alpha_from, alpha_from, alpha_from, alpha_from)
        draw_texture(texture_from, *params_from)

        gl.enable(gl.GLConstants.BLEND)
        gl.blend(gl.GLConstants.SRC_ALPHA, gl.GLConstants.ONE_MINUS_SRC_ALPHA)

        alpha_to = progress
        gl.color_4f(alpha_to, alpha_to, alpha_to, alpha_to)
        draw_texture(texture_to, *params_to)

        gl.disable(gl.GLConstants.BLEND)
        gl.color_4f(1, 1, 1, 1)

    def render_slide(self, texture_from, texture_to, progress, params_from, params_to, dir_x, dir_y):
        """Render slide transition."""
        offset_x = int(self.preview_width * progress * dir_x)
        offset_y = int(self.preview_height * progress * dir_y)

        from_x, from_y, from_w, from_h = params_from
        to_x, to_y, to_w, to_h = params_to

        draw_texture(texture_from, from_x + offset_x, from_y + offset_y, from_w, from_h)
        draw_texture(texture_to, to_x - (self.preview_width - offset_x) * dir_x, to_y - (self.preview_height - offset_y) * dir_y, to_w, to_h)

    def render_push(self, texture_from, texture_to, progress, params_from, params_to, dir_x, dir_y):
        """Render push transition."""
        offset_x = int(self.preview_width * progress * dir_x)
        offset_y = int(self.preview_height * progress * dir_y)

        from_x, from_y, from_w, from_h = params_from
        to_x, to_y, to_w, to_h = params_to

        draw_texture(texture_from, from_x + offset_x, from_y + offset_y, from_w, from_h)
        draw_texture(texture_to, to_x + offset_x - self.preview_width * dir_x, to_y + offset_y - self.preview_height * dir_y, to_w, to_h)

    def render_wipe(self, texture_from, texture_to, progress, params_from, params_to, dir_x, dir_y):
        """Render wipe transition."""
        gl.enable(gl.GLConstants.SCISSOR_TEST)

        if dir_x != 0:
            if dir_x > 0:
                scissor_x = self.preview_x
                scissor_width = int(self.preview_width * progress)
            else:
                scissor_width = int(self.preview_width * progress)
                scissor_x = self.preview_x + self.preview_width - scissor_width
            scissor_y = self.preview_y
            scissor_height = self.preview_height
        else:
            if dir_y > 0:
                scissor_y = self.preview_y
                scissor_height = int(self.preview_height * progress)
            else:
                scissor_height = int(self.preview_height * progress)
                scissor_y = self.preview_y + self.preview_height - scissor_height
            scissor_x = self.preview_x
            scissor_width = self.preview_width

        draw_texture(texture_from, *params_from)

        gl.scissor(scissor_x, scissor_y, scissor_width, scissor_height)
        draw_texture(texture_to, *params_to)

        gl.disable(gl.GLConstants.SCISSOR_TEST)

    def render_zoom_in(self, texture_from, texture_to, progress, params_from, params_to):
        """Render zoom in transition."""
        draw_texture(texture_from, *params_from)

        to_x, to_y, to_w, to_h = params_to

        scale = progress
        new_w = int(to_w * scale)
        new_h = int(to_h * scale)

        center_x = to_x + to_w // 2
        center_y = to_y + to_h // 2

        new_x = center_x - new_w // 2
        new_y = center_y - new_h // 2

        gl.enable(gl.GLConstants.BLEND)
        gl.blend(gl.GLConstants.SRC_ALPHA, gl.GLConstants.ONE_MINUS_SRC_ALPHA)
        gl.color_4f(1, 1, 1, progress)
        draw_texture(texture_to, new_x, new_y, new_w, new_h)
        gl.disable(gl.GLConstants.BLEND)
        gl.color_4f(1, 1, 1, 1)

    def render_zoom_out(self, texture_from, texture_to, progress, params_from, params_to):
        """Render zoom out transition."""
        from_x, from_y, from_w, from_h = params_from

        scale = 1.0 + progress
        new_w = int(from_w * scale)
        new_h = int(from_h * scale)

        center_x = from_x + from_w // 2
        center_y = from_y + from_h // 2

        new_x = center_x - new_w // 2
        new_y = center_y - new_h // 2

        draw_texture(texture_to, *params_to)

        gl.enable(gl.GLConstants.BLEND)
        gl.blend(gl.GLConstants.SRC_ALPHA, gl.GLConstants.ONE_MINUS_SRC_ALPHA)
        gl.color_4f(1, 1, 1, 1.0 - progress)
        draw_texture(texture_from, new_x, new_y, new_w, new_h)
        gl.disable(gl.GLConstants.BLEND)
        gl.color_4f(1, 1, 1, 1)

    def update_slideshow(self):
        """Update slideshow playback."""
        if self.in_transition:
            return

        current_time = time.time()
        time_per_frame = 1.0 / self.current_fps

        if current_time - self.last_frame_time >= time_per_frame:
            if self.transition_type != TransitionType.NONE and self.image_loader.get_image_count() > 1:
                self.start_transition()
            else:
                self.image_loader.next_image()

            self.last_frame_time = current_time

    def start_transition(self):
        """Start a transition to the next image."""
        self.transition_from_index = self.image_loader.current_index

        next_index = self.image_loader.current_index + 1
        if next_index >= len(self.image_loader.image_paths):
            if self.image_loader.loop_enabled:
                next_index = 0
            else:
                next_index = len(self.image_loader.image_paths) - 1

        self.transition_to_index = next_index
        self.in_transition = True
        self.transition_start_time = time.time()

    def handle_scroll(self, x: int, y: int, scroll_y: float):
        """Handle scroll events."""
        self.transition_dropdown.handle_scroll(x, y, scroll_y)

    def handle_click(self, x: int, y: int):
        """Handle mouse click events."""
        if self.transition_dropdown.handle_click(x, y):
            selected_value = self.transition_dropdown.get_selected_value()
            if selected_value == "Transition":
                self.transition_type = TransitionType.NONE
            else:
                for transition in TransitionType:
                    if transition.value == selected_value:
                        self.transition_type = transition
                        break
            return

        panel_y = self.preview_y + self.preview_height + 20
        button_y = panel_y + 10
        button_x = self.preview_x

        if self.is_button_clicked(x, y, button_x, button_y):
            self.toggle_playback()
            return

        button_x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value
        if self.is_button_clicked(x, y, button_x, button_y):
            self.image_loader.previous_image()
            return

        button_x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value
        if self.is_button_clicked(x, y, button_x, button_y):
            self.image_loader.next_image()
            return

        button_x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value
        if self.is_button_clicked(x, y, button_x, button_y):
            self.image_loader.toggle_shuffle()
            return

        button_x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value
        if self.is_button_clicked(x, y, button_x, button_y):
            self.image_loader.toggle_loop()
            return

        button_y += SlideshowConstants.BUTTON_HEIGHT.value + SlideshowConstants.BUTTON_MARGIN.value
        button_x = self.preview_x

        if self.is_button_clicked(x, y, button_x, button_y):
            self.toggle_background()
            return

        button_x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value
        if self.is_button_clicked(x, y, button_x, button_y):
            self.load_folder()
            return

        button_x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value
        if self.is_button_clicked(x, y, button_x, button_y):
            self.load_files()
            return

        button_x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value
        if self.is_button_clicked(x, y, button_x, button_y):
            self.clear_all_images()
            return

        button_x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value
        if self.is_button_clicked(x, y, button_x, button_y):
            self.export_video()
            return

        button_x += SlideshowConstants.BUTTON_WIDTH.value + 20
        if self.is_small_button_clicked(x, y, button_x, button_y):
            self.adjust_fps(-1)
            return

        button_x += 45 + 75
        if self.is_small_button_clicked(x, y, button_x, button_y):
            self.adjust_fps(1)
            return

    def is_button_clicked(self, click_x: int, click_y: int, btn_x: int, btn_y: int) -> bool:
        """Check if button was clicked."""
        return (btn_x <= click_x <= btn_x + SlideshowConstants.BUTTON_WIDTH.value and
                btn_y <= click_y <= btn_y + SlideshowConstants.BUTTON_HEIGHT.value)

    def is_small_button_clicked(self, click_x: int, click_y: int, btn_x: int, btn_y: int) -> bool:
        """Check if small button was clicked."""
        btn_width = 40
        return (btn_x <= click_x <= btn_x + btn_width and
                btn_y <= click_y <= btn_y + SlideshowConstants.BUTTON_HEIGHT.value)

    def toggle_playback(self):
        """Toggle play/pause."""
        self.is_playing = not self.is_playing
        if self.is_playing:
            self.last_frame_time = time.time()

    def toggle_background(self):
        """Toggle background color."""
        self.background_mode = BackgroundMode.BLACK if self.background_mode == BackgroundMode.WHITE else BackgroundMode.WHITE

        if self.background_mode == BackgroundMode.WHITE:
            self.video_exporter.set_background_color((255, 255, 255))
        else:
            self.video_exporter.set_background_color((0, 0, 0))

    def load_folder(self):
        """Load images from folder."""
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()

        folder_path = filedialog.askdirectory(title="Select Folder with Images")

        if folder_path:
            self.image_loader.load_from_folder(folder_path)
            logger.info(f"Loaded {self.image_loader.get_image_count()} images")

        root.destroy()

    def load_files(self):
        """Load individual image files."""
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()

        file_paths = filedialog.askopenfilenames(
            title="Select Images (Ctrl+Click for multiple, Ctrl+A for all)",
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png *.bmp"),
                ("JPEG files", "*.jpg *.jpeg"),
                ("PNG files", "*.png"),
                ("BMP files", "*.bmp"),
                ("All files", "*.*")
            ]
        )

        logger.info(f"File dialog returned {len(file_paths) if file_paths else 0} files")

        if file_paths:
            file_list = list(file_paths)
            logger.info(f"Converting to list: {len(file_list)} files")
            logger.info(f"First few files: {file_list[:3]}")

            self.image_loader.load_from_files(file_list)
            logger.info(f"After loading - image count: {self.image_loader.get_image_count()}")
            logger.info(f"Current index: {self.image_loader.current_index}")

        root.destroy()

    def handle_file_drop(self, paths):
        """Handle dropped files/folders."""
        from pathlib import Path

        logger.info(f"Files dropped: {paths}")

        if not paths:
            logger.warning("No paths received in drop")
            return

        if len(paths) == 1:
            path = Path(paths[0])
            logger.info(f"Single path dropped: {path}, is_dir: {path.is_dir()}, is_file: {path.is_file()}")

            if path.is_dir():
                self.image_loader.load_from_folder(str(path))
            elif path.is_file():
                self.image_loader.load_from_files([str(path)])
        else:
            logger.info(f"Multiple paths dropped: {len(paths)} files")
            self.image_loader.load_from_files([str(p) for p in paths])

        logger.info(f"Loaded {self.image_loader.get_image_count()} images from dropped files")

    def update_export_progress(self, message, progress):
        """Update export progress."""
        self.export_message = message
        self.export_progress = progress

    def export_video(self):
        """Export video."""
        if self.image_loader.get_image_count() == 0:
            logger.warning("No images to export")
            return

        import tkinter as tk
        from tkinter import filedialog
        import threading

        root = tk.Tk()
        root.withdraw()

        output_path = filedialog.asksaveasfilename(
            title="Save Video As",
            defaultextension=".mp4",
            filetypes=[("MP4 files", "*.mp4")]
        )

        root.destroy()

        if output_path:
            self.is_exporting = True
            self.export_progress = 0
            self.export_message = "Starting export..."

            self.video_exporter.set_fps(self.current_fps)
            self.video_exporter.set_transition(self.transition_type, self.transition_duration)
            self.video_exporter.progress_callback = self.update_export_progress

            def export_thread():
                success = self.video_exporter.export_video(self.image_loader.image_paths, output_path)

                import time
                time.sleep(1)

                self.is_exporting = False

                if success:
                    logger.info("Video exported successfully!")
                else:
                    logger.error("Video export failed")

            thread = threading.Thread(target=export_thread)
            thread.daemon = True
            thread.start()

    def adjust_fps(self, delta: int):
        """Adjust FPS value."""
        self.current_fps += delta
        self.current_fps = max(SlideshowConstants.MIN_FPS.value, min(SlideshowConstants.MAX_FPS.value, self.current_fps))

    def clear_all_images(self):
        """Clear all loaded images."""
        self.image_loader.clear_images()
        logger.info("Cleared all images")
