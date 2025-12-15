from typing import Optional, Tuple, Any
import glfw
from PIL import Image


class GLFWConstants:
    """GLFW constants for window hints and attributes."""

    # Window hints
    RESIZABLE = glfw.RESIZABLE  # Window resizable attribute
    VISIBLE = glfw.VISIBLE  # Window visible attribute
    DECORATED = glfw.DECORATED  # Window decorated attribute
    FOCUSED = glfw.FOCUSED  # Window focused attribute
    AUTO_ICONIFY = glfw.AUTO_ICONIFY  # Window auto iconify attribute
    FLOATING = glfw.FLOATING  # Window floating attribute
    MAXIMIZED = glfw.MAXIMIZED  # Window maximized attribute

    # Boolean values
    TRUE = glfw.TRUE  # Boolean true value
    FALSE = glfw.FALSE  # Boolean false value

    # Key actions
    PRESS = glfw.PRESS  # Key press action
    RELEASE = glfw.RELEASE  # Key release action
    REPEAT = glfw.REPEAT  # Key repeat action

    # Key constants
    KEY_BACKSPACE = glfw.KEY_BACKSPACE  # Backspace key
    KEY_ESCAPE = glfw.KEY_ESCAPE  # Escape key
    KEY_ENTER = glfw.KEY_ENTER  # Enter key

    # Numpad keys
    KEY_KP_0 = glfw.KEY_KP_0  # Numpad 0
    KEY_KP_1 = glfw.KEY_KP_1  # Numpad 1
    KEY_KP_2 = glfw.KEY_KP_2  # Numpad 2
    KEY_KP_3 = glfw.KEY_KP_3  # Numpad 3
    KEY_KP_4 = glfw.KEY_KP_4  # Numpad 4
    KEY_KP_5 = glfw.KEY_KP_5  # Numpad 5
    KEY_KP_6 = glfw.KEY_KP_6  # Numpad 6
    KEY_KP_7 = glfw.KEY_KP_7  # Numpad 7
    KEY_KP_8 = glfw.KEY_KP_8  # Numpad 8
    KEY_KP_9 = glfw.KEY_KP_9  # Numpad 9
    KEY_KP_DECIMAL = glfw.KEY_KP_DECIMAL  # Numpad decimal point


# Modifier key constants
MOD_SHIFT = glfw.MOD_SHIFT  # Shift modifier key
MOD_CONTROL = glfw.MOD_CONTROL  # Control modifier key


def init() -> bool:
    """Initialize the GLFW library.

    Returns
    -------
    bool
        True if initialization succeeded, False otherwise.

    Notes
    -----
    This function must be called before any other GLFW function.
    """
    return glfw.init()


def terminate() -> None:
    """Terminate the GLFW library.

    Notes
    -----
    This function destroys all remaining windows and cursors, restores any modified
    gamma ramps and frees any other allocated resources. Once this function is called,
    you must initialize GLFW again before using any GLFW functions.
    """
    glfw.terminate()


def window_hint(hint: int, value: int) -> None:
    """Set a window creation hint.

    Parameters
    ----------
    hint : int
        The window hint to set (e.g., GLFWConstants.RESIZABLE).
    value : int
        The new value of the hint (e.g., GLFWConstants.TRUE).

    Notes
    -----
    Window hints are set before window creation and affect the next window created.
    """
    glfw.window_hint(hint, value)


def create_window(width: int, height: int, title: str,
                  monitor: Optional[Any] = None,
                  share: Optional[Any] = None) -> Optional[Any]:
    """Create a window and its associated OpenGL context.

    Parameters
    ----------
    width : int
        The desired width, in screen coordinates, of the window.
    height : int
        The desired height, in screen coordinates, of the window.
    title : str
        The initial window title.
    monitor : Optional[Any], default=None
        The monitor to use for fullscreen mode, or None for windowed mode.
    share : Optional[Any], default=None
        The window whose context to share resources with, or None.

    Returns
    -------
    Optional[Any]
        The handle of the created window, or None if window creation failed.
    """
    return glfw.create_window(width, height, title, monitor, share)


def make_context_current(window: Any) -> None:
    """Make the OpenGL context of the specified window current.

    Parameters
    ----------
    window : Any
        The window whose context to make current.

    Notes
    -----
    A context can only be made current on a single thread at a time and each thread
    can have only a single current context at a time.
    """
    glfw.make_context_current(window)


def window_should_close(window: Any) -> bool:
    """Check if the specified window should close.

    Parameters
    ----------
    window : Any
        The window to query.

    Returns
    -------
    bool
        True if the window should close, False otherwise.

    Notes
    -----
    This flag is set when the user attempts to close the window (e.g., by clicking
    the close button).
    """
    return glfw.window_should_close(window)


def poll_events() -> None:
    """Process all pending events.

    Notes
    -----
    This function processes only those events that are already in the event queue
    and then returns immediately. Processing events will cause the window and input
    callbacks associated with those events to be called.
    """
    glfw.poll_events()


def swap_buffers(window: Any) -> None:
    """Swap the front and back buffers of the specified window.

    Parameters
    ----------
    window : Any
        The window whose buffers to swap.

    Notes
    -----
    When rendering with OpenGL, you typically render to the back buffer while
    the front buffer is displayed. This function swaps them.
    """
    glfw.swap_buffers(window)


def get_window_size(window: Any) -> Tuple[int, int]:
    """Get the size of the content area of the specified window.

    Parameters
    ----------
    window : Any
        The window to query.

    Returns
    -------
    Tuple[int, int]
        A tuple containing (width, height) in screen coordinates.
    """
    return glfw.get_window_size(window)


def set_window_icon(window: Any, count: int, images: list) -> None:
    """Set the icon for the specified window.

    Parameters
    ----------
    window : Any
        The window whose icon to set.
    count : int
        The number of images in the array.
    images : list
        List of PIL Image objects to use as window icons.

    Notes
    -----
    The images should be in RGBA format. GLFW will select the most appropriate
    size for the platform.
    """
    glfw.set_window_icon(window, count=count, images=images)

def get_cursor_pos(window: Any) -> Tuple[float, float]:
    """Get the position of the cursor relative to the window.

    Parameters
    ----------
    window : Any
        The window to query.

    Returns
    -------
    Tuple[float, float]
        The cursor x and y position relative to the upper-left corner of the window.

    Notes
    -----
    The cursor position is in screen coordinates relative to the upper-left corner
    of the window content area.
    """
    return glfw.get_cursor_pos(window)

def set_window_size_callback(window: Any, callback: Any) -> None:
    """Set the size callback for the specified window.

    Parameters
    ----------
    window : Any
        The window whose callback to set.
    callback : Any
        The new callback function, or None to remove the current callback.

    Notes
    -----
    The callback function receives the window and the new width and height in screen coordinates.
    """
    glfw.set_window_size_callback(window, callback)

def set_mouse_button_callback(window: Any, callback: Any) -> None:
    """Set the mouse button callback for the specified window.

    Parameters
    ----------
    window : Any
        The window whose callback to set.
    callback : Any
        The new callback function, or None to remove the current callback.

    Notes
    -----
    The callback function receives the window, button, action, and modifier bits.
    """
    glfw.set_mouse_button_callback(window, callback)

def set_cursor_pos_callback(window: Any, callback: Any) -> None:
    """Set the cursor position callback for the specified window.

    Parameters
    ----------
    window : Any
        The window whose callback to set.
    callback : Any
        The new callback function, or None to remove the current callback.

    Notes
    -----
    The callback function receives the window and the new cursor x and y positions.
    """
    glfw.set_cursor_pos_callback(window, callback)

def set_scroll_callback(window: Any, callback: Any) -> None:
    """Set the scroll callback for the specified window.

    Parameters
    ----------
    window : Any
        The window whose callback to set.
    callback : Any
        The new callback function, or None to remove the current callback.

    Notes
    -----
    The callback function receives the window and the scroll offset along x and y axes.
    """
    glfw.set_scroll_callback(window, callback)

def set_key_callback(window: Any, callback: Any) -> None:
    """Set the key callback for the specified window.

    Parameters
    ----------
    window : Any
        The window whose callback to set.
    callback : Any
        The new callback function, or None to remove the current callback.

    Notes
    -----
    The callback function receives the window, key, scancode, action, and modifier bits.
    """
    glfw.set_key_callback(window, callback)

def get_clipboard_string(window: Any) -> str:
    """Get the clipboard contents as a string.

    Parameters
    ----------
    window : Any
        The window to query.

    Returns
    -------
    str
        The clipboard contents as a UTF-8 string, or empty string if clipboard is empty.
    """
    try:
        return glfw.get_clipboard_string(window) or ""
    except Exception:
        return ""

def set_clipboard_string(window: Any, string: str) -> None:
    """Set the clipboard contents to a string.

    Parameters
    ----------
    window : Any
        The window to use.
    string : str
        The UTF-8 string to set as clipboard contents.
    """
    try:
        glfw.set_clipboard_string(window, string)
    except Exception:
        pass

def set_drop_callback(window: Any, callback: Any) -> None:
    """Set the file drop callback for the specified window.

    Parameters
    ----------
    window : Any
        The window whose callback to set.
    callback : Any
        The new callback function, or None to remove the current callback.

    Notes
    -----
    The callback function receives the window and a list of file paths.
    """
    glfw.set_drop_callback(window, callback)
