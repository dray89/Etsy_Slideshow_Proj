import os
from pathlib import Path
from typing import List, Optional
from PIL import Image, ImageOps
import random
from slideshow_constants import SlideshowConstants
import gl_wrapper as gl
from async_logger import AsyncLogger

logger = AsyncLogger(app_name="Art Slideshow Studio")


class ImageLoader:
    """Manages loading and caching of images for slideshow."""

    def __init__(self):
        """Initialize the image loader."""
        self.image_paths: List[Path] = []
        self.current_index = 0
        self.shuffle_enabled = False
        self.loop_enabled = True
        self.loaded_textures = {}

    def load_from_folder(self, folder_path: str):
        """Load all images from a folder (adds to existing images)."""
        folder = Path(folder_path)
        if not folder.exists() or not folder.is_dir():
            return

        existing_paths = set(str(p) for p in self.image_paths)
        added_count = 0

        for file in folder.iterdir():
            if file.suffix.lower() in SlideshowConstants.IMAGE_EXTENSIONS.value:
                if str(file) not in existing_paths:
                    self.image_paths.append(file)
                    existing_paths.add(str(file))
                    added_count += 1

        logger.info(f"Added {added_count} new images from folder (total: {len(self.image_paths)})")

        if self.shuffle_enabled:
            random.shuffle(self.image_paths)

    def load_from_files(self, file_paths: List[str]):
        """Load specific image files (adds to existing images)."""
        logger.info(f"Attempting to add {len(file_paths)} files")

        existing_paths = set(str(p) for p in self.image_paths)
        added_count = 0

        for file_path in file_paths:
            path = Path(file_path)
            logger.info(f"Checking file: {path}, exists: {path.exists()}, suffix: {path.suffix.lower()}")

            if path.exists() and path.suffix.lower() in SlideshowConstants.IMAGE_EXTENSIONS.value:
                if str(path) not in existing_paths:
                    self.image_paths.append(path)
                    existing_paths.add(str(path))
                    added_count += 1
                    logger.info(f"Added image: {path}")
                else:
                    logger.info(f"Skipped duplicate: {path}")
            else:
                logger.warning(f"Skipped file: {path} (exists: {path.exists()}, valid extension: {path.suffix.lower() in SlideshowConstants.IMAGE_EXTENSIONS.value})")

        logger.info(f"Added {added_count} new images (total: {len(self.image_paths)})")

        if self.shuffle_enabled:
            random.shuffle(self.image_paths)

    def clear_images(self):
        """Clear all loaded images and textures."""
        for texture_id in self.loaded_textures.values():
            gl.delete_texture(texture_id)

        self.loaded_textures.clear()
        self.image_paths.clear()
        self.current_index = 0

    def get_current_image(self) -> Optional[Path]:
        """Get the current image path."""
        if not self.image_paths:
            return None

        return self.image_paths[self.current_index]

    def next_image(self):
        """Move to the next image."""
        if not self.image_paths:
            return

        self.current_index += 1

        if self.current_index >= len(self.image_paths):
            if self.loop_enabled:
                self.current_index = 0
            else:
                self.current_index = len(self.image_paths) - 1

    def previous_image(self):
        """Move to the previous image."""
        if not self.image_paths:
            return

        self.current_index -= 1

        if self.current_index < 0:
            if self.loop_enabled:
                self.current_index = len(self.image_paths) - 1
            else:
                self.current_index = 0

    def get_texture_for_current_image(self) -> Optional[int]:
        """Get OpenGL texture ID for current image."""
        current_path = self.get_current_image()
        if not current_path:
            return None

        if str(current_path) in self.loaded_textures:
            return self.loaded_textures[str(current_path)]

        try:
            img = Image.open(current_path)
            img = ImageOps.exif_transpose(img)
            img = img.convert('RGBA')

            texture_id = gl.gen_texture()
            self.loaded_textures[str(current_path)] = texture_id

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
                img.tobytes()
            )
            gl.tex_parameter_i(gl.GLConstants.TEXTURE_2D, gl.GLConstants.TEXTURE_MIN_FILTER, gl.GLConstants.LINEAR)
            gl.tex_parameter_i(gl.GLConstants.TEXTURE_2D, gl.GLConstants.TEXTURE_MAG_FILTER, gl.GLConstants.LINEAR)

            return texture_id

        except Exception as e:
            logger.error(f"Error loading image {current_path}", exception=e)
            return None

    def toggle_shuffle(self):
        """Toggle shuffle mode."""
        self.shuffle_enabled = not self.shuffle_enabled

        if self.shuffle_enabled and self.image_paths:
            random.shuffle(self.image_paths)
            self.current_index = 0

    def toggle_loop(self):
        """Toggle loop mode."""
        self.loop_enabled = not self.loop_enabled

    def get_image_count(self) -> int:
        """Get total number of loaded images."""
        return len(self.image_paths)
