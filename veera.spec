# -*- mode: python ; coding: utf-8 -*-
import os
import sys
from pathlib import Path
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

block_cipher = None

project_dir = Path(os.path.abspath(SPECPATH))
src_dir = project_dir / "src"

# Auto-detect Anaconda / Conda runtime paths
conda_root = Path(sys.prefix)
for candidate in [conda_root, Path(os.path.expanduser("~")) / "anaconda3", Path(r"C:\ProgramData\anaconda3"), Path(os.path.expanduser("~")) / "miniconda3"]:
    if (candidate / "Library" / "bin").is_dir():
        conda_root = candidate
        break

conda_bin = conda_root / "Library" / "bin"
conda_lib = conda_root / "Library" / "lib"

# Collect assets and customtkinter data files
datas = [
    (str(project_dir / "assets"), "assets"),
]
datas += collect_data_files("customtkinter")

# Include Tcl/Tk runtime folders from Anaconda if present
if (conda_lib / "tcl8.6").is_dir():
    datas.append((str(conda_lib / "tcl8.6"), "tcl8.6"))
    datas.append((str(conda_lib / "tcl8.6"), "_internal/tcl8.6"))
if (conda_lib / "tk8.6").is_dir():
    datas.append((str(conda_lib / "tk8.6"), "tk8.6"))
    datas.append((str(conda_lib / "tk8.6"), "_internal/tk8.6"))

# Collect required Windows C-runtime DLLs from Anaconda Library/bin
binaries = []
conda_dlls = [
    "tk86t.dll", "tcl86t.dll", "libcrypto-3-x64.dll", "libssl-3-x64.dll",
    "liblzma.dll", "LIBBZ2.dll", "ffi.dll", "libexpat.dll", "zstd.dll",
    "cares.dll", "libjpeg.dll", "openjp2.dll", "tiff.dll", "libwebp.dll",
    "libwebpdemux.dll", "libwebpmux.dll", "avif.dll", "lcms2.dll"
]
for dll in conda_dlls:
    dll_path = conda_bin / dll
    if dll_path.is_file():
        binaries.append((str(dll_path), "."))

# Collect hidden modules
hiddenimports = [
    "customtkinter",
    "speech_recognition",
    "pyttsx3",
    "pyttsx3.drivers",
    "pyttsx3.drivers.sapi5",
    "edge_tts",
    "requests",
    "pyaudio",
    "psutil",
    "win32gui",
    "win32con",
    "win32api",
    "win32com",
    "win32com.client",
    "PIL",
    "PIL.Image",
    "PIL.ImageTk",
    "asyncio",
    "multiprocessing",
]
hiddenimports += collect_submodules("veera")

# Exclude heavy third-party packages not used by Veera
excludes = [
    "PyQt5", "PyQt6", "PySide2", "PySide6",
    "matplotlib", "scipy", "pandas", "numpy",
    "tensorflow", "torch", "IPython", "ipykernel",
    "notebook", "jupyter", "sphinx", "docutils",
    "botocore", "boto3", "jmespath", "s3transfer",
    "black", "zmq", "tornado", "pytest", "unittest",
    "tkinter.test", "test", "tests"
]

a = Analysis(
    [str(project_dir / "gui.py")],
    pathex=[str(project_dir), str(src_dir)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="Veera",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(project_dir / "assets" / "veera_logo.ico"),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="Veera",
)
