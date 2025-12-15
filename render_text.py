from typing import Tuple
from enum import Enum
from PIL import Image, ImageFont, ImageDraw
import gl_wrapper as gl
from gl_wrapper import GLConstants
from helpers import draw_textured_rect, calculate_text_width, resource_path
from view_constants import ViewConstants
import math
import json
import ctypes
import numpy as np
from OpenGL.GL import *
from OpenGL.GL import shaders
import glm 
from OpenGL.GL import glGetError

# Check if PIL is available
PIL_AVAILABLE = True

class TextConstants(Enum):
    JSON_PATH = resource_path("Assets/font.json")
    IMAGE_PATH = resource_path("Assets/font.png")

    """Text rendering configuration constants."""
    # Default font settings
    DEFAULT_FONT = ViewConstants.FONT_TYPE.value
    DEFAULT_FONT_SIZE = 12

    # Color constants
    TEXT_PRIMARY = (30, 30, 30, 255)  # Default text color (RGBA 0-255)
    TRANSPARENT = (0, 0, 0, 0)  # Transparent background for text images
    WHITE = (1.0, 1.0, 1.0, 1.0)  # White color for rendering (RGBA 0-1)
    FALLBACK_TEXT = (0.1, 0.1, 0.1, 1)  # Fallback text color when PIL unavailable

    # Fallback text rendering (when PIL unavailable)
    FALLBACK_TEXT_Y_OFFSET = 2
    FALLBACK_TEXT_WIDTH_MULTIPLIER = 0.4
    FALLBACK_TEXT_HEIGHT_MULTIPLIER = 0.15
    FALLBACK_MIN_HEIGHT = 2

    # gl.enable(cap=...)
    cap_texture = GLConstants.TEXTURE_2D  # Options: [TEXTURE_2D, TEXTURE_CUBE_MAP_SEAMLESS]
    cap_blend = GLConstants.BLEND  # Options: [BLEND, DEPTH_TEST, STENCIL_TEST, SCISSOR_TEST, CULL_FACE]

    # gl.blend(sfactor=..., dfactor=...)
    sfactor = GLConstants.SRC_ALPHA  # Options: [ZERO, ONE, SRC_COLOR, SRC_ALPHA, DST_COLOR, DST_ALPHA, CONSTANT_COLOR, CONSTANT_ALPHA, SRC_ALPHA_SATURATE]
    dfactor = GLConstants.ONE_MINUS_SRC_ALPHA  # Options: [ZERO, ONE, ONE_MINUS_SRC_COLOR, ONE_MINUS_SRC_ALPHA, ONE_MINUS_DST_COLOR, ONE_MINUS_DST_ALPHA, ONE_MINUS_CONSTANT_COLOR, ONE_MINUS_CONSTANT_ALPHA]

    # gl.bind_texture(target=..., texture=...)
    target = GLConstants.TEXTURE_2D  # Options: [TEXTURE_2D]

    # gl.tex_image_2d(target=..., level=..., internalformat=..., format=..., type=...)
    level = 0  # Mipmap level
    internalformat = GLConstants.RGBA  # Options: [RGB, RGBA]
    _format = GLConstants.RGBA  # Options: [RGB, RGBA]
    _type = GLConstants.UNSIGNED_BYTE  # Options: [UNSIGNED_BYTE, UNSIGNED_INT]
    border = 0  # Border width

    # gl.tex_parameteri(target=..., pname=..., param=...)
    pname_min = GLConstants.TEXTURE_MIN_FILTER  # Options: [TEXTURE_MIN_FILTER]
    pname_mag = GLConstants.TEXTURE_MAG_FILTER  # Options: [TEXTURE_MAG_FILTER]
    _filter = GLConstants.NEAREST   # Options: [LINEAR, NEAREST] - NEAREST prevents blurring of cutout text edges

    # gl.begin(mode=...)
    mode = GLConstants.QUADS  # Options: [QUADS, TRIANGLES, LINES, POINTS]

    # Image format
    image_mode = "RGBA"  # PIL image mode

    # Texture coordinates for text quad (image parts)
    IMAGE_TOP_LEFT = (0, 0)
    IMAGE_TOP_RIGHT = (1, 0)
    IMAGE_BOTTOM_RIGHT = (1, 1)
    IMAGE_BOTTOM_LEFT = (0, 1)

    # --- SHADERS ---
    VERTEX_SHADER = """
    #version 330 core
    layout (location = 0) in vec2 aPos;
    layout (location = 1) in vec2 aTexCoord;

    out vec2 TexCoords;
    uniform mat4 projection;

    void main() {
        gl_Position = projection * vec4(aPos, 0.0, 1.0);
        TexCoords = aTexCoord;
    }
    """
    '''
    FRAGMENT_SHADER = """
    #version 330 core
    in vec2 TexCoords;
    out vec4 color;

    uniform sampler2D msdf;
    uniform vec4 textColor; // <--- CHANGED from vec3 to vec4

    float median(float r, float g, float b) {
        return max(min(r, g), min(max(r, g), b));
    }

    void main() {
        vec3 msd = texture(msdf, TexCoords).rgb;
        float sd = median(msd.r, msd.g, msd.b);
    
        float screenPxDistance = fwidth(sd) * 0.5;
        float opacity = smoothstep(0.5 - screenPxDistance, 0.5 + screenPxDistance, sd);
    
        if (opacity < 0.01) discard;
        
        // Multiply the MSDF shape opacity by the user's requested alpha
        color = vec4(textColor.rgb, textColor.a * opacity); 
    }

    """
    '''
    FRAGMENT_SHADER =  """
  #version 330 core
  in vec2 TexCoords;
  out vec4 color;

  void main() {
      color = vec4(1.0, 0.0, 1.0, 1.0);  // Bright magenta, always
  }
  """

class TextRenderer:
    def __init__(self):
        """
        font_path: path to a TTF/OTF font (e.g. 'C:/Windows/Fonts/arial.ttf')
        font_size: font size in pixels
        program:   optional GL shader program that draws a textured quad.
                   (must have aPos/aUV attributes and a 'uTex' sampler uniform)
        """
        self.font_path = ViewConstants.FONT_TYPE.value
        self.font_size = 12
        self.font = ImageFont.truetype(self.font_path, self.font_size)
        self.program = None
        self.cache = {}
        # Create VAO/VBO for a generic textured quad (x, y, u, v)
        self.vao = glGenVertexArrays(1)
        self.vbo = glGenBuffers(1)

        glBindVertexArray(self.vao)
        glBindBuffer(GL_ARRAY_BUFFER, self.vbo)

        stride = 16  # 4 floats * 4 bytes
        glEnableVertexAttribArray(0)
        glVertexAttribPointer(0, 2, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(0))
        glEnableVertexAttribArray(1)
        glVertexAttribPointer(1, 2, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(8))

        glBindBuffer(GL_ARRAY_BUFFER, 0)
        glBindVertexArray(0)

        # inside TextRenderer.__init__
        vs_src = """
        #version 330 core
        layout(location = 0) in vec2 aPos;
        layout(location = 1) in vec2 aUV;
        out vec2 vUV;
        void main() {
            gl_Position = vec4(aPos, 0.0, 1.0);
            vUV = aUV;
        }
        """

        fs_src = """
        #version 330 core
        in vec2 vUV;
        out vec4 FragColor;
        uniform sampler2D uTex;
        void main() {
            FragColor = texture(uTex, vUV);
        }
        """
        self.program = self.create_program(vs_src, fs_src)
        #self.program = None

    def get_font(self, font, font_size):
        """Get a PIL ImageFont object for the specified font and size.
        Args:
            font: Path to the font file
            font_size: Size of the font in pixels
        """
        try:
            self.font = ImageFont.truetype(resource_path(font), int(font_size))
        except Exception as e:
            raise RuntimeError(f"Failed to load font: {font} at size {font_size}") from e

        if self.font is None:
            raise RuntimeError(f"Failed to load font: {font} at size {font_size}")

        return self.font

    def compile_shader(self, src, shader_type):
        s = glCreateShader(shader_type)
        glShaderSource(s, src)
        glCompileShader(s)
        if glGetShaderiv(s, GL_COMPILE_STATUS) != GL_TRUE:
            raise RuntimeError(glGetShaderInfoLog(s).decode())
        return s

    def create_program(self, vs_src, fs_src):
        vs = self.compile_shader(vs_src, GL_VERTEX_SHADER)
        fs = self.compile_shader(fs_src, GL_FRAGMENT_SHADER)
        prog = glCreateProgram()
        glAttachShader(prog, vs)
        glAttachShader(prog, fs)
        glLinkProgram(prog)
        if glGetProgramiv(prog, GL_LINK_STATUS) != GL_TRUE:
            raise RuntimeError(glGetProgramInfoLog(prog).decode())
        glDeleteShader(vs)
        glDeleteShader(fs)
        return prog


    def draw_text_over_image(self,
                             text,
                             x_px,
                             y_px,
                             screen_w,
                             screen_h,
                             color=(255, 255, 255, 255),
                             program=None,
                             delete_tex=True):
        """
        Draw `text` at (x_px, y_px) in pixel coordinates on the current framebuffer.

        text:      string to render
        x_px,y_px: top-left corner in framebuffer pixels
        screen_w,h: framebuffer size in pixels
        color:     RGBA tuple, 0–255 (Pillow-style)
        program:   optional override shader program (otherwise uses self.program)
        delete_tex: True = delete GL texture after drawing (no caching)
        """
        # --- Render text to an RGBA image with Pillow ---
        tmp = Image.new("RGBA", (1, 1))
        d = ImageDraw.Draw(tmp)
        bbox = d.textbbox((0, 0), text, font=self.font)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]

        img = Image.new("RGBA", (text_w, text_h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        draw.text((-bbox[0], -bbox[1]), text, font=self.font, fill=color)
        img_data = img.tobytes("raw", "RGBA", 0, -1)

        # --- Upload as a GL texture ---
        tex_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, tex_id)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA,
                        text_w, text_h, 0,
                        GL_RGBA, GL_UNSIGNED_BYTE, img_data)

        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)
        '''
        # --- Bind shader program ---
        prog = program if program is not None else self.program
        if prog is not None:
            glUseProgram(prog)
            loc_tex = glGetUniformLocation(prog, "uTex")
            if loc_tex != -1:
                glUniform1i(loc_tex, 0)

        glActiveTexture(GL_TEXTURE0)
        glBindTexture(GL_TEXTURE_2D, tex_id)

        glBindVertexArray(self.vao)

        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        # --- Pixel coords -> NDC quad ---
        x0 = (x_px / screen_w) * 2.0 - 1.0
        y0 = 1.0 - (y_px / screen_h) * 2.0
        x1 = ((x_px + text_w) / screen_w) * 2.0 - 1.0
        y1 = 1.0 - ((y_px + text_h) / screen_h) * 2.0

        verts = (ctypes.c_float * 24)(
            # tri 1 (flipped V coordinates)
            x0, y0, 0.0, 1.0,
            x1, y0, 1.0, 1.0,
            x1, y1, 1.0, 0.0,
            # tri 2
            x0, y0, 0.0, 1.0,
            x1, y1, 1.0, 0.0,
            x0, y1, 0.0, 0.0,
        )

        glBindBuffer(GL_ARRAY_BUFFER, self.vbo)
        glBufferData(GL_ARRAY_BUFFER, ctypes.sizeof(verts), verts, GL_DYNAMIC_DRAW)
        glDrawArrays(GL_TRIANGLES, 0, 6)

        glDisable(GL_BLEND)
        glBindVertexArray(0)
        glBindTexture(GL_TEXTURE_2D, 0)

        if delete_tex:
            glDeleteTextures([tex_id])

        if prog is not None:
            glUseProgram(0)
        '''
        gl.enable(TextConstants.cap_texture.value)          
        gl.enable(TextConstants.cap_blend.value)
        gl.blend(TextConstants.sfactor.value, TextConstants.dfactor.value)
        gl.bind_texture(TextConstants.target.value, tex_id)

        draw_textured_rect(
              x_px,
              y_px,
              text_w,
              text_h,
               ((0, 1), (1, 1), (1, 0), (0, 0))  # tex_coords: top-left, top-right, bottom-right, bottom-left
          )

        gl.disable(TextConstants.cap_blend.value)
        gl.disable(TextConstants.cap_texture.value)

    def draw_text_over_image__test(self,
                             text,
                             x_px,
                             y_px,
                             screen_w,
                             screen_h,
                             color=(255, 255, 255, 255),
                             program=None,
                             delete_tex=True):
        """
        Draw `text` at (x_px, y_px) in pixel coordinates on the current framebuffer.

        text:      string to render
        x_px,y_px: top-left corner in framebuffer pixels
        screen_w,h: framebuffer size in pixels
        color:     RGBA tuple, 0–255 (Pillow-style)
        program:   optional override shader program (otherwise uses self.program)
        delete_tex: True = delete GL texture after drawing (no caching)
        """

        # --- Render text to an RGBA image with Pillow ---
        tmp = Image.new("RGBA", (1, 1))
        d = ImageDraw.Draw(tmp)
        bbox = d.textbbox((0, 0), text, font=self.font)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]

        img = Image.new("RGBA", (text_w, text_h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        draw.text((-bbox[0], -bbox[1]), text, font=self.font, fill=color)
        img_data = img.tobytes("raw", "RGBA", 0, -1)

        # --- Upload as a GL texture ---
        tex_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, tex_id)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA,
                     text_w, text_h, 0,
                     GL_RGBA, GL_UNSIGNED_BYTE, img_data)

        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)

        # --- Bind shader program ---
        prog = program if program is not None else self.program
        if prog is not None:
            glUseProgram(prog)

            # Bind texture sampler
            loc_tex = glGetUniformLocation(prog, "uTex")
            if loc_tex != -1:
                glUniform1i(loc_tex, 0)

            # Force a non-scrolling transform for this text draw
            # Try common matrix uniform names; whichever exists gets set to identity.
            identity = (ctypes.c_float * 16)(
                1, 0, 0, 0,
                0, 1, 0, 0,
                0, 0, 1, 0,
                0, 0, 0, 1,
            )
            for name in ("uMVP", "uProjection", "uViewProj"):
                loc_mtx = glGetUniformLocation(prog, name)
                if loc_mtx != -1:
                    glUniformMatrix4fv(loc_mtx, 1, GL_FALSE, identity)
                    break

        glActiveTexture(GL_TEXTURE0)
        glBindTexture(GL_TEXTURE_2D, tex_id)

        glBindVertexArray(self.vao)

        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        # --- Pixel coords -> NDC quad ---
        x0 = (x_px / screen_w) * 2.0 - 1.0
        y0 = 1.0 - (y_px / screen_h) * 2.0
        x1 = ((x_px + text_w) / screen_w) * 2.0 - 1.0
        y1 = 1.0 - ((y_px + text_h) / screen_h) * 2.0

        verts = (ctypes.c_float * 24)(
            # tri 1 (flipped V coordinates)
            x0, y0, 0.0, 1.0,
            x1, y0, 1.0, 1.0,
            x1, y1, 1.0, 0.0,
            # tri 2
            x0, y0, 0.0, 1.0,
            x1, y1, 1.0, 0.0,
            x0, y1, 0.0, 0.0,
        )

        glBindBuffer(GL_ARRAY_BUFFER, self.vbo)
        glBufferData(GL_ARRAY_BUFFER, ctypes.sizeof(verts), verts, GL_DYNAMIC_DRAW)
        glDrawArrays(GL_TRIANGLES, 0, 6)

        glDisable(GL_BLEND)
        glBindVertexArray(0)
        glBindTexture(GL_TEXTURE_2D, 0)

        if delete_tex:
            glDeleteTextures([tex_id])

        if prog is not None:
            glUseProgram(0)
