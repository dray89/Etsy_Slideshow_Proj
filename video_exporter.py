import subprocess
from pathlib import Path
from typing import List, Optional, Tuple
from PIL import Image, ImageDraw, ImageFont, ImageChops
from slideshow_constants import SlideshowConstants, ExportFormat, TransitionType, TransitionConstants
from async_logger import AsyncLogger
import tempfile
import os

logger = AsyncLogger(app_name="Art Slideshow Studio")


class VideoExporter:
    """Handles video export functionality."""

    def __init__(self):
        """Initialize the video exporter."""
        self.export_format = ExportFormat.SQUARE_1_1
        self.fps = SlideshowConstants.DEFAULT_FPS.value
        self.overlay_text = ""
        self.watermark_path = None
        self.background_color = (255, 255, 255)
        self.transition_type = TransitionType.NONE
        self.transition_duration = TransitionConstants.DEFAULT_DURATION.value
        self.progress_callback = None

    def set_export_format(self, fmt: ExportFormat):
        """Set the export video format."""
        self.export_format = fmt

    def set_fps(self, fps: int):
        """Set frames per second for export."""
        self.fps = max(SlideshowConstants.MIN_FPS.value, min(SlideshowConstants.MAX_FPS.value, fps))

    def set_overlay_text(self, text: str):
        """Set overlay text."""
        self.overlay_text = text

    def set_watermark(self, path: Optional[str]):
        """Set watermark image path."""
        self.watermark_path = path

    def set_background_color(self, color: Tuple[int, int, int]):
        """Set background color for letterboxing."""
        self.background_color = color

    def set_transition(self, transition_type: TransitionType, duration: float = None):
        """Set transition type and duration."""
        self.transition_type = transition_type
        if duration is not None:
            self.transition_duration = max(TransitionConstants.MIN_DURATION.value,
                                         min(TransitionConstants.MAX_DURATION.value, duration))

    def get_ffmpeg_transition_name(self, transition_type: TransitionType, bg_color: Tuple[int, int, int]) -> str:
        """Map TransitionType to FFmpeg xfade transition name."""
        mapping = {
            TransitionType.NONE: None,
            TransitionType.FADE: 'fadeblack' if bg_color == (0, 0, 0) else 'fadewhite',
            TransitionType.CROSSFADE: 'fade',
            TransitionType.SLIDE_LEFT: 'slideleft',
            TransitionType.SLIDE_RIGHT: 'slideright',
            TransitionType.SLIDE_UP: 'slideup',
            TransitionType.SLIDE_DOWN: 'slidedown',
            TransitionType.PUSH_LEFT: 'slideleft',
            TransitionType.PUSH_RIGHT: 'slideright',
            TransitionType.PUSH_UP: 'slideup',
            TransitionType.PUSH_DOWN: 'slidedown',
            TransitionType.WIPE_LEFT: 'wipeleft',
            TransitionType.WIPE_RIGHT: 'wiperight',
            TransitionType.WIPE_UP: 'wipeup',
            TransitionType.WIPE_DOWN: 'wipedown',
            TransitionType.ZOOM_IN: 'fade',
            TransitionType.ZOOM_OUT: 'fade',
        }
        return mapping.get(transition_type)

    def export_video(self, image_paths: List[Path], output_path: str):
        """Export images to MP4 video using FFmpeg xfade transitions."""
        if not image_paths:
            logger.warning("No images to export")
            return False

        try:
            temp_dir = tempfile.mkdtemp()
            image_dir = Path(temp_dir) / "images"
            image_dir.mkdir(exist_ok=True)

            if self.export_format == ExportFormat.SQUARE_1_1:
                width = SlideshowConstants.EXPORT_1_1_WIDTH.value
                height = SlideshowConstants.EXPORT_1_1_HEIGHT.value
            else:
                width = SlideshowConstants.EXPORT_9_16_WIDTH.value
                height = SlideshowConstants.EXPORT_9_16_HEIGHT.value

            prepared_images = []
            total_images = len(image_paths)

            for idx, img_path in enumerate(image_paths):
                if self.progress_callback:
                    progress = (idx / total_images) * 50
                    self.progress_callback(f"Preparing image {idx + 1}/{total_images}", progress)

                frame = self.prepare_frame(img_path, width, height)
                prepared_path = image_dir / f"image_{idx:05d}.png"
                frame.save(prepared_path)
                prepared_images.append(prepared_path)

            if self.progress_callback:
                self.progress_callback("Encoding video with FFmpeg...", 50)

            success = self.run_ffmpeg_with_xfade(prepared_images, output_path, self.fps)

            self.cleanup_temp_dir(temp_dir)

            if self.progress_callback:
                self.progress_callback("Export complete!", 100)

            return success

        except Exception as e:
            logger.error(f"Error exporting video", exception=e)
            return False

    def prepare_frame(self, img_path: Path, target_width: int, target_height: int) -> Image.Image:
        """Prepare a single frame with resizing, letterboxing, text, and watermark."""
        img = Image.open(img_path).convert('RGBA')

        aspect_ratio = img.width / img.height
        target_ratio = target_width / target_height

        if aspect_ratio > target_ratio:
            new_width = target_width
            new_height = int(target_width / aspect_ratio)
        else:
            new_height = target_height
            new_width = int(target_height * aspect_ratio)

        img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)

        canvas = Image.new('RGBA', (target_width, target_height), self.background_color + (255,))

        x_offset = (target_width - new_width) // 2
        y_offset = (target_height - new_height) // 2
        canvas.paste(img, (x_offset, y_offset), img)

        if self.watermark_path and Path(self.watermark_path).exists():
            watermark = Image.open(self.watermark_path).convert('RGBA')
            wm_width = target_width // 6
            wm_ratio = wm_width / watermark.width
            wm_height = int(watermark.height * wm_ratio)
            watermark = watermark.resize((wm_width, wm_height), Image.Resampling.LANCZOS)

            wm_x = target_width - wm_width - 20
            wm_y = target_height - wm_height - 20
            canvas.paste(watermark, (wm_x, wm_y), watermark)

        if self.overlay_text:
            draw = ImageDraw.Draw(canvas)
            try:
                font = ImageFont.truetype("arial.ttf", 48)
            except Exception:
                font = ImageFont.load_default()

            text_bbox = draw.textbbox((0, 0), self.overlay_text, font=font)
            text_width = text_bbox[2] - text_bbox[0]
            text_height = text_bbox[3] - text_bbox[1]

            text_x = (target_width - text_width) // 2
            text_y = target_height - text_height - 40

            draw.text((text_x + 2, text_y + 2), self.overlay_text, font=font, fill=(0, 0, 0, 128))
            draw.text((text_x, text_y), self.overlay_text, font=font, fill=(255, 255, 255, 255))

        return canvas.convert('RGB')

    def run_ffmpeg_with_xfade(self, image_paths: List[Path], output_path: str, fps: int) -> bool:
        """Run FFmpeg with xfade filter for transitions."""
        try:
            display_time = max(1.0, 1.0 / fps)

            if self.transition_type == TransitionType.NONE or len(image_paths) == 1:
                return self.run_ffmpeg_without_transitions(image_paths, output_path, display_time)

            xfade_name = self.get_ffmpeg_transition_name(self.transition_type, self.background_color)
            if not xfade_name:
                return self.run_ffmpeg_without_transitions(image_paths, output_path, display_time)

            cmd = ['ffmpeg', '-y']

            for idx, img_path in enumerate(image_paths):
                if idx < len(image_paths) - 1:
                    duration = display_time + self.transition_duration
                else:
                    duration = display_time

                cmd.extend(['-loop', '1', '-t', str(duration), '-i', str(img_path)])

            filter_complex = self.build_xfade_filter(len(image_paths), xfade_name, display_time)

            cmd.extend([
                '-filter_complex', filter_complex,
                '-map', '[out]',
                '-c:v', 'libx264',
                '-pix_fmt', 'yuv420p',
                '-crf', '23',
                output_path
            ])

            result = subprocess.run(cmd, capture_output=True, text=True)

            if result.returncode == 0:
                logger.info(f"Video exported successfully to {output_path}")
                return True
            else:
                logger.error(f"FFmpeg error: {result.stderr}")
                return False

        except FileNotFoundError:
            logger.error("FFmpeg not found. Please install FFmpeg to export videos.")
            return False
        except Exception as e:
            logger.error(f"Error running FFmpeg", exception=e)
            return False

    def build_xfade_filter(self, num_images: int, xfade_name: str, display_time: float) -> str:
        """Build filter_complex string for xfade transitions."""
        filters = []
        current_label = None
        offset = display_time

        for i in range(num_images - 1):
            input_a = current_label if current_label else f'[{i}:v]'
            input_b = f'[{i+1}:v]'
            output_label = f'[v{i:02d}]' if i < num_images - 2 else '[out]'

            xfade_filter = f"{input_a}{input_b}xfade=transition={xfade_name}:duration={self.transition_duration}:offset={offset}{output_label}"
            filters.append(xfade_filter)

            current_label = output_label if i < num_images - 2 else None
            offset += display_time

        return ';'.join(filters)

    def run_ffmpeg_without_transitions(self, image_paths: List[Path], output_path: str, display_time: float) -> bool:
        """Run FFmpeg without transitions (concatenate images)."""
        try:
            cmd = ['ffmpeg', '-y']

            for img_path in image_paths:
                cmd.extend(['-loop', '1', '-t', str(display_time), '-i', str(img_path)])

            filter_parts = [f'[{i}:v]' for i in range(len(image_paths))]
            filter_complex = f"{''.join(filter_parts)}concat=n={len(image_paths)}:v=1:a=0[out]"

            cmd.extend([
                '-filter_complex', filter_complex,
                '-map', '[out]',
                '-c:v', 'libx264',
                '-pix_fmt', 'yuv420p',
                '-crf', '23',
                output_path
            ])

            result = subprocess.run(cmd, capture_output=True, text=True)

            if result.returncode == 0:
                logger.info(f"Video exported successfully to {output_path}")
                return True
            else:
                logger.error(f"FFmpeg error: {result.stderr}")
                return False

        except FileNotFoundError:
            logger.error("FFmpeg not found. Please install FFmpeg to export videos.")
            return False
        except Exception as e:
            logger.error(f"Error running FFmpeg", exception=e)
            return False

    def cleanup_temp_dir(self, temp_dir: str):
        """Clean up temporary directory."""
        try:
            import shutil
            shutil.rmtree(temp_dir)
        except Exception as e:
            logger.warning(f"Error cleaning up temp directory", exception=e)
