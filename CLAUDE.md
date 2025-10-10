# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Windows desktop application for adding watermarks to photos, developed as a software engineering assignment. The project is currently in the planning phase with detailed requirements specified in `need.txt`.

## Requirements

The application needs to implement the following core functionality:

### File Processing
- **Import**: Support single image drag/drop, batch import, and folder import with thumbnail preview
- **Formats**: Input: JPEG, PNG (with transparency support), BMP, TIFF; Output: JPEG, PNG
- **Export**: Custom output folder, naming rules (prefix/suffix), quality control, and resizing options

### Watermark Types
- **Text Watermarks**: Custom text content with font, color, transparency, shadow/stroke effects
- **Image Watermarks**: Logo/image overlay with transparency and scaling support

### Layout and Styling
- **Real-time Preview**: Live preview with drag-and-drop positioning
- **Positioning**: 9-grid preset positions or manual drag positioning
- **Rotation**: Adjustable watermark rotation angle

### Configuration Management
- **Templates**: Save/load watermark configuration templates
- **Persistence**: Auto-load last used settings on startup

## Development Approach

Since this is a new project with no existing codebase, the development should focus on:

1. **Technology Stack Selection**: Choose appropriate Windows desktop framework (Electron, WPF, WinForms, etc.)
2. **Image Processing**: Implement image manipulation using libraries like Sharp, ImageMagick, or native Windows APIs
3. **UI/UX Design**: Create intuitive interface with real-time preview capabilities
4. **File Management**: Handle batch operations and format conversions efficiently

## Project Structure

Currently minimal with only:
- `need.txt`: Detailed requirements specification
- `README.md`: Basic project description
- `LICENSE`: MIT License

## Notes

- The project is MIT licensed
- Target platform is Windows
- No existing build system or dependencies established yet
- Requirements include both core and advanced features