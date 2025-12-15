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

            frame_counter = 0
            total_images = len(image_paths)

            for idx, img_path in enumerate(image_paths):
                if self.progress_callback:
                    progress = (idx / total_images) * 100
                    self.progress_callback(f"Processing image {idx + 1}/{total_images}", progress)

                frame = self.prepare_frame(img_path, width, height)
                frame_path = frame_dir / f"frame_{frame_counter:05d}.png"
                frame.save(frame_path)
                frame_counter += 1

                if self.transition_type != TransitionType.NONE and idx < len(image_paths) - 1:
                    transition_frames = self.generate_transition_frames(
                        img_path,
                        image_paths[idx + 1],
                        width,
                        height
                    )

                    for trans_frame in transition_frames:
                        frame_path = frame_dir / f"frame_{frame_counter:05d}.png"
                        trans_frame.save(frame_path)
                        frame_counter += 1

            if self.progress_callback:
                self.progress_callback("Encoding video with FFmpeg...", 100)

            success = self.run_ffmpeg(frame_dir, output_path, self.fps)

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

    def generate_transition_frames(self, from_path: Path, to_path: Path, width: int, height: int) -> List[Image.Image]:
        """Generate transition frames between two images."""
        num_frames = int(self.fps * self.transition_duration)
        frames = []

        from_frame = self.prepare_frame(from_path, width, height)
        to_frame = self.prepare_frame(to_path, width, height)

        for i in range(num_frames):
            progress = (i + 1) / num_frames

            if self.transition_type == TransitionType.FADE:
                frame = self.blend_fade(from_frame, to_frame, progress)
            elif self.transition_type == TransitionType.CROSSFADE:
                frame = self.blend_crossfade(from_frame, to_frame, progress)
            elif self.transition_type == TransitionType.SLIDE_LEFT:
                frame = self.blend_slide(from_frame, to_frame, progress, width, -1, 0)
            elif self.transition_type == TransitionType.SLIDE_RIGHT:
                frame = self.blend_slide(from_frame, to_frame, progress, width, 1, 0)
            elif self.transition_type == TransitionType.SLIDE_UP:
                frame = self.blend_slide(from_frame, to_frame, progress, height, 0, -1)
            elif self.transition_type == TransitionType.SLIDE_DOWN:
                frame = self.blend_slide(from_frame, to_frame, progress, height, 0, 1)
            elif self.transition_type == TransitionType.PUSH_LEFT:
                frame = self.blend_push(from_frame, to_frame, progress, width, -1, 0)
            elif self.transition_type == TransitionType.PUSH_RIGHT:
                frame = self.blend_push(from_frame, to_frame, progress, width, 1, 0)
            elif self.transition_type == TransitionType.PUSH_UP:
                frame = self.blend_push(from_frame, to_frame, progress, height, 0, -1)
            elif self.transition_type == TransitionType.PUSH_DOWN:
                frame = self.blend_push(from_frame, to_frame, progress, height, 0, 1)
            elif self.transition_type == TransitionType.WIPE_LEFT:
                frame = self.blend_wipe(from_frame, to_frame, progress, -1, 0)
            elif self.transition_type == TransitionType.WIPE_RIGHT:
                frame = self.blend_wipe(from_frame, to_frame, progress, 1, 0)
            elif self.transition_type == TransitionType.WIPE_UP:
                frame = self.blend_wipe(from_frame, to_frame, progress, 0, -1)
            elif self.transition_type == TransitionType.WIPE_DOWN:
                frame = self.blend_wipe(from_frame, to_frame, progress, 0, 1)
            elif self.transition_type == TransitionType.ZOOM_IN:
                frame = self.blend_zoom_in(from_frame, to_frame, progress)
            elif self.transition_type == TransitionType.ZOOM_OUT:
                frame = self.blend_zoom_out(from_frame, to_frame, progress)
            else:
                frame = to_frame

            frames.append(frame)

        return frames

    def blend_fade(self, from_img: Image.Image, to_img: Image.Image, progress: float) -> Image.Image:
        """Create fade transition frame."""
        if progress < 0.5:
            alpha = int(255 * (1.0 - progress * 2))
            result = from_img.copy()
            black = Image.new('RGB', result.size, self.background_color)
            result = Image.blend(black, result, alpha / 255.0)
        else:
            alpha = int(255 * ((progress - 0.5) * 2))
            result = to_img.copy()
            black = Image.new('RGB', result.size, self.background_color)
            result = Image.blend(black, result, alpha / 255.0)

        return result

    def blend_crossfade(self, from_img: Image.Image, to_img: Image.Image, progress: float) -> Image.Image:
        """Create crossfade transition frame."""
        return Image.blend(from_img, to_img, progress)

    def blend_slide(self, from_img: Image.Image, to_img: Image.Image, progress: float, dimension: int, dir_x: int, dir_y: int) -> Image.Image:
        """Create slide transition frame."""
        offset = int(dimension * progress)

        canvas = Image.new('RGB', from_img.size, self.background_color)

        if dir_x != 0:
            from_x = offset * dir_x
            to_x = -dimension + (offset * dir_x)
            canvas.paste(from_img, (from_x, 0))
            canvas.paste(to_img, (to_x, 0))
        else:
            from_y = offset * dir_y
            to_y = -dimension + (offset * dir_y)
            canvas.paste(from_img, (0, from_y))
            canvas.paste(to_img, (0, to_y))

        return canvas

    def blend_push(self, from_img: Image.Image, to_img: Image.Image, progress: float, dimension: int, dir_x: int, dir_y: int) -> Image.Image:
        """Create push transition frame."""
        offset = int(dimension * progress)

        canvas = Image.new('RGB', from_img.size, self.background_color)

        if dir_x != 0:
            from_x = offset * dir_x
            to_x = offset * dir_x - dimension * dir_x
            canvas.paste(from_img, (from_x, 0))
            canvas.paste(to_img, (to_x, 0))
        else:
            from_y = offset * dir_y
            to_y = offset * dir_y - dimension * dir_y
            canvas.paste(from_img, (0, from_y))
            canvas.paste(to_img, (0, to_y))

        return canvas

    def blend_wipe(self, from_img: Image.Image, to_img: Image.Image, progress: float, dir_x: int, dir_y: int) -> Image.Image:
        """Create wipe transition frame."""
        canvas = from_img.copy()
        width, height = from_img.size

        if dir_x != 0:
            wipe_width = int(width * progress)
            if dir_x > 0:
                box = (0, 0, wipe_width, height)
            else:
                box = (width - wipe_width, 0, width, height)
            region = to_img.crop(box)
            canvas.paste(region, box)
        else:
            wipe_height = int(height * progress)
            if dir_y > 0:
                box = (0, 0, width, wipe_height)
            else:
                box = (0, height - wipe_height, width, height)
            region = to_img.crop(box)
            canvas.paste(region, box)

        return canvas

    def blend_zoom_in(self, from_img: Image.Image, to_img: Image.Image, progress: float) -> Image.Image:
        """Create zoom in transition frame."""
        canvas = from_img.copy()
        width, height = to_img.size

        new_w = int(width * progress)
        new_h = int(height * progress)

        if new_w > 0 and new_h > 0:
            zoomed = to_img.resize((new_w, new_h), Image.Resampling.LANCZOS)

            x = (width - new_w) // 2
            y = (height - new_h) // 2

            alpha_mask = Image.new('L', (new_w, new_h), int(255 * progress))
            canvas.paste(zoomed, (x, y), alpha_mask)

        return canvas

    def blend_zoom_out(self, from_img: Image.Image, to_img: Image.Image, progress: float) -> Image.Image:
        """Create zoom out transition frame."""
        canvas = to_img.copy()
        width, height = from_img.size

        scale = 1.0 + progress
        new_w = int(width * scale)
        new_h = int(height * scale)

        zoomed = from_img.resize((new_w, new_h), Image.Resampling.LANCZOS)

        x = (width - new_w) // 2
        y = (height - new_h) // 2

        alpha = 1.0 - progress
        alpha_mask = Image.new('L', (new_w, new_h), int(255 * alpha))

        temp_canvas = Image.new('RGB', (width, height), self.background_color)
        temp_canvas.paste(canvas, (0, 0))

        crop_x = max(0, -x)
        crop_y = max(0, -y)
        crop_w = min(new_w, width + crop_x)
        crop_h = min(new_h, height + crop_y)

        if crop_w > crop_x and crop_h > crop_y:
            zoomed_crop = zoomed.crop((crop_x, crop_y, crop_w, crop_h))
            mask_crop = alpha_mask.crop((crop_x, crop_y, crop_w, crop_h))

            paste_x = max(0, x)
            paste_y = max(0, y)

            temp_canvas.paste(zoomed_crop, (paste_x, paste_y), mask_crop)

        return temp_canvas

    def cleanup_temp_dir(self, temp_dir: str):
        """Clean up temporary directory."""
        try:
            import shutil
            shutil.rmtree(temp_dir)
        except Exception as e:
            logger.warning(f"Error cleaning up temp directory", exception=e)
