from typing import Optional, List, Any
from enum import Enum
from PIL import Image
import numpy as np
from OpenGL.GL import (
    GL_ALPHA_TEST,
    GL_BLEND,
    GL_CLIP_DISTANCE0,
    GL_COLOR_LOGIC_OP,
    GL_CULL_FACE,
    GL_DEBUG_OUTPUT,
    GL_DEBUG_OUTPUT_SYNCHRONOUS,
    GL_DEPTH_CLAMP,
    GL_DEPTH_TEST,
    GL_DITHER,
    GL_FRAMEBUFFER_SRGB,
    GL_LINE_SMOOTH,
    GL_MULTISAMPLE,
    GL_POLYGON_OFFSET_FILL,
    GL_POLYGON_OFFSET_LINE,
    GL_POLYGON_OFFSET_POINT,
    GL_POLYGON_SMOOTH,
    GL_PRIMITIVE_RESTART,
    GL_PRIMITIVE_RESTART_FIXED_INDEX,
    GL_RASTERIZER_DISCARD,
    GL_SAMPLE_ALPHA_TO_COVERAGE,
    GL_SAMPLE_ALPHA_TO_ONE,
    GL_SAMPLE_COVERAGE,
    GL_SAMPLE_SHADING,
    GL_SAMPLE_MASK,
    GL_SCISSOR_TEST,
    GL_STENCIL_TEST,
    GL_TEXTURE_CUBE_MAP_SEAMLESS,
    GL_PROGRAM_POINT_SIZE,
    GL_ZERO,
    GL_ONE,
    GL_SRC_COLOR,
    GL_ONE_MINUS_SRC_COLOR,
    GL_DST_COLOR,
    GL_ONE_MINUS_DST_COLOR,
    GL_DST_ALPHA,
    GL_ONE_MINUS_DST_ALPHA,
    GL_CONSTANT_COLOR,
    GL_ONE_MINUS_CONSTANT_COLOR,
    GL_CONSTANT_ALPHA,
    GL_ONE_MINUS_CONSTANT_ALPHA,
    GL_SRC_ALPHA_SATURATE,
    GL_SRC1_COLOR,
    GL_ONE_MINUS_SRC1_COLOR,
    GL_SRC1_ALPHA,
    GL_ONE_MINUS_SRC1_ALPHA,
    GL_LINE_SMOOTH_HINT,
    GL_POLYGON_SMOOTH_HINT,
    GL_TEXTURE_COMPRESSION_HINT,
    GL_FRAGMENT_SHADER_DERIVATIVE_HINT,
    GL_FASTEST,
    GL_NICEST,
    GL_DONT_CARE,
    glEnable,

)

from OpenGL.GL import (
        glAlphaFunc,
        glBegin,
        glBindTexture,
        glBlendFunc,
        glClear,
        glClearColor,
        glClearStencil,
        glColor3f,
        glColor4f,
        glColorMask,
        glDisable,
        glEnable,
        glEnd,
        glGenTextures,
        glHint,
        glLineWidth,
        glLoadIdentity,
        glMatrixMode,
        glOrtho,
        glStencilFunc,
        glStencilMask,
        glStencilOp,
        glTexCoord2f,
        glTexImage2D,
        glTexParameteri,
        glVertex2f,
        glViewport,
        glGenerateMipmap,
        glDeleteTextures,
        glScissor,
        glPushMatrix,
        glPopMatrix,
        glTranslatef,
        GL_COLOR_BUFFER_BIT,
        GL_STENCIL_BUFFER_BIT,
        GL_MODELVIEW,
        GL_PROJECTION,
        GL_QUADS,
        GL_TRIANGLES,
        GL_TRIANGLE_FAN,
        GL_LINE_LOOP,
        GL_LINES,
        GL_POINTS,
        GL_LINEAR,
        GL_TEXTURE_2D,
        GL_RGBA,
        GL_UNSIGNED_BYTE,
        GL_TEXTURE_MIN_FILTER,
        GL_TEXTURE_MAG_FILTER,
        GL_NEAREST,
        GL_LINEAR_MIPMAP_LINEAR,
        GL_REPEAT,
        GL_CLAMP_TO_EDGE,
        GL_RGB,
        GL_UNSIGNED_INT,
        GL_SRC_ALPHA,
        GL_ONE_MINUS_SRC_ALPHA,
        GL_BLEND,
        GL_TEXTURE_WRAP_S,
        GL_TEXTURE_WRAP_T,
        GL_TEXTURE0,
        GL_ALWAYS,
        GL_NEVER,
        GL_LESS,
        GL_LEQUAL,
        GL_GREATER,
        GL_GEQUAL,
        GL_EQUAL,
        GL_NOTEQUAL,
        GL_KEEP,
        GL_REPLACE,
        GL_INCR,
        GL_INCR_WRAP,
        GL_DECR,
        GL_DECR_WRAP,
        GL_INVERT,
        GL_TRUE,
        GL_FALSE,
    )


class GLConstants:
    """OpenGL constants organized by function and parameter.

    Each constant is grouped under the function(s) it's used with, making it easier
    to find available options for each OpenGL function argument.
    """

    # ============================================================================
    # gl.enable(cap=...) / gl.disable(cap=...)
    # Options for the 'cap' parameter - OpenGL capabilities that can be toggled
    # ============================================================================
    
    # --- Texturing ---
    TEXTURE_2D = GL_TEXTURE_2D  # Enable 2D texturing
    TEXTURE_CUBE_MAP_SEAMLESS = GL_TEXTURE_CUBE_MAP_SEAMLESS  # Enable seamless cubemap sampling

    # --- Blending ---
    BLEND = GL_BLEND  # Enable color blending

    # --- Depth ---
    DEPTH_TEST = GL_DEPTH_TEST  # Enable depth buffer comparisons
    DEPTH_CLAMP = GL_DEPTH_CLAMP  # Enable depth clamping

    # --- Stencil ---
    STENCIL_TEST = GL_STENCIL_TEST  # Enable stencil testing

    # --- Alpha ---
    ALPHA_TEST = GL_ALPHA_TEST  # Enable alpha testing (legacy)

    # --- Scissor ---
    SCISSOR_TEST = GL_SCISSOR_TEST  # Enable scissor testing

    # --- Face Culling ---
    CULL_FACE = GL_CULL_FACE  # Enable backface culling

    # --- Polygon Offset ---
    POLYGON_OFFSET_FILL = GL_POLYGON_OFFSET_FILL  # Enable polygon offset for filled polygons
    POLYGON_OFFSET_LINE = GL_POLYGON_OFFSET_LINE  # Enable polygon offset for lines
    POLYGON_OFFSET_POINT = GL_POLYGON_OFFSET_POINT  # Enable polygon offset for points

    # --- Antialiasing/Smoothing ---
    LINE_SMOOTH = GL_LINE_SMOOTH  # Enable line antialiasing
    POLYGON_SMOOTH = GL_POLYGON_SMOOTH  # Enable polygon antialiasing

    # --- Multisampling ---
    MULTISAMPLE = GL_MULTISAMPLE  # Enable multisampling
    SAMPLE_ALPHA_TO_COVERAGE = GL_SAMPLE_ALPHA_TO_COVERAGE  # Enable alpha to coverage
    SAMPLE_ALPHA_TO_ONE = GL_SAMPLE_ALPHA_TO_ONE  # Enable alpha to one
    SAMPLE_COVERAGE = GL_SAMPLE_COVERAGE  # Enable sample coverage
    SAMPLE_SHADING = GL_SAMPLE_SHADING  # Enable sample shading
    SAMPLE_MASK = GL_SAMPLE_MASK  # Enable sample mask

    # --- Other ---
    CLIP_DISTANCE0 = GL_CLIP_DISTANCE0  # Enable user clipping plane 0
    COLOR_LOGIC_OP = GL_COLOR_LOGIC_OP  # Enable logical operations
    DITHER = GL_DITHER  # Enable dithering
    FRAMEBUFFER_SRGB = GL_FRAMEBUFFER_SRGB  # Enable sRGB framebuffer
    PRIMITIVE_RESTART = GL_PRIMITIVE_RESTART  # Enable primitive restart
    PRIMITIVE_RESTART_FIXED_INDEX = GL_PRIMITIVE_RESTART_FIXED_INDEX  # Enable primitive restart with fixed index
    RASTERIZER_DISCARD = GL_RASTERIZER_DISCARD  # Discard primitives before rasterization
    PROGRAM_POINT_SIZE = GL_PROGRAM_POINT_SIZE  # Enable program-defined point size
    DEBUG_OUTPUT = GL_DEBUG_OUTPUT  # Enable debug output
    DEBUG_OUTPUT_SYNCHRONOUS = GL_DEBUG_OUTPUT_SYNCHRONOUS  # Enable synchronous debug output

    # ============================================================================
    # gl.blend(sfactor=..., dfactor=...)
    # Options for blend source and destination factors
    # Used to control how source and destination colors are combined
    # ============================================================================

    ZERO = GL_ZERO  # Factor (0,0,0,0)
    ONE = GL_ONE  # Factor (1,1,1,1)
    SRC_COLOR = GL_SRC_COLOR  # Factor (Rs,Gs,Bs,As) - source color
    ONE_MINUS_SRC_COLOR = GL_ONE_MINUS_SRC_COLOR  # Factor (1-Rs,1-Gs,1-Bs,1-As)
    DST_COLOR = GL_DST_COLOR  # Factor (Rd,Gd,Bd,Ad) - destination color
    ONE_MINUS_DST_COLOR = GL_ONE_MINUS_DST_COLOR  # Factor (1-Rd,1-Gd,1-Bd,1-Ad)
    SRC_ALPHA = GL_SRC_ALPHA  # Factor (As,As,As,As) - source alpha (most common for sfactor)
    ONE_MINUS_SRC_ALPHA = GL_ONE_MINUS_SRC_ALPHA  # Factor (1-As,1-As,1-As,1-As) (most common for dfactor)
    DST_ALPHA = GL_DST_ALPHA  # Factor (Ad,Ad,Ad,Ad) - destination alpha
    ONE_MINUS_DST_ALPHA = GL_ONE_MINUS_DST_ALPHA  # Factor (1-Ad,1-Ad,1-Ad,1-Ad)
    CONSTANT_COLOR = GL_CONSTANT_COLOR  # Factor from glBlendColor
    ONE_MINUS_CONSTANT_COLOR = GL_ONE_MINUS_CONSTANT_COLOR  # Factor (1 - blend color)
    CONSTANT_ALPHA = GL_CONSTANT_ALPHA  # Alpha from glBlendColor
    ONE_MINUS_CONSTANT_ALPHA = GL_ONE_MINUS_CONSTANT_ALPHA  # (1 - blend alpha)
    SRC_ALPHA_SATURATE = GL_SRC_ALPHA_SATURATE  # min(As, 1-Ad) - for antialiased polygons
    SRC1_COLOR = GL_SRC1_COLOR  # Second source color (dual-source blending)
    ONE_MINUS_SRC1_COLOR = GL_ONE_MINUS_SRC1_COLOR  # (1 - second source color)
    SRC1_ALPHA = GL_SRC1_ALPHA  # Second source alpha (dual-source blending)
    ONE_MINUS_SRC1_ALPHA = GL_ONE_MINUS_SRC1_ALPHA  # (1 - second source alpha)

    # ============================================================================
    # gl.stencil_func(func=...) / gl.alpha_func(func=...)
    # Options for comparison function parameter
    # Determines how values are compared in stencil/alpha tests
    # ============================================================================

    ALWAYS = GL_ALWAYS  # Test always passes
    NEVER = GL_NEVER  # Test never passes
    LESS = GL_LESS  # Test passes if (ref & mask) < (stencil & mask)
    LEQUAL = GL_LEQUAL  # Test passes if (ref & mask) <= (stencil & mask)
    GREATER = GL_GREATER  # Test passes if (ref & mask) > (stencil & mask)
    GEQUAL = GL_GEQUAL  # Test passes if (ref & mask) >= (stencil & mask)
    EQUAL = GL_EQUAL  # Test passes if (ref & mask) == (stencil & mask)
    NOTEQUAL = GL_NOTEQUAL  # Test passes if (ref & mask) != (stencil & mask)

    # ============================================================================
    # gl.stencil_op(sfail=..., dpfail=..., dppass=...)
    # Options for stencil operation parameters
    # Specifies what action to take based on stencil/depth test results
    # ============================================================================

    KEEP = GL_KEEP  # Keep current stencil value (no change)
    # ZERO already defined above in blend factors section
    REPLACE = GL_REPLACE  # Replace stencil value with reference value
    INCR = GL_INCR  # Increment stencil value (clamp at max)
    INCR_WRAP = GL_INCR_WRAP  # Increment stencil value (wrap to 0 at max)
    DECR = GL_DECR  # Decrement stencil value (clamp at 0)
    DECR_WRAP = GL_DECR_WRAP  # Decrement stencil value (wrap to max at 0)
    INVERT = GL_INVERT  # Bitwise invert stencil value

    # ============================================================================
    # gl.bind_texture(target=...) / gl.tex_image_2d(target=...) / gl.tex_parameteri(target=...)
    # Options for texture target parameter
    # Specifies which texture type to operate on
    # ============================================================================

    # TEXTURE_2D already defined above in capabilities section

    # ============================================================================
    # gl.tex_parameteri(pname=...)
    # Options for texture parameter name
    # Specifies which texture parameter to set
    # ============================================================================

    TEXTURE_MIN_FILTER = GL_TEXTURE_MIN_FILTER  # Texture minification filter
    TEXTURE_MAG_FILTER = GL_TEXTURE_MAG_FILTER  # Texture magnification filter
    TEXTURE_WRAP_S = GL_TEXTURE_WRAP_S  # Texture wrapping mode for S coordinate
    TEXTURE_WRAP_T = GL_TEXTURE_WRAP_T  # Texture wrapping mode for T coordinate

    # ============================================================================
    # gl.tex_parameteri(param=...) - when pname is GL_TEXTURE_MIN_FILTER or GL_TEXTURE_MAG_FILTER
    # Options for texture filter values
    # Specifies how textures are sampled
    # ============================================================================

    LINEAR = GL_LINEAR  # Linear interpolation (smooth)
    NEAREST = GL_NEAREST  # Nearest neighbor (sharp/blocky)
    LINEAR_MIPMAP_LINEAR = GL_LINEAR_MIPMAP_LINEAR  # Trilinear filtering

    # ============================================================================
    # gl.tex_parameteri(param=...) - when pname is GL_TEXTURE_WRAP_S or GL_TEXTURE_WRAP_T
    # Options for texture wrap values
    # Specifies how textures behave outside [0,1] UV coordinates
    # ============================================================================

    REPEAT = GL_REPEAT  # Tile the texture
    CLAMP_TO_EDGE = GL_CLAMP_TO_EDGE  # Stretch edge pixels

    # ============================================================================
    # gl.tex_image_2d(internalformat=..., format=...)
    # Options for pixel format parameters
    # Specifies color channel configuration
    # ============================================================================

    RGB = GL_RGB  # 3 channels (red, green, blue)
    RGBA = GL_RGBA  # 4 channels (red, green, blue, alpha)

    # ============================================================================
    # gl.tex_image_2d(type=...)
    # Options for pixel data type parameter
    # Specifies how pixel data is stored
    # ============================================================================

    UNSIGNED_BYTE = GL_UNSIGNED_BYTE  # 8 bits per channel (0-255)
    UNSIGNED_INT = GL_UNSIGNED_INT  # 32 bits per channel

    # ============================================================================
    # gl.active_texture(texture=...)
    # Options for texture unit parameter
    # Specifies which texture unit to make active
    # ============================================================================

    TEXTURE0 = GL_TEXTURE0  # Texture unit 0

    # ============================================================================
    # gl.clear(mask=...)
    # Options for buffer bit mask parameter (can be OR'd together)
    # Specifies which buffers to clear
    # ============================================================================

    COLOR_BUFFER_BIT = GL_COLOR_BUFFER_BIT  # Clear color buffer
    STENCIL_BUFFER_BIT = GL_STENCIL_BUFFER_BIT  # Clear stencil buffer

    # ============================================================================
    # gl.matrix_mode(mode=...)
    # Options for matrix mode parameter
    # Specifies which matrix stack to operate on
    # ============================================================================

    PROJECTION = GL_PROJECTION  # Projection matrix
    MODELVIEW = GL_MODELVIEW  # Modelview matrix

    # ============================================================================
    # gl.begin(mode=...)
    # Options for primitive mode parameter
    # Specifies what kind of primitive to draw
    # ============================================================================

    QUADS = GL_QUADS  # Quadrilaterals (4 vertices per primitive)
    TRIANGLES = GL_TRIANGLES  # Triangles (3 vertices per primitive)
    TRIANGLE_FAN = GL_TRIANGLE_FAN  # Triangle fan
    LINE_LOOP = GL_LINE_LOOP  # Connected line loop
    LINES = GL_LINES  # Individual lines (2 vertices per primitive)
    POINTS = GL_POINTS  # Individual points (1 vertex per primitive)

    # ============================================================================
    # Boolean values (used in glColorMask and other functions)
    # ============================================================================

    TRUE = GL_TRUE  # OpenGL true value
    FALSE = GL_FALSE  # OpenGL false value

    # ============================================================================
    # gl.hint(target=...)
    # Options for hint target parameter
    # Specifies which rendering behavior to provide hints for
    # ============================================================================

    LINE_SMOOTH_HINT = GL_LINE_SMOOTH_HINT  # Hint for line antialiasing quality
    POLYGON_SMOOTH_HINT = GL_POLYGON_SMOOTH_HINT  # Hint for polygon antialiasing quality
    TEXTURE_COMPRESSION_HINT = GL_TEXTURE_COMPRESSION_HINT  # Hint for texture compression quality/speed
    FRAGMENT_SHADER_DERIVATIVE_HINT = GL_FRAGMENT_SHADER_DERIVATIVE_HINT  # Hint for fragment shader derivative accuracy

    # ============================================================================
    # gl.hint(mode=...)
    # Options for hint mode parameter
    # Specifies the quality vs. performance tradeoff preference
    # ============================================================================

    FASTEST = GL_FASTEST  # Prefer performance over quality
    NICEST = GL_NICEST  # Prefer quality over performance
    DONT_CARE = GL_DONT_CARE  # No preference (let implementation decide)

def enable(cap: int) -> None:
    '''
    Args:
    cap: Specifies a symbolic constant indicating a GL capability.

    Note:
    index: Specifies the index of the switch to disable (for glEnablei and glDisablei only).

    Description
    glEnable and glDisable enable and disable various capabilities. Use glIsEnabled or glGet to determine the current setting of any capability.
    The initial value for each capability with the exception of GL_DITHER and GL_MULTISAMPLE is GL_FALSE. The initial value for GL_DITHER and GL_MULTISAMPLE is GL_TRUE.
    Both glEnable and glDisable take a single argument, cap, which can assume one of the following values:
    Some of the GL's capabilities are indexed. glEnablei and glDisablei enable and disable indexed capabilities.

    Errors
    GL_INVALID_ENUM is generated if cap is not one of the values listed previously.
    GL_INVALID_VALUE is generated by glEnablei and glDisablei if index is greater than or equal to the number of indexed capabilities for cap.

    Notes
    GL_PRIMITIVE_RESTART is available only if the GL version is 3.1 or greater.
    GL_TEXTURE_CUBE_MAP_SEAMLESS is available only if the GL version is 3.2 or greater.
    GL_PRIMITIVE_RESTART_FIXED_INDEX is available only if the GL version is 4.3 or greater.
    GL_DEBUG_OUTPUT and GL_DEBUG_OUTPUT_SYNCHRONOUS are available only if the GL version is 4.3 or greater.
    Any token accepted by glEnable or glDisable is also accepted by glEnablei and glDisablei, but if the capability is not indexed, the maximum value that index may take is zero.
    In general, passing an indexed capability to glEnable or glDisable will enable or disable that capability for all indices, resepectively.

    Associated Gets
    glIsEnabled
    glGet

    Version Support
    OpenGL Version
    Function / Feature Name	2.0	2.1	3.0	3.1	3.2	3.3	4.0	4.1	4.2	4.3	4.4	4.5
    glDisable	✔	✔	✔	✔	✔	✔	✔	✔	✔	✔	✔	✔
    glDisablei	-	-	✔	✔	✔	✔	✔	✔	✔	✔	✔	✔
    glEnable	✔	✔	✔	✔	✔	✔	✔	✔	✔	✔	✔	✔
    glEnablei	-	-	✔	✔	✔	✔	✔	✔	✔	✔	✔	✔
    See Also
    glActiveTexture, glBlendFunc, glCullFace, glDepthFunc, glDepthRange, glGet, glIsEnabled, glLineWidth, glLogicOp, glPointSize, glPolygonMode, glPolygonOffset, glSampleCoverage, glScissor, glStencilFunc, glStencilOp, glTexImage1D, glTexImage2D, glTexImage3D
    '''
    glEnable(cap)

def blend(sfactor: int, dfactor: int) -> None:
    '''
    Args:
    sfactor: Specifies how the source color components are scaled. Initial value is GL_ONE.
    dfactor: Specifies how the destination color components are scaled. Initial value is GL_ZERO.

    Note:
    buf: For glBlendFunci only, specifies the index of the draw buffer for which to set the blend function.

    Description:
    Blends incoming (source) RGBA values with existing framebuffer (destination) RGBA values using configurable scale factors.
    Blending is initially disabled - use glEnable(GL_BLEND) to enable.
    glBlendFunc applies to all draw buffers. glBlendFunci applies to a single draw buffer specified by buf.
    sfactor and dfactor determine how source and destination colors are scaled before combining.
    Final blended color: Rd=min(kR,Rs*sR+Rd*dR), Gd=min(kG,Gs*sG+Gd*dG), Bd=min(kB,Bs*sB+Bd*dB), Ad=min(kA,As*sA+Ad*dA)
    Blending arithmetic is not precisely specified due to imprecise integer color representation.

    Common Blend Modes:
    Standard transparency: (GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA) - Requires primitives sorted back-to-front. Most common for UI elements and transparent objects.
    Additive blending: (GL_ONE, GL_ONE) - Adds source and destination colors. Used for glow effects, particle systems, light accumulation.
    Multiplicative blending: (GL_DST_COLOR, GL_ZERO) - Multiplies source by destination. Used for shadows, darkening effects.
    Antialiased polygon rendering: (GL_SRC_ALPHA_SATURATE, GL_ONE) - Requires destination alpha buffer and front-to-back sorting. Prevents over-saturation.

    Errors:
    GL_INVALID_ENUM is generated if either sfactor or dfactor is not an accepted value.
    GL_INVALID_VALUE is generated by glBlendFunci if buf >= GL_MAX_DRAW_BUFFERS.

    Notes:
    Source alpha typically represents material opacity: 1.0 (opaque) to 0.0 (fully transparent)..
    When multiple color buffers are enabled, GL performs blending separately for each buffer using that buffer's destination color.
    Dual-source blending (GL_SRC1_* factors) limits enabled draw buffers to GL_MAX_DUAL_SOURCE_DRAW_BUFFERS (may be less than GL_MAX_DRAW_BUFFERS). Requires OpenGL 3.3+.
    All blend factors have range [0,1] and define four scale factors (one each for R, G, B, A).
    Color component values are integers between 0 and kc where kc=2^(mc)-1 and mc is the number of bitplanes for that component.

    Associated Gets:
    glGet with GL_BLEND_SRC_RGB, GL_BLEND_SRC_ALPHA, GL_BLEND_DST_RGB, GL_BLEND_DST_ALPHA
    glIsEnabled with GL_BLEND

    Version Support:
    OpenGL Version
    Function / Feature Name	2.0	2.1	3.0	3.1	3.2	3.3	4.0	4.1	4.2	4.3	4.4	4.5
    glBlendFunc	✔	✔	✔	✔	✔	✔	✔	✔	✔	✔	✔	✔
    glBlendFunci	-	-	-	-	-	-	✔	✔	✔	✔	✔	✔

    See Also:
    glBlendColor, glBlendEquation, glBlendFuncSeparate, glClear, glDrawBuffer, glEnable, glLogicOp, glStencilFunc
    '''
    glBlendFunc(sfactor, dfactor)

def clear(mask: int) -> None:
    '''
    Args:
    mask: Bitwise OR of masks indicating buffers to clear (GL_COLOR_BUFFER_BIT, GL_DEPTH_BUFFER_BIT, GL_STENCIL_BUFFER_BIT).

    Description:
    Sets bitplane area of window to values previously selected by glClearColor, glClearDepth, and glClearStencil.
    Clears specified buffers while ignoring rendering operations like blending and texture mapping.

    Errors:
    GL_INVALID_VALUE is generated if any undefined bits are set in mask.

    Notes:
    If a buffer is not present, glClear directed at that buffer has no effect.

    Version Support:
    OpenGL Version
    Function / Feature Name	2.0	2.1	3.0	3.1	3.2	3.3	4.0	4.1	4.2	4.3	4.4	4.5
    glClear	✔	✔	✔	✔	✔	✔	✔	✔	✔	✔	✔	✔

    See Also:
    glClearColor, glClearDepth, glClearStencil
    '''
    glClear(mask)

def clear_color(red: float, green: float, blue: float, alpha: float) -> None:
    '''
    Args:
    red: Red value used when color buffers are cleared (clamped to [0,1]).
    green: Green value used when color buffers are cleared (clamped to [0,1]).
    blue: Blue value used when color buffers are cleared (clamped to [0,1]).
    alpha: Alpha value used when color buffers are cleared (clamped to [0,1]).

    Description:
    Specifies RGBA values used by glClear to clear color buffers.
    Values are clamped to range [0,1].

    Notes:
    Parameter types changed from GLclampf to GLfloat (transparent to user code).

    Associated Gets:
    glGet with GL_COLOR_CLEAR_VALUE

    Version Support:
    OpenGL Version
    Function / Feature Name	2.0	2.1	3.0	3.1	3.2	3.3	4.0	4.1	4.2	4.3	4.4	4.5
    glClearColor	✔	✔	✔	✔	✔	✔	✔	✔	✔	✔	✔	✔

    See Also:
    glClear
    '''
    glClearColor(red, green, blue, alpha)

def bind_texture(target: int, texture: int) -> None:
    '''
    Args:
    target: Texture target (GL_TEXTURE_2D, GL_TEXTURE_3D, etc.).
    texture: Name of texture to bind.

    Description:
    Creates or uses a named texture.
    When first bound, texture assumes specified target (1D, 2D, 3D, cube map, etc.).

    Errors:
    GL_INVALID_ENUM if target is not allowable.
    GL_INVALID_VALUE if texture is not a name from glGenTextures.
    GL_INVALID_OPERATION if texture was previously created with mismatched target.

    Notes:
    GL_TEXTURE_2D_MULTISAMPLE and GL_TEXTURE_2D_MULTISAMPLE_ARRAY targets available only if GL version >= 3.2.

    Version Support:
    OpenGL Version
    Function / Feature Name	2.0	2.1	3.0	3.1	3.2	3.3	4.0	4.1	4.2	4.3	4.4	4.5
    glBindTexture	✔	✔	✔	✔	✔	✔	✔	✔	✔	✔	✔	✔

    See Also:
    glGenTextures, glDeleteTextures, glTexParameter
    '''
    glBindTexture(target, texture)

def gen_textures(n: int) -> int:
    '''
    Args:
    n: Number of texture names to generate.

    Description:
    Returns n texture names.
    Generated textures have no dimensionality and assume dimensionality of texture target to which first bound.
    Returned texture names are unique and not reused until deleted.

    Errors:
    GL_INVALID_VALUE is generated if n is negative.

    Notes:
    Returned texture names are guaranteed unused before function call.
    Texture names can be deleted using glDeleteTextures.

    Version Support:
    OpenGL Version
    Function / Feature Name	2.0	2.1	3.0	3.1	3.2	3.3	4.0	4.1	4.2	4.3	4.4	4.5
    glGenTextures	✔	✔	✔	✔	✔	✔	✔	✔	✔	✔	✔	✔

    See Also:
    glBindTexture, glDeleteTextures
    '''
    return glGenTextures(n)


def gen_texture() -> int:
    """Generate a single texture ID."""
    return gen_textures(1)

def tex_image_2d(target: int, level: int, internalformat: int, width: int, height: int, border: int, format: int, type: int, data: Optional[Any]) -> None:
    '''
    Args:
    target: Texture target (GL_TEXTURE_2D, etc.).
    level: Mipmap level (0 is base image).
    internalformat: Color component format.
    width: Texture width.
    height: Texture height.
    border: Border width (must be 0).
    format: Pixel data format.
    type: Pixel data type.
    data: Pointer to image data (or None to allocate without data).

    Description:
    Defines two-dimensional texture image, specifying parameters, format, and pixel data.
    Can allocate texture memory without initial data by passing None for data.
    Operates on current texture unit.

    Errors:
    GL_INVALID_ENUM if invalid target specified.

    Notes:
    Supports various texture formats and color spaces.
    Stencil index support in version 4.4+.

    Version Support:
    OpenGL 4 reference

    See Also:
    glBindTexture, glTexParameter, glTexSubImage2D
    '''
    glTexImage2D(target, level, internalformat, width, height, border, format, type, data)

def tex_parameteri(target: int, pname: int, param: int) -> None:
    '''
    Args:
    target: Texture target (GL_TEXTURE_2D, GL_TEXTURE_1D, etc.).
    pname: Texture parameter name (GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER, GL_TEXTURE_WRAP_S, etc.).
    param: Parameter value.

    Description:
    Sets texture parameters for active texture unit.
    Specifies how texture should be sampled, filtered, or wrapped.
    Common parameters: GL_TEXTURE_MIN_FILTER (minification), GL_TEXTURE_MAG_FILTER (magnification), GL_TEXTURE_WRAP_S/T/R (wrapping).

    Errors:
    GL_INVALID_ENUM if target, parameter name, or parameter value is invalid.
    GL_INVALID_OPERATION for certain texture types with specific parameter restrictions.

    Version Support:
    OpenGL 2.0+

    See Also:
    glBindTexture, glTexImage2D
    '''
    glTexParameteri(target, pname, param)


def tex_parameter_i(target: int, pname: int, param: int) -> None:
    """Alias for tex_parameteri with underscore naming."""
    tex_parameteri(target, pname, param)

def generate_mipmap(target: int) -> None:
    '''
    Args:
    target: Texture target (GL_TEXTURE_1D, GL_TEXTURE_2D, GL_TEXTURE_3D, GL_TEXTURE_1D_ARRAY, GL_TEXTURE_2D_ARRAY, GL_TEXTURE_CUBE_MAP, GL_TEXTURE_CUBE_MAP_ARRAY).

    Description:
    Generates mipmaps for specified texture object bound to target.
    Mipmap generation replaces texel image levels with images derived from base level image.

    Errors:
    GL_INVALID_ENUM if target is not accepted texture target.
    GL_INVALID_OPERATION if texture object is not cube complete for cube map textures.

    Notes:
    Cube map array textures accepted only if GL version >= 4.0.

    Version Support:
    OpenGL Version
    Function / Feature Name	3.0	3.1	3.2	3.3	4.0	4.1	4.2	4.3	4.4	4.5
    glGenerateMipmap	✔	✔	✔	✔	✔	✔	✔	✔	✔	✔

    See Also:
    glBindTexture, glTexImage2D
    '''
    glGenerateMipmap(target)

def delete_textures(n: int, textures: List[int]) -> None:
    '''
    Args:
    n: Number of textures to delete.
    textures: Array of texture names to delete.

    Description:
    Deletes n textures named by elements of textures array.
    After deletion, texture has no contents or dimensionality, and name is free for reuse.

    Errors:
    GL_INVALID_VALUE is generated if n is negative.

    Notes:
    Silently ignores 0's and names that do not correspond to existing textures.
    If currently bound texture is deleted, binding reverts to 0 (default texture).

    Version Support:
    OpenGL Version
    Function / Feature Name	2.0	2.1	3.0	3.1	3.2	3.3	4.0	4.1	4.2	4.3	4.4	4.5
    glDeleteTextures	✔	✔	✔	✔	✔	✔	✔	✔	✔	✔	✔	✔

    See Also:
    glGenTextures, glBindTexture
    '''
    glDeleteTextures(n, textures)


def delete_texture(texture_id: int) -> None:
    """Delete a single texture."""
    delete_textures(1, [texture_id])

def begin(mode: int) -> None:
    '''
    Args:
    mode: Primitive type (GL_POINTS, GL_LINES, GL_LINE_STRIP, GL_LINE_LOOP, GL_TRIANGLES, GL_TRIANGLE_STRIP, GL_TRIANGLE_FAN, GL_QUADS, GL_QUAD_STRIP, GL_POLYGON).

    Description:
    Delimits vertices that define primitive or group of like primitives.
    Use with glEnd. Only specific OpenGL commands allowed between glBegin and glEnd.

    Errors:
    GL_INVALID_ENUM if unaccepted mode used.
    GL_INVALID_OPERATION if glBegin called multiple times without glEnd or unauthorized commands used between glBegin and glEnd.

    Notes:
    Part of legacy fixed-function pipeline (deprecated in modern OpenGL).

    See Also:
    glEnd, glVertex, glColor
    '''
    glBegin(mode)

def end() -> None:
    '''
    Description:
    Terminates vertex list started by glBegin.

    Errors:
    GL_INVALID_OPERATION if called without matching glBegin.

    See Also:
    glBegin
    '''
    glEnd()

def vertex_2f(x: float, y: float) -> None:
    '''
    Args:
    x: x-coordinate.
    y: y-coordinate.

    Description:
    Specifies vertex within glBegin/glEnd pair.
    When only x and y specified, z defaults to 0 and w defaults to 1.

    Notes:
    Invoking outside glBegin/glEnd pair results in undefined behavior.

    See Also:
    glBegin, glEnd, glTexCoord, glColor
    '''
    glVertex2f(x, y)

def tex_coord_2f(s: float, t: float) -> None:
    '''
    Args:
    s: First texture coordinate (x-axis).
    t: Second texture coordinate (y-axis).

    Description:
    Specifies texture coordinates in two dimensions.
    Default values initially (0, 0, 0, 1).
    Can be called between glBegin and glEnd.

    Notes:
    Updates texture unit GL_TEXTURE0 when ARB_imaging extension supported.

    See Also:
    glBegin, glEnd, glVertex
    '''
    glTexCoord2f(s, t)

def matrix_mode(mode: int) -> None:
    '''
    Args:
    mode: Matrix stack for subsequent operations (GL_MODELVIEW, GL_PROJECTION, GL_TEXTURE, GL_COLOR).

    Description:
    Sets current matrix mode.
    Determines which matrix stack will be target for subsequent matrix operations.
    Initial matrix mode is GL_MODELVIEW.

    Errors:
    GL_INVALID_ENUM if mode is not accepted value.
    GL_INVALID_OPERATION if called between glBegin and glEnd.

    Notes:
    Part of legacy fixed-function pipeline.
    Can determine current matrix mode using glGet with GL_MATRIX_MODE.

    See Also:
    glLoadIdentity, glLoadMatrix, glPushMatrix, glPopMatrix
    '''
    glMatrixMode(mode)

def load_identity() -> None:
    '''
    Description:
    Replaces current matrix with identity matrix.
    Equivalent to loading 4x4 identity matrix (1s on diagonal, 0s elsewhere).

    Errors:
    GL_INVALID_OPERATION if executed between glBegin and glEnd.

    Notes:
    More efficient than explicitly loading identity matrix.
    Can be used with different matrix modes (modelview, projection, texture).

    See Also:
    glLoadMatrix, glMatrixMode, glMultMatrix
    '''
    glLoadIdentity()

def ortho(left: float, right: float, bottom: float, top: float, near_val: float, far_val: float) -> None:
    '''
    Args:
    left: Left vertical clipping plane coordinate.
    right: Right vertical clipping plane coordinate.
    bottom: Bottom horizontal clipping plane coordinate.
    top: Top horizontal clipping plane coordinate.
    near_val: Distance to near depth clipping plane.
    far_val: Distance to far depth clipping plane.

    Description:
    Describes transformation producing parallel projection.
    Multiplies current matrix with orthographic projection matrix.
    Typically used when matrix mode is GL_PROJECTION.

    Errors:
    GL_INVALID_VALUE if left = right, bottom = top, or near_val = far_val.
    GL_INVALID_OPERATION if called between glBegin and glEnd.

    Notes:
    Both near_val and far_val can be positive or negative.
    Typically maps points on near clipping plane to window corners.
    Use glPushMatrix and glPopMatrix to save and restore matrix stack.

    See Also:
    glMatrixMode, glLoadIdentity, glPushMatrix, glPopMatrix, glFrustum
    '''
    glOrtho(left, right, bottom, top, near_val, far_val)

def disable(cap: int) -> None:
    '''
    Args:
    cap: Specifies a symbolic constant indicating a GL capability.

    Description:
    glDisable disables various capabilities. Use glIsEnabled or glGet to determine the current setting of any capability.
    The initial value for each capability with the exception of GL_DITHER and GL_MULTISAMPLE is GL_FALSE.
    Takes a single argument, cap, which can assume various GL capability values.

    Errors:
    GL_INVALID_ENUM is generated if cap is not one of the accepted values.

    See Also:
    glEnable, glIsEnabled, glGet
    '''
    glDisable(cap)

def color_4f(red: float, green: float, blue: float, alpha: float) -> None:
    '''
    Args:
    red: Red component of the color (0.0 to 1.0).
    green: Green component of the color (0.0 to 1.0).
    blue: Blue component of the color (0.0 to 1.0).
    alpha: Alpha component of the color (0.0 to 1.0).

    Description:
    Sets the current color for rendering operations.
    Color values are clamped to range [0.0, 1.0].
    The current color affects subsequent vertex, raster, and bitmap operations.

    Notes:
    Initial value is (1, 1, 1, 1) - white with full opacity.
    Color persists until changed by another glColor command.

    See Also:
    glVertex, glBegin, glEnd
    '''
    glColor4f(red, green, blue, alpha)

def viewport(x: int, y: int, width: int, height: int) -> None:
    '''
    Args:
    x: Lower-left corner x coordinate of viewport rectangle (in pixels).
    y: Lower-left corner y coordinate of viewport rectangle (in pixels).
    width: Width of the viewport (in pixels).
    height: Height of the viewport (in pixels).

    Description:
    Specifies the transformation from normalized device coordinates to window coordinates.
    Sets the viewport rectangle where rendering will appear in the window.
    Typically called when window is resized.

    Notes:
    Initial viewport is set to entire window when context is first attached.
    Negative width or height generates GL_INVALID_VALUE error.
    Viewport affects how normalized coordinates map to pixel coordinates.

    See Also:
    glDepthRange, glScissor
    '''
    glViewport(x, y, width, height)

def clear_stencil(s: int) -> None:
    """Set the clear value for the stencil buffer.

    Parameters
    ----------
    s : int
        Value to clear stencil buffer to.
    """
    glClearStencil(s)


def stencil_func(func: int, ref: int, mask: int) -> None:
    """Set stencil test function.

    Parameters
    ----------
    func : int
        Test function (e.g., GL_ALWAYS, GL_EQUAL).
    ref : int
        Reference value for stencil test.
    mask : int
        Mask for stencil test.
    """
    glStencilFunc(func, ref, mask)


def stencil_op(sfail: int, dpfail: int, dppass: int) -> None:
    """Set stencil test actions.

    Parameters
    ----------
    sfail : int
        Action when stencil test fails.
    dpfail : int
        Action when stencil passes but depth test fails.
    dppass : int
        Action when both tests pass.
    """
    glStencilOp(sfail, dpfail, dppass)


def stencil_mask(mask: int) -> None:
    """Control writing to stencil buffer.

    Parameters
    ----------
    mask : int
        Bit mask for writing to stencil buffer.
    """
    glStencilMask(mask)


def color_mask(red: bool, green: bool, blue: bool, alpha: bool) -> None:
    """Enable/disable writing to color buffer channels.

    Parameters
    ----------
    red : bool
        Enable red channel writing.
    green : bool
        Enable green channel writing.
    blue : bool
        Enable blue channel writing.
    alpha : bool
        Enable alpha channel writing.
    """
    glColorMask(
        GL_TRUE if red else GL_FALSE,
        GL_TRUE if green else GL_FALSE,
        GL_TRUE if blue else GL_FALSE,
        GL_TRUE if alpha else GL_FALSE
    )


def alpha_func(func: int, ref: float) -> None:
    """Set alpha test function and reference value.

    Parameters
    ----------
    func : int
        Comparison function (e.g., GL_GREATER, GL_EQUAL).
    ref : float
        Reference alpha value (0.0 to 1.0).
    """
    glAlphaFunc(func, ref)


def load_texture(filename: str, transpose: bool) -> int:
    """Loads an image from a file and creates an OpenGL texture.

    Args:
        filename: The path to the image file.
        transpose: Whether to transpose the image (flip it vertically).

    Returns:
        The OpenGL texture ID.
    """
    img = Image.open(filename)
    if transpose:
        img = img.transpose(Image.FLIP_TOP_BOTTOM)

    img_data = img.convert("RGBA").tobytes()

    texture = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, texture)
    glTexImage2D(
        GL_TEXTURE_2D, 0, GL_RGBA,
        img.width, img.height, 0,
        GL_RGBA, GL_UNSIGNED_BYTE, img_data
    )

    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

    return (texture, img)


def load_texture_from_array(img_data: np.ndarray) -> int:
    """Create an OpenGL texture from a numpy array.

    Args:
        img_data: Numpy array with image data (RGBA format)

    Returns:
        The OpenGL texture ID
    """
    height, width = img_data.shape[:2]

    img_bytes = img_data.tobytes()

    texture = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, texture)
    glTexImage2D(
        GL_TEXTURE_2D, 0, GL_RGBA,
        width, height, 0,
        GL_RGBA, GL_UNSIGNED_BYTE, img_bytes
    )

    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

    return texture


def scissor(x: int, y: int, width: int, height: int) -> None:
    """Define the scissor box for clipping rendered fragments.

    Parameters
    ----------
    x : int
        Lower-left corner x coordinate of scissor rectangle (in pixels).
    y : int
        Lower-left corner y coordinate of scissor rectangle (in pixels).
    width : int
        Width of the scissor rectangle (in pixels).
    height : int
        Height of the scissor rectangle (in pixels).

    Description
    -----------
    Defines a scissor box that restricts rendering to a rectangular region.
    Fragments outside the scissor box are discarded.
    Scissor test is enabled/disabled with glEnable/glDisable(GL_SCISSOR_TEST).
    Coordinates use window coordinates (origin at bottom-left).

    Notes
    -----
    Initial scissor box matches the window dimensions.
    Scissor coordinates are window-relative, not viewport-relative.
    Useful for rendering to sub-regions without changing viewport.
    """
    glScissor(x, y, width, height)


def push_matrix() -> None:
    """Push the current matrix stack down by one, duplicating the current matrix.

    Description
    -----------
    Saves the current matrix by pushing it onto the current matrix stack.
    The pushed matrix becomes the second matrix on the stack.
    The top matrix is a copy of the previous top matrix.
    Useful for saving transformation state before applying temporary transformations.

    Errors
    ------
    GL_STACK_OVERFLOW if matrix stack is already at maximum depth.
    GL_INVALID_OPERATION if called between glBegin and glEnd.

    Notes
    -----
    Part of legacy fixed-function pipeline (deprecated in modern OpenGL).
    Matrix stack depth varies by matrix mode (typically 32 for modelview, 2 for projection).
    Must be paired with glPopMatrix to restore state.
    """
    glPushMatrix()


def pop_matrix() -> None:
    """Pop the current matrix stack, replacing the current matrix with the one below it.

    Description
    -----------
    Restores the matrix that was saved with the last glPushMatrix call.
    Removes the top matrix from the stack, making the second matrix the new top.
    Used to restore transformation state after temporary transformations.

    Errors
    ------
    GL_STACK_UNDERFLOW if matrix stack is already at minimum depth (only one matrix).
    GL_INVALID_OPERATION if called between glBegin and glEnd.

    Notes
    -----
    Part of legacy fixed-function pipeline (deprecated in modern OpenGL).
    Must be paired with previous glPushMatrix call.
    Unmatched push/pop calls cause stack overflow/underflow errors.
    """
    glPopMatrix()


def translate(tx: float, ty: float, tz: float) -> None:
    """Multiply the current matrix by a translation matrix.

    Parameters
    ----------
    tx : float
        X component of translation vector.
    ty : float
        Y component of translation vector.
    tz : float
        Z component of translation vector.

    Description
    -----------
    Translates the current matrix by the specified offsets.
    Equivalent to multiplying current matrix by translation matrix.
    Affects all subsequent rendering operations until matrix is changed.

    Errors
    ------
    GL_INVALID_OPERATION if called between glBegin and glEnd.

    Notes
    -----
    Part of legacy fixed-function pipeline (deprecated in modern OpenGL).
    For 2D rendering, typically use tz=0.
    Translation accumulates with existing transformations.
    Order of transformations matters (not commutative).
    """
    glTranslatef(tx, ty, tz)


def color_3f(red: float, green: float, blue: float) -> None:
    """Sets the current color for rendering operations (RGB only, alpha defaults to 1.0).

    Parameters
    ----------
    red : float
        Red component of the color (0.0 to 1.0).
    green : float
        Green component of the color (0.0 to 1.0).
    blue : float
        Blue component of the color (0.0 to 1.0).

    Description
    -----------
    Sets the current RGB color for rendering operations.
    Color values are clamped to range [0.0, 1.0].
    Alpha component is implicitly set to 1.0 (fully opaque).
    The current color affects subsequent vertex, raster, and bitmap operations.

    Notes
    -----
    Initial value is (1, 1, 1) - white with full opacity.
    Color persists until changed by another glColor command.
    For colors with custom alpha, use color_4f instead.

    See Also
    --------
    color_4f, glVertex, glBegin, glEnd
    """
    glColor3f(red, green, blue)


def line_width(width: float) -> None:
    """Specify the width of rasterized lines.

    Parameters
    ----------
    width : float
        Width of rasterized lines in pixels. Must be positive.

    Description
    -----------
    Sets the width of rasterized lines drawn with GL_LINES, GL_LINE_STRIP,
    GL_LINE_LOOP, and the outline of polygons drawn with GL_LINE mode.
    The actual line width may be clamped to an implementation-dependent range.

    Errors
    ------
    GL_INVALID_VALUE if width is less than or equal to 0.
    GL_INVALID_OPERATION if called between glBegin and glEnd.

    Notes
    -----
    Initial line width is 1.0.
    Line width is aliased (non-smooth) by default.
    Enable GL_LINE_SMOOTH for antialiased lines.
    Wide lines may not be supported on all implementations.
    Query GL_ALIASED_LINE_WIDTH_RANGE or GL_SMOOTH_LINE_WIDTH_RANGE
    for supported width range.

    See Also
    --------
    enable (with LINE_SMOOTH), glBegin, glVertex
    """
    glLineWidth(width)


def hint(target: int, mode: int) -> None:
    """Specify implementation-specific hints for rendering behavior.

    Parameters
    ----------
    target : int
        Specifies the behavior to control. Common values include:
        GL_LINE_SMOOTH_HINT, GL_POLYGON_SMOOTH_HINT,
        GL_TEXTURE_COMPRESSION_HINT, GL_FRAGMENT_SHADER_DERIVATIVE_HINT.
    mode : int
        Specifies the desired hint behavior:
        GL_FASTEST - prefer performance over quality
        GL_NICEST - prefer quality over performance
        GL_DONT_CARE - no preference

    Description
    -----------
    Provides hints to the GL implementation about how to trade off
    quality vs. performance for specific rendering operations.
    Hints are suggestions only - implementations may ignore them.

    Errors
    ------
    GL_INVALID_ENUM if target or mode is not an accepted value.
    GL_INVALID_OPERATION if called between glBegin and glEnd.

    Notes
    -----
    GL_LINE_SMOOTH_HINT - quality of antialiased lines
    GL_POLYGON_SMOOTH_HINT - quality of antialiased polygons
    GL_TEXTURE_COMPRESSION_HINT - texture compression quality/speed
    GL_FRAGMENT_SHADER_DERIVATIVE_HINT - derivative accuracy (GL 2.0+)
    Hints do not guarantee specific behavior - they're recommendations.

    See Also
    --------
    enable (with LINE_SMOOTH, POLYGON_SMOOTH)
    """
    glHint(target, mode)
