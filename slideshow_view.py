import time
from pathlib import Path
from typing import Optional
import tkinter as tk
from tkinter import filedialog
import gl_wrapper as gl
from render_text import TextRenderer
from slideshow_constants import SlideshowConstants, ExportFormat, BackgroundMode, TransitionType, TransitionConstants
from image_loader import ImageLoader
from video_exporter import VideoExporter
from view_constants import ViewConstants
from async_logger import AsyncLogger
from helpers import draw_rect, draw_texture, draw_rect_outline, resource_path, calculate_text_width
from dropdown import Dropdown
import numpy as np
from PIL import Image as PILImage
from save_progress_view import SaveProgressView
from PIL import Image
import cv2
import tempfile
import threading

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
        self.export_format = ExportFormat.SQUARE_1_1

        self.last_frame_time = time.time()

        self.preview_x = 0
        self.preview_y = 0
        self.preview_width = 0
        self.preview_height = 0
        self.update_preview_dimensions()

        self.transition_type = TransitionType.NONE
        self.transition_duration = TransitionConstants.DEFAULT_DURATION.value

        self.transition_dropdown = self.transition_dropdown()
        self.aspect_ratio_dropdown = self.aspect_ratio_dropdown()

        self.save_progress_view = SaveProgressView()
        self.show_progress = False

        # Load no images loaded message image
        self.no_images_texture, no_images_img = gl.load_texture(resource_path('assets/no_images_loaded.png'), transpose=False)
        self.no_images_width = int(no_images_img.width * SlideshowConstants.NO_IMAGES_WIDTH_MULTIPLE.value)
        self.no_images_height = int(no_images_img.height * SlideshowConstants.NO_IMAGES_HEIGHT_MULTIPLE.value)

        # Load navigation arrow images
        self.left_arrow_texture, _ = gl.load_texture(resource_path('assets/left_arrow.png'), transpose=False)
        self.right_arrow_texture, _ = gl.load_texture(resource_path('assets/right_arrow.png'), transpose=False)

        self.preview_video_path = None
        self.is_previewing = False
        self.is_paused = False
        self.video_capture = None
        self.video_frame_texture = None
        self.video_frame_width = 0
        self.video_frame_height = 0
        self.last_video_frame_time = time.time()

        self.draw_width = 0
        self.draw_height = 0
        self.counter_width = 0
        self.text_color_255 = tuple(int(c * 255) for c in SlideshowConstants.TEXT_COLOR.value)

    def transition_dropdown(self):
        transition_options = ["Transition"] + [t.value for t in TransitionType]
        panel_y = self.preview_y + self.preview_height + SlideshowConstants.CONTROL_PANEL_Y_OFFSET.value
        row1_y = panel_y + SlideshowConstants.BUTTON_Y_OFFSET.value
        dropdown_x = self.preview_x + 150 + SlideshowConstants.BUTTON_MARGIN.value
        dropdown_y = row1_y
        return Dropdown(dropdown_x, dropdown_y, 150, transition_options, 0)

    def aspect_ratio_dropdown(self):
        aspect_ratio_options = [f.value for f in ExportFormat]
        panel_y = self.preview_y + self.preview_height + SlideshowConstants.CONTROL_PANEL_Y_OFFSET.value
        row1_y = panel_y + SlideshowConstants.BUTTON_Y_OFFSET.value
        dropdown_x = self.preview_x
        dropdown_y = row1_y
        return Dropdown(dropdown_x, dropdown_y, 150, aspect_ratio_options, 0)

    def update_preview_dimensions(self):
        """Update preview area dimensions based on selected aspect ratio."""
        max_width = ViewConstants.CARD_WIDTH.value - 40
        max_height = ViewConstants.CARD_HEIGHT.value - SlideshowConstants.CONTROL_PANEL_HEIGHT.value - 70

        if self.export_format == ExportFormat.SQUARE_1_1:
            size = min(max_width, max_height)
            self.preview_width = size
            self.preview_height = size
        elif self.export_format == ExportFormat.VERTICAL_9_16:
            aspect_ratio = 9 / 16
            if max_width * (1 / aspect_ratio) <= max_height:
                self.preview_width = max_width
                self.preview_height = int(max_width * (1 / aspect_ratio))
            else:
                self.preview_height = max_height
                self.preview_width = int(max_height * aspect_ratio)

        self.preview_x = ViewConstants.CARD_X.value + (max_width - self.preview_width) // 2 + 20
        self.preview_y = ViewConstants.CARD_Y.value + (max_height - self.preview_height) // 2 + 50

    def draw(self):
        """Draw the slideshow view."""
        self.draw_preview_area()

        if self.show_progress:
            self.save_progress_view.draw()
        elif self.is_previewing:
            self.draw_video_preview()
            self.draw_video_controls()
        else:
            self.draw_current_image()

            self.draw_controls()
                
            if self.image_loader.get_image_count() > 0:
                self.draw_navigation_arrows()

            self.draw_info_text()
            self.draw_image_counter(SlideshowConstants.SMALL_TEXT.value)
            self.draw_filename(SlideshowConstants.SMALL_TEXT.value)

            self.aspect_ratio_dropdown.draw_list()
            self.transition_dropdown.draw_list()

    def draw_video_controls(self):
        """Draw video playback controls."""
        panel_y = self.preview_y + self.preview_height + SlideshowConstants.CONTROL_PANEL_Y_OFFSET.value
        x = self.preview_x
        y = panel_y + SlideshowConstants.BUTTON_Y_OFFSET.value

        self.draw_play_button(x, y)
        x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value

        self.draw_pause_button(x, y)
        x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value

        self.draw_replay_button(x, y)
        x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value

        self.draw_return_button(x, y)
        x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value

        self.draw_button("Export Video", x, y)

    def draw_preview_area(self):
        """Draw the preview area background."""
        draw_rect(
            self.preview_x,
            self.preview_y,
            self.preview_width,
            self.preview_height,
            SlideshowConstants.DEFAULT_BG_COLOR.value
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

        texture_id = self.image_loader.get_texture_for_current_image()
        if not texture_id:
            self.draw_no_image_message()
            return

        current_path = self.image_loader.get_current_image()
        if not current_path:
            return

        
        try:
            img = Image.open(current_path)
            img_width, img_height = img.size

            # Add padding to ensure image doesn't touch edges
            padding = SlideshowConstants.PREVIEW_IMAGE_PADDING.value
            max_width = self.preview_width - (padding * 2)
            max_height = self.preview_height - (padding * 2)

            aspect_ratio = img_width / img_height
            preview_ratio = max_width / max_height

            self.draw_width, self.draw_height = self.dimensions(aspect_ratio, preview_ratio, max_width, max_height)

            # Center the image in the preview area
            x_offset = self.x_offset
            y_offset = self.y_offset

            draw_texture(
                texture_id,
                self.preview_x + x_offset,
                self.preview_y + y_offset,
                self.draw_width,
                self.draw_height
            )

        except Exception as e:
            logger.error(f"Error drawing image", exception=e)

    @property
    def x_offset(self):
        return (self.preview_width - self.draw_width) // 2

    @property
    def y_offset(self):
        return (self.preview_height - self.draw_height) // 2

    def dimensions(self, aspect_ratio, preview_ratio, max_width, max_height):
        if aspect_ratio > preview_ratio:
            # Image is wider - fit to width
            draw_width = max_width
            draw_height = int(max_width / aspect_ratio)
        else:
            # Image is taller - fit to height
            draw_height = max_height
            draw_width = int(max_height * aspect_ratio)

        return draw_width, draw_height



    def initialize_video_capture(self):
        """Initialize video capture if needed."""
        if self.video_capture is None and self.preview_video_path and self.preview_video_path.exists():
            self.video_capture = cv2.VideoCapture(str(self.preview_video_path))
            self.last_video_frame_time = time.time()

    def should_read_next_frame(self):
        """Check if enough time has passed to read next frame."""
        if self.is_paused:
            return False

        if self.video_capture is None or not self.video_capture.isOpened():
            return False

        current_time = time.time()
        video_fps = self.video_capture.get(cv2.CAP_PROP_FPS) or self.current_fps
        time_per_frame = 1.0 / video_fps

        return current_time - self.last_video_frame_time >= time_per_frame

    def read_video_frame(self):
        """Read next video frame with loop handling."""
        ret, frame = self.video_capture.read()

        if not ret:
            if self.image_loader.loop_enabled:
                self.video_capture.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ret, frame = self.video_capture.read()
            else:
                self.is_previewing = False
                if self.video_capture:
                    self.video_capture.release()
                    self.video_capture = None
                return None

        return frame if ret else None

    def convert_frame_to_texture(self, frame):
        """Convert video frame to OpenGL texture."""
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame_rgba = np.zeros((frame_rgb.shape[0], frame_rgb.shape[1], 4), dtype=np.uint8)
        frame_rgba[:, :, :3] = frame_rgb
        frame_rgba[:, :, 3] = 255

        if self.video_frame_texture:
            gl.delete_texture(self.video_frame_texture)

        self.video_frame_texture = gl.load_texture_from_array(frame_rgba)
        self.video_frame_width = frame_rgba.shape[1]
        self.video_frame_height = frame_rgba.shape[0]

    def draw_video_frame(self):
        """Draw the current video frame texture."""
        if not self.video_frame_texture:
            return

        img_width, img_height = self.video_frame_width, self.video_frame_height
        padding = SlideshowConstants.PREVIEW_IMAGE_PADDING.value
        max_width = self.preview_width - (padding * 2)
        max_height = self.preview_height - (padding * 2)

        aspect_ratio = img_width / img_height
        preview_ratio = max_width / max_height

        self.draw_width, self.draw_height = self.dimensions(aspect_ratio, preview_ratio, max_width, max_height)

        draw_texture(
            self.video_frame_texture,
            self.preview_x + self.x_offset,
            self.preview_y + self.y_offset,
            self.draw_width,
            self.draw_height
        )

    def draw_video_preview(self):
        """Draw video preview from temp file."""
        self.initialize_video_capture()

        if self.should_read_next_frame():
            frame = self.read_video_frame()
            if frame is not None:
                self.convert_frame_to_texture(frame)
                self.last_video_frame_time = time.time()

        self.draw_video_frame()

    def handle_play_click(self):
        """Resume video playback."""
        self.is_paused = False

    def handle_pause_click(self):
        """Pause video playback."""
        self.is_paused = True

    def handle_replay_click(self):
        """Restart video from beginning."""
        if self.video_capture and self.video_capture.isOpened():
            self.video_capture.set(cv2.CAP_PROP_POS_FRAMES, 0)
            self.is_paused = False

    def handle_return_click(self):
        """Exit preview mode and return to regular view."""
        self.is_previewing = False
        self.is_paused = False
        if self.video_capture:
            self.video_capture.release()
            self.video_capture = None

    def draw_no_image_message(self):
        """Draw message when no images are loaded."""
        # Center the image in the preview area
        x = self.preview_x + (self.preview_width - self.no_images_width) // 2
        y = self.preview_y + (self.preview_height - self.no_images_height) // 2

        draw_texture(
            self.no_images_texture,
            x,
            y,
            self.no_images_width,
            self.no_images_height
        )

    def draw_navigation_arrows(self):
        """Draw left and right navigation arrows on preview area."""
        arrow_width = SlideshowConstants.ARROW_WIDTH.value
        arrow_color = SlideshowConstants.ARROW_COLOR.value
        arrow_alpha = SlideshowConstants.ARROW_ALPHA.value

        # Left arrow background
        left_x = self.preview_x
        arrow_y = self.preview_y
        arrow_height = self.preview_height

        draw_rect(left_x, arrow_y, arrow_width, arrow_height, (*arrow_color, arrow_alpha))

        # Right arrow background
        right_x = self.preview_x + self.preview_width - arrow_width
        draw_rect(right_x, arrow_y, arrow_width, arrow_height, (*arrow_color, arrow_alpha))

        # Draw arrow images centered vertically
        arrow_image_size = SlideshowConstants.ARROW_IMAGE_SIZE.value
        arrow_image_y = self.preview_y + (self.preview_height // 2) - (arrow_image_size // 2)
        arrow_image_x_offset = (arrow_width - arrow_image_size) // 2

        # Left arrow image
        draw_texture(
            self.left_arrow_texture,
            left_x + arrow_image_x_offset,
            arrow_image_y,
            arrow_image_size,
            arrow_image_size
        )

        # Right arrow image
        draw_texture(
            self.right_arrow_texture,
            right_x + arrow_image_x_offset,
            arrow_image_y,
            arrow_image_size,
            arrow_image_size
        )

    def draw_controls(self):
        """Draw control panel."""
        panel_y = self.preview_y + self.preview_height + SlideshowConstants.CONTROL_PANEL_Y_OFFSET.value
        row1_y = panel_y + SlideshowConstants.BUTTON_Y_OFFSET.value

        button_x = self.preview_x

        self.draw_button("All from Folder", button_x, row1_y)
        button_x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value

        self.draw_button("Pick Files", button_x, row1_y)
        button_x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value

        self.draw_button("Clear All", button_x, row1_y)
        button_x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value

        self.aspect_ratio_dropdown.x = button_x
        self.aspect_ratio_dropdown.y = row1_y
        button_x += self.aspect_ratio_dropdown.width + SlideshowConstants.BUTTON_MARGIN.value

        self.transition_dropdown.x = button_x
        self.transition_dropdown.y = row1_y
        button_x += self.transition_dropdown.width + SlideshowConstants.BUTTON_MARGIN.value

        self.draw_button(f"Loop: {'ON' if self.image_loader.loop_enabled else 'OFF'}", button_x, row1_y)
        button_x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value

        self.draw_small_button("-", button_x, row1_y)
        button_x += SlideshowConstants.SMALL_BUTTON_WIDTH.value + SlideshowConstants.FPS_BUTTON_MARGIN.value

        fps_label_x = button_x
        fps_label_y = row1_y + 12

        text_color_255 = tuple(int(c * 255) for c in SlideshowConstants.TEXT_COLOR.value)

        self.text_renderer.draw_text_over_image(
            text=f"FPS: {self.current_fps}",
            x_px=fps_label_x,
            y_px=fps_label_y,
            screen_w=ViewConstants.WINDOW_WIDTH.value,
            screen_h=ViewConstants.WINDOW_HEIGHT.value,
            color=text_color_255
        )

        button_x += SlideshowConstants.FPS_LABEL_WIDTH.value
        self.draw_small_button("+", button_x, row1_y)
        button_x += SlideshowConstants.SMALL_BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value

        self.draw_button("Preview", button_x, row1_y)

        self.draw_aspect_ratio_selector()
        self.draw_transition_selector()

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
        btn_width = SlideshowConstants.SMALL_BUTTON_WIDTH.value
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

    def draw_return_button(self, x: int, y: int):
        """Draw return button."""
        self.draw_button("Return", x, y)

    def draw_play_button(self, x: int, y: int):
        """Draw play button."""
        self.draw_button("Play", x, y)

    def draw_pause_button(self, x: int, y: int):
        """Draw pause button."""
        self.draw_button("Pause", x, y)

    def draw_replay_button(self, x: int, y: int):
        """Draw replay button."""
        self.draw_button("Replay", x, y)

    def draw_info_text(self):
        """Draw information text."""
        if self.image_loader.get_image_count() == 0:
            return

        text_color_255 = tuple(int(c * 255) for c in SlideshowConstants.TEXT_COLOR.value)
        self.text_color_255 = text_color_255

        # Position info text on same line as app title, aligned to right
        info_y = ViewConstants.CARD_Y.value + ViewConstants.TITLE_Y_OFFSET.value
        text_size = SlideshowConstants.TEXT_SIZE.value

        # Calculate and display video duration (matches video_exporter display_time calculation)
        display_time = max(1.0, 1.0 / self.current_fps)
        total_seconds = self.image_loader.get_image_count() * display_time
        hours = int(total_seconds // 3600)
        minutes = int((total_seconds % 3600) // 60)
        seconds = int(total_seconds % 60)

        if hours > 0:
            duration_text = f"Duration: {hours}:{minutes:02d}:{seconds:02d}"
        else:
            duration_text = f"Duration: {minutes}:{seconds:02d}"

        # Position from right edge with same margin as title
        info_x = ViewConstants.CARD_X.value + ViewConstants.CARD_WIDTH.value - ViewConstants.TITLE_X_OFFSET.value - (len(duration_text) * text_size // 2)

        self.text_renderer.draw_text_over_image(
            text=duration_text,
            x_px=info_x,
            y_px=info_y,
            screen_w=ViewConstants.WINDOW_WIDTH.value,
            screen_h=ViewConstants.WINDOW_HEIGHT.value,
            color=text_color_255
        )





    def draw_image_counter(self, text_size):
        # Draw image counter below duration (spaced by text size * 1.5)
        counter_y = self.image_info_y(text_size)
        counter_text = f"Image {self.image_loader.current_index + 1} / {self.image_loader.get_image_count()}"
        counter_x = self.preview_x + self.x_offset
        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, text_size)
        self.counter_width = calculate_text_width(counter_text, text_size, self.text_renderer.font)

        self.text_renderer.draw_text_over_image(
            text=counter_text,
            x_px=counter_x,
            y_px=counter_y,
            screen_w=ViewConstants.WINDOW_WIDTH.value,
            screen_h=ViewConstants.WINDOW_HEIGHT.value,
            color=self.text_color_255
        )

    def image_info_y(self, text_size):
        return self.preview_y + self.preview_height + (text_size // 2)

    def draw_filename(self, text_size):
        # Draw filename below preview area (spaced by half text size)
        current_path = self.image_loader.get_current_image()
        if current_path:
            filename = current_path.name
            filename_y = self.image_info_y(text_size)
            filename_x = self.preview_x + self.x_offset + self.counter_width + SlideshowConstants.COUNTER_FILENAME_SPACING.value

            max_chars = SlideshowConstants.FILENAME_MAX_CHARS.value
            if len(filename) > max_chars:
                filename = filename[:max_chars-3] + "..."

            self.text_renderer.draw_text_over_image(
                text=filename,
                x_px=filename_x,
                y_px=filename_y,
                screen_w=ViewConstants.WINDOW_WIDTH.value,
                screen_h=ViewConstants.WINDOW_HEIGHT.value,
                color=self.text_color_255
            )

    def draw_transition_selector(self):
        """Draw transition selector dropdown."""
        self.transition_dropdown.draw()

    def draw_aspect_ratio_selector(self):
        """Draw aspect ratio selector dropdown."""
        self.aspect_ratio_dropdown.draw()

    def handle_scroll(self, x: int, y: int, scroll_y: float):
        """Handle scroll events."""
        self.transition_dropdown.handle_scroll(x, y, scroll_y)
        self.aspect_ratio_dropdown.handle_scroll(x, y, scroll_y)

    def handle_mouse_move(self, x: int, y: int):
        """Handle mouse movement."""
        self.transition_dropdown.handle_mouse_move(x, y)
        self.aspect_ratio_dropdown.handle_mouse_move(x, y)

    def handle_key(self, key, scancode, action, mods, window):
        """Handle keyboard input."""
        pass

    def handle_click(self, x: int, y: int):
        """Handle mouse click events."""
        if self.is_previewing:
            panel_y = self.preview_y + self.preview_height + SlideshowConstants.CONTROL_PANEL_Y_OFFSET.value
            button_x = self.preview_x
            button_y = panel_y + SlideshowConstants.BUTTON_Y_OFFSET.value

            if self.is_button_clicked(x, y, button_x, button_y):
                self.handle_play_click()
                return

            button_x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value
            if self.is_button_clicked(x, y, button_x, button_y):
                self.handle_pause_click()
                return

            button_x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value
            if self.is_button_clicked(x, y, button_x, button_y):
                self.handle_replay_click()
                return

            button_x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value
            if self.is_button_clicked(x, y, button_x, button_y):
                self.handle_return_click()
                return

            button_x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value
            if self.is_button_clicked(x, y, button_x, button_y):
                self.export_video()
                return
            return

        if self.aspect_ratio_dropdown.handle_click(x, y):
            selected_value = self.aspect_ratio_dropdown.get_selected_value()
            for format_option in ExportFormat:
                if format_option.value == selected_value:
                    self.export_format = format_option
                    self.update_preview_dimensions()
                    break
            return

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

        # Check navigation arrow clicks
        arrow_click = self.check_arrow_click(x, y)
        if arrow_click == 'left':
            self.image_loader.previous_image()
            return
        elif arrow_click == 'right':
            self.image_loader.next_image()
            return

        panel_y = self.preview_y + self.preview_height + SlideshowConstants.CONTROL_PANEL_Y_OFFSET.value
        row1_y = panel_y + SlideshowConstants.BUTTON_Y_OFFSET.value

        button_x = self.preview_x

        if self.is_button_clicked(x, y, button_x, row1_y):
            self.load_folder()
            return

        button_x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value
        if self.is_button_clicked(x, y, button_x, row1_y):
            self.load_files()
            return

        button_x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value
        if self.is_button_clicked(x, y, button_x, row1_y):
            self.clear_all_images()
            return

        button_x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value
        button_x += self.aspect_ratio_dropdown.width + SlideshowConstants.BUTTON_MARGIN.value
        button_x += self.transition_dropdown.width + SlideshowConstants.BUTTON_MARGIN.value

        if self.is_button_clicked(x, y, button_x, row1_y):
            self.image_loader.toggle_loop()
            return

        button_x += SlideshowConstants.BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value
        if self.is_small_button_clicked(x, y, button_x, row1_y):
            self.adjust_fps(-1)
            return

        button_x += SlideshowConstants.SMALL_BUTTON_WIDTH.value + SlideshowConstants.FPS_BUTTON_MARGIN.value + SlideshowConstants.FPS_LABEL_WIDTH.value
        if self.is_small_button_clicked(x, y, button_x, row1_y):
            self.adjust_fps(1)
            return

        button_x += SlideshowConstants.SMALL_BUTTON_WIDTH.value + SlideshowConstants.BUTTON_MARGIN.value
        if self.is_button_clicked(x, y, button_x, row1_y):
            self.generate_preview()
            return

    def is_button_clicked(self, click_x: int, click_y: int, btn_x: int, btn_y: int) -> bool:
        """Check if button was clicked."""
        return (btn_x <= click_x <= btn_x + SlideshowConstants.BUTTON_WIDTH.value and
                btn_y <= click_y <= btn_y + SlideshowConstants.BUTTON_HEIGHT.value)

    def is_small_button_clicked(self, click_x: int, click_y: int, btn_x: int, btn_y: int) -> bool:
        """Check if small button was clicked."""
        btn_width = SlideshowConstants.SMALL_BUTTON_WIDTH.value
        return (btn_x <= click_x <= btn_x + btn_width and
                btn_y <= click_y <= btn_y + SlideshowConstants.BUTTON_HEIGHT.value)

    def check_arrow_click(self, x: int, y: int) -> str:
        """Check if navigation arrow was clicked.

        Returns:
            'left' if left arrow clicked, 'right' if right arrow clicked, None otherwise
        """
        if self.image_loader.get_image_count() == 0 or self.is_previewing:
            return None

        arrow_width = SlideshowConstants.ARROW_WIDTH.value
        left_x = self.preview_x
        right_x = self.preview_x + self.preview_width - arrow_width

        # Check if click is within preview area vertically
        if not (self.preview_y <= y <= self.preview_y + self.preview_height):
            return None

        # Check left arrow
        if left_x <= x <= left_x + arrow_width:
            return 'left'

        # Check right arrow
        if right_x <= x <= right_x + arrow_width:
            return 'right'

        return None

    def generate_preview(self):
        """Generate preview video."""
        if self.image_loader.get_image_count() == 0:
            logger.warning("No images to preview")
            return

        if self.show_progress:
            logger.warning("Export already in progress")
            return

        temp_dir = tempfile.gettempdir()
        self.preview_video_path = Path(temp_dir) / "art_slideshow_preview.mp4"

        self.show_progress = True
        self.save_progress_view.save_progress = 0
        self.save_progress_view.save_message = "Generating preview..."

        self.video_exporter.set_fps(self.current_fps)
        self.video_exporter.set_transition(self.transition_type, self.transition_duration)
        self.video_exporter.progress_callback = self.update_export_progress

        thread = threading.Thread(target=self._run_preview_thread)
        thread.daemon = True
        thread.start()

    def _run_preview_thread(self):
        """Thread function for preview generation."""
        success = self.video_exporter.export_video(self.image_loader.image_paths, str(self.preview_video_path))

        time.sleep(0.5)

        self.show_progress = False

        if success:
            self.is_previewing = True
            logger.info("Preview video generated successfully!")
        else:
            logger.error("Preview generation failed")

    def load_folder(self):
        """Load images from folder."""
        root = tk.Tk()
        root.withdraw()

        folder_path = filedialog.askdirectory(title="Select Folder with Images")

        if folder_path:
            self.image_loader.load_from_folder(folder_path)
            logger.info(f"Loaded {self.image_loader.get_image_count()} images")

        root.destroy()

    def load_files(self):
        """Load individual image files."""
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
        self.save_progress_view.update_progress(message, progress)

    def export_video(self):
        """Export video."""
        if self.image_loader.get_image_count() == 0:
            logger.warning("No images to export")
            return

        root = tk.Tk()
        root.withdraw()

        output_path = filedialog.asksaveasfilename(
            title="Save Video As",
            defaultextension=".mp4",
            filetypes=[("MP4 files", "*.mp4")]
        )

        root.destroy()

        if output_path:
            self.show_progress = True
            self.save_progress_view.save_progress = 0
            self.save_progress_view.save_message = "Starting export..."

            self.video_exporter.set_fps(self.current_fps)
            self.video_exporter.set_transition(self.transition_type, self.transition_duration)
            self.video_exporter.progress_callback = self.update_export_progress

            thread = threading.Thread(target=self._run_export_thread, args=(output_path,))
            thread.daemon = True
            thread.start()

    def _run_export_thread(self, output_path):
        """Thread function for video export."""
        success = self.video_exporter.export_video(self.image_loader.image_paths, output_path)

        time.sleep(1)

        self.show_progress = False

        if success:
            logger.info("Video exported successfully!")
        else:
            logger.error("Video export failed")

    def adjust_fps(self, delta: int):
        """Adjust FPS value."""
        self.current_fps += delta
        self.current_fps = max(SlideshowConstants.MIN_FPS.value, min(SlideshowConstants.MAX_FPS.value, self.current_fps))

    def clear_all_images(self):
        """Clear all loaded images."""
        self.image_loader.clear_images()
        logger.info("Cleared all images")
