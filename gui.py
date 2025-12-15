import sys
import math
import numpy as np
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional, Tuple, Callable, Dict, Any
import os
import json
from pathlib import Path
import threading
import time
import sqlite3
import platform
import ctypes
import gl_wrapper as gl
from gl_wrapper import GLConstants
import glfw_wrapper as glfw
from glfw_wrapper import GLFWConstants
from view_constants import ViewConstants

# Make app DPI-aware on Windows to prevent OS bitmap scaling
if platform.system() == 'Windows':
    try:
        # Per-monitor DPI awareness (Windows 8.1+)
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            # System DPI awareness (fallback for older Windows)
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass  # DPI awareness not available

class ColorPalette:
    """RGBA color constants for UI elements."""
    APP_BG = (1, 1, 1, 1)

class AppWindowConstants(Enum):
    APP_NAME = ViewConstants.APP_NAME.value
    WINDOW_WIDTH = ViewConstants.WINDOW_WIDTH.value
    WINDOW_HEIGHT = ViewConstants.WINDOW_HEIGHT.value

    # glfw.window_hint(hint=..., value=...) - Window creation hints
    hint = GLFWConstants.RESIZABLE  # Options: [RESIZABLE, VISIBLE, DECORATED, FOCUSED, AUTO_ICONIFY, FLOATING, MAXIMIZED]
    value = GLFWConstants.FALSE  # Options: [TRUE, FALSE]

    # gl.clear(mask=...) - Buffer clear mask
    mask = GLConstants.COLOR_BUFFER_BIT  # Options: [COLOR_BUFFER_BIT, DEPTH_BUFFER_BIT, STENCIL_BUFFER_BIT]

    # gl.matrix_mode(mode=...) - Matrix mode for projection setup
    mode = GLConstants.PROJECTION  # Options: [PROJECTION, MODELVIEW]

class AppWindow:
    """Handles GLFW window creation and OpenGL context setup."""

    def __init__(self):
        """Initialize GLFW window and OpenGL context."""
        self.window = self.initialize_glfw()
        self.apply_color_scheme()

    def initialize_glfw(self):
        """Initialize GLFW and create window.

        Returns
        -------
        Any
            GLFW window handle.
        """
        glfw.init()
        w, h = AppWindowConstants.WINDOW_WIDTH.value, AppWindowConstants.WINDOW_HEIGHT.value
        glfw.window_hint(hint=AppWindowConstants.hint.value, value=AppWindowConstants.value.value)
        win = glfw.create_window(w, h, AppWindowConstants.APP_NAME.value, None, None)
        if not win:
            glfw.terminate()

        glfw.make_context_current(win)
        self.setup_projection_matrix()

        return win

    def setup_projection_matrix(self):
        """Set up OpenGL projection matrix."""
        gl.matrix_mode(mode=AppWindowConstants.mode.value)
        gl.load_identity()
        gl.ortho(-1, 1, -1, 1, -1, 1)  # normalized device coordinates

    def apply_color_scheme(self):
        """Apply the current color scheme to the OpenGL context."""
        gl.clear_color(*ColorPalette.APP_BG)

    def prepare_frame(self):
        """Prepare for rendering a new frame.

        Clears buffers and sets up coordinate system.

        Returns
        -------
        bool
            True if frame should be rendered, False if window is minimized.
        """
        # Get window size for coordinate conversion
        ww, wh = glfw.get_window_size(self.window)

        # Skip rendering if window is minimized (width or height is 0)
        if ww == 0 or wh == 0:
            return False

        gl.clear(mask=AppWindowConstants.mask.value)

        # Set up pixel coordinates (origin at top-left)
        gl.matrix_mode(mode=AppWindowConstants.mode.value)
        gl.load_identity()
        gl.ortho(0, ww, wh, 0, -1, 1)

        return True


