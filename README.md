# Art Slideshow Studio

A desktop application for creating and exporting video slideshows from JPEG images. Perfect for showcasing digital art, tattoo designs, and other creative work.

## Features

### Image Management
- **All from Folder** - Add all images from a selected folder
- **Pick Files** - Add individual image files (supports multi-select with Ctrl+Click)
- **Clear All** - Remove all loaded images and start fresh
- **Drag & Drop** - Drag files or folders directly onto the window
- **Additive Loading** - Both buttons ADD to your collection (no overwriting)
- **Duplicate Prevention** - Same image won't be added twice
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
- Transition effects between images (17 total):
  - **None** - Instant cut between images
  - **Fade** - Fade to background color, then fade in next image
  - **Crossfade** - Smooth blend between images
  - **Slide** (Left/Right/Up/Down) - Next image slides in while old image stays
  - **Push** (Left/Right/Up/Down) - Next image pushes old image off screen
  - **Wipe** (Left/Right/Up/Down) - Hard edge reveal transition
  - **Zoom In** - Next image zooms in from center
  - **Zoom Out** - Current image zooms out revealing next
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
pip install pillow glfw pyopengl numpy opencv-python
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
- `N` - Next image
- `B` - Previous image
- `S` - Toggle shuffle
- `L` - Toggle loop
- `+` - Increase FPS
- `-` - Decrease FPS
- `ESC` - Exit application

### Controls

**Row 1 (Playback):**
- **Preview** - Generate and play video preview with transitions
- **Previous** - Go to previous image
- **Next** - Go to next image
- **Shuffle: ON/OFF** - Toggle random playback order
- **Loop: ON/OFF** - Toggle continuous playback
- **Transition:** Dropdown - Select from 17 transition effects (None, Fade, Crossfade, Slide/Push/Wipe directions, Zoom In/Out)

**Row 2 (File Management):**
- **BG: White/Black** - Toggle background color
- **All from Folder** - Add all images from a folder to your collection
- **Pick Files** - Select and add individual image files
- **Clear All** - Remove all loaded images
- **Export Video** - Export slideshow to MP4
- **-** button - Decrease playback speed
- **FPS: N** - Current playback speed display
- **+** button - Increase playback speed

**Transition Effects:**
- Transitions are generated using FFmpeg's xfade filter
- Preview generates a temporary video file to show exact export output
- Transition duration: 0.5 seconds (default)

### Exporting Videos

1. **Build your image collection:**
   - Click "All from Folder" to add all images from a folder
   - Click "Pick Files" to add individual images (use Ctrl+Click for multiple)
   - Use both buttons to combine images from different sources
   - Click "Clear All" if you want to start over

2. **Configure your slideshow:**
   - Adjust FPS to desired speed (1-30) using +/- buttons or keyboard shortcuts
   - Toggle background color (White/Black) if needed
   - Select transition effect from dropdown (None, Fade, Crossfade, or Slide variations)
   - Click Preview to generate temporary video and see exact export output with transitions

3. **Export:**
   - Click "Export Video"
   - Choose save location
   - Monitor progress bar showing export status
   - Wait for export to complete (transitions will add extra frames to video)
   - Export runs in background - you can see real-time progress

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

## Technical Details

- **Preview**: Generates temporary video using FFmpeg to show exact export output with transitions
- **Video Export**: Uses FFmpeg's native xfade filter for transitions, ensuring consistent, high-quality output
- **Transition Processing**: All 17 transitions are handled by FFmpeg, providing professional-quality effects
- **Preview Playback**: Requires OpenCV (cv2) for video playback

## Future Enhancements

- Drag-and-drop file support (partially implemented)
- Custom text overlay with font selection
- Multiple watermark positions
- Adjustable transition duration
- Audio track support
- Batch export multiple aspect ratios
- Preset configurations
- Additional transition effects

## License

For educational and personal use.

## Support

raydebra.gumroad.com
