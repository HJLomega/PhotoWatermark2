# 系统架构设计

## 1. 技术栈选择

### 1.1 核心技术
- **GUI框架**: Tkinter + customtkinter (现代化界面)
- **图像处理**: Pillow (PIL) for basic operations, OpenCV for advanced features
- **配置管理**: JSON for settings and templates
- **文件处理**: pathlib, os, shutil
- **多线程**: threading for batch processing

### 1.2 依赖库
```python
# requirements.txt
pillow>=9.0.0
opencv-python>=4.5.0
numpy>=1.21.0
customtkinter>=4.0.0
pathlib2>=2.3.0
```

## 2. 系统架构图

```
PhotoWatermark Application
├── Main Application (main.py)
│   ├── GUI Layer
│   ├── Business Logic Layer
│   └── Data Layer
├── Core Modules
│   ├── Image Processing Module
│   ├── Watermark Engine
│   ├── File Manager
│   └── Configuration Manager
└── Utility Modules
    ├── Preview Generator
    ├── Template Manager
    └── Export Manager
```

## 3. 模块设计

### 3.1 核心模块结构

```
src/
├── __init__.py
├── main.py                 # 应用程序入口
├── gui/                    # GUI相关模块
│   ├── __init__.py
│   ├── main_window.py      # 主窗口
│   ├── preview_panel.py    # 预览面板
│   ├── file_list.py        # 文件列表
│   ├── watermark_config.py # 水印配置面板
│   └── export_dialog.py    # 导出对话框
├── core/                   # 核心功能模块
│   ├── __init__.py
│   ├── image_processor.py  # 图像处理
│   ├── watermark_engine.py # 水印引擎
│   ├── file_manager.py     # 文件管理
│   └── config_manager.py   # 配置管理
├── models/                 # 数据模型
│   ├── __init__.py
│   ├── image_info.py       # 图片信息模型
│   ├── watermark_config.py # 水印配置模型
│   └── template.py         # 模板模型
├── utils/                  # 工具模块
│   ├── __init__.py
│   ├── preview_generator.py # 预览生成器
│   ├── template_manager.py # 模板管理器
│   └── export_manager.py   # 导出管理器
└── resources/              # 资源文件
    ├── icons/              # 图标
    ├── templates/          # 默认模板
    └── fonts/              # 字体资源
```

### 3.2 模块职责划分

#### 3.2.1 GUI层 (gui/)
- **main_window.py**: 主窗口协调器
- **preview_panel.py**: 实时预览显示
- **file_list.py**: 文件列表管理
- **watermark_config.py**: 水印参数配置界面
- **export_dialog.py**: 导出选项对话框

#### 3.2.2 业务逻辑层 (core/)
- **image_processor.py**: 图像格式转换、缩放、质量调整
- **watermark_engine.py**: 水印绘制核心算法
- **file_manager.py**: 文件导入、导出、批量处理
- **config_manager.py**: 配置读写、持久化

#### 3.2.3 数据层 (models/)
- **image_info.py**: 图片信息数据结构
- **watermark_config.py**: 水印配置数据结构
- **template.py**: 模板数据结构

#### 3.2.4 工具层 (utils/)
- **preview_generator.py**: 预览图生成优化
- **template_manager.py**: 模板CRUD操作
- **export_manager.py**: 导出流程管理

## 4. 核心算法设计

### 4.1 水印渲染算法

#### 4.1.1 文本水印渲染
```python
def render_text_watermark(image, text, font, color, position, rotation, opacity):
    """
    文本水印渲染算法
    1. 创建透明图层
    2. 渲染文本到图层
    3. 应用透明度
    4. 应用旋转
    5. 合并到原图
    """
    pass
```

#### 4.1.2 图片水印渲染
```python
def render_image_watermark(image, watermark_image, position, scale, rotation, opacity):
    """
    图片水印渲染算法
    1. 缩放水印图片
    2. 应用透明度
    3. 应用旋转
    4. 混合模式合成
    """
    pass
```

### 4.2 批量处理算法

#### 4.2.1 多线程处理
```python
def batch_process_images(image_list, watermark_config, export_config):
    """
    批量处理算法
    1. 创建线程池
    2. 分配任务到线程
    3. 进度监控
    4. 错误处理
    5. 结果汇总
    """
    pass
```

### 4.3 预览优化算法

#### 4.3.1 实时预览
```python
def generate_preview(image, watermark_config, preview_size=(400, 300)):
    """
    预览生成算法
    1. 原图缩放到预览尺寸
    2. 应用水印配置
    3. 缓存机制
    4. 增量更新
    """
    pass
```

## 5. 数据结构设计

### 5.1 图片信息模型
```python
class ImageInfo:
    def __init__(self, file_path):
        self.file_path = file_path
        self.filename = os.path.basename(file_path)
        self.file_size = os.path.getsize(file_path)
        self.image_size = (width, height)  # 原图尺寸
        self.format = format  # JPEG, PNG等
        self.thumbnail = None  # 缩略图数据
        self.preview = None    # 预览图数据
        self.watermarked = False  # 是否已添加水印
```

### 5.2 水印配置模型
```python
class WatermarkConfig:
    def __init__(self):
        self.type = 'text'  # 'text' or 'image'

        # 文本水印配置
        self.text_content = ""
        self.font_family = "Arial"
        self.font_size = 24
        self.font_bold = False
        self.font_italic = False
        self.text_color = (255, 255, 255)  # RGB
        self.text_opacity = 0.8

        # 图片水印配置
        self.watermark_image_path = ""
        self.watermark_scale = 1.0
        self.image_opacity = 0.8

        # 通用配置
        self.position = (0.5, 0.5)  # 相对位置 (0-1)
        self.rotation = 0  # 旋转角度
        self.shadow_enabled = False
        self.shadow_color = (0, 0, 0)
        self.shadow_offset = (2, 2)
        self.stroke_enabled = False
        self.stroke_color = (0, 0, 0)
        self.stroke_width = 1
```

### 5.3 导出配置模型
```python
class ExportConfig:
    def __init__(self):
        self.output_folder = ""
        self.naming_rule = "prefix"  # 'original', 'prefix', 'suffix'
        self.prefix = "wm_"
        self.suffix = "_watermarked"
        self.output_format = "JPEG"  # 'JPEG' or 'PNG'
        self.jpeg_quality = 85
        self.resize_option = "none"  # 'none', 'width', 'height', 'percentage'
        self.resize_value = 100
        self.overwrite_original = False
```

### 5.4 模板模型
```python
class Template:
    def __init__(self, name, watermark_config, export_config=None):
        self.name = name
        self.watermark_config = watermark_config
        self.export_config = export_config
        self.created_time = datetime.now()
        self.modified_time = datetime.now()
        self.thumbnail = None  # 模板预览缩略图
```

## 6. 界面状态管理

### 6.1 应用状态
```python
class ApplicationState:
    def __init__(self):
        self.image_list = []  # 图片列表
        self.current_image_index = -1  # 当前选中图片索引
        self.watermark_config = WatermarkConfig()  # 当前水印配置
        self.export_config = ExportConfig()  # 导出配置
        self.templates = []  # 模板列表
        self.is_processing = False  # 是否正在处理
        self.progress = 0  # 处理进度
        self.preview_cache = {}  # 预览缓存
```

## 7. 事件处理流程

### 7.1 用户操作流程
```
用户操作 → GUI事件 → 业务逻辑 → 数据更新 → 界面刷新
    ↓
1. 导入图片 → FileDialog → FileManager → ImageInfo列表 → FileList刷新
2. 选择图片 → SelectionEvent → State更新 → PreviewPanel刷新
3. 调整参数 → ConfigChange → WatermarkConfig更新 → 预览更新
4. 导出图片 → ExportDialog → ExportManager → 文件输出
```

### 7.2 批量处理流程
```
开始批量处理 → 验证配置 → 创建线程池 → 分配任务 → 监控进度 → 完成回调
    ↓
进度更新 → 界面进度条 → 错误处理 → 结果统计 → 完成提示
```

## 8. 性能优化策略

### 8.1 预览优化
- **缩略图缓存**: 生成并缓存缩略图
- **增量更新**: 只重新渲染变化的部分
- **预览尺寸**: 限制预览图尺寸
- **后台处理**: 大图处理在后台线程

### 8.2 内存管理
- **图片释放**: 及时释放大图片内存
- **缓存策略**: LRU缓存策略
- **批量限制**: 限制同时处理的图片数量

### 8.3 响应性优化
- **异步处理**: 长时间操作异步执行
- **进度反馈**: 实时更新处理进度
- **取消机制**: 支持取消长时间操作

## 9. 错误处理设计

### 9.1 错误类型
- **文件错误**: 文件不存在、格式不支持、权限问题
- **图像错误**: 图像损坏、尺寸过大、内存不足
- **配置错误**: 参数无效、路径错误
- **处理错误**: 处理失败、导出失败

### 9.2 错误处理策略
- **用户友好**: 显示易懂的错误信息
- **日志记录**: 记录详细错误日志
- **恢复机制**: 提供恢复和重试选项
- **错误隔离**: 单个图片失败不影响批量处理