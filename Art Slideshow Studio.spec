# -*- mode: python ; coding: utf-8 -*-
import os
import sys
from PyInstaller.utils.hooks import collect_dynamic_libs

glfw_binaries = collect_dynamic_libs('glfw')

# Conda often places glfw3.dll in Library\bin instead of site-packages\glfw
conda_glfw_dll = os.path.join(sys.prefix, 'Library', 'bin', 'glfw3.dll')
if os.path.exists(conda_glfw_dll):
    glfw_binaries.append((conda_glfw_dll, 'glfw'))
    glfw_binaries.append((conda_glfw_dll, '.'))


a = Analysis(
    ['app.py'],
    pathex=[],
    binaries=[('ffmpeg.exe', '.')] + glfw_binaries,
    datas=[('assets', 'assets')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='Art Slideshow Studio',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets/icon.ico',
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='Art Slideshow Studio',


)
