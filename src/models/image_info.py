"""
Image information model for PhotoWatermark application.
"""
import os
from pathlib import Path
from PIL import Image
from typing import Optional, Tuple


class ImageInfo:
    """Represents information about an image file."""

    def __init__(self, file_path: str):
        """
        Initialize ImageInfo with file path.

        Args:
            file_path: Path to the image file
        """
        self.file_path = file_path
        self.filename = os.path.basename(file_path)
        self.file_size = os.path.getsize(file_path)
        self.format = ""
        self.image_size = (0, 0)
        self.thumbnail = None
        self.preview = None
        self.watermarked = False
        self._load_image_info()

    def _load_image_info(self):
        """Load basic image information."""
        try:
            with Image.open(self.file_path) as img:
                self.format = img.format
                self.image_size = img.size
        except Exception as e:
            raise ValueError(f"Cannot load image {self.file_path}: {e}")

    def get_thumbnail(self, size: Tuple[int, int] = (100, 100)) -> Image.Image:
        """
        Generate thumbnail image.

        Args:
            size: Thumbnail size (width, height)

        Returns:
            PIL Image object for thumbnail
        """
        if self.thumbnail is None:
            try:
                with Image.open(self.file_path) as img:
                    img.thumbnail(size, Image.Resampling.LANCZOS)
                    self.thumbnail = img.copy()
            except Exception as e:
                print(f"Error generating thumbnail: {e}")
                return None
        return self.thumbnail

    def get_preview(self, size: Tuple[int, int] = (400, 300)) -> Image.Image:
        """
        Generate preview image.

        Args:
            size: Preview size (width, height)

        Returns:
            PIL Image object for preview
        """
        if self.preview is None:
            try:
                with Image.open(self.file_path) as img:
                    # Calculate aspect ratio
                    aspect_ratio = img.width / img.height
                    if aspect_ratio > size[0] / size[1]:
                        # Width is the limiting factor
                        new_width = size[0]
                        new_height = int(size[0] / aspect_ratio)
                    else:
                        # Height is the limiting factor
                        new_height = size[1]
                        new_width = int(size[1] * aspect_ratio)

                    self.preview = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
            except Exception as e:
                print(f"Error generating preview: {e}")
                return None
        return self.preview

    def get_file_size_mb(self) -> float:
        """Get file size in MB."""
        return self.file_size / (1024 * 1024)

    def get_dimensions_str(self) -> str:
        """Get dimensions as string."""
        return f"{self.image_size[0]} x {self.image_size[1]}"

    def __str__(self) -> str:
        """String representation."""
        return f"ImageInfo({self.filename}, {self.format}, {self.get_dimensions_str()})"

    def __repr__(self) -> str:
        """String representation."""
        return self.__str__()