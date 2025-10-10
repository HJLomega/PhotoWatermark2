"""
File management functionality for PhotoWatermark.
"""
import os
import shutil
from typing import List, Optional, Set
from pathlib import Path
from tkinter import filedialog, messagebox
import threading
from PIL import Image

from models.image_info import ImageInfo
from core.image_processor import ImageProcessor


class FileManager:
    """Handles file operations for the application."""

    def __init__(self):
        """Initialize file manager."""
        self.supported_formats = ImageProcessor.SUPPORTED_INPUT_FORMATS
        self.cancel_flag = False
        self.processing_thread = None

    def select_single_file(self) -> Optional[str]:
        """
        Open file dialog to select single image file.

        Returns:
            Selected file path or None if cancelled
        """
        file_types = [
            ("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff *.tif"),
            ("JPEG files", "*.jpg *.jpeg"),
            ("PNG files", "*.png"),
            ("BMP files", "*.bmp"),
            ("TIFF files", "*.tiff *.tif"),
            ("All files", "*.*")
        ]

        return filedialog.askopenfilename(
            title="Select Image File",
            filetypes=file_types
        )

    def select_multiple_files(self) -> List[str]:
        """
        Open file dialog to select multiple image files.

        Returns:
            List of selected file paths
        """
        file_types = [
            ("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff *.tif"),
            ("JPEG files", "*.jpg *.jpeg"),
            ("PNG files", "*.png"),
            ("BMP files", "*.bmp"),
            ("TIFF files", "*.tiff *.tif"),
            ("All files", "*.*")
        ]

        return filedialog.askopenfilenames(
            title="Select Image Files",
            filetypes=file_types
        )

    def select_folder(self) -> Optional[str]:
        """
        Open folder dialog to select folder containing images.

        Returns:
            Selected folder path or None if cancelled
        """
        return filedialog.askdirectory(
            title="Select Folder with Images"
        )

    def select_output_folder(self) -> Optional[str]:
        """
        Open folder dialog to select output folder.

        Returns:
            Selected folder path or None if cancelled
        """
        return filedialog.askdirectory(
            title="Select Output Folder"
        )

    def scan_folder_for_images(self, folder_path: str, recursive: bool = False) -> List[str]:
        """
        Scan folder for supported image files.

        Args:
            folder_path: Path to folder
            recursive: Whether to scan subfolders

        Returns:
            List of image file paths
        """
        image_files = []
        folder_path = Path(folder_path)

        if recursive:
            pattern = "**/*"
        else:
            pattern = "*"

        for file_path in folder_path.glob(pattern):
            if file_path.is_file() and file_path.suffix.lower() in self.supported_formats:
                image_files.append(str(file_path))

        return sorted(image_files)

    def import_images(self, file_paths: List[str]) -> List[ImageInfo]:
        """
        Import images and create ImageInfo objects.

        Args:
            file_paths: List of file paths to import

        Returns:
            List of ImageInfo objects
        """
        image_infos = []

        for file_path in file_paths:
            try:
                if ImageProcessor.is_supported_format(file_path):
                    image_info = ImageInfo(file_path)
                    image_infos.append(image_info)
                else:
                    print(f"Unsupported format: {file_path}")
            except Exception as e:
                print(f"Error importing {file_path}: {e}")

        return image_infos

    def validate_output_folder(self, folder_path: str, check_write_permission: bool = True) -> bool:
        """
        Validate output folder.

        Args:
            folder_path: Path to validate
            check_write_permission: Whether to check write permission

        Returns:
            True if valid, False otherwise
        """
        if not folder_path:
            return False

        if not os.path.exists(folder_path):
            return False

        if not os.path.isdir(folder_path):
            return False

        if check_write_permission:
            try:
                test_file = os.path.join(folder_path, ".write_test")
                with open(test_file, 'w') as f:
                    f.write("test")
                os.remove(test_file)
                return True
            except:
                return False

        return True

    def ensure_output_folder_exists(self, folder_path: str) -> bool:
        """
        Ensure output folder exists, create if necessary.

        Args:
            folder_path: Folder path to ensure exists

        Returns:
            True if successful, False otherwise
        """
        try:
            os.makedirs(folder_path, exist_ok=True)
            return True
        except Exception as e:
            print(f"Error creating output folder: {e}")
            return False

    def get_unique_filename(self, folder_path: str, base_filename: str) -> str:
        """
        Generate unique filename to avoid overwriting.

        Args:
            folder_path: Target folder
            base_filename: Base filename

        Returns:
            Unique filename
        """
        if not os.path.exists(os.path.join(folder_path, base_filename)):
            return base_filename

        name, ext = os.path.splitext(base_filename)
        counter = 1

        while True:
            new_filename = f"{name}_{counter}{ext}"
            if not os.path.exists(os.path.join(folder_path, new_filename)):
                return new_filename
            counter += 1

    def clean_temp_files(self, temp_folder: str = None):
        """
        Clean temporary files.

        Args:
            temp_folder: Temporary folder to clean
        """
        if temp_folder and os.path.exists(temp_folder):
            try:
                shutil.rmtree(temp_folder)
            except Exception as e:
                print(f"Error cleaning temp files: {e}")

    def get_folder_size(self, folder_path: str) -> int:
        """
        Get total size of folder.

        Args:
            folder_path: Path to folder

        Returns:
            Total size in bytes
        """
        total_size = 0
        for dirpath, dirnames, filenames in os.walk(folder_path):
            for filename in filenames:
                file_path = os.path.join(dirpath, filename)
                try:
                    total_size += os.path.getsize(file_path)
                except:
                    pass
        return total_size

    def get_file_info(self, file_path: str) -> dict:
        """
        Get detailed file information.

        Args:
            file_path: Path to file

        Returns:
            Dictionary with file information
        """
        try:
            stat = os.stat(file_path)
            image_info = ImageProcessor.get_image_info(file_path)

            return {
                'path': file_path,
                'size': stat.st_size,
                'modified': stat.st_mtime,
                'created': stat.st_ctime,
                'image_format': image_info.get('format', 'Unknown'),
                'image_size': image_info.get('size', (0, 0)),
                'has_transparency': image_info.get('has_transparency', False)
            }
        except Exception as e:
            print(f"Error getting file info: {e}")
            return {}

    def batch_copy_files(self, source_files: List[str], dest_folder: str,
                        progress_callback=None) -> List[bool]:
        """
        Batch copy files with progress callback.

        Args:
            source_files: List of source file paths
            dest_folder: Destination folder
            progress_callback: Progress callback function

        Returns:
            List of success status for each file
        """
        results = []
        total = len(source_files)

        for i, source_file in enumerate(source_files):
            try:
                dest_file = os.path.join(dest_folder, os.path.basename(source_file))
                shutil.copy2(source_file, dest_file)
                results.append(True)
            except Exception as e:
                print(f"Error copying {source_file}: {e}")
                results.append(False)

            if progress_callback:
                progress = ((i + 1) / total) * 100
                progress_callback(progress)

        return results

    def cancel_operation(self):
        """Cancel current operation."""
        self.cancel_flag = True

    def reset_cancel_flag(self):
        """Reset cancel flag."""
        self.cancel_flag = False

    def is_cancelled(self) -> bool:
        """Check if operation was cancelled."""
        return self.cancel_flag