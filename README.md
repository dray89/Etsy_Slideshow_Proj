# Art Slideshow Studio

A desktop application for creating and exporting video slideshows from JPEG images. Perfect for showcasing digital art, tattoo designs, and other creative work.

## Features

### Image Management
- **Load Folder** - Browse and select a folder containing images
- **Load Files** - Select individual image files
- **Drag & Drop** - Drag files or folders directly onto the window
- Supports JPEG, PNG, and BMP formats
- Preview images in real-time slideshow
- Shuffle mode for random playback
- Loop mode for continuous playback

### Slideshow Preview
- Adjustable playback speed (1-30 FPS)
- Real-time preview with adjustable frame rate
- White or black background toggle
- Automatic image scaling and letterboxing

### Video Export
- Export to MP4 format
- Two aspect ratio options:
  - 1:1 (1080x1080) - Square format
  - 9:16 (1080x1920) - Vertical format
- Optional text overlay
- Optional watermark image
- Configurable background color
- High-quality output with FFmpeg

## Installation

### Requirements
- Python 3.8+
- FFmpeg (for video export)

### Python Dependencies
```bash
pip install pillow glfw pyopengl numpy
```

### FFmpeg Installation
- Windows: Download from https://ffmpeg.org/download.html
- Add FFmpeg to your system PATH

## Usage

### Running the Application
```bash
python app.py
```

### Keyboard Shortcuts
- `P` - Play/Pause slideshow
- `N` - Next image
- `B` - Previous image
- `S` - Toggle shuffle
- `L` - Toggle loop
- `+` - Increase FPS
- `-` - Decrease FPS
- `ESC` - Exit application

### Controls
- **Play/Pause** - Start or stop slideshow playback
- **Previous** - Go to previous image
- **Next** - Go to next image
- **Shuffle: ON/OFF** - Toggle random playback order
- **Loop: ON/OFF** - Toggle continuous playback
- **BG: White/Black** - Toggle background color
- **Load Folder** - Browse and select folder containing images
- **Load Files** - Select individual image files
- **Export Video** - Export slideshow to MP4
- **FPS: N** - Current playback speed
- **Drag & Drop** - Drop image files or folders directly onto the window

### Exporting Videos

1. Load your images:
   - Click "Load Folder" to browse for a folder
   - Click "Load Files" to select individual files
   - Drag and drop files or folders onto the window
2. Adjust FPS to desired speed (1-30)
3. Toggle background color if needed
4. Click "Export Video"
5. Choose save location
6. Wait for export to complete

## Use Cases

- Showcase tattoo design portfolios
- Create social media content from artwork
- Quick video slideshows for Instagram/TikTok
- Preview image sequences
- Generate time-lapse style videos from static images

## Project Structure

```
etsy_proj/
├── app.py                    # Main application entry point
├── slideshow_view.py         # Main view with UI and controls
├── image_loader.py           # Image loading and management
├── video_exporter.py         # Video export functionality
├── slideshow_constants.py    # Configuration constants
├── view_constants.py         # UI layout constants
├── gui.py                    # OpenGL window setup
├── gl_wrapper.py             # OpenGL wrapper
├── glfw_wrapper.py           # GLFW wrapper
├── render_text.py            # Text rendering
├── background.py             # Background rendering
├── scrollbar.py              # Scrollbar widget
├── icon.py                   # Window icon handling
├── textbox.py                # Text input widget
├── dropdown.py               # Dropdown widget
├── menu.py                   # Menu system
├── helpers.py                # Helper functions
└── async_logger.py           # Logging system
```

## Future Enhancements

- Drag-and-drop file support
- Custom text overlay with font selection
- Multiple watermark positions
- Transition effects between images
- Audio track support
- Batch export multiple aspect ratios
- Preset configurations

## License

For educational and personal use.

## Support

raydebra.gumroad.com
