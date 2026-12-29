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
from helpers import draw_rect, draw_texture, draw_rect_outline, resource_path, calculate_text_width, draw_button_cutout, draw_3d_bg_cutout_button
from dropdown import Dropdown
import numpy as np
from PIL import Image as PILImage
from save_progress_view import SaveProgressView
from PIL import Image, ImageOps
import cv2
import tempfile
import threading
from enum import Enum
import webbrowser
import urllib.parse


class SelectionButtons(Enum):
    ALL_FROM_FOLDER = 'all_from_folder'
    PICK_FILES = 'pick_files'
    CLEAR_ALL = 'clear_all'
    LOOP = 'loop'
    FPS_MINUS = 'fps_minus'
    FPS_PLUS = 'fps_plus'
    PREVIEW = 'preview'

class PreviewTextures(Enum):
    PLAY = 'assets/play.png'
    PAUSE = 'assets/pause.png'
    REPLAY = 'assets/replay.png'
    RETURN = 'assets/return.png'
    EXPORT = 'assets/export.png'

class Dropdowns(Enum):
    TRANSITION_DROPDOWN = "TRANSITION_DROPDOWN"
    ASPECT_RATIO = "ASPECT_RATIO"

class PlaceholderTextures(Enum):
    PLACEHOLDER_TEXT = 'assets/no_images_loaded.png'

class ArrowTextures(Enum):
    LEFT_ARROW = 'assets/left_arrow.png'
    RIGHT_ARROW = 'assets/right_arrow.png'

class SelectionTextures(Enum):
    ALL_FROM_FOLDER = 'assets/button.png'
    PICK_FILES = 'assets/button2.png'
    CLEAR_ALL = 'assets/button3.png'

class OptionsTextures(Enum):
    MINUS = 'assets/minus_sign.png'
    FPS = 'assets/fps.png'
    PLUS = 'assets/plus_sign.png'
    PREVIEW = 'assets/button.png'

class SupportTextures(Enum):
    CONTACT_SUPPORT = 'assets/contact_support.png'


class SlideshowView:
    """Main slideshow view with preview and controls."""

    def __init__(self, background=None):
        """Initialize the slideshow view."""
        self.background = background
        self.pressed_btn = None
        self.text_renderer = TextRenderer()
        self.image_loader = ImageLoader()
        self.video_exporter = VideoExporter()

        self.is_playing = False
        self.current_fps = SlideshowConstants.DEFAULT_FPS.value
        self.export_format = ExportFormat.SQUARE_1_1

        self.last_frame_time = time.time()

        self.transition_type = TransitionType.NONE
        self.transition_duration = TransitionConstants.DEFAULT_DURATION.value

        self.transition_dropdown = self.transition_dropdown()
        self.aspect_ratio_dropdown = self.aspect_ratio_dropdown()

        self.save_progress_view = SaveProgressView()
        self.show_progress = False

        self.preview_video_path = None
        self.is_previewing = False
        self.is_paused = False
        self.video_capture = None
        self.video_frame_texture = None

        self.last_video_frame_time = time.time()

        self.text_color_255 = tuple(int(c * 255) for c in SlideshowConstants.TEXT_COLOR.value)
        self.selection_textures = self.load_textures(SelectionTextures)
        self.placeholder_textures = self.load_textures(PlaceholderTextures)
        self.arrow_textures = self.load_textures(ArrowTextures)
        self.options_textures = self.load_textures(OptionsTextures)
        self.preview_textures = self.load_textures(PreviewTextures)
        self.support_textures = self.load_textures(SupportTextures)
        self.button_coordinates = {}

    def set_button_coordinates(self, key, x, y, w, h):
        self.button_coordinates[key] = {"x": x, "y":y, "w": w, "h": h}
        
    def load_textures(self, enum_class):
        textures = {}
        for path in enum_class:
            texture, image = gl.load_texture(resource_path(path.value), transpose=False)
            textures[path.name] = {"texture":texture, "image": image}
        return textures

    def transition_dropdown(self):
        transition_options = ["Transition"] + [t.value for t in TransitionType]

        row1_y = self.row1_y
        x, y = self.preview_coordinates
        dropdown_x = x + 150 + SlideshowConstants.BUTTON_MARGIN.value
        dropdown_y = row1_y
        return Dropdown(dropdown_x, dropdown_y, 150, transition_options, 0)

    def aspect_ratio_dropdown(self):
        aspect_ratio_options = [f.value for f in ExportFormat]
        row1_y = self.row1_y
        x, y = self.preview_coordinates
        dropdown_x = x
        dropdown_y = row1_y
        return Dropdown(dropdown_x, dropdown_y, 150, aspect_ratio_options, 0)

    @property
    def aspect_ratios(self):
        return {
            ExportFormat.SQUARE_1_1: 1.0,
            ExportFormat.WIDESCREEN_16_9: 16 / 9,
            ExportFormat.STANDARD_4_3: 4 / 3,
            ExportFormat.PORTRAIT_4_5: 4 / 5,
            ExportFormat.VERTICAL_2_3: 2 / 3,
            ExportFormat.VERTICAL_9_16: 9 / 16,
        }

    @property
    def max_width(self):
        return ViewConstants.CARD_WIDTH.value - 40

    @property
    def max_height(self):
        return ViewConstants.CARD_HEIGHT.value - SlideshowConstants.CONTROL_PANEL_HEIGHT.value - 70

    @property
    def preview_dimensions(self):
        ''' width and height of the preview area '''
        aspect_ratios = self.aspect_ratios
        aspect_ratio = aspect_ratios[self.export_format]
        max_width = self.max_width 
        max_height = self.max_height 

        if max_width / aspect_ratio <= max_height:
            w = max_width
            h = int(w / aspect_ratio)
        else:
            h = max_height
            w = int(h * aspect_ratio)

        return (w, h)

    @property
    def preview_coordinates(self):
        """Preview Coordinates. x and y positions of the preview area"""
        max_width = self.max_width
        max_height = self.max_height

        w, h = self.preview_dimensions

        preview_x = ViewConstants.CARD_X.value + (max_width - w) // 2 + 20
        preview_y = ViewConstants.CARD_Y.value + (max_height - h) // 2 + 50
        return (preview_x, preview_y)

    def get_control_panel_y(self):
        """Get fixed Y position for control panel."""
        return ViewConstants.CARD_Y.value + ViewConstants.CARD_HEIGHT.value - SlideshowConstants.CONTROL_PANEL_HEIGHT.value

    def draw(self):
        """Draw the slideshow view."""
        self.draw_preview_area()

        if self.show_progress:
            self.save_progress_view.draw()

        elif self.is_previewing:
            self.draw_video_preview()
            self.draw_video_controls()
            self.draw_contact_support()
            self.draw_eula_link()
        else:
            self.draw_current_image()

            self.draw_controls()

            if self.image_loader.get_image_count() > 0:
                self.draw_arrow_buttons()

            self.draw_info_text()
            self.draw_image_counter(SlideshowConstants.SMALL_TEXT.value)
            self.draw_filename(SlideshowConstants.SMALL_TEXT.value)

            self.aspect_ratio_dropdown.draw_list()
            self.transition_dropdown.draw_list()
            self.draw_contact_support()
            self.draw_eula_link()

    def draw_video_controls(self):
        """Draw video playback controls."""
        self.draw_preview_buttons()

    def draw_preview_area(self):
        """Draw the preview area background."""
        w, h = self.preview_dimensions
        x, y = self.preview_coordinates

        draw_rect(
            x,
            y,
            w,
            h,
            SlideshowConstants.DEFAULT_BG_COLOR.value
        )

        border_color = (0.8, 0.8, 0.8, 1)
        draw_rect_outline(
            x,
            y,
            w,
            h,
            2,
            border_color
        )


    @property
    def preview_ratio(self):
        w, h = self.preview_dimensions
        max_width = self.max_image_width
        max_height = self.max_image_height
        preview_ratio = max_width / max_height
        return preview_ratio 

    @property 
    def max_image_width(self):
        ''' max image width of the image. width and height of the preview area minus a padding '''
        w, h = self.preview_dimensions
        padding = SlideshowConstants.PREVIEW_IMAGE_PADDING.value
        return w - (padding * 2)

    @property
    def max_image_height(self):
        w, h = self.preview_dimensions
        padding = SlideshowConstants.PREVIEW_IMAGE_PADDING.value
        return h - (padding * 2)

    @property
    def image_aspect_ratio(self):
        current_path = self.image_loader.get_current_image()
        if not current_path:
            return


        img = Image.open(current_path)
        img = ImageOps.exif_transpose(img)
        img_width, img_height = img.size

        # Add padding to ensure image doesn't touch edges
 
        aspect_ratio = img_width / img_height
        return aspect_ratio 

    def draw_current_image(self):
        """Draw the current image in the preview area."""

        texture_id = self.image_loader.get_texture_for_current_image()
        if not texture_id:
            self.draw_no_image_message()
            return

        draw_width, draw_height = self.draw_dimensions

        # Center the image in the preview area
        x_offset = self.x_offset
        y_offset = self.y_offset
        x, y = self.preview_coordinates

        draw_texture(
            texture_id,
            x + x_offset,
            y + y_offset,
            draw_width,
            draw_height
        )



    @property
    def x_offset(self):
        dw, dh = self.draw_dimensions
        w, h = self.preview_dimensions
        return (w - dw) // 2

    @property
    def y_offset(self):
        w, h = self.preview_dimensions
        dw, dh = self.draw_dimensions
        return (h - dh) // 2

    @property
    def draw_dimensions(self):
        max_width = self.max_image_width 
        max_height = self.max_image_height 
        aspect_ratio = self.aspect_ratios[self.export_format]
        w, h = self.preview_dimensions
        preview_ratio = w/h 

        if aspect_ratio > preview_ratio:
            # Image is wider - fit to width
            draw_width = max_width
            draw_height = int(max_width / aspect_ratio)
        else:
            # Image is taller - fit to height
            draw_height = max_height
            draw_width = int(max_height * aspect_ratio)

        aspect_ratio = self.image_aspect_ratio

        if aspect_ratio > max_width / max_height:
            draw_width = max_width 
            draw_height = int(max_width / aspect_ratio)
        else:
            draw_height = max_height
            draw_width = int(max_height * aspect_ratio)

        return (draw_width, draw_height)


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

        max_width = self.max_image_width
        max_height = self.max_image_height
        frame_aspect = self.video_frame_width / self.video_frame_height

        if frame_aspect > max_width / max_height:
            draw_width = max_width
            draw_height = int(max_width / frame_aspect)
        else:
            draw_height = max_height
            draw_width = int(max_height * frame_aspect)

        w, h = self.preview_dimensions
        x_offset = (w - draw_width) // 2
        y_offset = (h - draw_height) // 2

        x, y = self.preview_coordinates
        draw_texture(
            self.video_frame_texture,
            x + x_offset,
            y + y_offset,
            draw_width,
            draw_height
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
        texture = self.placeholder_textures['PLACEHOLDER_TEXT']
        img_width = texture['image'].width
        img_height = texture['image'].height

        img_ratio = img_width / img_height

        if img_ratio > self.preview_ratio:
            scaled_width = self.max_image_width
            scaled_height = int(self.max_image_width / img_ratio)
        else:
            scaled_height = self.max_image_height
            scaled_width = int(self.max_image_height * img_ratio)

        if scaled_height > 179 and scaled_width > 722:
            scaled_height = 179
            scaled_width = 722

        px, py = self.preview_coordinates
        w, h = self.preview_dimensions
        x = px + (w - scaled_width) // 2
        y = py + (h - scaled_height) // 2

        draw_texture(texture['texture'], x, y, scaled_width, scaled_height)

    def preview_button_positions(self):
        row1_y = self.row1_y
        x = SlideshowConstants.TITLE_X.value
        buttons = {}
        padding = 0
        for button in PreviewButtons:
            width = self.textures[button.name][button.value].width // 2
            height = self.textures[button.name][button.value].height // 2
            buttons[key] = {'x': x + padding, 'y': row1_y, 'w': width, 'h': height}
            padding = width + SlideshowConstants.BUTTON_MARGIN.value
        return buttons
   
    @property
    def row1_y(self):
        panel_y = self.get_control_panel_y()
        row1_y = panel_y + SlideshowConstants.BUTTON_Y_OFFSET.value
        return row1_y 

    def draw_controls(self):
        """Draw control panel."""
        self.draw_selection_buttons()
        self.draw_transition_selector()
        self.draw_aspect_ratio_selector()
        self.draw_option_buttons()


    def draw_option_buttons(self):
        x = self.current_x
        y = self.default_y
        depth = 4

        for key, value in self.options_textures.items():
            texture = value['texture']
            image = value['image']
            k, v = next(iter(self.button_coordinates.items()))
            if key == "PREVIEW":
                scale = SlideshowConstants.GENERAL_SCALE.value
                width = int(image.width * scale)
                height = int(image.height * scale)
            elif key == "FPS":
                width = v.get("h") + 15
                height = v.get("h")
            else:
                scale = SlideshowConstants.FPS_SCALE.value
                width = int(image.width * scale)
                height = int(image.height * scale)
                y = y + (v.get("h") - height) // 2

            is_pressed = (self.pressed_btn == key) if key == "PREVIEW" else False
            if key in ("FPS", "PREVIEW") and self.background is not None:
                draw_3d_bg_cutout_button(
                    self.background,
                    x, y, width, height,
                    depth=depth,
                    pressed=is_pressed,
                )
            else:
                draw_texture(texture, x, y, width, height)
            self.set_button_coordinates(key, x, y, width, height)

            press_offset = (depth - 1) if (self.background is not None and is_pressed) else 0

            if key == 'FPS':
                text = f"FPS: {self.current_fps}"
                text_size = SlideshowConstants.SMALL_TEXT.value
                self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, text_size)
                text_width = calculate_text_width(text, text_size, self.text_renderer.font)
                text_x = x + (width - text_width) // 2
                text_y = y + (height // 2) - (text_size // 2)
                self.text_renderer.draw_text_over_image(
                    text=text,
                    x_px=text_x,
                    y_px=text_y,
                    screen_w=ViewConstants.WINDOW_WIDTH.value,
                    screen_h=ViewConstants.WINDOW_HEIGHT.value,
                    color=(255,255,255)
                )

            elif key == 'PREVIEW':
                text = "Preview"
                text_size = SlideshowConstants.SMALL_TEXT.value
                self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, text_size)
                text_width = calculate_text_width(text, text_size, self.text_renderer.font)
                text_x = x + (width - text_width) // 2 + press_offset
                text_y = y + (height // 2) - (text_size // 2) + press_offset

                self.text_renderer.draw_text_over_image(
                    text=text,
                    x_px=text_x,
                    y_px=text_y,
                    screen_w=ViewConstants.WINDOW_WIDTH.value,
                    screen_h=ViewConstants.WINDOW_HEIGHT.value,
                    color=(255, 255, 255)
                )
            
            x += width + SlideshowConstants.BUTTON_MARGIN.value
            y = self.default_y

        self.current_x = x

    def draw_preview_buttons(self):
        x = self.centered_video_controls_x
        y = self.default_y
        depth = 4
        
        for key, value in self.preview_textures.items():
            texture = value['texture']
            image = value['image']
            scale = SlideshowConstants.GENERAL_SCALE.value
            width = int(image.width * scale)
            height = int(image.height * scale)

            is_pressed = (self.pressed_btn == key)
            if self.background is not None:
                draw_3d_bg_cutout_button(
                    self.background,
                    x, y, width, height,
                    depth=depth,
                    pressed=is_pressed,
                )
            else:
                draw_texture(texture, x, y, width, height)
            self.set_button_coordinates(key, x, y, width, height)

            press_offset = (depth - 1) if (self.background is not None and is_pressed) else 0
            text = key.replace('_', ' ').title()
            text_size = SlideshowConstants.SMALL_TEXT.value
            self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, text_size)
            text_width = calculate_text_width(text, text_size, self.text_renderer.font)

            text_x = x + (width - text_width) // 2 + press_offset
            text_y = y + (height // 2) - (text_size // 2) + press_offset

            self.text_renderer.draw_text_over_image(
                text=text,
                x_px=text_x,
                y_px=text_y,
                screen_w=ViewConstants.WINDOW_WIDTH.value,
                screen_h=ViewConstants.WINDOW_HEIGHT.value,
                color=(255, 255, 255)
            )

            x += width + SlideshowConstants.BUTTON_MARGIN.value

        self.current_x = x


    @property
    def default_y(self):
        return self.get_control_panel_y() + SlideshowConstants.BUTTON_Y_OFFSET.value

    @property
    def total_controls_width(self):
        """Calculate total width of all controls."""
        total = 0
        scale = SlideshowConstants.GENERAL_SCALE.value
        margin = SlideshowConstants.BUTTON_MARGIN.value

        for value in self.selection_textures.values():
            total += int(value['image'].width * scale) + margin

        total += 150 + margin
        total += 150 + margin

        for value in self.options_textures.values():
            total += int(value['image'].width * scale) + margin

        return total - margin

    @property
    def centered_start_x(self):
        """Calculate centered starting x position for controls."""
        px, py = self.preview_coordinates
        w, h = self.preview_dimensions
        total_width = self.total_controls_width
        return px + (w - total_width) // 2 + SlideshowConstants.CENTER_START_OFFSET.value

    @property
    def total_video_controls_width(self):
        """Calculate total width of video controls."""
        total = 0
        scale = SlideshowConstants.GENERAL_SCALE.value
        margin = SlideshowConstants.BUTTON_MARGIN.value

        for value in self.preview_textures.values():
            total += int(value['image'].width * scale) + margin

        return total - margin

    @property
    def centered_video_controls_x(self):
        """Calculate centered starting x position for video controls."""
        px, py = self.preview_coordinates
        w, h = self.preview_dimensions
        total_width = self.total_video_controls_width
        return px + (w - total_width) // 2

    def draw_selection_buttons(self):
        x = self.centered_start_x
        y = self.default_y
        depth = 4

        for key, value in self.selection_textures.items():
            texture = value['texture']
            image = value['image']
            scale = SlideshowConstants.GENERAL_SCALE.value
            width = int(image.width * scale)
            height = int(image.height * scale)
            if self.background is not None:
                draw_3d_bg_cutout_button(
                    self.background,
                    x, y, width, height,
                    depth=depth,
                    pressed=(self.pressed_btn == key),
                )
            else:
                draw_texture(texture, x, y, width, height)
            self.set_button_coordinates(key, x, y, width, height)
            x += width + SlideshowConstants.BUTTON_MARGIN.value

        self.current_x = x

        labels = {
            'ALL_FROM_FOLDER': "Choose Folder",
            'PICK_FILES': "Choose Files",
            'CLEAR_ALL': "Clear Selections"
        }

        for key, text in labels.items():
            coords = self.button_coordinates[key]
            x = coords['x']
            y = coords['y']
            width = coords['w']
            height = coords['h']

            text_size = SlideshowConstants.SMALL_TEXT.value
            self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, text_size)

            text_width = calculate_text_width(
                text, text_size, self.text_renderer.font
            )

            press_offset = (depth - 1) if (self.background is not None and self.pressed_btn == key) else 0
            text_x = x + (width - text_width) // 2 + press_offset
            text_y = y + (height // 2) - (text_size // 2) + press_offset

            self.text_renderer.draw_text_over_image(
                text=text,
                x_px=text_x,
                y_px=text_y,
                screen_w=ViewConstants.WINDOW_WIDTH.value,
                screen_h=ViewConstants.WINDOW_HEIGHT.value,
                color=(255, 255, 255)
            )

 
        

    def draw_arrow_buttons(self):
        scale = SlideshowConstants.ARROW_IMAGE_SCALE.value
        x, y = self.preview_coordinates
        x -= 100
        w, h = self.preview_dimensions
        y = (y + h)//2
        arrow_image_x_offset = (w + 17) 
        for key, value in self.arrow_textures.items():
            texture = value['texture']
            image = value['image']
            width = int(image.width * scale)
            height = int(image.height * scale)
            draw_texture(texture, x, y, width, height)
            self.set_button_coordinates(key, x, y, width, height) 
            x += width + arrow_image_x_offset

        self.current_x = x

    def draw_contact_support(self):
        """Draw contact support button in lower left."""
        texture = self.support_textures[SupportTextures.CONTACT_SUPPORT.name]['texture']
        image = self.support_textures[SupportTextures.CONTACT_SUPPORT.name]['image']
        scale = SlideshowConstants.GENERAL_SCALE.value
        width = int(image.width * scale)
        height = int(image.height * scale)

        x = ViewConstants.CARD_X.value + 20
        y = ViewConstants.CARD_Y.value + ViewConstants.CARD_HEIGHT.value - height - 20

        draw_texture(texture, x, y, width, height)
        self.set_button_coordinates(SupportTextures.CONTACT_SUPPORT.name, x, y, width, height)

    def draw_eula_link(self):
        """Draw EULA link text in lower right."""
        text = "End User License Agreement"
        text_size = SlideshowConstants.SMALL_TEXT.value
        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, text_size)
        text_width = calculate_text_width(text, text_size, self.text_renderer.font)

        x = ViewConstants.CARD_X.value + ViewConstants.CARD_WIDTH.value - text_width - 20
        y = ViewConstants.CARD_Y.value + ViewConstants.CARD_HEIGHT.value - text_size - 20

        self.text_renderer.draw_text_over_image(
            text=text,
            x_px=x,
            y_px=y,
            screen_w=ViewConstants.WINDOW_WIDTH.value,
            screen_h=ViewConstants.WINDOW_HEIGHT.value,
            color=(100, 100, 200, 255)
        )

        self.eula_link_x = x
        self.eula_link_y = y
        self.eula_link_width = text_width
        self.eula_link_height = text_size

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
        display_time = 1.0 / self.current_fps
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
        x, y = self.preview_coordinates
        counter_x = x #+ self.x_offset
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
        x, y = self.preview_coordinates
        w, h = self.preview_dimensions
        return y + h + (text_size // 2)

    def draw_filename(self, text_size):
        # Draw filename below preview area (spaced by half text size)
        current_path = self.image_loader.get_current_image()
        if current_path:
            filename = current_path.name
            filename_y = self.image_info_y(text_size)
            x, y = self.preview_coordinates
            filename_x = x + self.counter_width + SlideshowConstants.COUNTER_FILENAME_SPACING.value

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

        self.transition_dropdown.x = self.current_x
        self.transition_dropdown.y = self.row1_y
        
        self.transition_dropdown.draw()
        self.set_button_coordinates(Dropdowns.TRANSITION_DROPDOWN.name, self.transition_dropdown.x, self.transition_dropdown.y, self.transition_dropdown.width, self.transition_dropdown.height)
        self.current_x += self.transition_dropdown.width + SlideshowConstants.BUTTON_MARGIN.value

    def draw_aspect_ratio_selector(self):
        """Draw aspect ratio selector dropdown."""
        self.aspect_ratio_dropdown.x = self.current_x
        self.aspect_ratio_dropdown.y = self.row1_y
        
        self.aspect_ratio_dropdown.draw()
        self.set_button_coordinates(Dropdowns.ASPECT_RATIO.name, self.aspect_ratio_dropdown.x, self.aspect_ratio_dropdown.y, self.aspect_ratio_dropdown.width, self.aspect_ratio_dropdown.height)
        self.current_x += self.aspect_ratio_dropdown.width + SlideshowConstants.BUTTON_MARGIN.value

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
        coords = self.button_coordinates.get(SupportTextures.CONTACT_SUPPORT.name)
        if coords and (coords['x'] <= x <= coords['x'] + coords['w'] and
                      coords['y'] <= y <= coords['y'] + coords['h']):
            self.open_support_email()
            return

        if hasattr(self, 'eula_link_x'):
            if (self.eula_link_x <= x <= self.eula_link_x + self.eula_link_width and
                self.eula_link_y <= y <= self.eula_link_y + self.eula_link_height):
                return "EULA"

        if self.is_previewing:
            for btn_key in (
                PreviewTextures.PLAY.name,
                PreviewTextures.PAUSE.name,
                PreviewTextures.REPLAY.name,
                PreviewTextures.RETURN.name,
                PreviewTextures.EXPORT.name,
            ):
                coords = self.button_coordinates.get(btn_key)
                if coords and (coords['x'] <= x <= coords['x'] + coords['w'] and
                              coords['y'] <= y <= coords['y'] + coords['h']):
                    self.pressed_btn = btn_key
                    return
            return

        if self.aspect_ratio_dropdown.handle_click(x, y):
            selected_value = self.aspect_ratio_dropdown.get_selected_value()
            for format_option in ExportFormat:
                if format_option.value == selected_value:
                    self.export_format = format_option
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

        arrow_click = self.check_arrow_click(x, y)
        if arrow_click == 'left':
            self.image_loader.previous_image()
            return
        elif arrow_click == 'right':
            self.image_loader.next_image()
            return

        coords = self.button_coordinates.get(SelectionTextures.ALL_FROM_FOLDER.name)
        if coords and (coords['x'] <= x <= coords['x'] + coords['w'] and
                      coords['y'] <= y <= coords['y'] + coords['h']):
            self.pressed_btn = SelectionTextures.ALL_FROM_FOLDER.name
            return

        coords = self.button_coordinates.get(SelectionTextures.PICK_FILES.name)
        if coords and (coords['x'] <= x <= coords['x'] + coords['w'] and
                      coords['y'] <= y <= coords['y'] + coords['h']):
            self.pressed_btn = SelectionTextures.PICK_FILES.name
            return

        coords = self.button_coordinates.get(SelectionTextures.CLEAR_ALL.name)
        if coords and (coords['x'] <= x <= coords['x'] + coords['w'] and
                      coords['y'] <= y <= coords['y'] + coords['h']):
            self.pressed_btn = SelectionTextures.CLEAR_ALL.name
            return

        coords = self.button_coordinates.get(OptionsTextures.MINUS.name)
        if coords and (coords['x'] <= x <= coords['x'] + coords['w'] and
                      coords['y'] <= y <= coords['y'] + coords['h']):
            self.adjust_fps(-0.5)
            return

        coords = self.button_coordinates.get(OptionsTextures.PLUS.name)
        if coords and (coords['x'] <= x <= coords['x'] + coords['w'] and
                      coords['y'] <= y <= coords['y'] + coords['h']):
            self.adjust_fps(0.5)
            return

        coords = self.button_coordinates.get(OptionsTextures.PREVIEW.name)
        if coords and (coords['x'] <= x <= coords['x'] + coords['w'] and
                      coords['y'] <= y <= coords['y'] + coords['h']):
            self.pressed_btn = OptionsTextures.PREVIEW.name
            return

    def handle_mouse_release(self, x: int, y: int):
        """Handle mouse release events so 3D buttons visibly depress before acting."""
        if self.pressed_btn is None:
            return

        key = self.pressed_btn
        self.pressed_btn = None

        coords = self.button_coordinates.get(key)
        if not coords or not (coords['x'] <= x <= coords['x'] + coords['w'] and
                              coords['y'] <= y <= coords['y'] + coords['h']):
            return

        if key == SelectionTextures.ALL_FROM_FOLDER.name:
            self.load_folder()
        elif key == SelectionTextures.PICK_FILES.name:
            self.load_files()
        elif key == SelectionTextures.CLEAR_ALL.name:
            self.clear_all_images()
        elif key == OptionsTextures.PREVIEW.name:
            self.generate_preview()
        elif key == PreviewTextures.PLAY.name:
            self.handle_play_click()
        elif key == PreviewTextures.PAUSE.name:
            self.handle_pause_click()
        elif key == PreviewTextures.REPLAY.name:
            self.handle_replay_click()
        elif key == PreviewTextures.RETURN.name:
            self.handle_return_click()
        elif key == PreviewTextures.EXPORT.name:
            self.export_video()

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

        coords = self.button_coordinates.get(ArrowTextures.LEFT_ARROW.name)
        if self.check_coords(coords, x, y):
            return "left"

        coords = self.button_coordinates.get(ArrowTextures.RIGHT_ARROW.name)
        if self.check_coords(coords, x, y):
            return "right"
        return None

    def check_coords(self, coords, x, y):
        if coords and (coords['x'] <= x <= coords['x'] + coords['w'] and coords['y'] <= y <= coords['y'] + coords['h']):
            return True 

    def generate_preview(self):
        """Generate preview video."""
        if self.image_loader.get_image_count() == 0:
            return

        if self.show_progress:
            return

        temp_dir = tempfile.gettempdir()
        self.preview_video_path = Path(temp_dir) / "art_slideshow_preview.mp4"

        self.show_progress = True
        self.save_progress_view.save_progress = 0
        self.save_progress_view.save_message = "Generating preview..."

        self.video_exporter.set_export_format(self.export_format)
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

    def load_folder(self):
        """Load images from folder."""
        root = tk.Tk()
        root.withdraw()

        folder_path = filedialog.askdirectory(title="Select Folder with Images")

        if folder_path:
            self.image_loader.load_from_folder(folder_path)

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

        if file_paths:
            file_list = list(file_paths)
            self.image_loader.load_from_files(file_list)

        root.destroy()

    def handle_file_drop(self, paths):
        """Handle dropped files/folders."""
        if not paths:
            return

        if len(paths) == 1:
            path = Path(paths[0])

            if path.is_dir():
                self.image_loader.load_from_folder(str(path))
            elif path.is_file():
                self.image_loader.load_from_files([str(path)])
        else:
            self.image_loader.load_from_files([str(p) for p in paths])

    def update_export_progress(self, message, progress):
        """Update export progress."""
        self.save_progress_view.update_progress(message, progress)

    def export_video(self):
        """Export video."""
        if self.image_loader.get_image_count() == 0:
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

            self.video_exporter.set_export_format(self.export_format)
            self.video_exporter.set_fps(self.current_fps)
            self.video_exporter.set_transition(self.transition_type, self.transition_duration)
            self.video_exporter.progress_callback = self.update_export_progress

            thread = threading.Thread(target=self._run_export_thread, args=(output_path,))
            thread.daemon = True
            thread.start()

    def _run_export_thread(self, output_path):#good
        """Thread function for video export."""
        success = self.video_exporter.export_video(self.image_loader.image_paths, output_path)

        time.sleep(1)

        self.show_progress = False

    def adjust_fps(self, delta: float):
        """Adjust FPS value cleanly and clamp to configured bounds."""
        new_fps = round(self.current_fps + delta, 1)
        new_fps = max(SlideshowConstants.MIN_FPS.value, min(SlideshowConstants.MAX_FPS.value, new_fps))
        self.current_fps = int(new_fps) if float(new_fps).is_integer() else new_fps

    def clear_all_images(self):#good
        """Clear all loaded images."""
        self.image_loader.clear_images()

    def open_support_email(self):
        """Open user's default email client with support email pre-filled."""
        subject = f"{ViewConstants.APP_NAME.value} - Support Request"
        body = f"""Hi,

I need help with {ViewConstants.APP_NAME.value}.

[Please describe your issue here]

Thank you!"""
        mailto_url = f"mailto:raydebra89@gmail.com?subject={urllib.parse.quote(subject)}&body={urllib.parse.quote(body)}"
        webbrowser.open(mailto_url) 
