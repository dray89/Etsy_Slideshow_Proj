import subprocess
from pathlib import Path
from typing import List, Optional, Tuple
from PIL import Image, ImageDraw, ImageFont
from slideshow_constants import SlideshowConstants, ExportFormat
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

    def export_video(self, image_paths: List[Path], output_path: str):
        """Export images to MP4 video."""
        if not image_paths:
            logger.warning("No images to export")
            return False

        try:
            temp_dir = tempfile.mkdtemp()
            frame_dir = Path(temp_dir) / "frames"
            frame_dir.mkdir(exist_ok=True)

            if self.export_format == ExportFormat.SQUARE_1_1:
                width = SlideshowConstants.EXPORT_1_1_WIDTH.value
                height = SlideshowConstants.EXPORT_1_1_HEIGHT.value
            else:
                width = SlideshowConstants.EXPORT_9_16_WIDTH.value
                height = SlideshowConstants.EXPORT_9_16_HEIGHT.value

            for idx, img_path in enumerate(image_paths):
                frame = self.prepare_frame(img_path, width, height)
                frame_path = frame_dir / f"frame_{idx:05d}.png"
                frame.save(frame_path)

            success = self.run_ffmpeg(frame_dir, output_path, self.fps)

            self.cleanup_temp_dir(temp_dir)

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

    def run_ffmpeg(self, frame_dir: Path, output_path: str, fps: int) -> bool:
        """Run FFmpeg to create video from frames."""
        try:
            cmd = [
                'ffmpeg',
                '-y',
                '-framerate', str(fps),
                '-i', str(frame_dir / 'frame_%05d.png'),
                '-c:v', 'libx264',
                '-pix_fmt', 'yuv420p',
                '-crf', '23',
                output_path
            ]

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
