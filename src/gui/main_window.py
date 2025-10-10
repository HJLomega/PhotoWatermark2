"""
Main window controller for PhotoWatermark.
"""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import customtkinter as ctk
from PIL import Image, ImageTk
import threading
import os

from models.application_state import ApplicationState
from core.config_manager import ConfigManager
from core.file_manager import FileManager
from core.image_processor import ImageProcessor
from core.watermark_engine import WatermarkEngine

from gui.preview_panel import PreviewPanel
from gui.file_list import FileList
from gui.watermark_config import WatermarkConfigPanel
from gui.export_dialog import ExportDialog


class MainWindow:
    """Main application window controller."""

    def __init__(self, root: ctk.CTk, app_state: ApplicationState, config_manager: ConfigManager):
        """
        Initialize main window.

        Args:
            root: Root window
            app_state: Application state
            config_manager: Configuration manager
        """
        self.root = root
        self.app_state = app_state
        self.config_manager = config_manager

        # Initialize managers
        self.file_manager = FileManager()
        self.image_processor = ImageProcessor()
        self.watermark_engine = WatermarkEngine()

        # Create main layout
        self.create_layout()

        # Create panels
        self.create_panels()

        # Bind events
        self.bind_events()

        # Update initial state
        self.update_ui_state()

    def create_layout(self):
        """Create main window layout."""
        # Configure grid weights
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=3)
        self.root.grid_columnconfigure(1, weight=7)

        # Create main frames
        self.left_frame = ctk.CTkFrame(self.root)
        self.left_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

        self.right_frame = ctk.CTkFrame(self.root)
        self.right_frame.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)

        # Configure left frame
        self.left_frame.grid_rowconfigure(1, weight=1)
        self.left_frame.grid_columnconfigure(0, weight=1)

        # Configure right frame
        self.right_frame.grid_rowconfigure(0, weight=1)
        self.right_frame.grid_columnconfigure(0, weight=1)

    def create_panels(self):
        """Create all panels."""
        # File list frame
        self.file_list_frame = ctk.CTkFrame(self.left_frame)
        self.file_list_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

        # File list buttons
        file_buttons_frame = ctk.CTkFrame(self.left_frame)
        file_buttons_frame.grid(row=0, column=0, sticky="ew", padx=5, pady=5)

        self.btn_import_single = ctk.CTkButton(
            file_buttons_frame,
            text="导入单张",
            command=self.import_single_file,
            width=80
        )
        self.btn_import_single.pack(side="left", padx=2)

        self.btn_import_multiple = ctk.CTkButton(
            file_buttons_frame,
            text="导入多张",
            command=self.import_multiple_files,
            width=80
        )
        self.btn_import_multiple.pack(side="left", padx=2)

        self.btn_import_folder = ctk.CTkButton(
            file_buttons_frame,
            text="导入文件夹",
            command=self.import_folder,
            width=80
        )
        self.btn_import_folder.pack(side="left", padx=2)

        self.btn_clear_list = ctk.CTkButton(
            file_buttons_frame,
            text="清空列表",
            command=self.clear_file_list,
            width=80
        )
        self.btn_clear_list.pack(side="left", padx=2)

        # Create file list
        self.file_list = FileList(self.file_list_frame, self.app_state, self)

        # Preview panel
        self.preview_panel = PreviewPanel(self.right_frame, self.app_state, self)

        # Watermark config panel (bottom frame)
        self.bottom_frame = ctk.CTkFrame(self.root)
        self.bottom_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=5, pady=5)

        self.watermark_config = WatermarkConfigPanel(
            self.bottom_frame,
            self.app_state,
            self
        )

        # Export buttons frame
        export_buttons_frame = ctk.CTkFrame(self.right_frame)
        export_buttons_frame.grid(row=1, column=0, sticky="ew", padx=5, pady=5)

        self.btn_export_single = ctk.CTkButton(
            export_buttons_frame,
            text="单个导出",
            command=self.export_single,
            width=100
        )
        self.btn_export_single.pack(side="left", padx=2)

        self.btn_export_batch = ctk.CTkButton(
            export_buttons_frame,
            text="批量导出",
            command=self.export_batch,
            width=100
        )
        self.btn_export_batch.pack(side="left", padx=2)

        # Status bar
        self.status_frame = ctk.CTkFrame(self.root)
        self.status_frame.grid(row=2, column=0, columnspan=2, sticky="ew", padx=5, pady=2)

        self.status_label = ctk.CTkLabel(
            self.status_frame,
            text="就绪",
            anchor="w"
        )
        self.status_label.pack(side="left", padx=5)

        self.progress_bar = ctk.CTkProgressBar(self.status_frame)
        self.progress_bar.pack(side="right", padx=5, expand=True, fill="x")
        self.progress_bar.set(0)

    def bind_events(self):
        """Bind UI events."""
        # File list selection change
        self.file_list.bind("<<ListboxSelect>>", self.on_file_selection_change)

        # Keyboard shortcuts
        self.root.bind("<Control-o>", lambda e: self.import_single_file())
        self.root.bind("<Control-s>", lambda e: self.export_single())
        self.root.bind("<Delete>", lambda e: self.remove_selected_file())

    def import_single_file(self):
        """Import single image file."""
        file_path = self.file_manager.select_single_file()
        if file_path:
            self.import_files([file_path])

    def import_multiple_files(self):
        """Import multiple image files."""
        file_paths = self.file_manager.select_multiple_files()
        if file_paths:
            self.import_files(list(file_paths))

    def import_folder(self):
        """Import images from folder."""
        folder_path = self.file_manager.select_folder()
        if folder_path:
            image_files = self.file_manager.scan_folder_for_images(folder_path)
            if image_files:
                self.import_files(image_files)
            else:
                messagebox.showinfo("提示", "所选文件夹中没有找到支持的图片文件")

    def import_files(self, file_paths):
        """Import list of files."""
        try:
            image_infos = self.file_manager.import_images(file_paths)
            if image_infos:
                for image_info in image_infos:
                    self.app_state.add_image(image_info)

                self.update_ui_state()
                self.update_status(f"成功导入 {len(image_infos)} 张图片")

                # Select first image if none selected
                if self.app_state.current_image_index == -1 and image_infos:
                    self.app_state.set_current_image(0)
                    self.file_list.select_item(0)
                    self.update_preview()
            else:
                messagebox.showwarning("警告", "没有找到支持的图片文件")

        except Exception as e:
            messagebox.showerror("错误", f"导入图片时出错：{e}")

    def clear_file_list(self):
        """Clear file list."""
        if messagebox.askyesno("确认", "确定要清空图片列表吗？"):
            self.app_state.clear_images()
            self.update_ui_state()
            self.update_status("已清空图片列表")

    def remove_selected_file(self):
        """Remove selected file from list."""
        selected_index = self.file_list.get_selected_index()
        if selected_index >= 0:
            self.app_state.remove_image(selected_index)
            self.update_ui_state()
            self.update_status("已删除图片")

    def on_file_selection_change(self, event):
        """Handle file selection change."""
        selected_index = self.file_list.get_selected_index()
        if selected_index >= 0:
            self.app_state.set_current_image(selected_index)
            self.update_preview()

    def update_preview(self):
        """Update preview panel."""
        self.preview_panel.update_preview()

    def update_ui_state(self):
        """Update UI based on application state."""
        # Update file list
        self.file_list.update_list()

        # Update button states
        has_images = self.app_state.get_image_count() > 0
        self.btn_clear_list.configure(state="normal" if has_images else "disabled")
        self.btn_export_single.configure(state="normal" if has_images else "disabled")
        self.btn_export_batch.configure(state="normal" if has_images else "disabled")

        # Update watermark config panel
        self.watermark_config.update_ui()

    def update_status(self, message: str):
        """Update status bar message."""
        self.status_label.configure(text=message)

    def export_single(self):
        """Export single image."""
        current_image = self.app_state.get_current_image()
        if not current_image:
            messagebox.showwarning("警告", "请先选择要导出的图片")
            return

        # Show export dialog
        dialog = ExportDialog(self.root, self.app_state.export_config)
        if dialog.result:
            self.app_state.export_config = dialog.result

            # Get output path
            output_path = self.app_state.export_config.get_output_path(current_image.file_path)

            try:
                # Load and process image
                image = self.image_processor.load_image(current_image.file_path)
                if image:
                    watermarked = self.image_processor.apply_watermark(image, self.app_state.watermark_config)
                    success = self.image_processor.save_image(watermarked, output_path, self.app_state.export_config)

                    if success:
                        messagebox.showinfo("成功", f"图片已导出到：\n{output_path}")
                        self.update_status(f"成功导出图片到 {output_path}")
                    else:
                        messagebox.showerror("错误", "导出图片失败")
                else:
                    messagebox.showerror("错误", "无法加载图片")

            except Exception as e:
                messagebox.showerror("错误", f"导出图片时出错：{e}")

    def export_batch(self):
        """Export all images."""
        if self.app_state.get_image_count() == 0:
            messagebox.showwarning("警告", "没有图片可以导出")
            return

        # Show export dialog
        dialog = ExportDialog(self.root, self.app_state.export_config)
        if dialog.result:
            self.app_state.export_config = dialog.result

            # Start batch processing
            self.start_batch_export()

    def start_batch_export(self):
        """Start batch export process."""
        self.app_state.start_processing()
        self.update_status("正在批量导出...")

        # Start processing in background thread
        processing_thread = threading.Thread(target=self.batch_export_worker)
        processing_thread.daemon = True
        processing_thread.start()

    def batch_export_worker(self):
        """Worker thread for batch export."""
        try:
            image_list = self.app_state.image_list

            def progress_callback(progress):
                # Update progress bar in main thread
                self.root.after(0, lambda: self.progress_bar.set(progress / 100))

            results = self.image_processor.batch_process_images(
                image_list,
                self.app_state.watermark_config,
                self.app_state.export_config,
                progress_callback
            )

            # Update UI in main thread
            self.root.after(0, lambda: self.batch_export_complete(results))

        except Exception as e:
            self.root.after(0, lambda: self.batch_export_error(str(e)))

    def batch_export_complete(self, results):
        """Handle batch export completion."""
        self.app_state.finish_processing()
        self.progress_bar.set(0)

        success_count = sum(1 for r in results if r)
        total_count = len(results)

        if success_count == total_count:
            messagebox.showinfo("成功", f"成功导出 {success_count}/{total_count} 张图片")
        else:
            messagebox.showwarning(
                "完成",
                f"批量导出完成。\n成功：{success_count}/{total_count} 张图片\n"
                f"失败：{total_count - success_count} 张图片"
            )

        self.update_status(f"批量导出完成：{success_count}/{total_count} 张图片")

    def batch_export_error(self, error_message):
        """Handle batch export error."""
        self.app_state.cancel_processing()
        self.progress_bar.set(0)
        messagebox.showerror("错误", f"批量导出失败：{error_message}")
        self.update_status("批量导出失败")

    def on_watermark_config_changed(self):
        """Handle watermark configuration change."""
        self.app_state.clear_preview_cache()
        self.update_preview()

    def on_template_selected(self, template_name):
        """Handle template selection."""
        template_data = self.config_manager.load_template(template_name)
        if template_data:
            try:
                self.app_state.watermark_config = self.app_state.watermark_config.from_dict(
                    template_data['watermark_config']
                )
                if template_data.get('export_config'):
                    self.app_state.export_config = self.app_state.export_config.from_dict(
                        template_data['export_config']
                    )
                self.watermark_config.update_ui()
                self.update_preview()
                self.update_status(f"已加载模板：{template_name}")
            except Exception as e:
                messagebox.showerror("错误", f"加载模板失败：{e}")

    def on_template_saved(self, template_name):
        """Handle template save."""
        try:
            self.config_manager.save_template(
                template_name,
                self.app_state.watermark_config,
                self.app_state.export_config
            )
            self.update_status(f"已保存模板：{template_name}")
        except Exception as e:
            messagebox.showerror("错误", f"保存模板失败：{e}")