"""
Watermark configuration panel for PhotoWatermark.
"""
import tkinter as tk
from tkinter import ttk, colorchooser, filedialog, messagebox
import customtkinter as ctk
from PIL import Image, ImageTk
import os

from models.application_state import ApplicationState
from models.watermark_config import WatermarkConfig


class WatermarkConfigPanel:
    """Watermark configuration panel."""

    def __init__(self, parent: ctk.CTkFrame, app_state: ApplicationState, main_window):
        """
        Initialize watermark configuration panel.

        Args:
            parent: Parent frame
            app_state: Application state
            main_window: Main window reference
        """
        self.parent = parent
        self.app_state = app_state
        self.main_window = main_window

        self.create_widgets()
        self.update_ui()

    def create_widgets(self):
        """Create watermark configuration widgets."""
        # Configure parent frame
        self.parent.grid_rowconfigure(0, weight=1)
        self.parent.grid_columnconfigure(0, weight=1)

        # Create notebook for tabs
        self.notebook = ttk.Notebook(self.parent)
        self.notebook.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

        # Create tabs
        self.text_tab = ctk.CTkFrame(self.notebook)
        self.image_tab = ctk.CTkFrame(self.notebook)
        self.effects_tab = ctk.CTkFrame(self.notebook)
        self.templates_tab = ctk.CTkFrame(self.notebook)

        self.notebook.add(self.text_tab, text="文本水印")
        self.notebook.add(self.image_tab, text="图片水印")
        self.notebook.add(self.effects_tab, text="效果设置")
        self.notebook.add(self.templates_tab, text="模板管理")

        # Create tab contents
        self.create_text_tab()
        self.create_image_tab()
        self.create_effects_tab()
        self.create_templates_tab()

        # Bind notebook change event
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_change)

    def create_text_tab(self):
        """Create text watermark configuration tab."""
        # Text content
        content_frame = ctk.CTkFrame(self.text_tab)
        content_frame.pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(content_frame, text="水印文本:").pack(anchor="w", padx=5, pady=2)

        self.text_content = ctk.CTkEntry(
            content_frame,
            placeholder_text="输入水印文本...",
            width=300
        )
        self.text_content.pack(fill="x", padx=5, pady=2)
        self.text_content.bind("<KeyRelease>", lambda e: self.on_text_config_change())

        # Font settings
        font_frame = ctk.CTkFrame(self.text_tab)
        font_frame.pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(font_frame, text="字体设置:").pack(anchor="w", padx=5, pady=2)

        # Font family
        font_controls_frame = ctk.CTkFrame(font_frame)
        font_controls_frame.pack(fill="x", padx=5, pady=2)

        ctk.CTkLabel(font_controls_frame, text="字体:").pack(side="left", padx=2)
        self.font_family = ctk.CTkComboBox(
            font_controls_frame,
            values=["Arial", "Times New Roman", "Courier New", "微软雅黑", "宋体"],
            width=120
        )
        self.font_family.pack(side="left", padx=2)
        self.font_family.bind("<<ComboboxSelected>>", lambda e: self.on_text_config_change())

        # Font size
        ctk.CTkLabel(font_controls_frame, text="大小:").pack(side="left", padx=2)
        self.font_size = ctk.CTkSlider(
            font_controls_frame,
            from_=8,
            to=72,
            number_of_steps=32,
            width=100
        )
        self.font_size.pack(side="left", padx=2)
        self.font_size.set(24)
        self.font_size.bind("<ButtonRelease-1>", lambda e: self.on_text_config_change())

        self.font_size_label = ctk.CTkLabel(font_controls_frame, text="24")
        self.font_size_label.pack(side="left", padx=2)

        # Font style
        self.font_bold = ctk.CTkCheckBox(
            font_controls_frame,
            text="粗体"
        )
        self.font_bold.pack(side="left", padx=2)
        self.font_bold.bind("<Button-1>", lambda e: self.on_text_config_change())

        self.font_italic = ctk.CTkCheckBox(
            font_controls_frame,
            text="斜体"
        )
        self.font_italic.pack(side="left", padx=2)
        self.font_italic.bind("<Button-1>", lambda e: self.on_text_config_change())

        # Color and transparency
        color_frame = ctk.CTkFrame(self.text_tab)
        color_frame.pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(color_frame, text="颜色和透明度:").pack(anchor="w", padx=5, pady=2)

        color_controls_frame = ctk.CTkFrame(color_frame)
        color_controls_frame.pack(fill="x", padx=5, pady=2)

        ctk.CTkLabel(color_controls_frame, text="颜色:").pack(side="left", padx=2)
        self.color_button = ctk.CTkButton(
            color_controls_frame,
            text="选择颜色",
            width=80,
            command=self.choose_text_color
        )
        self.color_button.pack(side="left", padx=2)

        self.color_preview = ctk.CTkLabel(
            color_controls_frame,
            text="    ",
            width=30
        )
        self.color_preview.pack(side="left", padx=2)

        ctk.CTkLabel(color_controls_frame, text="透明度:").pack(side="left", padx=2)
        self.text_opacity = ctk.CTkSlider(
            color_controls_frame,
            from_=0,
            to=100,
            width=100
        )
        self.text_opacity.pack(side="left", padx=2)
        self.text_opacity.set(80)
        self.text_opacity.bind("<ButtonRelease-1>", lambda e: self.on_text_config_change())

        self.text_opacity_label = ctk.CTkLabel(color_controls_frame, text="80%")
        self.text_opacity_label.pack(side="left", padx=2)

    def create_image_tab(self):
        """Create image watermark configuration tab."""
        # Image selection
        image_frame = ctk.CTkFrame(self.image_tab)
        image_frame.pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(image_frame, text="水印图片:").pack(anchor="w", padx=5, pady=2)

        image_controls_frame = ctk.CTkFrame(image_frame)
        image_controls_frame.pack(fill="x", padx=5, pady=2)

        self.image_path_entry = ctk.CTkEntry(
            image_controls_frame,
            placeholder_text="选择水印图片...",
            width=250
        )
        self.image_path_entry.pack(side="left", padx=2, fill="x", expand=True)

        self.browse_image_btn = ctk.CTkButton(
            image_controls_frame,
            text="浏览",
            width=60,
            command=self.browse_watermark_image
        )
        self.browse_image_btn.pack(side="left", padx=2)

        # Image preview
        self.image_preview_frame = ctk.CTkFrame(self.image_tab)
        self.image_preview_frame.pack(fill="x", padx=10, pady=5)

        self.image_preview_label = ctk.CTkLabel(
            self.image_preview_frame,
            text="图片预览",
            width=200,
            height=100
        )
        self.image_preview_label.pack(padx=5, pady=5)

        # Image scale
        scale_frame = ctk.CTkFrame(self.image_tab)
        scale_frame.pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(scale_frame, text="缩放比例:").pack(anchor="w", padx=5, pady=2)

        scale_controls_frame = ctk.CTkFrame(scale_frame)
        scale_controls_frame.pack(fill="x", padx=5, pady=2)

        self.image_scale = ctk.CTkSlider(
            scale_controls_frame,
            from_=10,
            to=200,
            width=150
        )
        self.image_scale.pack(side="left", padx=2)
        self.image_scale.set(100)
        self.image_scale.bind("<ButtonRelease-1>", lambda e: self.on_image_config_change())

        self.image_scale_label = ctk.CTkLabel(scale_controls_frame, text="100%")
        self.image_scale_label.pack(side="left", padx=2)

        # Image opacity
        opacity_frame = ctk.CTkFrame(self.image_tab)
        opacity_frame.pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(opacity_frame, text="透明度:").pack(anchor="w", padx=5, pady=2)

        opacity_controls_frame = ctk.CTkFrame(opacity_frame)
        opacity_controls_frame.pack(fill="x", padx=5, pady=2)

        self.image_opacity = ctk.CTkSlider(
            opacity_controls_frame,
            from_=0,
            to=100,
            width=150
        )
        self.image_opacity.pack(side="left", padx=2)
        self.image_opacity.set(80)
        self.image_opacity.bind("<ButtonRelease-1>", lambda e: self.on_image_config_change())

        self.image_opacity_label = ctk.CTkLabel(opacity_controls_frame, text="80%")
        self.image_opacity_label.pack(side="left", padx=2)

    def create_effects_tab(self):
        """Create effects configuration tab."""
        # Rotation
        rotation_frame = ctk.CTkFrame(self.effects_tab)
        rotation_frame.pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(rotation_frame, text="旋转角度:").pack(anchor="w", padx=5, pady=2)

        rotation_controls_frame = ctk.CTkFrame(rotation_frame)
        rotation_controls_frame.pack(fill="x", padx=5, pady=2)

        self.rotation = ctk.CTkSlider(
            rotation_controls_frame,
            from_=-180,
            to=180,
            width=150
        )
        self.rotation.pack(side="left", padx=2)
        self.rotation.set(0)
        self.rotation.bind("<ButtonRelease-1>", lambda e: self.on_effects_config_change())

        self.rotation_label = ctk.CTkLabel(rotation_controls_frame, text="0°")
        self.rotation_label.pack(side="left", padx=2)

        # Shadow effects
        shadow_frame = ctk.CTkFrame(self.effects_tab)
        shadow_frame.pack(fill="x", padx=10, pady=5)

        self.shadow_enabled = ctk.CTkCheckBox(
            shadow_frame,
            text="启用阴影效果"
        )
        self.shadow_enabled.pack(anchor="w", padx=5, pady=2)
        self.shadow_enabled.bind("<Button-1>", lambda e: self.on_effects_config_change())

        # Shadow color
        shadow_controls_frame = ctk.CTkFrame(shadow_frame)
        shadow_controls_frame.pack(fill="x", padx=5, pady=2)

        ctk.CTkLabel(shadow_controls_frame, text="阴影颜色:").pack(side="left", padx=2)
        self.shadow_color_button = ctk.CTkButton(
            shadow_controls_frame,
            text="选择颜色",
            width=60,
            command=self.choose_shadow_color
        )
        self.shadow_color_button.pack(side="left", padx=2)

        self.shadow_color_preview = ctk.CTkLabel(
            shadow_controls_frame,
            text="    ",
            width=20
        )
        self.shadow_color_preview.pack(side="left", padx=2)

        # Stroke effects
        stroke_frame = ctk.CTkFrame(self.effects_tab)
        stroke_frame.pack(fill="x", padx=10, pady=5)

        self.stroke_enabled = ctk.CTkCheckBox(
            stroke_frame,
            text="启用描边效果"
        )
        self.stroke_enabled.pack(anchor="w", padx=5, pady=2)
        self.stroke_enabled.bind("<Button-1>", lambda e: self.on_effects_config_change())

        # Stroke color
        stroke_controls_frame = ctk.CTkFrame(stroke_frame)
        stroke_controls_frame.pack(fill="x", padx=5, pady=2)

        ctk.CTkLabel(stroke_controls_frame, text="描边颜色:").pack(side="left", padx=2)
        self.stroke_color_button = ctk.CTkButton(
            stroke_controls_frame,
            text="选择颜色",
            width=60,
            command=self.choose_stroke_color
        )
        self.stroke_color_button.pack(side="left", padx=2)

        self.stroke_color_preview = ctk.CTkLabel(
            stroke_controls_frame,
            text="    ",
            width=20
        )
        self.stroke_color_preview.pack(side="left", padx=2)

        ctk.CTkLabel(stroke_controls_frame, text="宽度:").pack(side="left", padx=2)
        self.stroke_width = ctk.CTkSlider(
            stroke_controls_frame,
            from_=1,
            to=5,
            width=80
        )
        self.stroke_width.pack(side="left", padx=2)
        self.stroke_width.set(1)
        self.stroke_width.bind("<ButtonRelease-1>", lambda e: self.on_effects_config_change())

    def create_templates_tab(self):
        """Create templates management tab."""
        # Template list
        list_frame = ctk.CTkFrame(self.templates_tab)
        list_frame.pack(fill="both", expand=True, padx=10, pady=5)

        ctk.CTkLabel(list_frame, text="已保存的模板:").pack(anchor="w", padx=5, pady=2)

        # Template listbox with scroll
        list_container = ctk.CTkFrame(list_frame)
        list_container.pack(fill="both", expand=True, padx=5, pady=2)

        self.template_listbox = tk.Listbox(
            list_container,
            height=6,
            selectmode=tk.SINGLE
        )
        self.template_listbox.pack(side="left", fill="both", expand=True)

        scrollbar = tk.Scrollbar(list_container)
        scrollbar.pack(side="right", fill="y")

        self.template_listbox.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.template_listbox.yview)

        self.template_listbox.bind("<<ListboxSelect>>", self.on_template_select)

        # Template buttons
        button_frame = ctk.CTkFrame(self.templates_tab)
        button_frame.pack(fill="x", padx=10, pady=5)

        self.save_template_btn = ctk.CTkButton(
            button_frame,
            text="保存当前设置",
            command=self.save_template
        )
        self.save_template_btn.pack(side="left", padx=2)

        self.load_template_btn = ctk.CTkButton(
            button_frame,
            text="加载选中模板",
            command=self.load_selected_template
        )
        self.load_template_btn.pack(side="left", padx=2)

        self.delete_template_btn = ctk.CTkButton(
            button_frame,
            text="删除选中模板",
            command=self.delete_selected_template
        )
        self.delete_template_btn.pack(side="left", padx=2)

    def update_ui(self):
        """Update UI with current configuration."""
        config = self.app_state.watermark_config

        # Update text tab
        self.text_content.delete(0, tk.END)
        self.text_content.insert(0, config.text_content)
        self.font_family.set(config.font_family)
        self.font_size.set(config.font_size)
        self.font_size_label.configure(text=str(config.font_size))
        self.font_bold.select() if config.font_bold else self.font_bold.deselect()
        self.font_italic.select() if config.font_italic else self.font_italic.deselect()

        # Update color preview
        color_hex = '#{:02x}{:02x}{:02x}'.format(*config.text_color)
        self.color_preview.configure(text_color=color_hex)

        self.text_opacity.set(config.text_opacity * 100)
        self.text_opacity_label.configure(text=f"{int(config.text_opacity * 100)}%")

        # Update image tab
        self.image_path_entry.delete(0, tk.END)
        self.image_path_entry.insert(0, config.watermark_image_path)
        self.image_scale.set(config.watermark_scale * 100)
        self.image_scale_label.configure(text=f"{int(config.watermark_scale * 100)}%")
        self.image_opacity.set(config.image_opacity * 100)
        self.image_opacity_label.configure(text=f"{int(config.image_opacity * 100)}%")

        # Update image preview
        self.update_image_preview()

        # Update effects tab
        self.rotation.set(config.rotation)
        self.rotation_label.configure(text=f"{config.rotation}°")
        self.shadow_enabled.select() if config.shadow_enabled else self.shadow_enabled.deselect()

        shadow_color_hex = '#{:02x}{:02x}{:02x}'.format(*config.shadow_color)
        self.shadow_color_preview.configure(text_color=shadow_color_hex)

        self.stroke_enabled.select() if config.stroke_enabled else self.stroke_enabled.deselect()

        stroke_color_hex = '#{:02x}{:02x}{:02x}'.format(*config.stroke_color)
        self.stroke_color_preview.configure(text_color=stroke_color_hex)

        self.stroke_width.set(config.stroke_width)

        # Update template list
        self.update_template_list()

    def update_template_list(self):
        """Update template list."""
        self.template_listbox.delete(0, tk.END)
        template_names = self.main_window.config_manager.get_template_names()
        for name in template_names:
            self.template_listbox.insert(tk.END, name)

    def on_tab_change(self, event):
        """Handle tab change."""
        # Update watermark type based on selected tab
        current_tab = self.notebook.select()
        tab_text = self.notebook.tab(current_tab, "text")

        if tab_text == "文本水印":
            self.app_state.watermark_config.type = 'text'
        elif tab_text == "图片水印":
            self.app_state.watermark_config.type = 'image'

        self.main_window.on_watermark_config_changed()

    def on_text_config_change(self):
        """Handle text configuration change."""
        config = self.app_state.watermark_config

        config.text_content = self.text_content.get()
        config.font_family = self.font_family.get()
        config.font_size = int(self.font_size.get())
        config.font_bold = self.font_bold.get()
        config.font_italic = self.font_italic.get()
        config.text_opacity = self.text_opacity.get() / 100

        self.font_size_label.configure(text=str(config.font_size))
        self.text_opacity_label.configure(text=f"{int(config.text_opacity * 100)}%")

        self.main_window.on_watermark_config_changed()

    def on_image_config_change(self):
        """Handle image configuration change."""
        config = self.app_state.watermark_config

        config.watermark_image_path = self.image_path_entry.get()
        config.watermark_scale = self.image_scale.get() / 100
        config.image_opacity = self.image_opacity.get() / 100

        self.image_scale_label.configure(text=f"{int(config.watermark_scale * 100)}%")
        self.image_opacity_label.configure(text=f"{int(config.image_opacity * 100)}%")

        self.update_image_preview()
        self.main_window.on_watermark_config_changed()

    def on_effects_config_change(self):
        """Handle effects configuration change."""
        config = self.app_state.watermark_config

        config.rotation = int(self.rotation.get())
        config.shadow_enabled = self.shadow_enabled.get()
        config.stroke_enabled = self.stroke_enabled.get()
        config.stroke_width = int(self.stroke_width.get())

        self.rotation_label.configure(text=f"{config.rotation}°")

        self.main_window.on_watermark_config_changed()

    def choose_text_color(self):
        """Choose text color."""
        color = colorchooser.askcolor(
            title="选择文本颜色",
            initialcolor='#{:02x}{:02x}{:02x}'.format(*self.app_state.watermark_config.text_color)
        )
        if color[1]:  # color[1] is the hex string
            # Convert hex to RGB
            hex_color = color[1].lstrip('#')
            rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            self.app_state.watermark_config.text_color = rgb
            self.color_preview.configure(text_color=color[1])
            self.main_window.on_watermark_config_changed()

    def choose_shadow_color(self):
        """Choose shadow color."""
        color = colorchooser.askcolor(
            title="选择阴影颜色",
            initialcolor='#{:02x}{:02x}{:02x}'.format(*self.app_state.watermark_config.shadow_color)
        )
        if color[1]:
            hex_color = color[1].lstrip('#')
            rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            self.app_state.watermark_config.shadow_color = rgb
            self.shadow_color_preview.configure(text_color=color[1])
            self.main_window.on_watermark_config_changed()

    def choose_stroke_color(self):
        """Choose stroke color."""
        color = colorchooser.askcolor(
            title="选择描边颜色",
            initialcolor='#{:02x}{:02x}{:02x}'.format(*self.app_state.watermark_config.stroke_color)
        )
        if color[1]:
            hex_color = color[1].lstrip('#')
            rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            self.app_state.watermark_config.stroke_color = rgb
            self.stroke_color_preview.configure(text_color=color[1])
            self.main_window.on_watermark_config_changed()

    def browse_watermark_image(self):
        """Browse for watermark image."""
        file_path = filedialog.askopenfilename(
            title="选择水印图片",
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.bmp *.tiff"),
                ("PNG files", "*.png"),
                ("All files", "*.*")
            ]
        )
        if file_path:
            self.image_path_entry.delete(0, tk.END)
            self.image_path_entry.insert(0, file_path)
            self.app_state.watermark_config.watermark_image_path = file_path
            self.update_image_preview()
            self.main_window.on_watermark_config_changed()

    def update_image_preview(self):
        """Update watermark image preview."""
        image_path = self.image_path_entry.get()
        if image_path and os.path.exists(image_path):
            try:
                # Load and resize preview
                image = Image.open(image_path)
                image.thumbnail((150, 100), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(image)
                self.image_preview_label.configure(image=photo, text="")
                self.image_preview_label.image = photo  # Keep reference
            except Exception as e:
                self.image_preview_label.configure(image=None, text="加载失败")
        else:
            self.image_preview_label.configure(image=None, text="无图片")

    def on_template_select(self, event):
        """Handle template selection."""
        selection = self.template_listbox.curselection()
        if selection:
            template_name = self.template_listbox.get(selection[0])
            self.main_window.on_template_selected(template_name)

    def save_template(self):
        """Save current settings as template."""
        import tkinter.simpledialog as simpledialog
        template_name = simpledialog.askstring(
            "保存模板",
            "请输入模板名称:",
            parent=self.parent
        )
        if template_name:
            self.main_window.on_template_saved(template_name)
            self.update_template_list()

    def load_selected_template(self):
        """Load selected template."""
        selection = self.template_listbox.curselection()
        if selection:
            template_name = self.template_listbox.get(selection[0])
            self.main_window.on_template_selected(template_name)
            self.update_ui()

    def delete_selected_template(self):
        """Delete selected template."""
        selection = self.template_listbox.curselection()
        if selection:
            template_name = self.template_listbox.get(selection[0])
            if messagebox.askyesno("确认", f"确定要删除模板 '{template_name}' 吗？"):
                if self.main_window.config_manager.delete_template(template_name):
                    self.update_template_list()
                    messagebox.showinfo("成功", "模板已删除")