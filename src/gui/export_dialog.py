"""
Export dialog for PhotoWatermark.
"""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import customtkinter as ctk
import os

from models.export_config import ExportConfig


class ExportDialog:
    """Export configuration dialog."""

    def __init__(self, parent: ctk.CTk, export_config: ExportConfig):
        """
        Initialize export dialog.

        Args:
            parent: Parent window
            export_config: Export configuration
        """
        self.parent = parent
        self.export_config = export_config
        self.result = None

        # Create variables for radio buttons
        self.naming_var = tk.StringVar(value="original")
        self.format_var = tk.StringVar(value="JPEG")
        self.resize_var = tk.StringVar(value="none")

        # Create dialog window
        self.dialog = ctk.CTkToplevel(parent)
        self.dialog.title("导出设置")
        self.dialog.geometry("600x500")
        self.dialog.transient(parent)
        self.dialog.grab_set()

        # Set minimum size to prevent dialog from being too small
        self.dialog.minsize(500, 400)

        # Center dialog
        self.center_dialog()

        # Create widgets
        self.create_widgets()

        # Load current configuration
        self.load_config()

        # Wait for dialog to close
        self.dialog.wait_window()

    def center_dialog(self):
        """Center dialog on parent window."""
        self.dialog.update_idletasks()
        parent_x = self.parent.winfo_x()
        parent_y = self.parent.winfo_y()
        parent_width = self.parent.winfo_width()
        parent_height = self.parent.winfo_height()

        dialog_width = self.dialog.winfo_width()
        dialog_height = self.dialog.winfo_height()

        x = parent_x + (parent_width - dialog_width) // 2
        y = parent_y + (parent_height - dialog_height) // 2

        self.dialog.geometry(f"+{x}+{y}")

    def create_widgets(self):
        """Create dialog widgets."""
        # Create scrollable frame
        self.canvas = tk.Canvas(self.dialog)
        scrollbar = ctk.CTkScrollbar(self.dialog, command=self.canvas.yview)
        self.scrollable_frame = ctk.CTkFrame(self.canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        # Pack canvas and scrollbar
        self.canvas.pack(side="left", fill="both", expand=True, padx=(20, 0), pady=20)
        scrollbar.pack(side="right", fill="y", padx=(0, 20), pady=20)

        # Main frame
        main_frame = ctk.CTkFrame(self.scrollable_frame)
        main_frame.pack(fill="both", expand=True, padx=0, pady=0)

        # Output folder
        folder_frame = ctk.CTkFrame(main_frame)
        folder_frame.pack(fill="x", pady=10)

        ctk.CTkLabel(folder_frame, text="输出文件夹:").pack(anchor="w", padx=5, pady=2)

        folder_controls_frame = ctk.CTkFrame(folder_frame)
        folder_controls_frame.pack(fill="x", padx=5, pady=2)

        self.output_folder_entry = ctk.CTkEntry(
            folder_controls_frame,
            placeholder_text="选择输出文件夹...",
            width=300
        )
        self.output_folder_entry.pack(side="left", padx=2, fill="x", expand=True)

        self.browse_folder_btn = ctk.CTkButton(
            folder_controls_frame,
            text="浏览",
            width=60,
            command=self.browse_output_folder
        )
        self.browse_folder_btn.pack(side="left", padx=2)

        # Naming rules
        naming_frame = ctk.CTkFrame(main_frame)
        naming_frame.pack(fill="x", pady=10)

        ctk.CTkLabel(naming_frame, text="命名规则:").pack(anchor="w", padx=5, pady=2)

        self.naming_original = ctk.CTkRadioButton(
            naming_frame,
            text="保留原文件名",
            variable=self.naming_var,
            value="original"
        )
        self.naming_original.pack(anchor="w", padx=20, pady=2)

        self.naming_prefix = ctk.CTkRadioButton(
            naming_frame,
            text="添加前缀:",
            variable=self.naming_var,
            value="prefix"
        )
        self.naming_prefix.pack(anchor="w", padx=20, pady=2)

        self.prefix_entry = ctk.CTkEntry(
            naming_frame,
            placeholder_text="前缀",
            width=100
        )
        self.prefix_entry.pack(anchor="w", padx=120, pady=2)

        self.naming_suffix = ctk.CTkRadioButton(
            naming_frame,
            text="添加后缀:",
            variable=self.naming_var,
            value="suffix"
        )
        self.naming_suffix.pack(anchor="w", padx=20, pady=2)

        self.suffix_entry = ctk.CTkEntry(
            naming_frame,
            placeholder_text="后缀",
            width=100
        )
        self.suffix_entry.pack(anchor="w", padx=120, pady=2)

        # Output format
        format_frame = ctk.CTkFrame(main_frame)
        format_frame.pack(fill="x", pady=10)

        ctk.CTkLabel(format_frame, text="输出格式:").pack(anchor="w", padx=5, pady=2)

        format_controls_frame = ctk.CTkFrame(format_frame)
        format_controls_frame.pack(fill="x", padx=5, pady=2)

        self.format_jpeg = ctk.CTkRadioButton(
            format_controls_frame,
            text="JPEG",
            variable=self.format_var,
            value="JPEG"
        )
        self.format_jpeg.pack(side="left", padx=10)

        self.format_png = ctk.CTkRadioButton(
            format_controls_frame,
            text="PNG",
            variable=self.format_var,
            value="PNG"
        )
        self.format_png.pack(side="left", padx=10)

        # JPEG quality (only for JPEG format)
        self.quality_frame = ctk.CTkFrame(main_frame)
        self.quality_frame.pack(fill="x", pady=10)

        ctk.CTkLabel(self.quality_frame, text="JPEG 质量:").pack(anchor="w", padx=5, pady=2)

        quality_controls_frame = ctk.CTkFrame(self.quality_frame)
        quality_controls_frame.pack(fill="x", padx=5, pady=2)

        self.quality_slider = ctk.CTkSlider(
            quality_controls_frame,
            from_=1,
            to=100,
            width=200
        )
        self.quality_slider.pack(side="left", padx=2)

        self.quality_label = ctk.CTkLabel(quality_controls_frame, text="85")
        self.quality_label.pack(side="left", padx=2)

        self.quality_slider.bind("<ButtonRelease-1>", self.on_quality_change)

        # Resize options
        resize_frame = ctk.CTkFrame(main_frame)
        resize_frame.pack(fill="x", pady=10)

        ctk.CTkLabel(resize_frame, text="图片尺寸:").pack(anchor="w", padx=5, pady=2)

        self.resize_none = ctk.CTkRadioButton(
            resize_frame,
            text="保持原尺寸",
            variable=self.resize_var,
            value="none"
        )
        self.resize_none.pack(anchor="w", padx=20, pady=2)

        self.resize_width = ctk.CTkRadioButton(
            resize_frame,
            text="按宽度调整:",
            variable=self.resize_var,
            value="width"
        )
        self.resize_width.pack(anchor="w", padx=20, pady=2)

        self.width_entry = ctk.CTkEntry(
            resize_frame,
            placeholder_text="宽度(px)",
            width=80
        )
        self.width_entry.pack(anchor="w", padx=140, pady=2)

        self.resize_height = ctk.CTkRadioButton(
            resize_frame,
            text="按高度调整:",
            variable=self.resize_var,
            value="height"
        )
        self.resize_height.pack(anchor="w", padx=20, pady=2)

        self.height_entry = ctk.CTkEntry(
            resize_frame,
            placeholder_text="高度(px)",
            width=80
        )
        self.height_entry.pack(anchor="w", padx=140, pady=2)

        self.resize_percentage = ctk.CTkRadioButton(
            resize_frame,
            text="按百分比调整:",
            variable=self.resize_var,
            value="percentage"
        )
        self.resize_percentage.pack(anchor="w", padx=20, pady=2)

        self.percentage_entry = ctk.CTkEntry(
            resize_frame,
            placeholder_text="百分比",
            width=80
        )
        self.percentage_entry.pack(anchor="w", padx=140, pady=2)

        # Safety options
        safety_frame = ctk.CTkFrame(main_frame)
        safety_frame.pack(fill="x", pady=10)

        self.overwrite_original = ctk.CTkCheckBox(
            safety_frame,
            text="允许覆盖原文件（不推荐）"
        )
        self.overwrite_original.pack(anchor="w", padx=5, pady=2)

        # Buttons
        button_frame = ctk.CTkFrame(main_frame)
        button_frame.pack(fill="x", pady=10)

        self.ok_button = ctk.CTkButton(
            button_frame,
            text="确定",
            command=self.on_ok,
            width=100
        )
        self.ok_button.pack(side="right", padx=5)

        self.cancel_button = ctk.CTkButton(
            button_frame,
            text="取消",
            command=self.on_cancel,
            width=100
        )
        self.cancel_button.pack(side="right", padx=5)

        # Bind radio button events
        self.format_jpeg.bind("<Button-1>", lambda e: self.on_format_change("JPEG"))
        self.format_png.bind("<Button-1>", lambda e: self.on_format_change("PNG"))

        # Set default radio button states
        self.naming_original.select()
        self.format_jpeg.select()
        self.resize_none.select()

    def load_config(self):
        """Load current export configuration."""
        # Output folder
        self.output_folder_entry.delete(0, tk.END)
        self.output_folder_entry.insert(0, self.export_config.output_folder)

        # Naming rule
        self.naming_var.set(self.export_config.naming_rule)

        self.prefix_entry.delete(0, tk.END)
        self.prefix_entry.insert(0, self.export_config.prefix)

        self.suffix_entry.delete(0, tk.END)
        self.suffix_entry.insert(0, self.export_config.suffix)

        # Output format
        self.format_var.set(self.export_config.output_format)

        # JPEG quality
        self.quality_slider.set(self.export_config.jpeg_quality)
        self.quality_label.configure(text=str(self.export_config.jpeg_quality))

        # Resize options
        self.resize_var.set(self.export_config.resize_option)

        self.width_entry.delete(0, tk.END)
        self.width_entry.insert(0, str(self.export_config.resize_value))

        self.height_entry.delete(0, tk.END)
        self.height_entry.insert(0, str(self.export_config.resize_value))

        self.percentage_entry.delete(0, tk.END)
        self.percentage_entry.insert(0, str(self.export_config.resize_value))

        # Safety option
        self.overwrite_original.select() if self.export_config.overwrite_original else self.overwrite_original.deselect()

    def browse_output_folder(self):
        """Browse for output folder."""
        folder_path = filedialog.askdirectory(title="选择输出文件夹")
        if folder_path:
            self.output_folder_entry.delete(0, tk.END)
            self.output_folder_entry.insert(0, folder_path)

    def on_format_change(self, format_type):
        """Handle format change."""
        # Show/hide JPEG quality options
        if format_type == "JPEG":
            self.quality_frame.pack(fill="x", pady=10, after=self.format_frame.master)
        else:
            self.quality_frame.pack_forget()

    def on_quality_change(self, event):
        """Handle quality slider change."""
        quality = int(self.quality_slider.get())
        self.quality_label.configure(text=str(quality))

    def on_ok(self):
        """Handle OK button click."""
        try:
            # Validate output folder
            output_folder = self.output_folder_entry.get().strip()
            if not output_folder:
                messagebox.showerror("错误", "请选择输出文件夹")
                return

            if not os.path.exists(output_folder):
                messagebox.showerror("错误", "输出文件夹不存在")
                return

            # Get naming rule
            naming_rule = self.naming_var.get()

            # Get output format
            output_format = self.format_var.get()

            # Get resize option
            resize_option = self.resize_var.get()
            if resize_option == "none":
                resize_value = 100
            elif resize_option == "width":
                try:
                    resize_value = int(self.width_entry.get())
                    if resize_value <= 0:
                        raise ValueError()
                except ValueError:
                    messagebox.showerror("错误", "请输入有效的宽度值")
                    return
            elif resize_option == "height":
                try:
                    resize_value = int(self.height_entry.get())
                    if resize_value <= 0:
                        raise ValueError()
                except ValueError:
                    messagebox.showerror("错误", "请输入有效的高度值")
                    return
            elif resize_option == "percentage":
                try:
                    resize_value = int(self.percentage_entry.get())
                    if resize_value <= 0 or resize_value > 1000:
                        raise ValueError()
                except ValueError:
                    messagebox.showerror("错误", "请输入有效的百分比值 (1-1000)")
                    return
            else:
                resize_option = "none"
                resize_value = 100

            # Create export config
            new_config = ExportConfig(
                output_folder=output_folder,
                naming_rule=naming_rule,
                prefix=self.prefix_entry.get(),
                suffix=self.suffix_entry.get(),
                output_format=output_format,
                jpeg_quality=int(self.quality_slider.get()),
                resize_option=resize_option,
                resize_value=resize_value,
                overwrite_original=self.overwrite_original.get()
            )

            # Validate configuration
            if not new_config.validate():
                messagebox.showerror("错误", "导出配置无效")
                return

            # Set result and close dialog
            self.result = new_config
            self.dialog.destroy()

        except Exception as e:
            messagebox.showerror("错误", f"保存配置时出错：{e}")

    def on_cancel(self):
        """Handle Cancel button click."""
        self.dialog.destroy()