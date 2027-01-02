# Art Slideshow Studio

A desktop application for creating and exporting video slideshows from JPEG, PNG, and BMP images. Perfect for showcasing digital art, tattoo designs, and other creative work.

## Demo

https://github.com/user-attachments/assets/dd36e42e-ece1-41c4-b27f-1a5155b85246

<img width="1296" height="836" alt="Screenshot 2027-01-02 081017" src="https://github.com/user-attachments/assets/19f2c7d7-693c-4ee2-a390-71d39d83731f" />
<img width="1298" height="832" alt="Screenshot 2027-01-02 081001" src="https://github.com/user-attachments/assets/d95ca676-59e4-4326-87b2-0948a81048dc" />
<img width="1295" height="835" alt="Screenshot 2027-01-02 080922" src="https://github.com/user-attachments/assets/231c44b9-6d53-469b-b2a4-638d5c703728" />
<img width="1295" height="841" alt="Screenshot 2027-01-02 081053" src="https://github.com/user-attachments/assets/8580abff-aa3a-4e9a-b6bc-4c1039703192" />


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
- Adjustable playback speed (0.5-30 FPS)
- Real-time preview with adjustable frame rate
- White or black background toggle
- Automatic image scaling and letterboxing

### Video Export
- Export to MP4 format
- Six aspect ratio options:
  - 1:1 (1080x1080) - Square format
  - 16:9 (1920x1080) - Widescreen format
  - 4:3 (1440x1080) - Standard format
  - 4:5 (1080x1350) - Portrait format
  - 2:3 (1080x1620) - Vertical format
  - 9:16 (1080x1920) - Vertical / short-form format
- Transition effects between images (17 total):
  - **None** - Instant cut between images
  - **Fade** - Fade to background color, then fade in next image
  - **Crossfade** - Smooth blend between images
  - **Slide** (Left/Right/Up/Down) - Next image slides in over the old image (`coverleft`/`coverright`/`coverup`/`coverdown`)
  - **Push** (Left/Right/Up/Down) - Next image pushes old image off screen (`slideleft`/`slideright`/`slideup`/`slidedown`)
  - **Wipe** (Left/Right/Up/Down) - Hard edge reveal transition (`wipeleft`/`wiperight`/`wipeup`/`wipedown`)
  - **Zoom In** - Next image zooms in from center (`zoomin`)
  - **Zoom Out** - Smooth fade fallback (FFmpeg's `xfade` filter has no built-in `zoomout` transition)
- Real-time export and preview progress bar (`0%–50%` image preparation, `50%–100%` live FFmpeg encoding via `-progress pipe:1`)
- Optional text overlay
- Optional watermark image
- Configurable background color
- High-quality output with FFmpeg

### User Interface
- **3D Background-Cutout Buttons** - Main screen (`Choose Folder`, `Choose Files`, `Clear Selections`, `FPS`, `Preview`) and preview view (`Play`, `Pause`, `Replay`, `Return`, `Export`) buttons render as live background cutouts with drop shadows, extruded 3D lips, and bevel highlights (`draw_3d_bg_cutout_button()`).
- **Press/Release Depression Feedback** - Clickable buttons visibly sink while held down and trigger on mouse release, canceling the click if you drag off the button.
- **Easy Window Resizing** - `ViewConstants.WINDOW_HEIGHT` in `view_constants.py` acts as the single source of truth for window, card, and button cutout dimensions.

## Installation

### Requirements
- Python 3.8+
- FFmpeg (bundled as `ffmpeg.exe` for `.exe` builds, or on system `PATH` for development)

### Python Dependencies
```bash
pip install -r requirements.txt
```
(`opencv-python`, `pillow>=10.0.0`, `glfw>=2.6.0`, `pyopengl>=3.1.6`, `numpy>=1.24.0`, `PyGLM`)

### FFmpeg Installation
- Windows: Download a static build from https://ffmpeg.org/download.html
- Add FFmpeg to your system `PATH` (or place a static `ffmpeg.exe` in the project root for PyInstaller builds)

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
   - Adjust FPS to desired speed (0.5-30) using +/- buttons or keyboard shortcuts
   - Toggle background color (White/Black) if needed
   - Select an aspect ratio (1:1, 16:9, 4:3, 4:5, 2:3, or 9:16)
   - Select transition effect from dropdown (None, Fade, Crossfade, Slide/Push/Wipe directions, or Zoom In/Out)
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

## Building a Windows `.exe` (PyInstaller)

The repository includes `Art Slideshow Studio.spec`, which creates a folder-based build (`dist\Art Slideshow Studio\Art Slideshow Studio.exe`) with:
- Bundled `assets/` (including `assets/icon.ico` for the executable icon)
- Bundled `ffmpeg.exe` from the project root (use a **static** Windows build with `libx264` so end users don't need FFmpeg DLLs on `PATH`)
- Bundled `glfw3.dll` via `collect_dynamic_libs('glfw')` plus a conda `Library\bin` fallback

```powershell
conda activate etsy_proj
pip install pyinstaller
pyinstaller "Art Slideshow Studio.spec" --clean
.\dist\Art Slideshow Studio\Art Slideshow Studio.exe
```

## Project Structure

```
etsy_proj/
├── app.py                        # Main application entry point & mouse press/release routing
├── Art Slideshow Studio.spec     # PyInstaller build configuration (assets, ffmpeg, glfw3.dll)
├── slideshow_view.py             # Main view with 3D cutout controls and preview playback
├── save_progress_view.py         # Export/preview progress bar overlay
├── eula_view.py                  # End User License Agreement view
├── view_manager.py               # Screen switching and shared background injection
├── image_loader.py               # Image loading and management
├── video_exporter.py             # FFmpeg xfade export & live progress parsing
├── slideshow_constants.py        # Configuration constants
├── view_constants.py             # Single source of truth for window/card layout constants
├── gui.py                        # OpenGL window setup
├── gl_wrapper.py                 # OpenGL wrapper
├── glfw_wrapper.py               # GLFW wrapper
├── render_text.py                # Text rendering (resets GL color state before drawing)
├── background.py                 # Background rendering
├── scrollbar.py                  # Scrollbar widget
├── icon.py                       # Window icon handling (uses resource_path)
├── textbox.py                    # Text input widget
├── dropdown.py                   # Dropdown widget
├── menu.py                       # Menu system
├── helpers.py                    # Drawing helpers including 3D background-cutout buttons
└── async_logger.py               # Logging system
```

## Technical Details

- **Preview**: Generates temporary video using FFmpeg to show exact export output with transitions
- **Video Export**: Uses FFmpeg's native `xfade` filter for transitions and `concat` for hard cuts (`TransitionType.NONE`), with `CREATE_NO_WINDOW` on Windows to prevent console flashes
- **Live Progress**: Parses FFmpeg's `-progress pipe:1 -nostats` (`out_time_us`) via `subprocess.Popen` to smoothly drive the progress bar from `50%` to `100%` after image preparation (`0%–50%`)
- **3D Button Cutouts**: `draw_bg_cutout_rect()` and `draw_3d_bg_cutout_button()` in `helpers.py` slice the live background texture and layer drop shadows, extruded lips, and bevel highlights that invert on press
- **Resource Resolution**: `helpers.resource_path()` handles both dev mode and PyInstaller `_MEIPASS` bundles for assets, icons, and `ffmpeg.exe`
- **Preview Playback**: Requires OpenCV (`cv2`) for video playback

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
