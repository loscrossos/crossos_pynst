#!/usr/bin/env python3

"""




UseCases:
xInstall repository
xrepair repository
xinstall plugins
xinstall files
xverify installation integrity
xupdate installation code


ComfyUI.
Fully automatically, safely and fail proof perform these tasks with one single command:
-Install a fully configured (ALL accelerators!) ComnfyUI with start shortcut on your desktop from zero. 
-repair broken installation by rebuilding venv and updating code
-add plugins to an existing installation
-install any workflow (automatic collection and installation of workflow, plugins, models)

All this while:
-not needing any admin rights!
-not needing to disabl or override any security mechanisms of your OS

"""


"""
i need a python function that takes a string and uses the first letters of the frst 2 words (if only one word only the first 2 letters) to create a ico or png file with the letters as a logo.  (the format "png" or "ico" shall be given as a param)
e.g. if the input is "test command" then the letters are "te co".
make the letters rounded and nice. not blocky. 
only need A-Z (uppercase) and digits 0-9,
The ico or png dimensions is 256x256.
the program shall run on windows, linux and macos and shall not have any dependencies: only standard library.

any questions before coding?
"""

#***START***
#SHORTCUTMAKER

import os
import sys
from pathlib import Path
def get_desktop_directory() -> Path:
    """
    Returns the path to the user's desktop directory across different operating systems.
    Returns:
        Path: Path object pointing to the desktop directory
    """
    home = Path.home()
    if sys.platform == 'win32':
        # Windows
        desktop = home / 'Desktop'
        # On some Windows versions, the desktop might be localized
        if not desktop.exists():
            # Try getting it from environment variables
            desktop = Path(os.environ.get('USERPROFILE')) / 'Desktop'
    elif sys.platform == 'darwin':
        # macOS
        desktop = home / 'Desktop'
    else:
        # Linux and other UNIX-like systems
        # Try XDG user dirs first
        xdg_config = home / '.config' / 'user-dirs.dirs'
        if xdg_config.exists():
            try:
                with open(xdg_config, 'r') as f:
                    for line in f:
                        if line.startswith('XDG_DESKTOP_DIR'):
                            # Extract path, remove quotes and $HOME
                            path = line.split('=')[1].strip().strip('"')
                            path = path.replace('$HOME', str(home))
                            desktop = Path(path)
                            break
            except (IOError, IndexError):
                pass
        # Fallback if XDG method fails
        if 'desktop' not in locals():
            desktop = home / 'Desktop'
            # Some Linux systems might use lowercase 'desktop'
            if not desktop.exists():
                desktop = home / 'desktop'
    return desktop

###################################
import os
import sys
import tempfile
import subprocess
def create_shortcut_windows(app_name: str , python_command: str , icon_path: str , shortcut_path: str , working_dir: str ):
    """
    Create a clickable Windows .lnk shortcut.
    :param shortcut_path: Path to the shortcut file (.lnk)
    :param target: Command or executable to run
    :param icon_path: Optional path to .ico file
    :param working_dir: Optional working directory for the shortcut
    """
    shortcut_path=f"{shortcut_path}/{app_name}.lnk"
    #shortcut_path = os.path.expanduser(shortcut_path)
    icon_path = os.path.expanduser(icon_path) if icon_path else ""
    working_dir = os.path.expanduser(working_dir) if working_dir else ""
    # Ensure directory exists
    os.makedirs(os.path.dirname(shortcut_path), exist_ok=True)
    # Create a temporary VBScript to generate the shortcut
    vbs_content = f'''
Set oWS = WScript.CreateObject("WScript.Shell")
sLinkFile = "{shortcut_path}"
Set oLink = oWS.CreateShortcut(sLinkFile)
oLink.TargetPath = "C:\\Windows\\System32\\cmd.exe"
oLink.Arguments = "/K {python_command}"
oLink.WorkingDirectory = "{working_dir or os.path.dirname(python_command)}"
{"oLink.IconLocation = \"" + icon_path + "\"" if icon_path else ""}
oLink.Save
'''
    with tempfile.NamedTemporaryFile("w", suffix=".vbs", delete=False) as vbs_file:
        vbs_file.write(vbs_content)
        temp_vbs_path = vbs_file.name
    # Run the VBScript silently
    subprocess.run(["cscript", "//NoLogo", temp_vbs_path], check=True)
    # Remove the temporary VBScript
    os.remove(temp_vbs_path)
###############################################################
"""
for macos: i need a python script that creates a clickable file on the desktop (which runs a command i provide) and assigns an icon to it. it can be app bundle or  .command. its important that i dont want to install any dependencies for python. the icon format will be png. so any conversion if necessary should be in the script. existing files can be overwritten. the command to be run will be a python script  as in "python myfile.py"
"""
import os
import shutil
import subprocess
from pathlib import Path
def create_shortcut_mac(app_name: str , python_command: str , icon_path: str , shortcut_path: str , working_dir: str ):
    # === PATHS ===
    targetdir=Path(shortcut_path)
    app_path = targetdir / f"{app_name}.app"
    contents_path = app_path / "Contents"
    macos_path = contents_path / "MacOS"
    resources_path = contents_path / "Resources"
    icns_path = resources_path / "icon.icns"
    # === CLEAN EXISTING ===
    if app_path.exists():
        shutil.rmtree(app_path)
    # === CREATE FOLDER STRUCTURE ===
    macos_path.mkdir(parents=True)
    resources_path.mkdir()
    # === CREATE EXECUTABLE SCRIPT (open in Terminal) ===
    executable_path = macos_path / app_name
    with open(executable_path, "w") as f:
        f.write(f"""#!/bin/bash
    osascript -e 'tell application "Terminal" to do script "cd \\"{working_dir}\\"; {python_command}"'
    """)
    os.chmod(executable_path, 0o755)
    # === CONVERT PNG TO ICNS ===
    # Create temporary iconset
    iconset_path = resources_path / "icon.iconset"
    if iconset_path.exists():
        shutil.rmtree(iconset_path)
    iconset_path.mkdir()
    sizes = [16, 32, 64, 128, 256, 512, 1024]
    for size in sizes:
        png_resized = iconset_path / f"icon_{size}x{size}.png"
        subprocess.run(
            ["sips", "-z", str(size), str(size), icon_path, "--out", str(png_resized)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True
        )
    # Convert to ICNS
    subprocess.run(["iconutil", "-c", "icns", str(iconset_path), "-o", str(icns_path)])
    shutil.rmtree(iconset_path)
    # === CREATE Info.plist ===
    plist_content = f"""<?xml version="1.0" encoding="UTF-8"?>
    <!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
    <plist version="1.0">
    <dict>
        <key>CFBundleExecutable</key>
        <string>{app_name}</string>
        <key>CFBundleIconFile</key>
        <string>icon.icns</string>
        <key>CFBundleIdentifier</key>
        <string>com.user.{app_name}</string>
        <key>CFBundleName</key>
        <string>{app_name}</string>
        <key>CFBundleVersion</key>
        <string>1.0</string>
        <key>CFBundlePackageType</key>
        <string>APPL</string>
    </dict>
    </plist>
    """

    with open(contents_path / "Info.plist", "w") as f:
        f.write(plist_content)

 
###############################################################
import os
import stat
import sys
def create_shortcut_linux(app_name: str , python_command: str , icon_path: str , shortcut_path: str , working_dir: str ):
    icon_path = os.path.expanduser(icon_path)
    f_content=f"""
    #!/usr/bin/env xdg-open
    [Desktop Entry]
    Exec=/bin/bash -c '{python_command}'
    Name={app_name}
    Type=Application
    Terminal=true
    Icon={icon_path}
    Path={working_dir}
    """
    starter_extension=".desktop"
    f_name=f"{shortcut_path}{os.sep}{app_name}{starter_extension}"
    filename = os.path.expanduser(f_name)
    # Write the content to the file
    with open(filename, "w", encoding="utf-8") as f:
        f.write(f_content)
    st = os.stat(filename)
    os.chmod(filename, st.st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

##############



def crossos_make_shortcut(app_name, exec_line,  installpath, env_path, onDesktop=False, working_dir: str=None):
    """
    app_name: name of the shortcut. e.g. "ComfyUI CPU Mode"
    exec_line: python file to be called. include the folder from the installdir: e.g. ComfyUI/main.py
    installpath: path where the main installation takes place,
    env_path: path to the virtenv. used to build the calling command
    """
    if onDesktop and STARTER_NO_DESKTOP:
        log_subsubtask(f"Desktop shortcut creation skipped due to --{STARTOPTION_NODESKTOP}.")
        return
    
    env_bin_folder="bin"
    icon_ext="png"
    if sys.platform.startswith("win"):
        env_bin_folder="scripts"
        icon_ext="ico"


    param_env_path=env_path
    icon_path=f"{installpath}{os.sep}{app_name}_icon.{icon_ext}"

    param_app_name = f"{app_name}"            # Name of the app
    param_python_command = exec_line
    param_icon_path = icon_path  # Path to your PNG icon
    param_targetshortcut_path=installpath
    if onDesktop:
        param_targetshortcut_path=str(get_desktop_directory())

    param_working_dir=working_dir
    #crossos_make_icon(app_name, '#FFFFFF', '#0066CC', placement='sbs', size=256,  path=icon_path)

    crossos_make_icon_artsy(text=app_name, outfile=icon_path)

    if sys.platform.startswith("win"):
        create_shortcut_windows(app_name=param_app_name , python_command=param_python_command , icon_path=param_icon_path , shortcut_path=param_targetshortcut_path , working_dir=param_working_dir )
    if sys.platform.startswith("darwin"):
        create_shortcut_mac(app_name=param_app_name , python_command=param_python_command , icon_path=param_icon_path , shortcut_path=param_targetshortcut_path , working_dir=param_working_dir )
    if sys.platform.startswith("linux"):
        create_shortcut_linux(app_name=param_app_name , python_command=param_python_command , icon_path=param_icon_path , shortcut_path=param_targetshortcut_path , working_dir=param_working_dir )

#SHORTCUTMAKER
##***END***







































#***START***
###***ICONMAKER ***START***



#!/usr/bin/env python3
# Pure-stdlib logo generator with anti-aliased vector strokes.
# - Accepts a string, extracts first 2 letters of first 2 words (or first 2 of one word)
# - Renders smooth, geometric stroke letters (A–Z, 0–9) at 256x256
# - Saves as PNG or ICO (PNG-in-ICO) with configurable colors
#
# No external dependencies. Works on Windows, Linux, macOS.

from pathlib import Path
import math
import struct
import zlib


# --------------------------
# Utilities
# --------------------------

def clamp(x, lo, hi):
    return lo if x < lo else hi if x > hi else x


def lerp(a, b, t):
    return a + (b - a) * t


def length(x1, y1, x2, y2):
    return math.hypot(x2 - x1, y2 - y1)


def downsample_mask(mask_hi, w_hi, h_hi, ss):
    """Average ss x ss blocks from grayscale hi-res mask into low-res mask."""
    w_lo, h_lo = w_hi // ss, h_hi // ss
    mask_lo = [0.0] * (w_lo * h_lo)
    inv = 1.0 / (ss * ss)
    for y in range(h_lo):
        for x in range(w_lo):
            s = 0.0
            y0 = y * ss
            x0 = x * ss
            for yy in range(y0, y0 + ss):
                i = yy * w_hi + x0
                s += sum(mask_hi[i:i + ss])
            mask_lo[y * w_lo + x] = s * inv
    return mask_lo, w_lo, h_lo


def compose_rgba_over(bg, fg, alpha):  # colors are (r,g,b,a) 0..255, alpha is 0..1 (from mask)
    a_fg = (fg[3] / 255.0) * alpha
    a_bg = bg[3] / 255.0
    a_out = a_fg + a_bg * (1 - a_fg)
    if a_out == 0:
        return (0, 0, 0, 0)
    r = int((fg[0] * a_fg + bg[0] * a_bg * (1 - a_fg)) / a_out + 0.5)
    g = int((fg[1] * a_fg + bg[1] * a_bg * (1 - a_fg)) / a_out + 0.5)
    b = int((fg[2] * a_fg + bg[2] * a_bg * (1 - a_fg)) / a_out + 0.5)
    a = int(a_out * 255 + 0.5)
    return (r, g, b, a)


def encode_png(rgba_bytes, w, h):
    """Minimal PNG encoder for RGBA data."""
    stride = w * 4
    # Prepend filter 0 to each scanline
    raw = b"".join(b"\x00" + rgba_bytes[y * stride:(y + 1) * stride] for y in range(h))
    comp = zlib.compress(raw)
    def chunk(typ, data):
        return struct.pack("!I", len(data)) + typ + data + struct.pack("!I", zlib.crc32(typ + data) & 0xffffffff)
    ihdr = struct.pack("!2I5B", w, h, 8, 6, 0, 0, 0)  # 8-bit RGBA
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", comp) + chunk(b"IEND", b"")


def write_png_or_ico(png_bytes, outfile: Path, size):
    suf = outfile.suffix.lower()
    if suf == ".png":
        outfile.write_bytes(png_bytes)
    elif suf == ".ico":
        # Write ICO with a single PNG entry (supported since Vista/Win7+)
        header = struct.pack("<3H", 0, 1, 1)  # reserved=0, type=1(icon), count=1
        width = size if size < 256 else 0
        height = size if size < 256 else 0
        png_size = len(png_bytes)
        offset = 6 + 16  # header + single dir entry
        entry = struct.pack("<BBBBHHII",
                            width, height,
                            0, 0,      # colors, reserved
                            1, 32,     # planes, bitcount
                            png_size, offset)
        outfile.write_bytes(header + entry + png_bytes)
    else:
        raise ValueError("Output file must end with .png or .ico")


# --------------------------
# Stroke-based vector font
# --------------------------
# Each glyph defined by:
#   {
#     "w": advance width (relative, ~1.0),
#     "strokes": [(x1,y1,x2,y2), ...] in normalized glyph space [0..1]
#   }
# Coordinates follow a geometric, mono-line sans-serif style.
# Digits included. All uppercase.

def G(w, segs):  # helper to build glyph dict
    return {"w": w, "strokes": segs}

GLYPHS = {}

# Basic geometric helpers for consistency
MARGIN_X = 0.10
MARGIN_Y = 0.10
LEFT = MARGIN_X
RIGHT = 1.0 - MARGIN_X
TOP = MARGIN_Y
BOTTOM = 1.0 - MARGIN_Y
MID_X = 0.5
MID_Y = 0.5
BAR_HI = MID_Y - 0.02
BAR_LO = MID_Y + 0.02

# A
GLYPHS["A"] = G(1.0, [
    (LEFT, BOTTOM, MID_X, TOP),
    (RIGHT, BOTTOM, MID_X, TOP),
    (LEFT + 0.14, MID_Y, RIGHT - 0.14, MID_Y),
])

# B (angular bowls)
GLYPHS["B"] = G(1.0, [
    (LEFT, TOP, LEFT, BOTTOM),
    (LEFT, TOP, RIGHT - 0.1, TOP + 0.15),
    (RIGHT - 0.1, TOP + 0.15, LEFT, MID_Y),
    (LEFT, MID_Y, RIGHT - 0.1, MID_Y + 0.15),
    (RIGHT - 0.1, MID_Y + 0.15, LEFT, BOTTOM),
])

# C
GLYPHS["C"] = G(1.0, [
    (RIGHT, TOP + 0.1, LEFT + 0.15, TOP),
    (LEFT + 0.15, TOP, LEFT, MID_Y),
    (LEFT, MID_Y, LEFT + 0.15, BOTTOM),
    (LEFT + 0.15, BOTTOM, RIGHT, BOTTOM - 0.1),
])

# D
GLYPHS["D"] = G(1.0, [
    (LEFT, TOP, LEFT, BOTTOM),
    (LEFT, TOP, RIGHT - 0.1, MID_Y - 0.2),
    (RIGHT - 0.1, MID_Y - 0.2, RIGHT - 0.1, MID_Y + 0.2),
    (RIGHT - 0.1, MID_Y + 0.2, LEFT, BOTTOM),
])

# E
GLYPHS["E"] = G(0.95, [
    (LEFT, TOP, LEFT, BOTTOM),
    (LEFT, TOP, RIGHT, TOP),
    (LEFT, MID_Y, RIGHT - 0.15, MID_Y),
    (LEFT, BOTTOM, RIGHT, BOTTOM),
])

# F
GLYPHS["F"] = G(0.95, [
    (LEFT, TOP, LEFT, BOTTOM),
    (LEFT, TOP, RIGHT, TOP),
    (LEFT, MID_Y, RIGHT - 0.2, MID_Y),
])

# G
GLYPHS["G"] = G(1.0, [
    (RIGHT - 0.05, TOP + 0.12, LEFT + 0.15, TOP),
    (LEFT + 0.15, TOP, LEFT, MID_Y),
    (LEFT, MID_Y, LEFT + 0.15, BOTTOM),
    (LEFT + 0.15, BOTTOM, RIGHT, BOTTOM - 0.1),
    (RIGHT, BOTTOM - 0.1, RIGHT, MID_Y + 0.05),
    (RIGHT, MID_Y + 0.05, MID_X + 0.05, MID_Y + 0.05),
])

# H
GLYPHS["H"] = G(1.0, [
    (LEFT, TOP, LEFT, BOTTOM),
    (RIGHT, TOP, RIGHT, BOTTOM),
    (LEFT, MID_Y, RIGHT, MID_Y),
])

# I
GLYPHS["I"] = G(0.7, [
    (MID_X, TOP, MID_X, BOTTOM),
    (LEFT, TOP, RIGHT, TOP),
    (LEFT, BOTTOM, RIGHT, BOTTOM),
])

# J
GLYPHS["J"] = G(1.0, [
    (RIGHT - 0.2, TOP, RIGHT - 0.2, BOTTOM - 0.1),
    (RIGHT - 0.2, BOTTOM - 0.1, RIGHT - 0.5, BOTTOM),
    (RIGHT - 0.5, BOTTOM, LEFT + 0.15, BOTTOM - 0.1),
])

# K
GLYPHS["K"] = G(1.0, [
    (LEFT, TOP, LEFT, BOTTOM),
    (RIGHT, TOP, LEFT + 0.1, MID_Y),
    (LEFT + 0.1, MID_Y, RIGHT, BOTTOM),
])

# L
GLYPHS["L"] = G(0.9, [
    (LEFT, TOP, LEFT, BOTTOM),
    (LEFT, BOTTOM, RIGHT, BOTTOM),
])

# M
GLYPHS["M"] = G(1.1, [
    (LEFT, BOTTOM, LEFT, TOP),
    (LEFT, TOP, MID_X, MID_Y),
    (MID_X, MID_Y, RIGHT, TOP),
    (RIGHT, TOP, RIGHT, BOTTOM),
])

# O
GLYPHS["O"] = G(1.0, [
    (LEFT + 0.1, MID_Y, LEFT + 0.2, TOP + 0.1),
    (LEFT + 0.2, TOP + 0.1, MID_X, TOP),
    (MID_X, TOP, RIGHT - 0.2, TOP + 0.1),
    (RIGHT - 0.2, TOP + 0.1, RIGHT - 0.1, MID_Y),
    (RIGHT - 0.1, MID_Y, RIGHT - 0.2, BOTTOM - 0.1),
    (RIGHT - 0.2, BOTTOM - 0.1, MID_X, BOTTOM),
    (MID_X, BOTTOM, LEFT + 0.2, BOTTOM - 0.1),
    (LEFT + 0.2, BOTTOM - 0.1, LEFT + 0.1, MID_Y),
])

# P
GLYPHS["P"] = G(0.95, [
    (LEFT, TOP, LEFT, BOTTOM),
    (LEFT, TOP, RIGHT - 0.1, TOP),
    (RIGHT - 0.1, TOP, RIGHT - 0.1, MID_Y),
    (RIGHT - 0.1, MID_Y, LEFT, MID_Y),
])

# Q
GLYPHS["Q"] = G(1.0, GLYPHS["O"]["strokes"] + [
    (MID_X + 0.05, MID_Y + 0.05, RIGHT, BOTTOM),
])

# R
GLYPHS["R"] = G(1.0, [
    (LEFT, TOP, LEFT, BOTTOM),
    (LEFT, TOP, RIGHT - 0.1, TOP),
    (RIGHT - 0.1, TOP, RIGHT - 0.1, MID_Y),
    (RIGHT - 0.1, MID_Y, LEFT, MID_Y),
    (LEFT + 0.2, MID_Y, RIGHT, BOTTOM),
])

# S
GLYPHS["S"] = G(1.0, [
    (RIGHT - 0.05, TOP + 0.15, MID_X, TOP),
    (MID_X, TOP, LEFT + 0.05, TOP + 0.15),
    (LEFT + 0.05, TOP + 0.15, LEFT + 0.15, MID_Y - 0.05),
    (LEFT + 0.15, MID_Y - 0.05, RIGHT - 0.15, MID_Y + 0.05),
    (RIGHT - 0.15, MID_Y + 0.05, RIGHT - 0.05, BOTTOM - 0.15),
    (RIGHT - 0.05, BOTTOM - 0.15, MID_X, BOTTOM),
    (MID_X, BOTTOM, LEFT + 0.05, BOTTOM - 0.15),
])

# T
GLYPHS["T"] = G(1.0, [
    (LEFT, TOP, RIGHT, TOP),
    (MID_X, TOP, MID_X, BOTTOM),
])

# U
GLYPHS["U"] = G(1.0, [
    (LEFT, TOP, LEFT, BOTTOM - 0.15),
    (LEFT, BOTTOM - 0.15, MID_X, BOTTOM),
    (MID_X, BOTTOM, RIGHT, BOTTOM - 0.15),
    (RIGHT, BOTTOM - 0.15, RIGHT, TOP),
])

# V
GLYPHS["V"] = G(1.0, [
    (LEFT, TOP, MID_X, BOTTOM),
    (MID_X, BOTTOM, RIGHT, TOP),
])

# W
GLYPHS["W"] = G(1.2, [
    (LEFT, TOP, LEFT + 0.25, BOTTOM),
    (LEFT + 0.25, BOTTOM, MID_X, TOP),
    (MID_X, TOP, RIGHT - 0.25, BOTTOM),
    (RIGHT - 0.25, BOTTOM, RIGHT, TOP),
])

# X
GLYPHS["X"] = G(1.0, [
    (LEFT, TOP, RIGHT, BOTTOM),
    (RIGHT, TOP, LEFT, BOTTOM),
])

# Y
GLYPHS["Y"] = G(1.0, [
    (LEFT, TOP, MID_X, MID_Y),
    (RIGHT, TOP, MID_X, MID_Y),
    (MID_X, MID_Y, MID_X, BOTTOM),
])

# Z
GLYPHS["Z"] = G(1.0, [
    (LEFT, TOP, RIGHT, TOP),
    (RIGHT, TOP, LEFT, BOTTOM),
    (LEFT, BOTTOM, RIGHT, BOTTOM),
])

# Digits 0–9 (geometric)
GLYPHS["0"] = G(1.0, GLYPHS["O"]["strokes"])
GLYPHS["1"] = G(0.8, [
    (MID_X, TOP, MID_X, BOTTOM),
    (MID_X - 0.2, TOP + 0.2, MID_X, TOP),
])
GLYPHS["2"] = G(1.0, [
    (LEFT + 0.05, TOP + 0.15, MID_X, TOP),
    (MID_X, TOP, RIGHT - 0.05, TOP + 0.15),
    (RIGHT - 0.05, TOP + 0.15, RIGHT - 0.1, MID_Y),
    (RIGHT - 0.1, MID_Y, LEFT + 0.1, BOTTOM),
    (LEFT + 0.1, BOTTOM, RIGHT, BOTTOM),
])
GLYPHS["3"] = G(1.0, [
    (LEFT + 0.05, TOP + 0.15, MID_X, TOP),
    (MID_X, TOP, RIGHT - 0.05, TOP + 0.15),
    (RIGHT - 0.05, TOP + 0.15, RIGHT - 0.1, MID_Y),
    (RIGHT - 0.1, MID_Y, MID_X, MID_Y),
    (MID_X, MID_Y, RIGHT - 0.1, MID_Y + 0.01),
    (RIGHT - 0.1, MID_Y + 0.01, RIGHT - 0.05, BOTTOM - 0.15),
    (RIGHT - 0.05, BOTTOM - 0.15, MID_X, BOTTOM),
    (MID_X, BOTTOM, LEFT + 0.05, BOTTOM - 0.15),
])
GLYPHS["4"] = G(1.0, [
    (RIGHT - 0.2, TOP, RIGHT - 0.2, BOTTOM),
    (LEFT, MID_Y, RIGHT - 0.2, MID_Y),
    (LEFT, MID_Y, RIGHT - 0.5, TOP),
])
GLYPHS["5"] = G(1.0, [
    (RIGHT, TOP, LEFT, TOP),
    (LEFT, TOP, LEFT, MID_Y),
    (LEFT, MID_Y, RIGHT - 0.05, MID_Y),
    (RIGHT - 0.05, MID_Y, RIGHT, BOTTOM - 0.15),
    (RIGHT, BOTTOM - 0.15, MID_X, BOTTOM),
    (MID_X, BOTTOM, LEFT + 0.1, BOTTOM - 0.15),
])
GLYPHS["6"] = G(1.0, [
    (RIGHT - 0.05, TOP + 0.15, MID_X, TOP),
    (MID_X, TOP, LEFT + 0.1, TOP + 0.2),
    (LEFT + 0.1, TOP + 0.2, LEFT, MID_Y + 0.05),
    (LEFT, MID_Y + 0.05, LEFT + 0.15, BOTTOM),
    (LEFT + 0.15, BOTTOM, MID_X, BOTTOM),
    (MID_X, BOTTOM, RIGHT - 0.05, BOTTOM - 0.15),
    (RIGHT - 0.05, BOTTOM - 0.15, RIGHT - 0.1, MID_Y),
    (RIGHT - 0.1, MID_Y, LEFT + 0.1, MID_Y),
])
GLYPHS["7"] = G(1.0, [
    (LEFT, TOP, RIGHT, TOP),
    (RIGHT, TOP, LEFT + 0.2, BOTTOM),
])
GLYPHS["8"] = G(1.0, [
    (MID_X, MID_Y, LEFT + 0.1, TOP + 0.2),
    (LEFT + 0.1, TOP + 0.2, MID_X, TOP),
    (MID_X, TOP, RIGHT - 0.1, TOP + 0.2),
    (RIGHT - 0.1, TOP + 0.2, MID_X, MID_Y),
    (MID_X, MID_Y, LEFT + 0.15, BOTTOM - 0.2),
    (LEFT + 0.15, BOTTOM - 0.2, MID_X, BOTTOM),
    (MID_X, BOTTOM, RIGHT - 0.15, BOTTOM - 0.2),
    (RIGHT - 0.15, BOTTOM - 0.2, MID_X, MID_Y),
])
GLYPHS["9"] = G(1.0, [
    (LEFT + 0.05, BOTTOM - 0.15, MID_X, BOTTOM),
    (MID_X, BOTTOM, RIGHT - 0.1, BOTTOM - 0.2),
    (RIGHT - 0.1, BOTTOM - 0.2, RIGHT, MID_Y - 0.05),
    (RIGHT, MID_Y - 0.05, RIGHT - 0.15, TOP),
    (RIGHT - 0.15, TOP, MID_X, TOP),
    (MID_X, TOP, LEFT + 0.05, TOP + 0.15),
    (LEFT + 0.05, TOP + 0.15, LEFT + 0.1, MID_Y),
    (LEFT + 0.1, MID_Y, RIGHT - 0.1, MID_Y),
])


# --------------------------
# Stroke rendering (supersampled, anti-aliased)
# --------------------------

def draw_disk(mask, w, h, cx, cy, r):
    """Draw a filled disk (antialiased via supersampling done later)."""
    x0 = int(math.floor(cx - r))
    x1 = int(math.ceil (cx + r))
    y0 = int(math.floor(cy - r))
    y1 = int(math.ceil (cy + r))
    r2 = r * r
    for y in range(y0, y1 + 1):
        if y < 0 or y >= h:
            continue
        dy = y - cy
        dx_max2 = r2 - dy * dy
        if dx_max2 < 0:
            continue
        dx_max = math.sqrt(dx_max2)
        x_start = int(math.floor(cx - dx_max))
        x_end   = int(math.ceil (cx + dx_max))
        base = y * w
        for x in range(x_start, x_end + 1):
            if 0 <= x < w:
                mask[base + x] = 1.0  # binary coverage; AA comes from downsample


def swept_points(x1, y1, x2, y2, n=8, strength=1.0):
    """Return n points along the segment with a smooth perpendicular bow.

    `strength` is in pixels and controls how much the stroke bows outward
    (positive bows to one side; the caller can invert sign to flip).
    """
    pts = []
    dx = x2 - x1
    dy = y2 - y1
    seg_len = math.hypot(dx, dy)
    if seg_len < 1e-6:
        return [(x1, y1)] * n
    nx = -dy / seg_len
    ny = dx / seg_len
    for i in range(n):
        t = i / (n - 1)
        bx = x1 + dx * t
        by = y1 + dy * t
        # smooth bell-shaped bow: sin(pi * t)
        off = math.sin(math.pi * t) * strength
        pts.append((bx + nx * off, by + ny * off))
    return pts


def draw_thick_segment(mask, w, h, x1, y1, x2, y2, radius, start_radius=None, end_radius=None, ox=0.0, oy=0.0):
    """Draw a thick line segment with optional taper and offset.

    - `start_radius`, `end_radius`: if provided the local radius is linearly
      interpolated along the segment, allowing tapered strokes.
    - `ox`, `oy`: apply a constant offset to the whole segment (useful for
      rendering a subtle shadow/brush offset into a separate mask).
    """
    # Apply offset to the segment endpoints
    if ox != 0.0 or oy != 0.0:
        x1 += ox; x2 += ox; y1 += oy; y2 += oy

    dx = x2 - x1
    dy = y2 - y1
    seg_len2 = dx * dx + dy * dy
    if seg_len2 == 0:
        draw_disk(mask, w, h, x1, y1, radius if start_radius is None else start_radius)
        return

    # bounding box expanded by largest radius + 1 for AA
    max_r = radius
    if start_radius is not None:
        max_r = max(max_r, start_radius)
    if end_radius is not None:
        max_r = max(max_r, end_radius)
    x0 = int(math.floor(min(x1, x2) - max_r - 1))
    x1i = int(math.ceil (max(x1, x2) + max_r + 1))
    y0 = int(math.floor(min(y1, y2) - max_r - 1))
    y1i = int(math.ceil (max(y1, y2) + max_r + 1))

    inv_seg_len2 = 1.0 / seg_len2
    for yy in range(y0, y1i + 1):
        if yy < 0 or yy >= h:
            continue
        py = yy + 0.5
        base = yy * w
        for xx in range(x0, x1i + 1):
            if xx < 0 or xx >= w:
                continue
            px = xx + 0.5
            # Project point onto segment (param t in [0,1])
            t = ((px - x1) * dx + (py - y1) * dy) * inv_seg_len2
            if t <= 0.0:
                cx = x1
                cy = y1
            elif t >= 1.0:
                cx = x2
                cy = y2
            else:
                cx = x1 + t * dx
                cy = y1 + t * dy
            # radius at this point (allow taper)
            if start_radius is not None and end_radius is not None:
                r_here = lerp(start_radius, end_radius, t)
            else:
                r_here = radius
            dist = math.hypot(px - cx, py - cy)
            # linear AA over 1.0 hi-res pixel
            val = (r_here + 0.5 - dist)
            if val <= 0.0:
                continue
            cov = 1.0 if val > 1.0 else val
            idx = base + xx
            if mask[idx] < cov:
                mask[idx] = cov


def render_glyphs_to_mask(letters, size, stroke_px=22, spacing=0.12, ss=4):
    """
    Render the given letters (string with A-Z 0-9 and spaces) to a hi-res grayscale mask (0..1),
    using supersampling for antialiasing.
    """
    reduction_factor_for_second_letter=0.6
    # Supersampled canvas
    W = size * ss
    H = size * ss
    mask = [0.0] * (W * H)
    # subtle shadow/brush pass and inner highlight
    shadow_mask = [0.0] * (W * H)
    highlight_mask = [0.0] * (W * H)

    # Layout: normalize glyph height to 1.0 box; scale to fit into vertical bounds
    # Leave uniform paddings
    pad = 0.05  # normalized padding around (small edge on each side)
    box_h = 1.0 - 2 * pad
    # Compute total advance width
    advances = []
    total_w = 0.0
    for ch in letters:
        if ch == " ":
            adv = 0.35  # space width
        else:
            g = GLYPHS.get(ch)
            if not g:
                continue
            adv = g["w"]
        advances.append((ch, adv))
        total_w += adv
        total_w += spacing if ch != " " else spacing * 0.6
    if advances:
        total_w -= spacing  # no trailing spacing

    # Ensure a minimum pixel edge (so letters never touch the image border)
    min_edge_px = 4  # in final pixels
    min_edge_hi = min_edge_px * ss

    # Compute pad in hi-res pixels (at least min_edge_hi)
    pad_px = max(int(round(pad * size * ss)), min_edge_hi)

    # Add a tiny extra hi-res padding on the right to guarantee a visible edge
    extra_right_hi = ss  # one final output pixel worth of extra hi-res padding

    # Scale so that glyphs fit horizontally into the available pixel width
    pad_left = pad_px
    pad_right = pad_px + extra_right_hi
    avail_w = max(1, W - pad_left - pad_right)
    scale_px = avail_w / max(1e-6, total_w)

    # Convert normalized coords to pixels (within inner box)
    def NX(x): return x * scale_px
    def NY(y): return y * (H - pad_left - pad_right)

    # Stroke radius in hi-res pixels
    radius = stroke_px * ss / 2.0

    # Draw each glyph; start at left pad (shifted 4 pixels left)
    x_cursor = pad_left - 4 * ss
    for ch, adv in advances:
        if ch == " ":
            x_cursor += adv * scale_px + spacing * 0.6 * scale_px
            #reset radius after a space
            radius = stroke_px * ss / 2.0
            continue
        g = GLYPHS.get(ch)
        if not g:
            x_cursor += spacing * scale * size * ss
            continue
        for (x1, y1, x2, y2) in g["strokes"]:
            X1 = x_cursor + NX(x1)
            X2 = x_cursor + NX(x2)
            Y1 = pad_px + NY(y1)
            Y2 = pad_px + NY(y2)
            # compute perpendicular for subtle offset shadow
            dx_px = X2 - X1
            dy_px = Y2 - Y1
            seg_len = math.hypot(dx_px, dy_px)
            if seg_len > 1e-6:
                nx = -dy_px / seg_len
                ny = dx_px / seg_len
            else:
                nx = 0.0
                ny = 0.0
            # shadow: slightly offset in the perpendicular direction and a bit thinner
            draw_thick_segment(shadow_mask, W, H,
                               X1 + nx * radius * 0.35, Y1 + ny * radius * 0.35,
                               X2 + nx * radius * 0.35, Y2 + ny * radius * 0.35,
                               radius * 0.9,
                               start_radius=radius * 0.9,
                               end_radius=radius * 0.85)
            # main stroke: tapered for an artistic brush-like profile
            draw_thick_segment(mask, W, H, X1, Y1, X2, Y2, radius,
                               start_radius=radius * 1.15,
                               end_radius=radius * 0.6)
            # inner highlight: thin stroke offset slightly opposite the shadow
            draw_thick_segment(highlight_mask, W, H,
                               X1 - nx * radius * 0.15, Y1 - ny * radius * 0.15,
                               X2 - nx * radius * 0.15, Y2 - ny * radius * 0.15,
                               radius * 0.4,
                               start_radius=radius * 0.35,
                               end_radius=radius * 0.25)
        x_cursor += g["w"] * scale_px + spacing * scale_px
        #reduce radius for the second letter
        radius = (stroke_px*reduction_factor_for_second_letter) * ss / 2.0
    # Return three hi-res masks for separate compositing
    return mask, shadow_mask, highlight_mask, W, H


# --------------------------
# Text handling & main API
# --------------------------
"""
i need a function in python def extract_initial_letters(text: str, lettersamount: int, uppercase=False) -> str: that takes a string and a number and a bool uppercase param. It will extract a number X of letters (in uppercase if indicated by the uppercase param) indicated by lettersamount (e.g. 4) in this way: take all initials of the string until number X. If there arent enough words use the next letters of the first word X as placeholder. e.g. 
for X=4 and string="first word of area" -> "fwoa".
for X=4 and string="first word area" -> "fiwoa".
for X=4 and string="first word" -> "firw".
for X=5 and string="first word of area" -> "fiwoa".
any questions before coding?
"""
import re

 

def extract_initial_letters(text: str, lettersamount: int=4, uppercase=True) -> str:
    words = re.findall(r'\b\w+\b', text)
    if not words:
        # hardcoded fallback word
        words = ["losCrossos"]

    # Take one initial from each word
    initials = [w[0] for w in words if w]

    # If not enough initials, fill from *next letters* of the first word
    if len(initials) < lettersamount:
        first_word = words[0]
        # number of missing letters
        needed = lettersamount - len(initials)
        # take next letters from first word (after the first letter)
        extra = first_word[1:1 + needed]
        # if even the first word is too short, pad with X
        if len(extra) < needed:
            extra += "X" * (needed - len(extra))
        # insert filler letters right after the first initial
        initials = [initials[0]] + list(extra) + initials[1:]

    # if still shorter than requested (edge cases), pad with X
    if len(initials) < lettersamount:
        initials += ["X"] * (lettersamount - len(initials))

    result = ''.join(initials[:lettersamount])
    return result.upper() if uppercase else result


def old_extract_initial_letters(text: str) -> str:
    words = [w for w in text.strip().split() if w]
    if not words:
        return "AA"  # fallback
    if len(words) >= 2:
        s = words[0][:2] + " " + words[1][:2]
    else:
        s = words[0][:2]
    return s.upper()


def crossos_make_icon_artsy(text: str,
              outfile: str,
              size: int = 256,
              fg=(0, 0, 0, 255),
              bg=(255, 255, 255, 255),
              stroke_px: int = 22,
              supersample: int = 10):
    """
    Create a 256x256 logo with stroke-rendered letters (A-Z, 0-9).
    - text: input string; we use first 2 letters of first 2 words (or first 2 of one word)
    - outfile: path ending in .png or .ico
    - size: output size (default 256)
    - fg, bg: RGBA tuples (0..255)
    - stroke_px: stroke thickness in output pixels (approximate)
    - supersample: supersampling factor for antialiasing (4 is good)
    """
    letters = extract_initial_letters(text)
    # Render supersampled masks (main, shadow, highlight)
    mask_hi, shadow_hi, highlight_hi, W, H = render_glyphs_to_mask(letters, size=size, stroke_px=stroke_px, spacing=0.06, ss=supersample)
    # Downsample each mask to final size
    mask, w, h = downsample_mask(mask_hi, W, H, supersample)
    shadow, _, _ = downsample_mask(shadow_hi, W, H, supersample)
    highlight, _, _ = downsample_mask(highlight_hi, W, H, supersample)

    # Precompute darker and lighter foreground variations
    def darken(col, amt=40):
        return (max(0, col[0] - amt), max(0, col[1] - amt), max(0, col[2] - amt), col[3])
    def lighten(col, amt=40):
        return (min(255, col[0] + amt), min(255, col[1] + amt), min(255, col[2] + amt), col[3])
    dark_fg = darken(fg, 36)
    light_fg = lighten(fg, 56)

    # Compose RGBA using layered masks: shadow -> main -> highlight
    out = bytearray(w * h * 4)
    for y in range(h):
        for x in range(w):
            idx = y * w + x
            sh_a = clamp(shadow[idx], 0.0, 1.0)
            ma_a = clamp(mask[idx], 0.0, 1.0)
            hi_a = clamp(highlight[idx], 0.0, 1.0)

            # start with background
            bg_col = bg
            # shadow (subtle darkening)
            if sh_a > 0.001:
                bg_col = compose_rgba_over(bg_col, dark_fg, sh_a * 0.55)
            # main stroke
            if ma_a > 0.001:
                bg_col = compose_rgba_over(bg_col, fg, ma_a)
            # highlight on top
            if hi_a > 0.001:
                bg_col = compose_rgba_over(bg_col, light_fg, hi_a * 0.6)

            r, g, b, a_out = bg_col
            i = idx * 4
            out[i + 0] = r
            out[i + 1] = g
            out[i + 2] = b
            out[i + 3] = a_out
    # Encode PNG
    png_bytes = encode_png(bytes(out), w, h)
    # Save as PNG or ICO
    write_png_or_ico(png_bytes, Path(outfile), size)

#crossos_make_icon_artsy(text="Tester Comfy Install", outfile="mylogo.ico")














### END engine3















































































































































# -*- coding: utf-8 -*-

"""
 
A single-file, cross-platform (Windows/Linux/macOS) installer/repairer for Python repositories
driven by a .txt instruction file.

- No external packages required (stdlib only).
- Modes:
  * install
  * repair (with --embedded for embedded/portable distributions)

Implements commands (case-insensitive) from the .txt, in order:
  - PYTHON <version>
  - RFILTER <pkg1> <pkg2> ...
  - REQFILE <path-or-URL>
  - GITCLONE|GITCLON <url> <path_suffix>
  - REQSCAN <path_suffix>
  - STARTER <label or "label with spaces"> <args...>

See the user's spec for full semantics.
"""

import argparse
import os
import sys
import subprocess
import shutil
import tempfile
import urllib.request
import urllib.parse
import urllib.error
import ssl
import platform
import re
from pathlib import Path



# ========= Global defaults & flags =========
APP_NAME="Pynst 1.0"
GLOBAL_EXPERIMENTAL_FEATURE_UV=True
GLOBAL_SETTING_SHOW_CMD_NR=True
#main modes of operation

STARTOPTION_MODE_SENSOINSTALL="senso"
STARTOPTION_MODE_INSTALL="install"
STARTOPTION_MODE_REBUILD="revenv"
STARTOPTION_INPUTFILE="inputfile"
STARTOPTION_INPUTDIR="targetdirectory"
STARTOPTION_EMBEDDED="embedded"
STARTOPTION_NODESKTOP="nodesktop"
STARTOPTION_DRYRUN="dryrun"
STARTOPTION_VERBOSE="verbose"
STARTOPTION_BACKUP="backup"
STARTOPTION_NOBLOB="noblob"
STARTOPTION_VENVNAME="venvname"
STARTOPTION_FORCEGITLATEST="gitlatest"
STARTOPTION_FORCEGITSTABLE="gitstable"#TODO
STARTOPTION_DEBUGTEST="debugtest"
STARTOPTION_SAFECHECK="safecheck"
STARTOPTION_FORCEUPDATE = "update"
STARTOPTION_FORCEUPGRADE = "upgrade"
STARTOPTION_SYSREPORT = "sysreport"
STARTOPTION_COPYMODE = "copymode"
STARTOPTION_MATCHMODE = "matchmode"
    
DEFAULT_PYTHON_VERSION = "3.13"
COMFYUI_PYTHON_EMBEDDED_FOLDER_NAME="python_embedded"
COMFYUI_PYTHON_EMBEDDED_FOLDER_NAME_FALLBACK="python_embeded"

DEFAULT_VENV_NAME_MAC=".env_mac"
DEFAULT_VENV_NAME_WINDOWS=".env_win"
DEFAULT_VENV_NAME_LINUX=".env_lin"
DEFAULT_REQUIREMENTS_FILENAME="requirements.txt"

STARTER_NO_DESKTOP = False
DRYRUN = False
VERBOSE = False
BACKUP = False
GLOBAL_OPTION_FORCE_REINSTALL =False 
OVERRIDE_COPYMODE = None
OVERRIDE_MATCHMODE = None


#download options
BLOB_COLLECT_DIR="BLOB_COLLECT_"
BLOB_SOURCE_PREFIX="BLOB_REPO_"
COPYMODE_VAR="COPYMODE"
MATCHMODE_VAR="MATCHMODE"
ENV_FILENAME = ".env"
ENV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ENV_FILENAME)
_cache_config_logged = False
PLACEHOLDERDIR_LIN="/testdirplaceholder"
PLACEHOLDERDIR_WIN="C:\\testdirplaceholder"

def get_sysreport():
    """Generate anonymized system report for debugging."""
    import platform
    import socket
    import hashlib
    import getpass
    
    report = {}
    report['platform'] = sys.platform
    report['os'] = platform.system()
    report['os_release'] = platform.release()
    report['os_version'] = platform.version()
    report['architecture'] = platform.architecture()
    report['machine'] = platform.machine()
    report['processor'] = platform.processor()
    report['python_version'] = sys.version
    report['python_executable'] = sys.executable
    
    # Anonymize hostname by hashing it
    hostname = socket.gethostname()
    report['hostname_hash'] = hashlib.sha256(hostname.encode()).hexdigest()[:16]  # first 16 chars of hash
    
    # CPU count
    try:
        report['cpu_count'] = os.cpu_count()
    except:
        report['cpu_count'] = 'unknown'
    
    # Get user name for anonymization
    try:
        user_name = getpass.getuser()
    except:
        user_name = os.environ.get('USERNAME') or os.environ.get('USER') or 'unknown'
    
    # Path-related environment variables
    path_vars = {}
    for key, value in os.environ.items():
        if os.sep in value or (sys.platform == 'win32' and ';' in value and '\\' in value):  # likely a path variable
            # Anonymize user name in the value
            anonymized_value = value.replace(user_name, '<USER>')
            # Also anonymize home directory
            home = str(Path.home())
            anonymized_value = anonymized_value.replace(home, '<HOME>')
            path_vars[key] = anonymized_value
    
    report['path_vars'] = path_vars
    
    return report

# Standard colors
BLACK   = '\033[30m'
RED     = '\033[31m'
GREEN   = '\033[32m'
YELLOW  = '\033[33m'
BLUE    = '\033[34m'
MAGENTA = '\033[35m'   # aka PURPLE
CYAN    = '\033[36m'
WHITE   = '\033[37m'

# Bright colors
BRIGHT_BLACK   = '\033[90m'   # often appears as GRAY
BRIGHT_RED     = '\033[91m'
BRIGHT_GREEN   = '\033[92m'
BRIGHT_YELLOW  = '\033[93m'
BRIGHT_BLUE    = '\033[94m'
BRIGHT_MAGENTA = '\033[95m'   # aka PURPLE
BRIGHT_CYAN    = '\033[96m'
BRIGHT_WHITE   = '\033[97m'

BOLD = '\033[1m'
UNDERLINE = '\033[4m'

COLOR_APP_SECTION=BRIGHT_MAGENTA
COLOR_TASK = GREEN     
COLOR_SUBTASK = BLUE
COLOR_SUBSUBTASK = CYAN
COLOR_ERROR = RED
COLOR_WARNING=YELLOW
COLOR_SYSCALL=BRIGHT_BLACK

COLOR_RESET = "\033[0m"

#Here a full list of the commands with their placeholder var names for python and an explanation of what they do in the differen modes.
 
CMD_COMMENTEDOUT_LINE=      "#" #|**Arguments:** any. <br> **Description**: comment line. this line will be ignored.
CMD_PYTHON=                 "PYTHON" #|**Arguments:** a float number (python version). <br> **Description**:  set python version to be used for venvs from now on.. Script will abort if an existing venv has another version (unless the venv shall be deleted and rebuilt). in revenv mode pynst will delete existing venvs and create a new venv with the scpecified version. on embedded python it will empty the venv and rebuild it.
CMD_SETVENV=                "SETVENV" #|**Arguments:** a directory path relative to the target directory. <br> **Description**:  Ensures a venv exists at the path provided. Either by looking is one exists or by creating a new one. This path is also scanned for a requirements.txt file, if so then this file is installed automatically.
CMD_PIPREQFILE=             "REQFILE" #|**Arguments:** a file path relative to the target directory or a remote url to a file. <br> **Description**:  installs a requirements file to the current venv. local or remote.
CMD_PIPREQFILE_FORCE=       "REQFILEFORCE" #|**Arguments:** a file path relative to the target directory or a remote url to a file. <br> **Description**:  installs a requirements file to the current venv. local or remote.
CMD_PIPREQPACKAGE=          "PIPINST" #|**Arguments:** a list of arguments to be passed directly to "pip install". <br> **Description**:  installs wheels or modules to the current venv. Can be wheel file URL (not a file path) or a pip package
CMD_RFILTER=                "RFILTER" #|**Arguments:** a list of words. <br> **Description**:  Filter out packages (from REQ* commands) from now on. Filter is reset when the command is used again with no parameters. these packages will not be installed if present on req files. can be reset by putting single command with no params. The words are filtered by looking at the start of a line until a not allowed letter appears (any letter apart from A-Z, a-z, '-' or '_'). We anchor at start (ignoring leading whitespace). Example "torch" matches: 'torch==2.1.0', 'torch ', 'torch[extra]', 'torch\t', 'torch; python_version<"3.12"'. Does NOT match 'torchaudio' or 'torchvision'.
CMD_GITCLONE=               "CLONEIT" #|**Arguments:** an url to a repository AND a directory path relative to target AND an optional target directory name. <br> **Description**:  clone a repo into a dir. The directory will be created if it does not exist. If target directory name is omitted, default repo name is used.
CMD_BLOBCLONE=              "CLONELF" #|**Arguments:** an url to a repository AND a directory path relative to target AND an optional target directory name. <br> **Description**:  clone a repo into a dir. Deletes the .git history after cloning to save space. The directory will be created if it does not exist. If target directory name is omitted, default repo name is used.
CMD_REQSCAN=                "REQSCAN" #|**Arguments:** a directory path relative to the target directory. <br> **Description**:  Specifies a directory to scan for subdirectories (git repositories) with "requirements.txt" to install. git repositories found, will be updated first. Will not update code in senso mode  
CMD_GETFILE=                "GETFILE" #|**Arguments:** url to a file. <br> **Description**:  Downloads a file to a directory. Only downloads if the file does not exist or has a different size than the remote file.  
CMD_GETBLOB=                "GETBLOB" #|**Arguments:** url to a file. <br> **Description**:  Downloads a file to a directory. Used for large files (e.g. models). Same as GETFILE but this command has an option to disable the downloads of this kind.
CMD_PRINT=                  "PRINTIT" #|**Arguments:** any number of words. <br> **Description**:  Prints an info message for the user to command line. e.g. when you know that the next step is going to take a long time. "the next step might take a while"
CMD_CONFIRM_FILE_OR_ABORT=  "HASFILE" #|**Arguments:** a file path relative to the target directory. <br> **Description**:  Checks that a file exists. Aborts run if it fails.
CMD_PAUSE=                  "PAUSEIT" #|**Arguments:** none. <br> **Description**:  Pauses the execution until user confirms   
CMD_SHORTCUT_DESK_ICON  =   "DESKICO" #|**Arguments:** a python file path (relative to target dir) wiht arguments. <br> **Description**:  Creates a Desktop icon with a command line   
CMD_SHORTCUT_DESK_SCRIPT=   "DESKEXE" #|**Arguments:** a python file path (relative to target dir) wiht arguments.. <br> **Description**:  Creates a Desktop script with a command line  
CMD_SHORTCUT_BASE_ICON  =   "HOMEICO" #|**Arguments:** a python file path (relative to target dir) wiht arguments.. <br> **Description**:  Creates a Installdir icon with a command line   
CMD_SHORTCUT_BASE_SCRIPT=   "HOMEEXE" #|**Arguments:** a python file path (relative to target dir) wiht arguments.. <br> **Description**:  Creates a installdir script with a command line   
CMD_PYNSTIT=                "PYNSTIT" #|**Arguments:** normal pynst arguments. <br> **Description**: installs a pynst  
CMD_XRUNCOMMAND_GIT =       "XRUNCMD_GIT" #|**Arguments:** commands to pass directly to git. <br> **Description**: Runs a git command directly 
CMD_XRUNCOMMAND_PIP =       "XRUNCMD_PIP" #|**Arguments:** commands to pass directly to pip. <br> **Description**:  Advanced: Raw command line passed to pip.       
CMD_EXEC =                  "XRUNPYTHONFILE" #|**Arguments:** commands to pass directly to python. <br> **Description**:  Runs a python file (arguments and params allowed)   

#TODO: use keyword CONFIRM

TOKEN_INPUTFILE_COMMAND_PREFIX="CMD"
TOKEN_PRINT_PREFIX="Info: "
TOKEN_TASK_DELIM=""
TOKEN_SUB_TASK_DELIM="-"
TOKEN_SUBSUB_TASK_DELIM="---"
# ========= Utility logging =========


def show_ansi_colors():
    reset = "\033[0m"
    colors = {
        30: "Black", 31: "Red", 32: "Green", 33: "Yellow",
        34: "Blue", 35: "Magenta", 36: "Cyan", 37: "White",
        90: "Bright Black (Gray)", 91: "Bright Red", 92: "Bright Green",
        93: "Bright Yellow", 94: "Bright Blue", 95: "Bright Magenta",
        96: "Bright Cyan", 97: "Bright White"
    }
    
    for code, name in colors.items():
        print(f"\033[{code}m{code} - {name}{reset}")
        
        

    
    
def log_app_section(msg: str):
    print(f"{UNDERLINE}{BOLD}{COLOR_APP_SECTION}{msg}{COLOR_RESET}")

def log_task(msg: str):
    print(f"{COLOR_TASK}{TOKEN_TASK_DELIM}{msg}{COLOR_RESET}")


def log_subtask(msg: str):
    print(f"{COLOR_SUBTASK}{TOKEN_SUBSUB_TASK_DELIM}{msg}{COLOR_RESET}")

def log_subsubtask(msg: str):
    print(f"{COLOR_SUBSUBTASK}{TOKEN_SUB_TASK_DELIM}{msg}{COLOR_RESET}")

def log_warning(msg: str):
    print(f"{COLOR_WARNING}{msg}{COLOR_RESET}")

def log_syscall(msg: str, cmd:str):
    print(f"{COLOR_SUBSUBTASK}{TOKEN_SUBSUB_TASK_DELIM}{msg}: {COLOR_SYSCALL}{str(cmd)}{COLOR_RESET}")
    
def log_error(msg: str):
    print(f"{COLOR_ERROR}{msg}{COLOR_RESET}")

def abort(msg: str, code: int = 1):
    log_error(msg)
    sys.exit(code)


import io
def run_cmd(cmd, cwd=None, task_description=None) -> int:
    """
    Run a command with optional output suppression.
    Returns the process return code.
    """
    if task_description is not None:
        log_subsubtask(f"Executing task: {task_description}")
        
    if DRYRUN:
        log_syscall(f"[DRYRUN] would run (workdir={cwd or os.getcwd()})",' '.join(map(str, cmd)))
        return 0
    
    if VERBOSE:
        return subprocess.call(cmd, cwd=cwd )
    else:
# Silent run with forced ASCII environment to handle Unicode issues
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "ascii:replace"  # Force ASCII, replace invalid chars
        env["LANG"] = "C"  # Set locale to C to avoid Unicode issues
        try:
            p = subprocess.run(
                cmd,
                cwd=cwd,
                stdout=subprocess.DEVNULL,  # Discard output
                stderr=subprocess.DEVNULL,  # Discard errors
                env=env  # Use modified environment
            )
            return p.returncode
        except Exception:
            # Fallback to basic run if environment tweak fails
            p = subprocess.run(
                cmd,
                cwd=cwd,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            return p.returncode

def is_valid_version_format(version: str) -> bool:
    """
    Validates if a string is formatted like a software version number.
    Examples: '3', '3.22', '3.22.22'
    
    Args:
        version (str): The string to validate
        
    Returns:
        bool: True if the string is a valid version number format, False otherwise
    """
    # Check if string is empty or contains non-numeric/non-dot characters
    if not version or not all(c.isdigit() or c == '.' for c in version):
        return False
    
    # Split by dots
    parts = version.split('.')
    
    # Check if there's at least one part and no empty parts
    if not parts or '' in parts:
        return False
        
    # Check if all parts are numeric
    try:
        return all(part.isdigit() for part in parts)
    except ValueError:
        return False


def ensure_utf8(path: Path):
    """
    Ensure a text file is UTF-8 encoded. If not, re-save with replacement characters.
    """
    raw = path.read_bytes()
    try:
        raw.decode("utf-8")
        return
    except UnicodeDecodeError:
        text = raw.decode(errors="replace")
        path.write_text(text, encoding="utf-8")

def which(exe: str) -> str | None:
    return shutil.which(exe)

def require_tool(exe: str, how_to: str):
    """
    Confirm a tool exists in PATH; otherwise abort with hint.
    """
    if which(exe) is None:
        abort(f"Required tool '{exe}' not found in PATH. {how_to}")



import sys

def validate_file(path, allowed_keywords, limited_keywords):
    """
    Validate a text file against keyword rules.
    
    Args:
        path (str): Path to the text file.
        allowed_keywords (set[str]): All keywords that are valid as line starters.
        limited_keywords (dict[str, int]): Keywords with usage limits.
                                           Example: {"ONCE_ONLY": 1, "TEN_TIMES": 10}
    """
    counts = {k: 0 for k in limited_keywords}

    with open(path, "r", encoding="utf-8") as f:
        for lineno, line in enumerate(f, start=1):
            stripped = line.strip()
            if not stripped:
                continue  # skip empty lines if allowed (remove this if not allowed)
            
            first_word = stripped.split()[0]

            # Rule 1: line must start with allowed keyword
            if first_word not in allowed_keywords:
                log_subsubtask(f"FilePrecheck: on Inputfile Error at line {lineno}: '{first_word}' is not an allowed keyword (is not in allowed list for this version).")
                sys.exit(1)

            # Rule 2: count restricted keywords
            if first_word in limited_keywords:
                counts[first_word] += 1
                if counts[first_word] > limited_keywords[first_word]:
                    log_subsubtask(f"FilePrecheck:  on Inputfile: Error at line {lineno}: '{first_word}' "
                          f"exceeds allowed limit ({limited_keywords[first_word]}).")
                    sys.exit(1)


# ========= Python / venv helpers =========
def python_cmd_for_version(version: str) -> list[str]:
    """
    Construct the command to invoke the specified Python version (system Python, not venv).
    Windows: py -3.12
    Linux/macOS: python3.12
    """
    system = platform.system().lower()
    if system == "windows":
        return ["py", f"-{version}"]
    else:
        return [f"python{version if version.startswith('3.') else '3.' + version.split('.')[-1]}"]


import subprocess
import re
import os

def check_python_version(exec_path: str, desired_version: str) -> bool:
    """
    Check if the Python executable at exec_path matches the desired version.
    
    Args:
        exec_path (str): Path to the Python executable
        desired_version (str): Desired version (e.g., '3', '3.12', '3.12.1')
    
    Returns:
        bool: True if version matches, False otherwise
    
    Raises:
        FileNotFoundError: If the executable path doesn't exist
        PermissionError: If the executable cannot be run
        RuntimeError: If version cannot be determined
    """
    # Validate executable path
    if not os.path.isfile(exec_path):
        abort(f"Python executable not found at: {exec_path}")
    
    # Ensure executable is accessible
    if not os.access(exec_path, os.X_OK):
        abort(f"No executable permissions for: {exec_path}")
    
    try:
        # Run python --version command
        result = subprocess.run(
            [exec_path, "--version"],
            capture_output=True,
            text=True,
            check=True
        )
        
        # Extract version from output (stdout or stderr)
        output = result.stdout or result.stderr
        version_match = re.search(r"Python (\d+(?:\.\d+)*)", output)
        
        if not version_match:
            abort("Could not determine Python version")
        
        actual_version = version_match.group(1)
        
        # Escape desired_version for regex and replace dots with literal dots
        desired_version_escaped = re.escape(desired_version)
        
        # Create regex pattern to match desired version
        pattern = f"^{desired_version_escaped}(?:\\.\\d+)*$"
        
        # Check if actual version matches the desired version pattern
        result_matches=bool(re.match(pattern, actual_version))
        if result_matches==False:
            log_subsubtask(f"Version does not match: need '{desired_version}' but got '{actual_version}'")
        return result_matches
    
    except subprocess.CalledProcessError:
        abort(f"Failed to execute {exec_path} --version")
    except Exception as e:
        abort(f"Error checking Python version: {str(e)}")
    
    

def check_system_python_version_available(version: str):
    cmd = python_cmd_for_version(version) + ["--version"]
    try:
        rc = run_cmd(cmd=cmd,task_description=f"checking availability of system python version: {version}")
        if rc != 0:
                abort(f"Python {version} not available on this system. Please install it and try again.")
    except Exception as e:
        abort(f"Python {version} not available on this system. Please install it and try again.")

def ensure_venv_exists(venv_path: Path, venv_python_exec: str, required_python_version: str=None, do_backup: bool=False, operation_mode=None, embedded_mode=False, path_for_requirementstxt=None, current_filters: list[str]=None ):
    """
    ensure a venv exists:
    if venv exists based on OP_mode: 
        -if backup mode
            -do backup (embedded copy, non embedded rename)
        -if sensoinstall:
            -do nothing
        elif install:
            -upgrade pip
        elif rebuild:
            -embedded 
                -empty venv
            -non embeded
                -delete and recreate
            -upgrade pip
    if venv does not exist:
        -if embedded:
            -error
        else:
            -create one
"""

    #ENSURE A VENV EXISTS
    #PRE-Existing VENV
    if venv_path.exists():
        log_subsubtask("Found a venv at the location")
        

        #precheck
        if operation_mode==STARTOPTION_MODE_SENSOINSTALL or operation_mode == STARTOPTION_MODE_INSTALL:
            if os.path.exists(venv_python_exec)==False:
                abort(f"Python executable does not exist or corrupted. Maybe run in rebuild mode to fix: {venv_python_exec}")
        
        
        #First: HANDLE BACKUP
        if do_backup:
            bak = unique_bak_name(venv_path)
            if DRYRUN:
                log_subsubtask(f"[DRYRUN] Would backup existing venv '{venv_path}' -> '{bak}'")
            else:
                log_subsubtask(f"Backing up existing venv to: {bak}")
                if embedded_mode:
                    shutil.copytree(venv_path, bak)
                else:
                    venv_path.rename(bak)

        #now handle existing venv
        if operation_mode==STARTOPTION_MODE_SENSOINSTALL:
            log_subsubtask("Will use existing venv but will not upgrade it due to extra safe settings")
            return
        if operation_mode==STARTOPTION_MODE_INSTALL:
            log_subsubtask("Will use existing venv and upgrade it to latest pip")
            pip_upgrade_pip(venv_python_exec)
            return
        if operation_mode==STARTOPTION_MODE_REBUILD:
            if embedded_mode:
                log_subsubtask("Will empty embedded venv to rebuild it")
                # empty venv
                uninstall_all_packages(venv_python_exec)
                # Verify empty
                if not is_venv_empty(venv_python_exec):
                    abort("Embedded environment is not empty after uninstalling all packages. Aborting.")
                if path_for_requirementstxt is not None:
                    pip_install_requirements_file(python_exec=venv_python_exec, req_file=path_for_requirementstxt, current_filters=current_filters, fail_label=str(path_for_requirementstxt))
                return
            else:
                #delete venv
                if DRYRUN:
                    log_subsubtask(f"[DRYRUN] Would delete existing venv: {venv_path}")
                else:
                    log_subsubtask(f"Deleting existing venv to rebuild it")
                    shutil.rmtree(venv_path, ignore_errors=True)
                
    #at this point there is no venv.
    if required_python_version is None:
        log_subsubtask(f"setting Python version to {APP_NAME}-default: {required_python_version}")
        required_python_version = DEFAULT_PYTHON_VERSION
        check_system_python_version_available(required_python_version)

    # Create new venv
    cmd = python_cmd_for_version(required_python_version) + ["-m", "venv", str(venv_path)]
    rc = run_cmd(cmd=cmd, task_description=f"creating new venv: {venv_path}")
    if rc != 0:
        abort(f"Failed to create virtual environment at {venv_path}")
    
    #upgrade pip
    pip_upgrade_pip(venv_python_exec)

    #install requirements
    if path_for_requirementstxt is not None:
        pip_install_requirements_file(python_exec=venv_python_exec, req_file=path_for_requirementstxt, current_filters=current_filters, fail_label=str(path_for_requirementstxt))

    log_subsubtask(f"Created virtual environment: {venv_path}")




def get_theoretic_venv_python_executable(venv_path: Path) -> str:
    system = platform.system().lower()
    if system == "windows":
        return str(venv_path / "Scripts" / "python.exe")
    else:
        return str(venv_path / "bin" / "python")

def is_venv_empty(python_exec: str) -> bool:
    """
    True if 'pip freeze' returns zero packages.
    """
    if DRYRUN:
        # In dry-run, pretend it's empty to let flow proceed without side-effects.
        log_subsubtask("[DRYRUN] Assuming environment is empty for checks.")
        return True
    try:
        ensure_uv_is_installed(python_exec=python_exec)
        out = subprocess.check_output([python_exec, "-m", "uv", "pip", "freeze"], stderr=subprocess.STDOUT)
        lines = [l.strip() for l in out.decode("utf-8", errors="replace").splitlines() if l.strip()]
        return len(lines) == 0
    except Exception:
        return False


import os
import re
import shutil
import subprocess
def repair_venv_package_list(python_exec):
    """
    This function will scan the venv for oprhaned temp directories and delete them
    From pip source code:
    https://github.com/pypa/pip/blob/19.2.2/src/pip/_internal/utils/temp_dir.py#L87-L106
    directories starting with tilde are temp dirs and can be deleted.    
    """
    MODULENAME_REPAIR="VENVREPAIR"
    if DRYRUN:
        log_subsubtask(f"[DRYRUN] {MODULENAME_REPAIR}: Would run 'pip freeze' and repair broken packages.")
        return
    try:
        ensure_uv_is_installed(python_exec=python_exec)
        out = subprocess.check_output([python_exec, "-m", "uv", "pip", "freeze"], stderr=subprocess.STDOUT)
    except subprocess.CalledProcessError as e:
        abort("Failed to query installed packages via 'pip freeze'.")
    pkgs = [l.strip() for l in out.decode("utf-8", errors="replace").splitlines() if l.strip()]
    # Regular expression to match WARNING entries
    warning_pattern = re.compile(r'WARNING: Ignoring invalid distribution ~(\w+) \((.+)\)')
    # Set to store base directories from WARNINGs
    base_dir=None
    
    # First pass: process WARNING entries and collect base directory
    for entry in pkgs:
        match = warning_pattern.match(entry)
        if match:
            # Extract faulty package name and directory path
            dir_path = match.group(2)
            base_dir = dir_path
            log_subtask(f"{MODULENAME_REPAIR}: Found broken package in venv. Will attempt repair.")
            break
    # Second pass: if delete_all_tilde_dirs is True, remove all directories starting with ~
    if base_dir is not None:
        try:
            # List all items in the base directory
            for item in os.listdir(base_dir):
                if item.startswith('~'):
                    item_path = os.path.join(base_dir, item)
                    if os.path.isdir(item_path):
                        try:
                            shutil.rmtree(item_path)
                            log_subsubtask(f"Deleted temp directory: {item_path}")
                        except Exception as e:
                            abort(f"{MODULENAME_REPAIR}: Error deleting {item_path}: {e}")
        except Exception as e:
            abort(f"{MODULENAME_REPAIR}: Error accessing base directory {base_dir}: {e}")




def uninstall_all_packages(python_exec: str):
    """
    Uninstall all installed packages from the environment represented by python_exec.
    """
    log_subtask("Uninstalling all packages from current environment (pip freeze -> pip uninstall -y) ...")
    ensure_uv_is_installed(python_exec=python_exec)
    
    if DRYRUN:
        log_subsubtask("[DRYRUN] Would run 'pip freeze' and uninstall all packages.")
        return
    try:
        out = subprocess.check_output([python_exec, "-m", "uv", "pip", "freeze"], stderr=subprocess.STDOUT)
    except subprocess.CalledProcessError as e:
        abort("Failed to query installed packages via 'pip freeze'.")

    repair_venv_package_list(python_exec=python_exec)

    pkgs = [l.strip() for l in out.decode("utf-8", errors="replace").splitlines() if l.strip()]
    if not pkgs:
        log_subsubtask("No packages installed.")
        return
    # Write to temp file to avoid command-line length limits
    with tempfile.NamedTemporaryFile("w", delete=False, encoding="utf-8", suffix=".txt") as tf:
        for p in pkgs:
            
            tf.write(p + "\n")
        temp_list = tf.name
    try:
        rc = run_cmd(cmd=[python_exec, "-m", "uv", "pip", "uninstall", "-y", "-r", temp_list], task_description="uninstalling packages")
        if rc != 0:
            abort("Failed to uninstall some packages.")
    finally:
        try:
            os.remove(temp_list)
        except OSError:
            pass

# ========= Requirements filtering & installation =========
def compile_rfilter_pattern(filters: list[str]) -> re.Pattern | None:
    """
    Build a case-insensitive regex that matches lines starting with any filtered package
    name followed by whitespace or a NON alphabetic symbol (not A-Z, a-z, '-' or '_').
    We anchor at start (ignoring leading whitespace).
    Example matches: 'torch==2.1.0', 'torch ', 'torch[extra]', 'torch\t', 'torch; python_version<"3.12"'
    Does NOT match 'torchaudio' when 'torch' is filtered.
    """
    if not filters:
        return None
    # Escape and join names; allow optional leading whitespace before name.
    name_alt = "|".join(re.escape(x) for x in filters)
    # Start-of-line (after optional whitespace), then one of names, then lookahead for
    # whitespace OR a char that is NOT in [A-Za-z_-]
    pat = rf"^\s*(?:{name_alt})(?=\s|[^A-Za-z_-])"
    return re.compile(pat, re.IGNORECASE)

def apply_rfilter_to_file(src_path: Path, filters: list[str]) -> Path:
    """
    If filters present, create a filtered temp requirements file and return its path.
    Otherwise return src_path.
    """
    if not filters:
        return src_path
    pat = compile_rfilter_pattern(filters)
    tmp_fd, tmp_path = tempfile.mkstemp(suffix=".txt")
    os.close(tmp_fd)
    tmp = Path(tmp_path)
    src_path = Path(src_path)
    with src_path.open("r", encoding="utf-8", errors="replace") as src, tmp.open("w", encoding="utf-8") as dst:
        for line in src:
            # Preserve comments and blank lines as-is unless they match (they won't)
            if pat and pat.search(line):
                log_subsubtask(f"filtering out this line: {line}")
                continue
            dst.write(line)
            
    return tmp

def parse_git_file_url(url: str):
    """
    Parse a git web URL (e.g. GitHub, GitLab, Bitbucket raw or blob link) into components.
    Returns dict with keys 'host', 'owner', 'repo', 'ref', 'path' or None if not recognized.
    """
    try:
        parsed = urllib.parse.urlparse(url)
        host = parsed.netloc.lower()
        path = parsed.path.lstrip('/')
        parts = path.split('/')

        # GitHub: github.com or raw.githubusercontent.com
        if host in ('github.com', 'raw.githubusercontent.com'):
            if len(parts) >= 3:
                owner = parts[0]
                repo = parts[1]
                if repo.endswith('.git'):
                    repo = repo[:-4]
                remainder = parts[2:]
                if host == 'github.com':
                    if remainder and remainder[0] in ('raw', 'blob'):
                        remainder = remainder[1:]
                if remainder and remainder[0] == 'refs' and len(remainder) >= 3 and remainder[1] == 'heads':
                    ref = remainder[2]
                    file_path = '/'.join(remainder[3:])
                elif remainder:
                    ref = remainder[0]
                    file_path = '/'.join(remainder[1:])
                else:
                    ref = 'main'
                    file_path = ''
                return {'host': 'github.com', 'owner': owner, 'repo': repo, 'ref': ref, 'path': file_path}

        # GitLab: gitlab.com
        elif 'gitlab' in host:
            if '/-/' in path:
                repo_part, remainder_part = path.split('/-/', 1)
                repo_segments = repo_part.split('/')
                remainder_segments = remainder_part.split('/')
                if len(repo_segments) >= 2 and len(remainder_segments) >= 2:
                    owner = '/'.join(repo_segments[:-1])
                    repo = repo_segments[-1]
                    if repo.endswith('.git'):
                        repo = repo[:-4]
                    if remainder_segments[0] in ('raw', 'blob'):
                        remainder_segments = remainder_segments[1:]
                    ref = remainder_segments[0]
                    file_path = '/'.join(remainder_segments[1:])
                    return {'host': host, 'owner': owner, 'repo': repo, 'ref': ref, 'path': file_path}

        # Bitbucket: bitbucket.org
        elif 'bitbucket.org' in host:
            if len(parts) >= 4 and parts[2] in ('raw', 'src'):
                owner = parts[0]
                repo = parts[1]
                if repo.endswith('.git'):
                    repo = repo[:-4]
                ref = parts[3]
                file_path = '/'.join(parts[4:])
                return {'host': host, 'owner': owner, 'repo': repo, 'ref': ref, 'path': file_path}
    except Exception:
        pass

    return None

def fetch_file_via_git_or_gh(url: str, dest_path) -> bool:
    """
    Fallback mechanism: when an HTTP download fails (e.g. 404/403 for private repos),
    attempt download via authenticated GitHub CLI ('gh') or authenticated Git.
    """
    info = parse_git_file_url(url)
    if not info:
        return False

    dest = Path(dest_path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    owner, repo, ref, file_path, host = info['owner'], info['repo'], info['ref'], info['path'], info['host']

    # Method 1: GitHub CLI (gh api) - fast and supports private repos with standard user auth
    if host == 'github.com' and shutil.which('gh'):
        try:
            log_subsubtask(f"HTTP download failed. Attempting git fallback via GitHub CLI ('gh api') for private repo {owner}/{repo}...")
            api_endpoint = f"repos/{owner}/{repo}/contents/{file_path}"
            if ref:
                api_endpoint += f"?ref={ref}"
            cmd = ['gh', 'api', api_endpoint, '-H', 'Accept: application/vnd.github.raw']
            res = subprocess.run(cmd, capture_output=True)
            if res.returncode == 0 and res.stdout:
                dest.write_bytes(res.stdout)
                log_subsubtask(f"Successfully retrieved '{file_path}' from {owner}/{repo} via GitHub CLI.")
                return True
        except Exception as e:
            log_subsubtask(f"gh api fallback attempt failed: {e}")

    # Method 2: Git shallow clone & checkout (works with Git Credential Manager / SSH for GitHub, GitLab, etc.)
    if shutil.which('git'):
        try:
            log_subsubtask(f"Attempting git fallback via authenticated git clone for {owner}/{repo}...")
            git_repo_url = f"https://{host}/{owner}/{repo}.git"
            with tempfile.TemporaryDirectory(prefix="pynst_git_dl_") as tmp_dir:
                clone_cmd = ["git", "clone", "--depth", "1", "--no-checkout"]
                if ref:
                    clone_cmd.extend(["--branch", ref])
                clone_cmd.extend([git_repo_url, tmp_dir])
                res = subprocess.run(clone_cmd, capture_output=True, text=True)
                if res.returncode == 0:
                    checkout_cmd = ["git", "-C", tmp_dir, "checkout", ref or "HEAD", "--", file_path]
                    res = subprocess.run(checkout_cmd, capture_output=True, text=True)
                    if res.returncode == 0:
                        if shutil.which("git-lfs"):
                            try:
                                subprocess.run(["git", "-C", tmp_dir, "lfs", "pull", "--include", file_path], capture_output=True)
                            except Exception:
                                pass
                        extracted = Path(tmp_dir) / file_path
                        if extracted.is_file():
                            shutil.copyfile(str(extracted), str(dest))
                            log_subsubtask(f"Successfully retrieved '{file_path}' from {owner}/{repo} via authenticated git.")
                            return True
        except Exception as e:
            log_subsubtask(f"git clone fallback attempt failed: {e}")

    return False

def get_git_remote_file_size(url: str) -> int:
    """
    Fallback mechanism: when HTTP HEAD fails (e.g. 404 for private repos),
    attempt to query file size via GitHub CLI ('gh').
    """
    info = parse_git_file_url(url)
    if not info or info.get('host') != 'github.com':
        return -1
    if shutil.which('gh'):
        try:
            owner, repo, ref, path = info['owner'], info['repo'], info['ref'], info['path']
            api_endpoint = f"repos/{owner}/{repo}/contents/{path}"
            if ref:
                api_endpoint += f"?ref={ref}"
            cmd = ['gh', 'api', api_endpoint, '--jq', '.size']
            res = subprocess.run(cmd, capture_output=True, text=True)
            if res.returncode == 0 and res.stdout.strip().isdigit():
                return int(res.stdout.strip())
        except Exception:
            pass
    return -1

def download_to_temp(url: str, force_download: bool = False) -> Path:
    tmp_fd, tmp_path = tempfile.mkstemp(suffix=".txt")
    os.close(tmp_fd)
    p = Path(tmp_path)
    log_subsubtask(f"Downloading to tempfile: {p}")
    if DRYRUN and not force_download:
        log_subsubtask("[DRYRUN] Skipping actual download.")
        # Create an empty file to keep flow consistent
        p.write_text("", encoding="utf-8")
        return p
    
    # Try to download with default SSL context first
    try:
        opener = urllib.request.build_opener()
        opener.addheaders = [('User-Agent', f'pynst/1.0 ({sys.platform})')]
        urllib.request.install_opener(opener)
        urllib.request.urlretrieve(url, p)
    except (ssl.SSLError, urllib.error.URLError) as e:
        # Check if it's an SSL certificate error
        if isinstance(e, urllib.error.URLError) and not ('SSL' in str(e) or 'certificate' in str(e).lower()):
            if fetch_file_via_git_or_gh(url, p):
                return p
            raise
        
        # If SSL certificate verification fails, retry with unverified context
        log_warning(f"SSL certificate verification failed. Retrying with unverified context...")
        ssl_context = ssl._create_unverified_context()
        opener = urllib.request.build_opener(urllib.request.HTTPSHandler(context=ssl_context))
        opener.addheaders = [('User-Agent', f'pynst/1.0 ({sys.platform})')]
        urllib.request.install_opener(opener)
        try:
            urllib.request.urlretrieve(url, p)
        except Exception as retry_e:
            if fetch_file_via_git_or_gh(url, p):
                return p
            raise retry_e
        finally:
            # Restore default opener
            urllib.request.install_opener(urllib.request.build_opener())
    except Exception as e:
        if fetch_file_via_git_or_gh(url, p):
            return p
        raise
    finally:
        try:
            urllib.request.install_opener(urllib.request.build_opener())
        except Exception:
            pass
    
    return p


import os
def ensure_uv_is_installed(python_exec: str):
    """
    Return True if 'uv' is installed and runnable in the environment
    of the given Python executable (venv).

    :param python_exec: Path to a Python executable (e.g., '/path/to/venv/bin/python').
    """
    # Get venv root by going two levels up from the Python executable
    venv_root = os.path.dirname(os.path.dirname(os.path.abspath(python_exec)))
    if os.name == "nt":
        uv_exe = os.path.join(venv_root, "Scripts", "uv.exe")
    else:
        uv_exe = os.path.join(venv_root, "bin", "uv")

    if not os.path.isfile(uv_exe):
        run_cmd(cmd=[python_exec, "-m", "pip", "install",   "--upgrade", "uv"],task_description="installing UV")


"""USED PROMPT
i need python code that runs on windows mac and linux. the code shall use only standard python (no extra libraries needed).
i want a function that takes a path to a file. the file is a python requirements file which contains lines.
The code copies the file line by line to a temp file and filters out the lines that contain OS selectors that rule out the current line for the current selectors like sys_platform, platform_system, os_name, platform_machine, python_version. 
For example: if the current OS is Windows then all lines with "sys_platform  == 'darwin'" or "sys_platform  == 'linux'" or "sys_platform  != 'win32'" or "os_name != 'Windows'" are filtered out. 
Also it should filter selectors that use one or multiple operators like 'sys_platform == 'win32' and python_version == "3.12"'
The resulting file does not have any of the selectors. also the leading ";" is removed. 
the code should take into account that code behind a comment marker like "#" is not valid.
the function returns the path to the filtered temp file.
"""
## Requirements OS cleaner start---------------------------------------
import ast
import platform
import sys
import tempfile
import os
from typing import Any
def _current_env():
    return {
        "sys_platform": sys.platform,              # e.g. "win32", "linux", "darwin"
        "platform_system": platform.system(),     # e.g. "Windows", "Linux", "Darwin"
        "os_name": os.name,                       # e.g. "nt", "posix"
        "platform_machine": platform.machine(),   # e.g. "x86_64", "AMD64"
        "python_version": f"{sys.version_info.major}.{sys.version_info.minor}",  # "3.12"
    }

def _is_version_like(s: Any):
    if not isinstance(s, str):
        return False
    parts = s.split(".")
    return all(p.isdigit() for p in parts)

def _version_tuple(s: str):
    return tuple(int(p) for p in s.split("."))

# Safe AST evaluator for simple boolean marker expressions.
def _safe_eval_marker(expr: str, env: dict) -> bool:
    """
    Evaluate marker expressions like:
       sys_platform == 'win32' and python_version >= "3.10"
    Allowed AST nodes: Expression, BoolOp (and/or), UnaryOp (not), Compare, Name, Constant (or Str), 
    and operators ==, !=, <, <=, >, >=.
    """
    node = ast.parse(expr, mode="eval")

    def _eval(n: ast.AST):
        if isinstance(n, ast.Expression):
            return _eval(n.body)

        if isinstance(n, ast.Constant):  # Py3.8+
            return n.value
   #     if isinstance(n, ast.Str):  # older nodes
    #        return n.s

        if isinstance(n, ast.Name):
            if n.id in env:
                return env[n.id]
            raise ValueError(f"Unknown name in marker: {n.id}")

        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not):
            return not bool(_eval(n.operand))

        if isinstance(n, ast.BoolOp):
            if isinstance(n.op, ast.And):
                for v in n.values:
                    if not bool(_eval(v)):
                        return False
                return True
            if isinstance(n.op, ast.Or):
                for v in n.values:
                    if _eval(v):
                        return True
                return False
            raise ValueError("Unsupported BoolOp")

        if isinstance(n, ast.Compare):
            left = _eval(n.left)
            for op, comp in zip(n.ops, n.comparators):
                right = _eval(comp)

                # If either side looks like a version string, compare version-wise for ordering ops
                if _is_version_like(left) and _is_version_like(right) and type(op) in (ast.Lt, ast.LtE, ast.Gt, ast.GtE):
                    lv = _version_tuple(left)
                    rv = _version_tuple(right)
                    if isinstance(op, ast.Eq):
                        ok = (lv == rv)
                    elif isinstance(op, ast.NotEq):
                        ok = (lv != rv)
                    elif isinstance(op, ast.Lt):
                        ok = (lv < rv)
                    elif isinstance(op, ast.LtE):
                        ok = (lv <= rv)
                    elif isinstance(op, ast.Gt):
                        ok = (lv > rv)
                    elif isinstance(op, ast.GtE):
                        ok = (lv >= rv)
                    else:
                        raise ValueError("Unsupported comparison operator")
                else:
                    # Default python compare (strings, numbers)
                    if isinstance(op, ast.Eq):
                        ok = (left == right)
                    elif isinstance(op, ast.NotEq):
                        ok = (left != right)
                    elif isinstance(op, ast.Lt):
                        ok = (left < right)
                    elif isinstance(op, ast.LtE):
                        ok = (left <= right)
                    elif isinstance(op, ast.Gt):
                        ok = (left > right)
                    elif isinstance(op, ast.GtE):
                        ok = (left >= right)
                    else:
                        raise ValueError("Unsupported comparison operator")

                if not ok:
                    return False
                # for chained comparisons, continue with next comparator using previous comparator as new left
                left = right
            return True

        raise ValueError(f"Unsupported AST node in marker: {type(n).__name__}")

    result = _eval(node)
    return bool(result)

def _find_first_unquoted_char(s: str, ch: str) -> int:
    """
    Return index of first occurrence of ch in s that is not inside single or double quotes.
    If not found, return -1.
    """
    in_sq = False
    in_dq = False
    esc = False
    for i, c in enumerate(s):
        if esc:
            esc = False
            continue
        if c == "\\":
            esc = True
            continue
        if c == "'" and not in_dq:
            in_sq = not in_sq
            continue
        if c == '"' and not in_sq:
            in_dq = not in_dq
            continue
        if c == ch and not in_sq and not in_dq:
            return i
    return -1

#BUG: this does not correctly filter for python_version. it just removes it.
def filter_os_arch_lines_from_requirementstxt(req_path: str) -> str:
    """
    Reads a requirements-style file and returns path to a temp file where any environment marker
    (the part after an unquoted ';') that does NOT match the current environment is stripped
    (the whole line is removed). If the marker matches, the marker is removed and only the
    requirement portion is written (also dropping leading ';'). Comments (unquoted '#') after the marker
    are ignored for marker evaluation.
    """
    env = _current_env()
    fd, tmp_path = tempfile.mkstemp(prefix="filtered_requirements_", suffix=".txt")
    os.close(fd)

    with open(req_path, "r", encoding="utf-8") as infile, open(tmp_path, "w", encoding="utf-8") as outfile:
        for raw_line in infile:
            line = raw_line.rstrip("\n")
            stripped_l = line.lstrip()
            # preserve pure comment or empty lines as-is
            if not stripped_l or stripped_l.startswith("#"):
                outfile.write(raw_line)
                continue

            # Find first unquoted semicolon that separates requirement and marker
            semi_idx = _find_first_unquoted_char(line, ";")
            if semi_idx == -1:
                # no marker -> write line as-is (strip trailing spaces)
                outfile.write(line.rstrip() + "\n")
                continue

            req_part = line[:semi_idx].rstrip()
            marker_and_after = line[semi_idx + 1 :].lstrip()

            # If there's a '#' that is not quoted, it starts a comment; marker is before that
            hash_idx = _find_first_unquoted_char(marker_and_after, "#")
            if hash_idx != -1:
                marker_text = marker_and_after[:hash_idx].strip()
            else:
                marker_text = marker_and_after.strip()

            if not marker_text:
                # nothing to evaluate; write requirement part
                outfile.write(req_part + "\n")
                continue

            # Evaluate marker safely
            try:
                keep = _safe_eval_marker(marker_text, env)
            except Exception:
                # On any parse/eval problem, be conservative: drop the line (or choose to keep?).
                # Here we choose to drop to avoid writing incompatible packages.
                keep = False

            if keep:
                # write requirement part only (no selector)
                outfile.write(req_part + "\n")
            else:
                # skip line entirely
                continue

    return tmp_path

## Requirements OS cleaner start---------------------------------------


def pip_upgrade_pip(python_exec: str):
    """
    Install requirements from a (possibly remote) file with RFILTER applied.
    """
    #not effective
    #run_cmd(cmd=[python_exec, "-m", "pip", "ensurepip", "--upgrade"],task_description="upgrading pip")
    #python.exe -m pip install --upgrade pip
    run_cmd(cmd=[python_exec, "-m", "pip", "install",   "--upgrade", "pip"],task_description="upgrading pip")
    ensure_uv_is_installed(python_exec=python_exec)

def pip_install_requirements_file(python_exec: str, req_file: Path, current_filters: list[str], fail_label: str, force_reinstall=False, opt_update=False):
    """
    Install requirements from a (possibly remote) file with RFILTER applied.
    """
   
    if not os.path.exists(req_file):
        abort(f"Requirements file not found: {req_file}")
        
    #os_cleaned_file= filter_os_arch_lines_from_requirementstxt(req_path=req_file)
    os_cleaned_file=req_file
    log_subsubtask(f"using OS cleared requirements file: {os_cleaned_file}")
    
    filtered = apply_rfilter_to_file(src_path = os_cleaned_file, filters = current_filters)
    
    ensure_uv_is_installed(python_exec=python_exec)
    
    message_append=""
    if current_filters:
       message_append=f"(package filter applied and installing as temp file)" 
    #pip install --upgrade --force-reinstall --no-warn-script-location -r requirements.txt
    cmd=[python_exec, "-m", "uv", "pip", "install"]

    if opt_update:
        cmd.extend([ "--upgrade"])
    
    if force_reinstall:
        cmd.extend([ "--force-reinstall"])
    
    ismacos = sys.platform == 'darwin'
    if GLOBAL_EXPERIMENTAL_FEATURE_UV == True and ismacos==True:
        cmd.extend([ "--index-strategy"])
        cmd.extend([ "unsafe-best-match"])
    
    #cmd.extend(["--no-warn-script-location"])
    cmd.extend(["-r", str(filtered)])
    
    rc = run_cmd(cmd, task_description=f"Installing requirements from file{message_append}: {req_file}" )
    if rc != 0:
        abort(f"Failed to install requirements from: {fail_label}")

def pip_run_pip_install(python_exec: str, pip_command: list[str], fail_label: str="Pip command failed"):
    """
    run an arbitrary command through pip install.
    """
    ensure_uv_is_installed(python_exec=python_exec)
    if DRYRUN:
        log_subsubtask(f"[DRYRUN] Would run: pip install {" ".join(pip_command)}")
    else:
        log_subsubtask(f"Running pip command: pip install {" ".join(pip_command)}")
        rc = run_cmd(cmd=[python_exec, "-m", "uv", "pip", "install" ] + pip_command)
        if rc != 0:
            abort(f"Failed to run pip command: {fail_label}")


def pip_run_command(python_exec: str, pip_command: list[str], fail_label: str="Pip command failed"):
    """
    run a command through pip.
    """       
    ensure_uv_is_installed(python_exec=python_exec)
    rc = run_cmd(cmd=[python_exec, "-m", "uv", "pip" ]+pip_command,task_description=f"Running command: pip {" ".join(pip_command)}")
    if rc != 0:
        abort(f"Failed to run pip command: {fail_label}")



# ========= Git helpers =========

def extract_project_name(url):
    # Remove trailing '/' if any
    url = url.rstrip('/')    
    # Remove '.git' if present at the end
    if url.endswith('.git'):
        url = url[:-4]    
    # Split by '/' and take the last part
    project_name = url.split('/')[-1]
    return project_name

import os, shutil, stat
from pathlib import Path

def _force_remove_readonly(func, path, excinfo):
    """Clear readonly flag and reattempt removal"""
    os.chmod(path, stat.S_IWRITE)
    func(path)

def remove_dir_force(target: Path):
    if DRYRUN:
        log_subsubtask(f"[DRYRUN] Would remove existing directory: {target}")
    else:
        if target.exists():
            if target.is_file() or target.is_symlink():
                target.unlink()
            else:
                shutil.rmtree(target, onerror=_force_remove_readonly)


def do_git_clone(url: str, target: Path, operating_mode=None, force_gitpull_mode=False, git_blob_mode=False):

    if DRYRUN:
        log_subsubtask(f"[DRYRUN]: would ensure repo parent dir exists: {target.parent}")
    else:
        target.parent.mkdir(parents=True, exist_ok=True)

    if target.exists():
        if GLOBAL_OPTION_FORCE_REINSTALL:
            remove_dir_force(target)
        else:
            log_subsubtask(f"Repository already exists. Not cloning...")
            if operating_mode==STARTOPTION_MODE_INSTALL or operating_mode==STARTOPTION_MODE_REBUILD and git_blob_mode==False:
                log_subsubtask("Repository: updating code")
                do_git_pull(repo_path=target, operating_mode=operating_mode, force_gitpull_mode=force_gitpull_mode)
            return

    if git_blob_mode:
        blob_repos, blob_collect_dirs, copymode, matchmode = get_config()
        is_cache_feature_enabled = os.path.exists(ENV_FILE) and (blob_repos or blob_collect_dirs)
        if is_cache_feature_enabled:
            files_info = get_remote_git_tree_info(url)
            if files_info:
                required_size = sum(files_info.values())
                cache_dirs = blob_collect_dirs + blob_repos
                
                matched_dir = find_matching_directory_in_caches(files_info, cache_dirs, matchmode, extract_project_name(url))
                if matched_dir:
                    log_subsubtask(f"Found matching directory in cache: {matched_dir}. Linking/copying to target: {target}")
                    link_or_copy_directory(matched_dir, str(target), copymode=copymode)
                    return
                else:
                    log_subsubtask(f"No matching directory found in caches for repo {url}. Required size: {required_size} bytes. Will attempt to download and cache.")
                    import hashlib
                    url_hash = hashlib.md5(url.encode()).hexdigest()[:8]
                    repo_name = url.split('/')[-1]
                    if repo_name.endswith('.git'):
                        repo_name = repo_name[:-4]

                    def cache_path_resolver(cdir):
                        base = os.path.join(cdir, f"{repo_name}_{url_hash}")
                        ct = base
                        suffix = 0
                        while os.path.exists(ct):
                            suffix += 1
                            ct = f"{base}_{suffix}"
                        return ct

                    def download_func(path):
                        p = Path(path)
                        p.parent.mkdir(parents=True, exist_ok=True)
                        rc = run_cmd(cmd=["git", "clone", url, str(p)], cwd=str(p.parent), task_description="Cloning repo...")
                        if rc == 0:
                            git_dir = p / ".git"
                            if git_dir.exists() and git_dir.is_dir():
                                remove_dir_force(git_dir)
                            return True
                        return False

                    def link_wrapper(src, dst):
                        return link_or_copy_directory(src, dst, copymode=copymode)

                    if save_cached(url, blob_collect_dirs, required_size, str(target), download_func, link_wrapper, cache_path_resolver):
                        return

    rc = run_cmd(cmd=["git", "clone", url, str(target)],cwd=str(target.parent),task_description="Cloning repo...")
    if rc != 0:
        abort(f"Git clone failed for {url}")
    if git_blob_mode:
        # In git-blob mode, we only want the latest commit's files without .git history. 
        # After cloning, we can remove the .git directory to save space and avoid issues with git pull later.
        git_dir = target / ".git"
        if git_dir.exists() and git_dir.is_dir():
            remove_dir_force(git_dir)
            log_subsubtask("Removed .git directory for git-blob mode.")
    log_subsubtask(f"Cloned to: {target}")



def do_git_pull( repo_path: Path, operating_mode=None, force_gitpull_mode=False):
    """
    Perform a git pull on a directory
    """     
    if not repo_path.exists():
        abort(f"Directory to perform git pull not found: {repo_path}")

    # Check if it's a git repo
    if not (repo_path / ".git").is_dir():
        log_subsubtask(f"Not a git repository, skipping pull: {repo_path}")
        return

    if force_gitpull_mode==True:
        try:
            rc = run_cmd(cmd=["git", "restore", "." ],cwd=repo_path, task_description="Resetting repository due to rebuild mode")
            if rc != 0:
                log_subsubtask(f"Warning: 'Git restore .' failed. Repo could be broken or conflicting changes (force remove might be needed): {repo_path}. Ignore this if no further ERROR appears!")
        except Exception as e:
                abort(f"Warning(exception): 'Git restore .' failed. Repo could be broken or conflicting changes (try adding argument '--{STARTOPTION_FORCEGITLATEST}'): {repo_path}.")
    rc = run_cmd(cmd=["git", "pull"], cwd=repo_path, task_description=f"Updating git repository: {repo_path}")
    if rc != 0:
        if force_gitpull_mode==True:
            if operating_mode==STARTOPTION_MODE_SENSOINSTALL:
                log_subtask(f"{STARTOPTION_FORCEGITLATEST}-mode was cancelled out by {STARTOPTION_MODE_SENSOINSTALL}-mode")
                return
            log_subtask("git pull failed, trying force-pull")
            if do_force_git_pull_on_repository(repo_path):
                log_subsubtask("Repository was succesfully force-updated!")
                return
            else:
                abort(f"Force-pull failed. Aborting to not break further. Broken repo?: {repo_path}")
                return
        abort(f"Failed to update repository (broken or not a repo) (try adding argument '--{STARTOPTION_FORCEGITLATEST}'): {str(repo_path)}")
        

def do_git_command(target: Path, params):

    rc = run_cmd(cmd=["git"]+ params,cwd=str(target),task_description="running git command...")
    if rc != 0:
        abort(f"Git command failed for {target}")
 

import os
import subprocess
from pathlib import Path

def do_force_git_pull_on_repository(directory: str) -> bool:
    """
    Checks if a directory is a Git repository and ensures it is in a state to run 'git pull' on main or master.
    If not, attempts to put it in a pullable state (e.g., switch to main/master, stash changes).
    
    Args:
        directory (str): Path to the directory to check.
        
    Returns:
        bool: True if the repository is ready and git pull succeeds, False otherwise.
    """
    # Convert directory to Path object and ensure it exists
    dir_path = Path(directory)
    if not dir_path.is_dir():
        abort(f"Force-pull: Fatal Error: {directory} is not a valid directory")
        return False

    # Change to the directory
    original_dir = os.getcwd()
    try:
        os.chdir(dir_path)

        # Check if it's a Git repository
        result = subprocess.run(
            ["git", "rev-parse", "--is-inside-work-tree"],
            capture_output=True, text=True
        )
        if result.returncode != 0 or result.stdout.strip() != "true":
            log_subsubtask(f"Error: {directory} is not a Git repository")
            return False
        log_subsubtask("Force-pull: Git directory detected. attempting to move code version to 'nightly'")
        # Check current branch or detached HEAD state
        result = subprocess.run(
            ["git", "symbolic-ref", "--short", "HEAD"],
            capture_output=True, text=True
        )
        current_branch = result.stdout.strip() if result.returncode == 0 else None

        # Determine target branch (try main, then master)
        target_branch = None
        result = subprocess.run(
            ["git", "fetch", "--all"],
            capture_output=True, text=True
        )

        result = subprocess.run(
            ["git", "branch", "-r"],
            capture_output=True, text=True
        )
        remote_branches = result.stdout.splitlines()
        if "origin/main" in [b.strip() for b in remote_branches]:
            target_branch = "main"
        elif "origin/master" in [b.strip() for b in remote_branches]:
            target_branch = "master"
        else:
            log_subsubtask("Error: Neither main nor master branch found in remote")
            return False

        # If not on the target branch or in detached HEAD, switch to it
        if current_branch != target_branch:
            if current_branch is None:  # Detached HEAD
                log_subsubtask(f"Force-pull: Switching from detached HEAD to {target_branch}")
            else:
                log_subsubtask(f"Force-pull: Switching from {current_branch} to {target_branch}")
            
            # Check for local branch existence
            result = subprocess.run(
                ["git", "branch", "--list", target_branch],
                capture_output=True, text=True
            )
            if target_branch not in result.stdout:
                # Create local branch tracking remote
                result = subprocess.run(
                    ["git", "checkout", "-b", target_branch, f"origin/{target_branch}"],
                    capture_output=True, text=True
                )
            else:
                result = subprocess.run(
                    ["git", "checkout", target_branch],
                    capture_output=True, text=True
                )
            
            if result.returncode != 0:
                abort(f"Force-pull:Fatal error: Repo might be broken. Error switching to {target_branch}: {result.stderr}")
                return False

        # Check for uncommitted changes
        result = subprocess.run(
            ["git", "status", "--porcelain"],
            capture_output=True, text=True
        )
        if result.stdout.strip():
            log_subsubtask(f"Force-pull: Uncommitted changes detected, stashing them")
            result = subprocess.run(
                ["git", "stash", "push", "-m", "Auto-stash for git pull"],
                capture_output=True, text=True
            )
            if result.returncode != 0:
                abort(f"Force-pull:Fatal error: Error stashing changes: {result.stderr}")
                return False

        # Ensure branch is tracking remote
        result = subprocess.run(
            ["git", "branch", "--set-upstream-to", f"origin/{target_branch}", target_branch],
            capture_output=True, text=True
        )
        if result.returncode != 0:
            abort(f"Force-pull:Fatal error: Error setting upstream to origin/{target_branch}: {result.stderr}")
            return False

        # Perform git pull
        log_subsubtask(f"Force-pull: Running git pull on {target_branch}")
        result = subprocess.run(
            ["git", "pull"],
            capture_output=True, text=True
        )
        if result.returncode != 0:
            abort(f"Force-pull:Fatal Error: Error during git pull: {result.stderr}")
            return False

        log_subsubtask(f"Force-pull: Successfully pulled latest changes on {target_branch}")
        return True

    except Exception as e:
        abort(f"Force-pull:Fatal error: Unexpected error: {str(e)}")
        return False
    finally:
        # Restore original working directory
        os.chdir(original_dir)




def task_print(text_tokens="", prefix=TOKEN_PRINT_PREFIX):
    text = " ".join([quote_arg(x) for x in text_tokens])
    print(f"{COLOR_SUBSUBTASK}{prefix}{COLOR_RESET}{text}")
 
def task_pause(message:str = None):
    """
    Pause execution until the user presses Enter to continue
    or Ctrl+C to abort. Works on Windows, Linux, and macOS.
    """
    if message is None:
        message="Press Enter to continue or Ctrl+C to abort... "
    try:
        input(message)
    except KeyboardInterrupt:
        abort("\nAborted by user.")
        raise  # re-raise so caller can handle it if needed


# ========= Download helpers =========
    """
    the function get_config looks for one istance of BLOB_COLLECT_DIR.

it shall look for any variables that start with it and check if they exist.
if they exist add them to blob_collect_dir which is now an array.
also the functions using it will do so through a central function save_cached that takes the first path from the array that has enough storage space and stores it there before linking. if no paths have enough storage then a wanrning is given to the user. and the cache is not used also if the target file system has not enough storage then the process is aborted with an error message. any questions 
    """

 
def get_free_space(path):
    p = Path(path)
    while not p.exists() and p.parent != p:
        p = p.parent
    try:
        usage = shutil.disk_usage(str(p))
        return usage.free
    except Exception:
        return 0

def get_config():
    global _cache_config_logged, OVERRIDE_COPYMODE, OVERRIDE_MATCHMODE
    env_vars = {}
    env_exists = os.path.exists(ENV_FILE)
    if env_exists:
        with open(ENV_FILE, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    parts = line.split('=', 1)
                    if len(parts) == 2:
                        env_vars[parts[0].strip()] = parts[1].strip()

    # Collect raw paths
    raw_blob_repos = [v for k, v in env_vars.items() if k.startswith(BLOB_SOURCE_PREFIX)]
    
    raw_blob_collect_dirs = []
    # Collect BLOB_COLLECT_DIR and any BLOB_COLLECT_DIR_*
    for k in sorted([k for k in env_vars.keys() if k.startswith(BLOB_COLLECT_DIR)]):
        if env_vars[k] not in raw_blob_collect_dirs:
            raw_blob_collect_dirs.append(env_vars[k])

    # Filter out non-existent paths
    blob_repos = [v for v in raw_blob_repos if os.path.isdir(v)]
    blob_collect_dirs = [v for v in raw_blob_collect_dirs if os.path.isdir(v)]

    # Get copymode
    copymode = env_vars.get(COPYMODE_VAR, "link").lower()
    if OVERRIDE_COPYMODE:
        copymode = OVERRIDE_COPYMODE.lower()

    # Get matchmode
    matchmode = env_vars.get(MATCHMODE_VAR, "filelistandsize").lower()
    if OVERRIDE_MATCHMODE:
        matchmode = OVERRIDE_MATCHMODE.lower()

    if not _cache_config_logged:
        _cache_config_logged = True
        if not env_exists:
            log_subsubtask(f"Cache config: No {ENV_FILENAME} file found. Caching disabled.")
        else:
            if not raw_blob_collect_dirs and not raw_blob_repos:
                log_subsubtask(f"Cache config: No cache variables found in {ENV_FILENAME}. Caching disabled.")
            else:
                log_subsubtask(f"Cache config: Loaded from {ENV_FILENAME}")
                
                if blob_collect_dirs:
                    log_subsubtask(f"Cache collectors active: {', '.join(blob_collect_dirs)}")
                elif raw_blob_collect_dirs:
                    log_subsubtask(f"Cache collectors active: None (paths not found)")
                    
                if blob_repos:
                    log_subsubtask(f"Cache repositories active: {len(blob_repos)} ({', '.join(blob_repos[:2])}{'...' if len(blob_repos) > 2 else ''})")
                elif raw_blob_repos:
                    log_subsubtask(f"Cache repositories active: None (paths not found)")

                invalid_collects = [p for p in raw_blob_collect_dirs if not os.path.isdir(p) and p not in (PLACEHOLDERDIR_LIN, PLACEHOLDERDIR_WIN)]
                if invalid_collects:
                    log_subsubtask(f"Cache collectors ignored (path not found): {', '.join(invalid_collects)}")

                invalid_repos = [p for p in raw_blob_repos if not os.path.isdir(p) and p not in (PLACEHOLDERDIR_LIN, PLACEHOLDERDIR_WIN)]
                if invalid_repos:
                    log_subsubtask(f"Cache repositories ignored (path not found): {', '.join(invalid_repos)}")
                
                if copymode != "link":
                    log_subsubtask(f"Copy mode: {copymode}")
                    
                if matchmode != "filelistandsize":
                    log_subsubtask(f"Match mode: {matchmode}")

    return blob_repos, blob_collect_dirs, copymode, matchmode

def get_main_domain(hostname: str) -> str:
    if not hostname:
        return "unknown"
    tlds = {'com', 'org', 'net', 'co', 'io', 'cc', 'info', 'uk', 'de', 'cn', 'fr', 'gov', 'edu', 'us', 'xyz', 'me', 'biz', 'ca', 'jp', 'au', 'ru', 'ch', 'nl', 'se', 'no', 'fi'}
    subdomains = {'www', 'cdn', 'api', 'git', 'raw'}
    
    parts = hostname.split('.')
    parts = [p for p in parts if p]
    
    import re
    while parts:
        p_lower = parts[0].lower()
        if p_lower in subdomains or re.match(r'^server\d*$', p_lower):
            parts.pop(0)
        else:
            break
            
    while parts:
        p_lower = parts[-1].lower()
        if p_lower in tlds:
            parts.pop()
        else:
            break
            
    if parts:
        return "_".join(parts)
    return "unknown"

def get_path_segments(url_path: str, fname: str) -> list:
    parts = url_path.split('/')
    import urllib.parse
    parts = [urllib.parse.unquote(p) for p in parts]
    parts = [p for p in parts if p]
    if parts and parts[-1].lower() == fname.lower():
        parts.pop()
    return parts

def filter_ignored_words(segments: list) -> list:
    ignored = {'main', 'blob', 'master', 'raw', 'resolve', 'download', 'releases'}
    return [s for s in segments if s.lower() not in ignored]

def resolve_cache_dirs(url: str, fname: str):
    import urllib.parse
    parsed = urllib.parse.urlparse(url)
    main_domain = get_main_domain(parsed.netloc)
    
    segments = get_path_segments(parsed.path, fname)
    filtered = filter_ignored_words(segments)
    
    main_dir_parts = [main_domain] + filtered[:2]
    main_dir_name = "_".join(main_dir_parts)
    
    remaining_segments = filtered[2:]
    if remaining_segments:
        base_subdir_name = "_".join(remaining_segments)
    else:
        base_subdir_name = "default"
        
    return main_dir_name, base_subdir_name

def save_cached(identifier: str, blob_collect_dirs: list, required_size: int, target_path: str, download_func, link_func, cache_path_resolver):
    """
    Central function to handle caching with space checks.
    - identifier: Name/URL for logging.
    - blob_collect_dirs: List of cache directories.
    - required_size: Size in bytes.
    - target_path: Final destination.
    - download_func: Function(path) -> bool (True if success).
    - link_func: Function(cache_path, target_path).
    - cache_path_resolver: Function(cache_dir) -> cache_path.
    """
    # 1. Target filesystem check
    target_parent = os.path.dirname(os.path.abspath(target_path))
    free_target = get_free_space(target_parent)
    if required_size > 0 and free_target < required_size:
        abort(f"Not enough storage space on target filesystem for {identifier}. Required: {human_readable_size(required_size)}, Available: {human_readable_size(free_target)}")

    # 2. Cache selection
    selected_collect_dir = None
    for d in blob_collect_dirs:
        if get_free_space(d) > required_size:
            selected_collect_dir = d
            break
            
    if selected_collect_dir:
        os.makedirs(selected_collect_dir, exist_ok=True)
        cache_target = cache_path_resolver(selected_collect_dir)
        if download_func(cache_target):
            link_func(cache_target, target_path)
            return True
        else:
            return False 
    else:
        if blob_collect_dirs:
            log_warning(f"No cache directories have enough storage space for {identifier} ({human_readable_size(required_size)}). Cache will not be used.")
            
    # 3. Direct download to target
    return download_func(target_path)
def get_remote_git_tree_info(url: str):
    import tempfile, subprocess
    with tempfile.TemporaryDirectory() as tmpdir:
        cmd = ["git", "clone", "-n", "--depth", "1", "--filter=blob:none", url, tmpdir]
        rc = run_cmd(cmd=cmd, task_description="Fetching remote repository tree info")
        if rc != 0:
            return None
        
        cmd_ls = ["git", "ls-tree", "-r", "-l", "HEAD"]
        try:
            out = subprocess.check_output(cmd_ls, cwd=tmpdir, stderr=subprocess.DEVNULL)
        except Exception:
            return None
        
        files_info = {}
        for line in out.decode("utf-8", errors="replace").splitlines():
            line = line.strip()
            if not line:
                continue
            parts = line.split('\t', 1)
            if len(parts) == 2:
                meta, path = parts
                meta_parts = meta.split()
                if len(meta_parts) >= 4:
                    size_str = meta_parts[3]
                    if size_str.isdigit():
                        files_info[path.replace('\\', '/')] = int(size_str)
        return files_info

def directory_matches_files_info(dir_path: str, files_info: dict, match_mode: str = "filelistandsize") -> bool:
    # Filter out .git from files_info just in case the remote had them tracked
    filtered_files_info = {k: v for k, v in files_info.items() if not k.startswith('.git/') and '/.git/' not in k}

    actual_files = {}
    for root, dirs, files in os.walk(dir_path):
        if '.git' in dirs:
            dirs.remove('.git')  # Prevent walking into .git
        for f in files:
            full_path = os.path.join(root, f)
            rel_path = os.path.relpath(full_path, dir_path).replace(os.sep, '/')
            try:
                actual_files[rel_path] = os.path.getsize(full_path)
            except OSError:
                pass
    
    missing_locally = []
    different_size = []
    
    for k, v in filtered_files_info.items():
        if k not in actual_files:
            missing_locally.append(k)
        elif actual_files[k] != v:
            # Check if it's an LFS pointer remotely (typically < 200 bytes) and larger locally
            if v < 200 and actual_files[k] > v:
                pass # Treat as match (LFS resolved locally)
            else:
                different_size.append(k)
                
    extra_locally = [k for k in actual_files if k not in filtered_files_info]
    
    # If there are files missing or different size, it is a mismatch. Extra files are OK.
    is_mismatch = False
    if match_mode == "filelist":
        is_mismatch = bool(missing_locally)
    else:
        is_mismatch = bool(missing_locally or different_size)
            
    if is_mismatch:
        total_expected = len(filtered_files_info)
        match_ratio = max(0, (total_expected - len(missing_locally) - len(different_size)) / max(1, total_expected))
        
        # Only log details if it was almost a match (>= 75%) or if in filelist mode
        if match_mode == "filelist" or match_ratio >= 0.75:
            if match_mode != "filelist":
                log_subsubtask(f"Directory {dir_path} missed match: missing={len(missing_locally)}, diff_size={len(different_size)}, extra={len(extra_locally)} (Match Ratio: {match_ratio*100:.1f}%)")
            else:
                log_subsubtask(f"Directory {dir_path} missed match: missing={len(missing_locally)} (Match Mode: filelist)")

            if len(missing_locally) <= 5 and missing_locally:
                for m in missing_locally:
                    log_subsubtask(f"    Missing: {m}")
            if match_mode != "filelist" and len(different_size) <= 5 and different_size:
                for d in different_size:
                    log_subsubtask(f"    Diff size: {d} (Remote: {filtered_files_info[d]} Local: {actual_files.get(d, 0)})")
            if match_mode != "filelist" and len(extra_locally) <= 5 and extra_locally:
                for e in extra_locally:
                    log_subsubtask(f"    Extra locally: {e}")
        return False
            
    return True

def find_matching_directory_in_caches(files_info: dict, cache_dirs: list, match_mode: str = "filelistandsize", target_name: str = None) -> str:
    if not files_info:
        return None
    log_subsubtask(f"Looking for matching directory in caches with match mode: {match_mode}")
    filtered_files_info = {k: v for k, v in files_info.items() if not k.startswith('.git/') and '/.git/' not in k}
    if not filtered_files_info:
        return None
    
    target_file = max(filtered_files_info.items(), key=lambda x: x[1])[0]
    target_size = filtered_files_info[target_file]
    target_file_parts = target_file.split('/')
    target_filename = target_file_parts[-1]
    
    for cache_dir in cache_dirs:
        if not os.path.isdir(cache_dir):
            continue
        for root, dirs, files in os.walk(cache_dir):
            if '.git' in dirs:
                dirs.remove('.git')
            if target_filename in files:
                full_path = os.path.join(root, target_filename)
                try:
                    if match_mode == "filelist" or os.path.getsize(full_path) == target_size:
                        repo_root = full_path
                        for _ in target_file_parts:
                            repo_root = os.path.dirname(repo_root)
                        
                        if target_name and os.path.basename(repo_root) != target_name:
                            continue
                        log_subsubtask(f"Found candidate cache directory: {repo_root}, verifying...")
                        if directory_matches_files_info(repo_root, files_info, match_mode):
                            log_subsubtask(f"Cache directory {repo_root} matches remote repository structure and sizes.")
                            return repo_root
                except OSError:
                    pass
    return None

def link_or_copy_directory(src: str, dst: str, copymode: str = "link") -> bool:
    if copymode == "copy":
        try:
            shutil.copytree(src, dst)
            log_subsubtask(f"Copied existing directory from {src} to {dst}")
            return False
        except Exception as e:
            abort(f"Failed to copy directory: {e}")

    try:
        os.symlink(src, dst, target_is_directory=True)
        log_subsubtask(f"Symlinked existing directory from {src} to {dst}")
        return True
    except OSError:
        try:
            import _winapi
            import sys
            if sys.platform == "win32":
                _winapi.CreateJunction(str(src), str(dst))
                log_subsubtask(f"Junctioned existing directory from {src} to {dst}")
                return True
        except Exception:
            pass
            
        try:
            shutil.copytree(src, dst)
            log_subsubtask(f"Copied existing directory from {src} to {dst}")
            return False
        except Exception as e:
            abort(f"Failed to copy directory: {e}")


def get_remote_file_size(url: str, verbose=False) -> int:
    try:
        req = urllib.request.Request(url, method="HEAD")
        try:
            with urllib.request.urlopen(req) as response:
                length = response.getheader("Content-Length")
        except (ssl.SSLError, urllib.error.URLError) as e:
            if isinstance(e, urllib.error.URLError) and not ('SSL' in str(e) or 'certificate' in str(e).lower()):
                raise
            ssl_context = ssl._create_unverified_context()
            opener = urllib.request.build_opener(urllib.request.HTTPSHandler(context=ssl_context))
            with opener.open(req) as response:
                length = response.getheader("Content-Length")
            urllib.request.install_opener(urllib.request.build_opener())
        if length is None:
            git_size = get_git_remote_file_size(url)
            if git_size >= 0:
                return git_size
            if verbose:
                log_subsubtask(f"file does not exist on server: {url}")
            return -1
        return int(length)
    except Exception as e:
        git_size = get_git_remote_file_size(url)
        if git_size >= 0:
            return git_size
        if verbose:
            log_subsubtask(f"get_remote_file_size error: {e}")
        return -1

def check_if_file_is_aready_downloaded(url: str, filepath: str, verbose=False) -> bool:
    """
    Check if the file at 'filepath' exists and is complete compared to the file size on the server.
    """
    expected_size = get_remote_file_size(url, verbose)
    if expected_size == -1:
        return os.path.exists(filepath)
    if os.path.exists(filepath):
        actual_size = os.path.getsize(filepath)
        if actual_size != expected_size:
            log_subsubtask(f"Size on server different than file size! Server Size: {expected_size}. actual size {actual_size}")
        return actual_size == expected_size
    return False

def human_readable_size(num_bytes: int) -> str:
    """Convert bytes into human-readable string with appropriate unit."""
    for unit in ["bytes", "KB", "MB", "GB", "TB"]:
        if num_bytes < 1024.0 or unit == "TB":
            return f"{num_bytes:.2f} {unit}" if unit != "bytes" else f"{num_bytes} {unit}"
        num_bytes /= 1024.0

UNORIGINAL_FILENAMES = {
    # Generic model / weight files
    "model.safetensors",
    "diffusion_pytorch_model.safetensors",
    "pytorch_model.bin",
    "pytorch_model.safetensors",
    "diffusion_pytorch_model.bin",
    "model.bin",
    "model.pt",
    "model.pth",
    "model.ckpt",
    "model.onnx",
    "model.patch",
    "weights.safetensors",
    "weights.bin",
    "weights.pt",
    "weights.pth",
    "weights.ckpt",
    "adapter_model.safetensors",
    "adapter_model.bin",
    "consolidated.safetensors",
    "consolidated.bin",
    "consolidated.pth",
    "text_model.safetensors",
    "unet.safetensors",
    "vae.safetensors",
    # Common metadata / config files
    "config.json",
    "generation_config.json",
    "tokenizer_config.json",
    "tokenizer.json",
    "tokenizer.model",
    "special_tokens_map.json",
    "vocab.json",
    "vocab.txt",
    "merges.txt",
    "preprocessor_config.json",
    "inference_config.json",
    "model_index.json",
    "configuration.json",
    "chat_template.json",
    "scheduler_config.json",
    # Generic docs / repository files
    "readme.md",
    "readme.txt",
    "license",
    "license.txt",
    "license.md",
    "requirements.txt",
    "setup.py",
    "setup.cfg",
    "pyproject.toml",
    ".gitattributes",
    ".gitignore",
}

UNORIGINAL_FILE_PATTERNS = [
    re.compile(r"^(model|pytorch_model|diffusion_pytorch_model|weights|adapter_model|consolidated)(-\d+-of-\d+|\.\d+)?\.(safetensors|bin|pt|pth|ckpt|onnx|patch)$", re.IGNORECASE),
    re.compile(r"^consolidated\.\d+\.pth$", re.IGNORECASE),
    re.compile(r"^part[-_]?\d+\.(safetensors|bin)$", re.IGNORECASE),
]

def is_unoriginal_filename(fname: str) -> bool:
    """Check if filename is a common unoriginal name that should not be matched purely by filename."""
    if not fname:
        return False
    fname_lower = fname.lower()
    if fname_lower in UNORIGINAL_FILENAMES:
        return True
    for pat in UNORIGINAL_FILE_PATTERNS:
        if pat.match(fname_lower):
            return True
    return False

def extract_url_cache_identity(url: str, fname: str = ""):
    """
    Extract domain, account, repo name, subdirectories and collector dir name from a URL.
    Returns: (domain, account, repo_name, subdirs, main_dir_name, base_subdir_name)
    """
    if not url:
        return "", "", "", [], "", ""
    import urllib.parse
    parsed = urllib.parse.urlparse(url)
    domain = get_main_domain(parsed.netloc).lower()
    
    segments = get_path_segments(parsed.path, fname)
    filtered = filter_ignored_words(segments)
    
    account = filtered[0].lower() if len(filtered) >= 1 else ""
    repo_name = filtered[1].lower() if len(filtered) >= 2 else ""
    subdirs = [s.lower() for s in filtered[2:]] if len(filtered) > 2 else []
    
    main_dir_name, base_subdir_name = resolve_cache_dirs(url, fname)
    return domain, account, repo_name, subdirs, main_dir_name.lower(), base_subdir_name.lower()

def score_candidate_path(candidate_full_path: str, repo: str, main_dir_name: str, base_subdir_name: str) -> int:
    try:
        rel_path = os.path.relpath(candidate_full_path, repo).replace(os.sep, '/').lower()
    except Exception:
        rel_path = candidate_full_path.replace(os.sep, '/').lower()
        
    score = 0
    main_dir_lower = main_dir_name.lower() if main_dir_name else ""
    base_subdir_lower = base_subdir_name.lower() if base_subdir_name else ""
    
    if main_dir_lower and main_dir_lower in rel_path:
        score += 1000
        if base_subdir_lower and base_subdir_lower != "default":
            escaped_subdir = re.escape(base_subdir_lower)
            if re.search(rf"(^|/){escaped_subdir}(_\d+)?(/|$)", rel_path):
                score += 200
        elif "default" in rel_path.split('/'):
            score += 50
    elif base_subdir_lower and base_subdir_lower != "default":
        escaped_subdir = re.escape(base_subdir_lower)
        if re.search(rf"(^|/){escaped_subdir}(_\d+)?(/|$)", rel_path):
            score += 50
        
    return score

def find_file_in_repos(filename: str, expected_size: int, repos: list, matchmode: str = "filelistandsize", url: str = None, return_reason: bool = False):
    """
    Search for a file across cache repositories / collectors with prioritized matching tiers:
    1. Account/Repo folder match + exact filesize (highest confidence)
    2. Repo folder match + exact filesize
    3. Account/Repo folder match when remote webfile is unreachable/size unknown (expected_size == -1)
    4. Repo folder match when remote webfile is unreachable/size unknown
    5. Exact filesize match for unique filenames (or flat URLs with no account)
    6. Fallback pure filename match for unique filenames ONLY when webfile is down (very last option)
    
    Common unoriginal filenames (e.g. model.safetensors, config.json) have pure filename matching
    completely disabled to prevent incorrect model cross-matching.
    Files in conflicting account/repo folders are rejected.
    """
    if not filename or not repos:
        return (None, "") if return_reason else None

    filename_lower = filename.lower()
    domain, account, repo_name, subdirs, main_dir_name, base_subdir_name = extract_url_cache_identity(url, filename)
    is_generic = is_unoriginal_filename(filename)

    # Phase 1: Fast direct lookup in collector directories (O(1) lookups)
    for repo in repos:
        if not os.path.isdir(repo):
            continue
        direct_candidates = []
        if main_dir_name:
            if base_subdir_name and base_subdir_name != "default":
                direct_candidates.append(os.path.join(repo, main_dir_name, base_subdir_name, filename))
                if subdirs:
                    direct_candidates.append(os.path.join(repo, main_dir_name, *subdirs, filename))
            else:
                direct_candidates.append(os.path.join(repo, main_dir_name, "default", filename))
                direct_candidates.append(os.path.join(repo, main_dir_name, filename))
        if account and repo_name:
            if subdirs:
                direct_candidates.append(os.path.join(repo, account, repo_name, *subdirs, filename))
            else:
                direct_candidates.append(os.path.join(repo, account, repo_name, "default", filename))
                direct_candidates.append(os.path.join(repo, account, repo_name, filename))

        for cand_path in direct_candidates:
            if os.path.isfile(cand_path):
                try:
                    resolved_cand = str(Path(cand_path).resolve())
                    actual_size = os.path.getsize(resolved_cand)
                    size_known = (expected_size is not None and expected_size >= 0)
                    if not size_known or actual_size == expected_size:
                        reason = "account/repo match and size match" if size_known else "account/repo match (size unknown)"
                        if return_reason:
                            return resolved_cand, reason
                        return resolved_cand
                    elif size_known and matchmode != "filelist":
                        log_subsubtask(f"Found local file in collector but size does not match: {resolved_cand} (Local: {actual_size} bytes, Remote: {expected_size} bytes)")
                except OSError:
                    pass

    # Phase 2: Prioritized repository scan
    candidates = []

    for repo in repos:
        if not os.path.isdir(repo):
            continue
        for root, dirs, files in os.walk(repo):
            matching_files = [f for f in files if f.lower() == filename_lower]
            for f in matching_files:
                full_path = os.path.join(root, f)
                try:
                    actual_size = os.path.getsize(full_path)
                    mtime = os.path.getmtime(full_path)
                except OSError:
                    continue

                try:
                    rel_path = os.path.relpath(full_path, repo).replace(os.sep, '/').lower()
                except Exception:
                    rel_path = full_path.replace(os.sep, '/').lower()
                rel_dir = os.path.dirname(rel_path)
                rel_parts = [p for p in rel_dir.split('/') if p]

                # Conflict detection: check if candidate explicitly belongs to another domain collector/account
                has_account_conflict = False
                is_same_repo_diff_author = False

                if domain and account:
                    domain_prefix = f"{domain}_"
                    for part in rel_parts:
                        if part.startswith(domain_prefix):
                            remainder = part[len(domain_prefix):]
                            remainder_parts = remainder.split('_')
                            cand_account = remainder_parts[0] if remainder_parts else ""
                            cand_repo = "_".join(remainder_parts[1:]) if len(remainder_parts) > 1 else ""
                            if cand_account and cand_account != account:
                                if repo_name and (cand_repo == repo_name or repo_name in cand_repo or cand_repo in repo_name):
                                    is_same_repo_diff_author = True
                                else:
                                    has_account_conflict = True
                                    break
                            elif len(remainder_parts) > 1 and repo_name:
                                if cand_repo and cand_repo != repo_name and repo_name not in cand_repo and cand_repo not in repo_name:
                                    has_account_conflict = True
                                    break

                # Also check generic folder layout: <other_author>/<repo>/...
                if not has_account_conflict and not is_same_repo_diff_author and repo_name:
                    if repo_name in rel_parts and account not in rel_parts:
                        idx = rel_parts.index(repo_name)
                        if idx > 0:
                            is_same_repo_diff_author = True

                if has_account_conflict:
                    continue

                # Check subpath match
                inner_parts = []
                if main_dir_name and main_dir_name in rel_parts:
                    idx = rel_parts.index(main_dir_name)
                    inner_parts = rel_parts[idx + 1:]
                elif account and repo_name and repo_name in rel_parts:
                    idx = rel_parts.index(repo_name)
                    inner_parts = rel_parts[idx + 1:]
                else:
                    inner_parts = rel_parts

                subpath_matches = False
                if base_subdir_name and base_subdir_name != "default":
                    subpath_matches = bool(base_subdir_name in inner_parts or any(s in inner_parts for s in subdirs))
                else:
                    subpath_matches = bool(len(inner_parts) == 0 or inner_parts == ["default"])

                # Path scoring
                path_score = 0
                match_collector = False
                match_account_and_repo = False
                match_repo = False
                match_account = False

                if main_dir_name:
                    if main_dir_name in rel_parts or f"/{main_dir_name}/" in f"/{rel_dir}/" or rel_dir.startswith(main_dir_name):
                        match_collector = True
                        path_score = 1000
                        if subpath_matches:
                            path_score += 200

                if not match_collector and account and repo_name:
                    if account in rel_dir and repo_name in rel_dir:
                        match_account_and_repo = True
                        path_score = 800
                        if subpath_matches:
                            path_score += 150

                if not match_collector and not match_account_and_repo and is_same_repo_diff_author:
                    path_score = 700
                    if subpath_matches:
                        path_score += 150

                if not match_collector and not match_account_and_repo and not is_same_repo_diff_author and repo_name and len(repo_name) >= 3:
                    if repo_name in rel_dir:
                        match_repo = True
                        path_score = 500

                if not match_collector and not match_account_and_repo and not is_same_repo_diff_author and not match_repo and account and len(account) >= 3:
                    if account in rel_dir:
                        match_account = True
                        path_score = 300

                # For generic unoriginal names, require both repo confirmation AND strict subpath match!
                valid_path_for_generic = (path_score >= 500 and subpath_matches)

                # Unoriginal names in unrelated folders or mismatched subpaths are disqualified completely
                if is_generic and not valid_path_for_generic:
                    continue

                size_known = (expected_size is not None and expected_size >= 0)
                size_matches = (size_known and actual_size == expected_size)
                size_mismatch = (size_known and actual_size != expected_size)
                size_unknown = not size_known

                if size_mismatch and matchmode != "filelist":
                    if valid_path_for_generic or (not is_generic and path_score >= 300):
                        log_subsubtask(f"Found local file but size does not match: {full_path} (Local: {actual_size} bytes, Remote: {expected_size} bytes)")
                    continue

                tier = None
                match_reason = ""

                if size_matches and path_score >= 800:
                    tier = 1
                    match_reason = "account/repo match and size match"
                elif size_matches and is_same_repo_diff_author and subpath_matches:
                    tier = 2
                    match_reason = "same repo and path from different author (mirror/fork) and size match"
                elif size_matches and valid_path_for_generic:
                    tier = 3
                    match_reason = "repo folder and size match"
                elif size_matches and not is_generic and path_score >= 300:
                    tier = 3
                    match_reason = "account folder and size match for unique file"
                elif size_unknown and path_score >= 800:
                    tier = 4
                    match_reason = "account/repo match (size unknown)"
                elif size_unknown and is_same_repo_diff_author and subpath_matches:
                    tier = 5
                    match_reason = "same repo and path from different author (mirror/fork, size unknown)"
                elif size_unknown and valid_path_for_generic:
                    tier = 6
                    match_reason = "repo folder match (size unknown)"
                elif size_unknown and not is_generic and path_score >= 300:
                    tier = 6
                    match_reason = "account folder match for unique file (size unknown)"
                elif size_matches and path_score == 0:
                    if is_generic:
                        if account or repo_name:
                            log_subsubtask(f"Skipping generic filename match without account/path confirmation for '{filename}' at: {full_path}")
                            continue
                        tier = 7
                        match_reason = "size match (flat URL, no account)"
                    else:
                        tier = 7
                        match_reason = "size match for unique filename"
                elif size_unknown and path_score == 0:
                    if is_generic:
                        log_subsubtask(f"Skipping pure filename match for unoriginal name '{filename}' at: {full_path} (webfile size unknown)")
                        continue
                    tier = 8
                    match_reason = "fallback match by unique filename (size unknown)"
                elif matchmode == "filelist" and not size_matches:
                    if is_generic and not valid_path_for_generic:
                        log_subsubtask(f"Skipping generic filename in filelist mode without repo match for '{filename}' at: {full_path}")
                        continue
                    if path_score >= 800:
                        tier = 9
                        match_reason = "account/repo match in filelist mode"
                    elif is_same_repo_diff_author and subpath_matches:
                        tier = 10
                        match_reason = "same repo and path from different author in filelist mode"
                    elif valid_path_for_generic or (not is_generic and path_score >= 300):
                        tier = 11
                        match_reason = "repo/account folder match in filelist mode"
                    elif not is_generic:
                        tier = 12
                        match_reason = "fallback unique filename match in filelist mode"
                    else:
                        continue
                else:
                    continue

                candidates.append((tier, path_score, mtime, full_path, repo, match_reason))

    if not candidates:
        return (None, "") if return_reason else None

    # Sort by tier (ascending: lower number is higher priority), path_score (descending), mtime (descending)
    candidates.sort(key=lambda x: (x[0], -x[1], -x[2]))
    best = candidates[0]
    tier, score, mtime, best_path, repo, reason = best
    if return_reason:
        return best_path, reason
    return best_path

def download_file(url: str, filepath: str, show_progress: bool = False, use_cache: bool = False):
    """
    Download the file from 'url' into 'filepath'.
    Decodes %20 etc. in the local filename, but leaves the URL untouched.
    If show_progress is True, displays a progress bar with human-readable file size.
    Handles SSL certificate verification issues by falling back to unverified context.
    When use_cache is True, the function may reuse the blob cache repositories/collectors.
    """
    total_human = None
    last_reported_downloaded = 0
    last_reported_percent = -1

    def progress(block_num, block_size, total_size):
        nonlocal total_human, last_reported_downloaded, last_reported_percent
        if not show_progress:
            return

        downloaded = block_num * block_size
        downloaded_human = human_readable_size(downloaded)

        if total_size > 0:
            if total_human is None:
                total_human = human_readable_size(total_size)
            percent = min(100, downloaded * 100 / total_size)
            percent = max(0, percent)

            if downloaded >= total_size:
                sys.stdout.write(f"\rDownloading {os.path.basename(filepath)}: 100.00% ({downloaded_human} / {total_human})\n")
                sys.stdout.flush()
                return

            threshold = max(1024 * 1024, int(total_size / 50))
            if (downloaded - last_reported_downloaded) < threshold and (percent - last_reported_percent) < 2:
                return

            last_reported_downloaded = downloaded
            last_reported_percent = percent
            sys.stdout.write(f"\rDownloading {os.path.basename(filepath)}: {percent:6.2f}% ({downloaded_human} / {total_human})")
            sys.stdout.flush()
            return

        if downloaded == 0:
            sys.stdout.write(f"\rDownloading {os.path.basename(filepath)}: starting...")
            sys.stdout.flush()
            return

        threshold = 1024 * 1024
        if (downloaded - last_reported_downloaded) < threshold:
            return

        last_reported_downloaded = downloaded
        sys.stdout.write(f"\rDownloading {os.path.basename(filepath)}: received {downloaded_human} so far (size unknown)")
        sys.stdout.flush()

    try:
        dirpath, fname = os.path.split(filepath)
        if not fname:
            fname = os.path.basename(urllib.parse.urlparse(url).path)
        fname = urllib.parse.unquote(fname)
        filepath_decoded = os.path.join(dirpath, fname)

        expected_size = get_remote_file_size(url)

        if os.path.exists(filepath_decoded) and check_if_file_is_aready_downloaded(url, filepath_decoded, verbose=False):
            log_subsubtask(f"File already exists and is complete: {filepath_decoded}")
            if use_cache:
                # Populate collect if needed
                blob_repos, blob_collect_dirs, copymode, matchmode = get_config()
                actual_size = os.path.getsize(filepath_decoded)
                if blob_collect_dirs and find_file_in_repos(fname, actual_size, blob_collect_dirs, matchmode, url):
                    log_subsubtask(f"File already exists in cache collectors. Skipping populate for {fname}.")
                else:
                    for collect_dir in blob_collect_dirs:
                        main_dir_name, base_subdir_name = resolve_cache_dirs(url, fname)
                        subdir_name = base_subdir_name
                        collect_path = os.path.join(collect_dir, main_dir_name, subdir_name, fname)
                        suffix = 1
                        while os.path.exists(collect_path):
                            if os.path.getsize(collect_path) == actual_size:
                                break
                            suffix += 1
                            subdir_name = f"{base_subdir_name}_{suffix}"
                            collect_path = os.path.join(collect_dir, main_dir_name, subdir_name, fname)
                        
                        if not os.path.exists(collect_path):
                            if get_free_space(collect_dir) > actual_size:
                                os.makedirs(os.path.dirname(collect_path), exist_ok=True)
                                try:
                                    if copymode == "copy":
                                        shutil.copyfile(filepath_decoded, collect_path)
                                        log_subsubtask(f"Populate cache with file: Copied existing file from {filepath_decoded} to {collect_path}")
                                    else:
                                        os.link(filepath_decoded, collect_path)
                                        log_subsubtask(f"Populate cache with file: Linked existing file from {filepath_decoded} to {collect_path}")
                                except OSError:
                                    shutil.copyfile(filepath_decoded, collect_path)
                                    log_subsubtask(f"Populate cache with file: Copied existing file from {filepath_decoded} to {collect_path}")
                                break
            return filepath_decoded

        if use_cache:
            blob_repos, blob_collect_dirs, copymode, matchmode = get_config()

            def copy_or_link_cached_file(src: str, dst: str) -> bool:
                try:
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    if os.path.exists(dst):
                        os.remove(dst)
                    if copymode == "copy":
                        shutil.copyfile(src, dst)
                        log_subsubtask(f"Cached file copying: done")
                        return True
                    try:
                        os.link(src, dst)
                        log_subsubtask(f"Cached file linking: done")
                        return True
                    except OSError:
                        log_warning(f"Linking failed. Copying instead...")
                        shutil.copyfile(src, dst)
                        log_subsubtask(f"Cached file copying: done")
                        return True
                except OSError as e:
                    log_warning(f"Failed to use cached file from {src}: {e}")
                    return False

            is_feature_enabled = os.path.exists(ENV_FILE) and (blob_repos or blob_collect_dirs)
            
            if is_feature_enabled:
                all_cache_dirs = blob_repos + blob_collect_dirs
                if all_cache_dirs:
                    found_res = find_file_in_repos(fname, expected_size, all_cache_dirs, matchmode, url, return_reason=True)
                    found_path, match_reason = found_res if isinstance(found_res, tuple) else (found_res, "")
                    if found_path:
                        # Check target space even if linking
                        target_parent = os.path.dirname(os.path.abspath(filepath_decoded))
                        if expected_size > 0 and get_free_space(target_parent) < expected_size:
                             abort(f"Not enough storage space on target filesystem for {url}. Required: {human_readable_size(expected_size)}, Available: {human_readable_size(get_free_space(target_parent))}")

                        is_in_repo = False
                        for r in blob_repos:
                            try:
                                if os.path.commonpath([os.path.abspath(r), os.path.abspath(found_path)]) == os.path.abspath(r):
                                    is_in_repo = True
                                    break
                            except Exception:
                                pass
                        cache_type = "cache repo" if is_in_repo else "cache collectors"
                        action = "copy" if copymode == "copy" else "link"
                        reason_str = f" ({match_reason})" if match_reason else ""
                        log_subsubtask(f"Match in {cache_type}{reason_str}: {found_path}. Attempting to {action}.")
                        if copy_or_link_cached_file(found_path, filepath_decoded):
                            return filepath_decoded
                        log_warning(f"File exists at {found_path} but {'linking' if copymode != 'copy' else 'copying'} failed. Downloading anyway...")
                    
                    # If target file exists but not in cache collectors
                    if os.path.exists(filepath_decoded) and (expected_size == -1 or os.path.getsize(filepath_decoded) == expected_size):
                        for collect_dir in blob_collect_dirs:
                            main_dir_name, base_subdir_name = resolve_cache_dirs(url, fname)
                            subdir_name = base_subdir_name
                            collect_path = os.path.join(collect_dir, main_dir_name, subdir_name, fname)
                            suffix = 1
                            while os.path.exists(collect_path):
                                if os.path.getsize(collect_path) == os.path.getsize(filepath_decoded):
                                    break
                                suffix += 1
                                subdir_name = f"{base_subdir_name}_{suffix}"
                                collect_path = os.path.join(collect_dir, main_dir_name, subdir_name, fname)
                            
                            if not os.path.exists(collect_path):
                                actual_size = os.path.getsize(filepath_decoded)
                                if get_free_space(collect_dir) > actual_size:
                                    os.makedirs(os.path.dirname(collect_path), exist_ok=True)
                                    try:
                                        if copymode == "copy":
                                            shutil.copyfile(filepath_decoded, collect_path)
                                            log_subsubtask(f"Cached filled: Copied existing file from {filepath_decoded} to {collect_path}")
                                        else:
                                            os.link(filepath_decoded, collect_path)
                                            log_subsubtask(f"Cached filled: Linked existing file from {filepath_decoded} to {collect_path}")
                                    except OSError:
                                        shutil.copyfile(filepath_decoded, collect_path)
                                        log_subsubtask(f"Cached filled: Copied existing file from {filepath_decoded} to {collect_path}")
                                    return filepath_decoded

        def download_func(path):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            try:
                urllib.request.urlretrieve(url, path, reporthook=progress)
                return True
            except (ssl.SSLError, urllib.error.URLError) as e:
                if isinstance(e, urllib.error.URLError) and not ('SSL' in str(e) or 'certificate' in str(e).lower()):
                    if fetch_file_via_git_or_gh(url, path):
                        return True
                    raise
                log_warning(f"SSL certificate verification failed. Retrying with unverified context...")
                ssl_context = ssl._create_unverified_context()
                opener = urllib.request.build_opener(urllib.request.HTTPSHandler(context=ssl_context))
                urllib.request.install_opener(opener)
                try:
                    urllib.request.urlretrieve(url, path, reporthook=progress)
                    return True
                except Exception as retry_e:
                    if fetch_file_via_git_or_gh(url, path):
                        return True
                    raise retry_e
                finally:
                    urllib.request.install_opener(urllib.request.build_opener())
            except Exception as e:
                if fetch_file_via_git_or_gh(url, path):
                    return True
                abort(f"download_file error: {e}")
                return False

        def link_func(cache_path, target_path):
            try:
                os.makedirs(os.path.dirname(target_path), exist_ok=True)
                if os.path.exists(target_path):
                    os.remove(target_path)
                if copymode == "copy":
                    shutil.copyfile(cache_path, target_path)
                    log_subsubtask(f"Copied downloaded file from {cache_path} to {target_path}")
                else:
                    os.link(cache_path, target_path)
                    log_subsubtask(f"Linked downloaded file from {cache_path} to {target_path}")
            except OSError:
                log_warning(f"Linking failed after download (different drive). Copying instead...")
                shutil.copyfile(cache_path, target_path)

        def cache_path_resolver(cdir):
            main_dir_name, base_subdir_name = resolve_cache_dirs(url, fname)
            subdir_name = base_subdir_name
            cp = os.path.join(cdir, main_dir_name, subdir_name, fname)
            suffix = 1
            while os.path.exists(cp):
                if expected_size == -1 or os.path.getsize(cp) == expected_size:
                    break
                suffix += 1
                subdir_name = f"{base_subdir_name}_{suffix}"
                cp = os.path.join(cdir, main_dir_name, subdir_name, fname)
            return cp

        if use_cache:
            save_cached(url, blob_collect_dirs, expected_size, filepath_decoded, download_func, link_func, cache_path_resolver)
        else:
            log_subsubtask(f"Downloading directly to target path: {filepath_decoded}")
            download_func(filepath_decoded)
        if show_progress and os.path.exists(filepath_decoded):
            print(f"\nCompleted download: {os.path.basename(filepath_decoded)} ({human_readable_size(os.path.getsize(filepath_decoded))})")
        return filepath_decoded

    except Exception as e:
        abort(f"download_file error: {e}")
        return None

def download_only_if_not_existent(url, directory_target_path, verbose=False, show_progress=True, use_cache=False):
    os.makedirs(directory_target_path, exist_ok=True)
    filename = os.path.basename(urllib.parse.urlparse(url).path)
    filepath = os.path.join(directory_target_path, filename)
    log_subsubtask(f"Target file: {filepath}")
    download_file(url, filepath, show_progress=show_progress, use_cache=use_cache)




 
# ========= Starter helpers =========
def crossos_make_starter_script(basedir: Path, venv_py: str, label: str, cmd_line: list[str], working_dir: str):
    """
    Create .bat/.sh starter scripts that launch the given command with the venv python.
    Resolve any relative path to absolute under basedir if it exists there.
    """
    if STARTER_NO_DESKTOP:
        log_subsubtask(f"STARTER creation skipped due to --{STARTOPTION_NODESKTOP}.")
        return

    system = platform.system().lower()
    script_name = f"{label}{'.bat' if system == 'windows' else '.sh'}"
    script_path = basedir / script_name

    if system == "windows":
        content = f"cd {working_dir}\r\n" + cmd_line + "\r\n"
    else:
        content = "#!/usr/bin/env bash\n" +f"cd {working_dir}\n" + cmd_line + "\n"

    if DRYRUN:
        log_subsubtask(f"[DRYRUN] Would create starter: {script_path}")
        return

    script_path.write_text(content, encoding="utf-8")
    if system != "windows":
        os.chmod(script_path, 0o755)
    log_subsubtask(f"Created starter shortcut: {script_path}")

def quote_arg(s: str) -> str:
    if platform.system().lower() == "windows":
        # Basic quoting for Windows cmd
        if " " in s or "\t" in s or '"' in s:
            return f'"{s.replace("\"", "\\\"")}"'
        return s
    else:
        # POSIX shell quoting
        if re.search(r"\s|'|\"", s):
            return "'" + s.replace("'", "'\"'\"'") + "'"
        return s

# ========= REQSCAN helpers =========
def scan_requirements_one_level(root: Path) -> list[Path]:
    """
    Find requirements.txt files exactly one level below root (i.e., in each direct subdir).
    Also include root/requirements.txt if present (useful).
    """
    results: list[Path] = []
    if root.is_dir():
        root_req = root / DEFAULT_REQUIREMENTS_FILENAME
        if root_req.is_file():
            results.append(root_req)
        for entry in root.iterdir():
            if entry.is_dir():
                p = entry / DEFAULT_REQUIREMENTS_FILENAME
                if p.is_file():
                    results.append(p)
    return results

# ========= Backup helpers =========
def unique_bak_name(p: Path) -> Path:
    base = Path(str(p) + ".bak")
    if not base.exists():
        return base
    i = 1
    while True:
        candidate = Path(str(p) + f".bak{i}")
        if not candidate.exists():
            return candidate
        i += 1
 

# ========= Parsing ifile =========
def parse_inputfile(inputfile_path: Path) -> list[tuple[str, list[str]]]:
    """
    Returns a list of (COMMAND_UPPER, [params...]) preserving order.
    Supports quoted labels/params with spaces.
    Ignores blank lines and lines starting with '#'.
    """
    ensure_utf8(inputfile_path)
    commands: list[tuple[str, list[str]]] = []
    token_re = re.compile(r'"[^"]*"|\S+')
    for raw in inputfile_path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if not line or line.startswith(f"{CMD_COMMENTEDOUT_LINE}"):
            continue
        parts = token_re.findall(line)
        parts = [p[1:-1] if p.startswith('"') and p.endswith('"') else p for p in parts]
        cmd = parts[0].upper()
        params = parts[1:]
        commands.append((cmd, params))
    return commands




from pathlib import Path
import re

def get_dir_name(path: Path, root_fallback: str = "ROOT") -> str:
    """
    Returns the name of the directory for the given path.
    - If path is root (C: or /), returns root_fallback.
    - Ensures the name is alphanumeric, underscores, or dashes.
    Works on Windows, Linux, macOS.
    """
    path = path.resolve()

    # Handle root directories
    if path == path.anchor:
        return root_fallback

    name = path.name
    # Keep only alphanumeric, underscore, dash
    clean_name = re.sub(r'[^0-9A-Za-z_-]', '', name)

    # If nothing left after cleaning, use fallback
    return clean_name if clean_name else root_fallback


 

import os
def file_exists(path: str):
    """
    Check if the given path exists (file or directory).
    If not, prints an error message.
    """
    return os.path.exists(path)


def get_exec_variables(in_python_embedded_mode:bool=False,in_custom_venv_name:str=None, in_basedir:Path=None, required_venv_path:str=None ):
    #GET PYTHON TO BE USED DEPENDING ON PORTABLE OR NORMAL INSTALL
    if in_python_embedded_mode:
        log_subtask("Running in embedded mode. Will check if paths exist")
        current_venv_name=COMFYUI_PYTHON_EMBEDDED_FOLDER_NAME
        is_embedded_present=False
        if in_custom_venv_name is not None:
            current_venv_name = in_custom_venv_name
            embedded_dir = in_basedir / current_venv_name
            is_embedded_present = embedded_dir.is_dir()
        else:
            embedded_dir = in_basedir / current_venv_name
            is_embedded_present = embedded_dir.is_dir()
            if is_embedded_present == False:
                current_venv_name=COMFYUI_PYTHON_EMBEDDED_FOLDER_NAME_FALLBACK
                embedded_dir = in_basedir / current_venv_name
                is_embedded_present = embedded_dir.is_dir()

        if not is_embedded_present:
            abort(f"Venv not found! this is not a portable or manual installation. Missing: {embedded_dir}")
        else:
            log_subsubtask(f"embedded mode: found embedded dir at: {current_venv_name}")

        # Use embedded python executable (best effort cross-platform)
        python_exec = str(embedded_dir / ("python.exe" if platform.system().lower() == "windows" else "python"))
        log_subsubtask(f"attempting to search for {python_exec}")
        if not (Path(python_exec).exists()):
            # Fallback to 'python3' inside embedded_dir if present; else abort
            alt = str(embedded_dir / "python3")
            log_subsubtask(f"failed. attempting to search for {alt}")
            if not Path(alt).exists():
                abort(f"Directory exists but embedded Python executable not found in {embedded_dir}.")
            python_exec = alt

        # requirements installs will proceed using this python_exec
        venv_name=current_venv_name
        venv_python_exec = python_exec
        venv_path = embedded_dir
    else:
        #normal mode: non-embedded 
        # OS-specific venv name
        system = platform.system().lower()
        temp_venv_name = {
            "windows":  DEFAULT_VENV_NAME_WINDOWS,
            "linux":    DEFAULT_VENV_NAME_LINUX,
            "darwin":   DEFAULT_VENV_NAME_MAC
        }.get(system, ".env")
        if in_custom_venv_name is not None:
            temp_venv_name=in_custom_venv_name
        temp_venv_path = in_basedir / required_venv_path / temp_venv_name
        temp_venv_python_exec = get_theoretic_venv_python_executable(venv_path=temp_venv_path)
        
        venv_name= temp_venv_name
        venv_python_exec =  temp_venv_python_exec
        venv_path =  temp_venv_path
        
    return venv_name, venv_python_exec, venv_path

def check_that_file_exists_or_abort(path, file_description=None, hardabortmode=True, requestor_name="Filecheck"):
    
    file_desc="requested file"
    if file_description is not None:
        file_desc=file_description
    
    if DRYRUN:
        log_subsubtask(f"[DRYRUN] Would run: check for existence of {file_desc}: {path}")
    else:
        if os.path.exists(path)==False:
            if hardabortmode:
                abort(f"{requestor_name}: {file_desc}. Missing: {path}")
            else:
                log_subsubtask(f"{requestor_name}: {file_desc}. Missing: {path}")

# ========= MAIN PROCESS =========
def process_input_script(in_commands: list[tuple[str, list[str]]], 
                         in_basedir: Path, 
                         in_python_embedded_mode: bool,  
                         noblob_mode=False,
                         force_gitpull_mode=False, 
                         in_custom_venv_name=None, 
                         in_operation_mode=STARTOPTION_MODE_REBUILD,
                         precheck_updatemode=False,
                         pip_force_reinstall=False,
                         opt_update=False):
    # Ensure git available (not strictly required for repair flow, but keep parity)
    require_tool("git", "Please install Git and ensure it is on your PATH.")


    venv_path=None
    venv_python_exec=None
    venv_name=None

    # Build/rebuild a new venv with the requested/implicit Python version
    # Determine PYTHON version from commands (default 3.12 if absent)
    required_python_version = None

    #pre-check to see that all required versions in the input are present
    #pre-set the theoretical paths to a venv on the basedir. for embeddedd check existence
    venv_name, venv_python_exec, venv_path = get_exec_variables(in_python_embedded_mode=in_python_embedded_mode,in_custom_venv_name=in_custom_venv_name, in_basedir=in_basedir, required_venv_path="." )


    #PRECHECK1: if a python version is required ensure it is installed (emmbedded or system)
    for cmd, params in in_commands:
        if cmd == CMD_PYTHON:
            required_python_version = params[0]
            log_task(f"Pre-Check:{cmd}: Pre-checking that version is valid and exists in system: {required_python_version}")
            if is_valid_version_format(required_python_version)==False:
                abort(f"Provided version is invalid or not properly formatted: {required_python_version}")
            log_task(f"{cmd}: This pynst requires a python version of: {required_python_version}. Will check for it.")
            if in_python_embedded_mode:
                log_subsubtask("Embedded mode: checking version of embedded python")     
                if check_python_version(venv_python_exec, required_python_version)==False:
                    abort(f"Embedded Python version does not match to needed version! You can solve it by creating a new venv in normal mode (need to have pyhon {required_python_version} installed on your system)") 
            else:
                log_subsubtask(f"checking if System has python{required_python_version} installed")
                check_system_python_version_available(required_python_version)
            break

    
    #PRECHECK2: UPDATE MODE: check that CLONEIT repo dirs and HASFILE items already exist  issue a warning if not
    if precheck_updatemode:
        log_task(f"PRECHECK:{STARTOPTION_SAFECHECK}: will search for repository requirements and check if the repositories exist")
        #if this is set show a warning that some repos are not existent
        precheckwarning=False
        elements_to_check_exist=False
        for cmd, params in in_commands:
            if cmd == CMD_GITCLONE:
                elements_to_check_exist=True

                if len(params) < 2 or len(params) > 3:
                    abort(msg=f"{output_prefix}{cmd} requires 2 mandatory parameters and 1 optional: <url> <path_suffix> <optional: targetname>")
                url=None
                suffix=None
                optional_targetname=None
                log_task(msg=f"{output_prefix}{cmd} cloning: {url}")
                if len(params)==2:
                    url, suffix = params
                elif len(params)==3:
                    url, suffix, optional_targetname = params
                    
                basetarget = (in_basedir / suffix).resolve()
                if optional_targetname:
                    target = basetarget / optional_targetname
                else:
                    repo_project_name=extract_project_name(url)
                    targetrepo = basetarget / repo_project_name

    
                if os.path.exists(targetrepo)==False:
                    #on first violation show header
                    if not precheckwarning:
                        log_subtask(f"{STARTOPTION_SAFECHECK}:PRECHECK Possible errors found")
                    precheckwarning=True

                    #show failed repo
                    log_subsubtask(f"WARNING: Repo not found. Missing: {targetrepo}")
                else:
                    log_subsubtask(f"CHECKOK: Repo found. Checked for: {targetrepo}")
                    
            elif cmd == CMD_CONFIRM_FILE_OR_ABORT:
                path_to_confirm = params[0]
                target = (in_basedir / path_to_confirm).resolve()
                if file_exists(path=target)==False:
                    #on first violation show header
                    if not precheckwarning:
                        log_subtask(f"{STARTOPTION_SAFECHECK}:PRECHECK Possible errors found")
                    precheckwarning=True

                    #show failed repo
                    log_subsubtask(f"WARNING: File not found. Missing: {target}")
                else:
                    log_subsubtask(f"CHECKOK: File found. Checked for: {target}")

                
        pc2_message=f"{STARTOPTION_SAFECHECK}: "
        if elements_to_check_exist==False:
            pc2_message= pc2_message + f"No safe-check elements were found. No Check was performed. Aborting. To proceed rerun without option: --{STARTOPTION_SAFECHECK}"
            abort(msg=pc2_message)
        elif precheckwarning==True:
            pc2_message= pc2_message + f"There were warnings: \n-This installation is NOT safe as an update as some elements will be a new installation.\n-It is ok to upgrade an existing install (see summary above). \nAborting. To proceed rerun without option: --{STARTOPTION_SAFECHECK}"
            abort(msg=pc2_message)
        else:
            pc2_message= pc2_message + "Precheck Succesful as update of an existing installation. It is safe to continue. \nPress Enter to continue or Crtl+c to abort"    
        task_pause(pc2_message)
        #do_git_clone(url=url, target=target,operating_mode=in_operation_mode, force_gitpull_mode=force_gitpull_mode)
    
    
    log_app_section(f"Processing Input file")
    # Now process commands permitted in REPAIR mode: PYTHON (already handled), RFILTER, REQFILE, STARTER, REQSCAN
    rfilters: list[str] = []
    # Collect REQSCAN paths (process them after REQFILEs or as they appear? Spec: executed in order they appear. We'll execute in order.)
    total_commands=len(in_commands)
    current_command_nr=0
    
    for cmd, params in in_commands:
        current_command_nr=current_command_nr+1
        if cmd == CMD_PAUSE:
            output_prefix=""
            if GLOBAL_SETTING_SHOW_CMD_NR:
                output_prefix=f"{TOKEN_INPUTFILE_COMMAND_PREFIX}[{current_command_nr}/{total_commands}]:"
            message=f"{output_prefix}{cmd}: Press Enter to continue or Ctrl+C to abort... "
            task_pause(message=message)
            
            
        elif cmd == CMD_PRINT:
            required_python_version = params[0]
            output_prefix=""
            if GLOBAL_SETTING_SHOW_CMD_NR:
                output_prefix=f"{TOKEN_INPUTFILE_COMMAND_PREFIX}[{current_command_nr}/{total_commands}]:"
            log_task(f"{output_prefix}{cmd}: User provided Information")

            task_print(text_tokens=params)
            
    
        elif cmd == CMD_PYTHON:
            required_python_version = params[0]
            output_prefix=""
            if GLOBAL_SETTING_SHOW_CMD_NR:
                output_prefix=f"{TOKEN_INPUTFILE_COMMAND_PREFIX}[{current_command_nr}/{total_commands}]:"
            log_task(f"{output_prefix}{cmd}: setting version to be used as: {required_python_version}")
            continue
        
        
        elif cmd == CMD_SETVENV:
            output_prefix=""
            if GLOBAL_SETTING_SHOW_CMD_NR:
                output_prefix=f"{TOKEN_INPUTFILE_COMMAND_PREFIX}[{current_command_nr}/{total_commands}]:"
           
            required_venv_path = params[0]
            log_task(f"{output_prefix}{cmd}: Ensuring existence of venv at path {required_venv_path}")
            venv_name, venv_python_exec, venv_path = get_exec_variables(in_python_embedded_mode=in_python_embedded_mode,in_custom_venv_name=in_custom_venv_name, in_basedir=in_basedir, required_venv_path=required_venv_path )
            path_to_req_file=None            
            req_temp_path= in_basedir / required_venv_path / DEFAULT_REQUIREMENTS_FILENAME
            if os.path.exists(req_temp_path):
                path_to_req_file= str(req_temp_path)
                log_subsubtask(f"{DEFAULT_REQUIREMENTS_FILENAME} found.")
            ensure_venv_exists(venv_path=venv_path,venv_python_exec=venv_python_exec, required_python_version=required_python_version, do_backup=BACKUP,embedded_mode=in_python_embedded_mode, operation_mode=in_operation_mode,current_filters=rfilters,path_for_requirementstxt=path_to_req_file)
            check_that_file_exists_or_abort(venv_python_exec,"python executable")


        elif cmd == CMD_RFILTER:
            output_prefix=""
            if GLOBAL_SETTING_SHOW_CMD_NR:
                output_prefix=f"{TOKEN_INPUTFILE_COMMAND_PREFIX}[{current_command_nr}/{total_commands}]:"
            rfilters = params[:]
            if len(params) == 0:
                log_task(f"{output_prefix}{cmd} Filters cleared! {rfilters}")
            else:
                log_task(f"{output_prefix}{cmd} filters set: {', '.join(rfilters)}")


        elif cmd == CMD_PIPREQFILE or cmd == CMD_PIPREQFILE_FORCE:
            output_prefix=""
            if GLOBAL_SETTING_SHOW_CMD_NR:
                output_prefix=f"{TOKEN_INPUTFILE_COMMAND_PREFIX}[{current_command_nr}/{total_commands}]:"
            req_file_to_install = params[0]
            pip_force_reinstall=False
            if cmd== CMD_PIPREQFILE_FORCE:
                pip_force_reinstall=True

            log_task(f"{output_prefix}{cmd} installing: {req_file_to_install}")
            check_that_file_exists_or_abort(venv_python_exec,"python executable")
            if re.match(r"^https?://", req_file_to_install, re.I):
                req_file_to_install = download_to_temp(req_file_to_install)
            else:
                req_file_to_install=(in_basedir / req_file_to_install) if not Path(req_file_to_install).is_file() else Path(req_file_to_install)
            pip_install_requirements_file(python_exec=venv_python_exec, req_file=req_file_to_install,current_filters= rfilters, fail_label=req_file_to_install,force_reinstall=pip_force_reinstall, opt_update=opt_update)


        elif cmd == CMD_REQSCAN:
            output_prefix=""
            if GLOBAL_SETTING_SHOW_CMD_NR:
                output_prefix=f"{TOKEN_INPUTFILE_COMMAND_PREFIX}[{current_command_nr}/{total_commands}]:"
            log_task(f"{output_prefix}{cmd} searching for requirements in: {in_basedir / params[0]} (depth=1)")
            #TODO: maybe its more efficient to collect all reqscans and copy all reqfiles and concatenate them into once command as in: pip install -r fiole1.txt -r file2.txt -r file3.txt
            check_that_file_exists_or_abort(venv_python_exec,"python executable")
            # Search one level below basedir/suffix for requirements.txt (plus root-of-suffix)
            scan_root = (in_basedir / params[0]).resolve()
            if not scan_root.exists():
                log_subsubtask(f"{cmd} path does not exist, skipping: {scan_root}")
                continue
            reqs = scan_requirements_one_level(scan_root)
            if not reqs:
                log_subsubtask(f"No {DEFAULT_REQUIREMENTS_FILENAME} files found at the specified depth.")
            for req in reqs:
                path = Path(req)
                git_dir=path.parent
                log_subtask(f"{cmd} Repository found: {git_dir}")
                do_git_pull(git_dir, operating_mode=in_operation_mode, force_gitpull_mode=force_gitpull_mode)
                pip_install_requirements_file(python_exec=venv_python_exec, req_file=req, current_filters=rfilters, fail_label=str(req), opt_update=opt_update)
                

        elif  cmd == CMD_SHORTCUT_BASE_ICON or cmd == CMD_SHORTCUT_DESK_ICON or cmd == CMD_SHORTCUT_BASE_SCRIPT or cmd == CMD_SHORTCUT_DESK_SCRIPT :
            output_prefix=""
            if GLOBAL_SETTING_SHOW_CMD_NR:
                output_prefix=f"{TOKEN_INPUTFILE_COMMAND_PREFIX}[{current_command_nr}/{total_commands}]:"
            log_task(f"{output_prefix}{cmd}: creating start shortcuts")
            if not params:
                abort(f"{output_prefix}{cmd} requires parameters.")

            if cmd in (CMD_SHORTCUT_DESK_ICON, CMD_SHORTCUT_DESK_SCRIPT) and STARTER_NO_DESKTOP:
                log_subsubtask(f"{cmd} skipped due to --{STARTOPTION_NODESKTOP}.")
                continue

            check_that_file_exists_or_abort(venv_python_exec,"python executable")
            #the first param is the shortcut name
            shortcut_name = params[0]
            #the params follow
            actual_params = params[1:]
            fill_gap=" "
            base_name=get_dir_name(in_basedir)
            shortcut_name= f"{shortcut_name}{fill_gap}{base_name}{fill_gap}{venv_name}"
            exec_working_dir, full_exec_line, main_executable_file, executable_as_list = get_executable_line_and_dir(in_basedir, venv_python_exec, actual_params) 
            if cmd == CMD_SHORTCUT_BASE_SCRIPT:
                crossos_make_starter_script(in_basedir, venv_python_exec, shortcut_name, full_exec_line, working_dir=exec_working_dir)
            elif cmd == CMD_SHORTCUT_DESK_SCRIPT:
                crossos_make_starter_script(Path(get_desktop_directory()), venv_python_exec, shortcut_name, full_exec_line, working_dir=exec_working_dir)
            elif cmd == CMD_SHORTCUT_BASE_ICON:
                if DRYRUN:
                    log_subsubtask(f"DRY_RUN: would create a homedir shortcut file: '{shortcut_name}' venv: '{venv_path}', basedir: '{in_basedir}'. Exec line: '{full_exec_line}'")
                else:
                    crossos_make_shortcut(app_name=shortcut_name, exec_line=full_exec_line, installpath=in_basedir,env_path=venv_path, onDesktop=False, working_dir=exec_working_dir)
            elif cmd == CMD_SHORTCUT_DESK_ICON:
                if DRYRUN:
                    log_subsubtask(f"DRY_RUN: would create a Desktop shortcut file: '{shortcut_name}' venv: '{venv_path}', basedir: '{in_basedir}'. Exec line: '{full_exec_line}'")
                else:
                    crossos_make_shortcut(app_name=shortcut_name, exec_line=full_exec_line, installpath=in_basedir,env_path=venv_path, onDesktop=True, working_dir=exec_working_dir)
            log_subsubtask(f"{cmd} Created Starter Shortcut: '{shortcut_name}'")


        elif cmd == CMD_EXEC:
            output_prefix=""
            if GLOBAL_SETTING_SHOW_CMD_NR:
                output_prefix=f"{TOKEN_INPUTFILE_COMMAND_PREFIX}[{current_command_nr}/{total_commands}]:"
                
            if not params:
                abort(f"{output_prefix}{cmd} requires parameters.")
            log_task(f"{output_prefix}{cmd}: will execute python command: {' '.join(params)}")
            check_that_file_exists_or_abort(venv_python_exec,"python executable")
            exec_working_dir, full_exec_line, main_executable_file, params_as_list = get_executable_line_and_dir(in_basedir, venv_python_exec, params)
            log_subsubtask(f"Full command line: '{full_exec_line}', CWD='{exec_working_dir}'")
            exec_command= [venv_python_exec] +  [main_executable_file] + params_as_list 
            rc = run_cmd(cmd = exec_command, cwd = exec_working_dir, task_description="executing command")
            if rc != 0:
                abort(f"Failed to exec command: {str(exec_command)}")


        elif cmd in (CMD_GITCLONE, CMD_BLOBCLONE):
            output_prefix=""
            if GLOBAL_SETTING_SHOW_CMD_NR:
                output_prefix=f"{TOKEN_INPUTFILE_COMMAND_PREFIX}[{current_command_nr}/{total_commands}]:"

            git_blob_mode = False
            if cmd == CMD_BLOBCLONE:
                git_blob_mode = True

            if len(params) < 2 or len(params) > 3:
                abort(msg=f"{output_prefix}{cmd} requires 2 mandatory parameters and 1 optional: <url> <path_suffix> <optional: targetname>")
            url=None
            suffix=None
            optional_targetname=None

            if len(params)==2:
                url, suffix = params
            elif len(params)==3:
                url, suffix, optional_targetname = params
            log_task(msg=f"{output_prefix}{cmd} cloning: {url}")                
            basetarget = (in_basedir / suffix).resolve()
            if optional_targetname:
                target = basetarget / optional_targetname
            else:
                repo_project_name=extract_project_name(url)
                target = basetarget / repo_project_name
           
            log_subsubtask(msg=f"target: {target}")
            
            do_git_clone(url=url, target=target, operating_mode=in_operation_mode, force_gitpull_mode=force_gitpull_mode, git_blob_mode=git_blob_mode)
            
            
        elif cmd == CMD_GETFILE or cmd==CMD_GETBLOB:
            output_prefix=""
            if GLOBAL_SETTING_SHOW_CMD_NR:
                output_prefix=f"{TOKEN_INPUTFILE_COMMAND_PREFIX}[{current_command_nr}/{total_commands}]:"
                
            if len(params) != 2:
                abort(msg=f"{output_prefix}{cmd} requires exactly 2 parameters: <url> <path_suffix>")
            url, suffix = params
            log_task(msg=f"{output_prefix}{cmd}: retrieving file: {url}")
            
            targetdir = (in_basedir / suffix).resolve()
            if noblob_mode and cmd==CMD_GETBLOB:
                log_subsubtask(msg=f"No-blob mode. ignoring download")    
                continue
            if DRYRUN:
                log_subsubtask(msg=f"[DRYRUN]: would download {url}")
            else:
                #url = "https://huggingface.co/Phr00t/WAN2.2-14B-Rapid-AllInOne/resolve/main/wan2.2-i2v-rapid-aio-example.json"
                #path = "d:/resources/"
                download_only_if_not_existent(
                    url=url,
                    directory_target_path=targetdir,
                    verbose=VERBOSE,
                    show_progress=True,
                    use_cache=(cmd == CMD_GETBLOB),
                )
        
        
        elif cmd ==CMD_XRUNCOMMAND_PIP:
            output_prefix=""
            if GLOBAL_SETTING_SHOW_CMD_NR:
                output_prefix=f"{TOKEN_INPUTFILE_COMMAND_PREFIX}[{current_command_nr}/{total_commands}]:"
            if len(params) < 1:
                abort(f"{output_prefix}{cmd} requires at least one parameter")
            log_task(f"{output_prefix}{cmd}: executing pip command: {" ".join(params)}")
            check_that_file_exists_or_abort(venv_python_exec,"python executable")            
            pip_run_command(python_exec=venv_python_exec, pip_command= params)


        elif cmd ==CMD_PIPREQPACKAGE:
            output_prefix=""
            if GLOBAL_SETTING_SHOW_CMD_NR:
                output_prefix=f"{TOKEN_INPUTFILE_COMMAND_PREFIX}[{current_command_nr}/{total_commands}]:"
            if len(params) < 1:
                abort(f"{output_prefix}{cmd} requires at least one parameter")
            log_task(f"{output_prefix}{cmd}: installing pip packages: {" ".join(params)}")
            check_that_file_exists_or_abort(path=venv_python_exec, file_description="python executable")
            pip_run_pip_install(python_exec=venv_python_exec, pip_command= params)


        elif cmd == CMD_COMMENTEDOUT_LINE:
            output_prefix=""
            if GLOBAL_SETTING_SHOW_CMD_NR:
                output_prefix=f"{TOKEN_INPUTFILE_COMMAND_PREFIX}[{current_command_nr}/{total_commands}]:"
            log_task(f"{output_prefix}{cmd}: skipping comment")
            continue
        

        elif cmd == CMD_CONFIRM_FILE_OR_ABORT:
            output_prefix=""
            if GLOBAL_SETTING_SHOW_CMD_NR:
                output_prefix=f"{TOKEN_INPUTFILE_COMMAND_PREFIX}[{current_command_nr}/{total_commands}]:"
                
            path_to_confirm = params[0]
            log_task(msg=f"{output_prefix}{cmd}: Checking for file existence: {str(path_to_confirm)}")
            
            target = (in_basedir / path_to_confirm).resolve()
            
            check_that_file_exists_or_abort(path=target)
            
        
        elif cmd ==CMD_XRUNCOMMAND_GIT:
            output_prefix=""
            if GLOBAL_SETTING_SHOW_CMD_NR:
                output_prefix=f"{TOKEN_INPUTFILE_COMMAND_PREFIX}[{current_command_nr}/{total_commands}]:"
            git_command_relative_cwd = params[0]
            #the params follow
            git_command_params = params[1:]
            git_command_absolute_cwd = (in_basedir / git_command_relative_cwd).resolve()
            
            log_task(msg=f"{output_prefix}{cmd}: executing git command on: {git_command_absolute_cwd}")
            
            if not git_command_absolute_cwd.exists():
                log_subsubtask(f"Target directory not found.")
                if in_operation_mode==STARTOPTION_MODE_SENSOINSTALL:
                    log_subsubtask(f"Operation mode forbids creation of target directory: mode={STARTOPTION_MODE_SENSOINSTALL}")
                elif DRYRUN:
                    log_subsubtask(f"[DRYRUN] Would create target directory: {git_command_absolute_cwd}")
                else:
                    log_subsubtask(f"Creating target directory: {git_command_absolute_cwd}")
                    git_command_absolute_cwd.mkdir(parents=True, exist_ok=True)

            
            check_that_file_exists_or_abort(path=git_command_absolute_cwd, file_description="Target directory",requestor_name=CMD_XRUNCOMMAND_GIT)
            
            
            
            do_git_command(target=Path(git_command_absolute_cwd), params=git_command_params)

        elif cmd == CMD_PYNSTIT:
            output_prefix=""
            if GLOBAL_SETTING_SHOW_CMD_NR:
                output_prefix=f"{TOKEN_INPUTFILE_COMMAND_PREFIX}[{current_command_nr}/{total_commands}]:"
            if not params:
                abort(f"{output_prefix}{cmd} requires arguments (e.g. [options] <inputfile_or_url> <targetdirectory>)")
            
            log_task(f"{output_prefix}{cmd}: executing pynst installer: {' '.join(params)}")

            # Resolve relative target directory against in_basedir
            resolved_params = list(params)
            flags_with_val = {"--copymode", "--matchmode", "--venvname"}
            positional_indices = []
            skip_next = False
            for idx, p in enumerate(resolved_params):
                if skip_next:
                    skip_next = False
                    continue
                if p in flags_with_val:
                    skip_next = True
                    continue
                if not p.startswith("-"):
                    positional_indices.append(idx)

            if len(positional_indices) >= 2:
                target_idx = positional_indices[-1]
                target_val = resolved_params[target_idx]
                resolved_params[target_idx] = str((in_basedir / target_val).resolve())
            elif len(positional_indices) == 1:
                resolved_params.append(str(in_basedir.resolve()))

            nodesktop_flag = f"--{STARTOPTION_NODESKTOP}"
            if STARTER_NO_DESKTOP and nodesktop_flag not in resolved_params:
                resolved_params.insert(0, nodesktop_flag)

            pynst_script = str(Path(__file__).resolve())
            exec_command = [sys.executable, pynst_script] + resolved_params
            
            if DRYRUN:
                log_subsubtask(f"[DRYRUN] would execute: {' '.join(quote_arg(x) for x in exec_command)}")
            else:
                log_subsubtask(f"Running pynst installer: {' '.join(quote_arg(x) for x in exec_command)}")
                result = subprocess.run(exec_command, cwd=str(in_basedir))
                if result.returncode != 0:
                    abort(f"{output_prefix}{cmd} failed with exit code {result.returncode}")

        else:
            abort(msg=f"Unknown command in inputfile: {cmd}")




def get_executable_line_and_dir(basedir, venv_python, params):
    main_executable_file=None
    params_as_list = []
    exec_working_dir=None
    full_exec_line=None
    

    single_exec_params = params[1:]
    main_executable_temp= basedir / params[0]

    if not DRYRUN and not main_executable_temp.exists():
        abort(f"Python file not found: {main_executable_temp}")

    main_executable_file = str(main_executable_temp)
    params_as_list = []
    for i, a in enumerate(single_exec_params):
        #if a.startswith("./") or a.startswith(".\\") or "/" in a or "\\" in a:
        params_as_list.append(a)
    exec_working_dir= str(Path(main_executable_file).parent)
    full_exec_line = " ".join([quote_arg(venv_python)] +[main_executable_file]+ [quote_arg(x) for x in params_as_list])

    return exec_working_dir,full_exec_line, main_executable_file, params_as_list
    


import os
def is_file(path):
    """
    Check if the given path is an existing file.
    Args: path (str): The path to check
    Returns:  bool: True if path exists and is a file, False otherwise
    """
    return os.path.exists(path) and os.path.isfile(path)

def is_directory(path):
    """
    Check if the given path is an existing directory.
    Args:  path (str): The path to check
    Returns:  bool: True if path exists and is a directory, False otherwise
    """
    return os.path.exists(path) and os.path.isdir(path)




# ========= Helper =========
def printargs(args):
    """Print all parsed arguments with their values."""
    for k, v in vars(args).items():
        print(f"{k}: {v}")
























# ========= Main =========
def main():
    global STARTER_NO_DESKTOP, DRYRUN, VERBOSE, BACKUP
    


    parser = argparse.ArgumentParser(description="Install or repair a Python project based on a instruction file.", epilog="Have fun!")
    parser.add_argument(f"--{STARTOPTION_MODE_REBUILD}", action="store_true",help=f"rebuilds the venv from zero. Can be used to repair an installation with a broken venv.")
    parser.add_argument(f"--{STARTOPTION_MODE_SENSOINSTALL}",action="store_true", help=f"adds extra care not to change/replace any existing code or file and only add new elements.")


    
    parser.add_argument(STARTOPTION_INPUTFILE, nargs='?', help="Path or URL to inputfile (HTTP/HTTPS will be downloaded to temp file)")
    parser.add_argument(STARTOPTION_INPUTDIR, nargs='?', help="Base directory for install/repair")

    parser.add_argument(f"--{STARTOPTION_EMBEDDED}", action="store_true", help="Treat venv installation as portable with a 'python_embedded' folder (or name defined with custom venv option)")
    parser.add_argument(f"--{STARTOPTION_NODESKTOP}", action="store_true", help="Do not create Dekstop shortcuts even when defined in the input file")
    parser.add_argument(f"--{STARTOPTION_DRYRUN}", action="store_true", help="Simulated run. All actions are performed without changing files or installing anything. would-be commands are shown")
    parser.add_argument(f"--{STARTOPTION_VERBOSE}", action="store_true",help="Show full subprocess output. Good for debugging (can be long)")
    parser.add_argument(f"--{STARTOPTION_BACKUP}", action="store_true", help="Backup existing venv before deleting/replacing or changing anything (backup is the original name and a suffix on the same location)")
    parser.add_argument(f"--{STARTOPTION_NOBLOB}", action="store_true",help="Disable Filedownloads marked as blobs. This can reduce band width usage but some files will be missing")
    parser.add_argument(f"--{STARTOPTION_VENVNAME}",type=str,default=None,help="Provide a custom name for the virtual environment")
    parser.add_argument(f"--{STARTOPTION_FORCEGITLATEST}", action="store_true",help="Force git repository code to the newest version on the main/master branch (sometimes called 'nightly')")
    parser.add_argument(f"--{STARTOPTION_FORCEUPDATE}", action="store_true", help="Update all libraries installed by req files the newest version allowed by the req file (will not do a reinstall if version is the same)")
    parser.add_argument(f"--{STARTOPTION_FORCEUPGRADE}", action="store_true", help="Force upgrade or reinstall of libraries installed by req files(stronger than update, will do a reinstall even if version is the same)")
    #parser.add_argument(f"--{STARTOPTION_FORCEGITSTABLE}", action="store_true",help="Force git repository code to the newest release version on the main/master branch (sometimes called 'release')")
    parser.add_argument(f"--{STARTOPTION_SAFECHECK}", action="store_true",help="Pre-Check if the comand will create a new installation or update an existing one. This will check if repositories to be cloned already exist and warn if they dont. This helps ensure an installation will be updated and the target exists. Else a typo would cause a full installation besides an existing one.")
    parser.add_argument(f"--{STARTOPTION_DEBUGTEST}", action="store_true",help="Show debug info and quit")
    parser.add_argument(f"--{STARTOPTION_SYSREPORT}", action="store_true", help="Output anonymized system information for debugging and quit")
    parser.add_argument(f"--{STARTOPTION_COPYMODE}", type=str, choices=['link', 'copy'], help=f"Override {COPYMODE_VAR} from {ENV_FILENAME} (link or copy)")
    parser.add_argument(f"--{STARTOPTION_MATCHMODE}", type=str, choices=['filelistandsize', 'filelist'], help=f"Override {MATCHMODE_VAR} from {ENV_FILENAME} (filelistandsize or filelist)")
    args = parser.parse_args()


    if  getattr(args, STARTOPTION_DEBUGTEST):
        show_ansi_colors()
        log_app_section("test App Section")
        log_task("test Task Section")
        log_subtask("Subtask")
        log_subsubtask("Sub-sub-task")
        log_warning("test warning")
        printargs(args=args)
        abort("end")

    if getattr(args, STARTOPTION_SYSREPORT):
        import json
        report = get_sysreport()
        print("System Report:")
        print(json.dumps(report, indent=2))
        sys.exit(0)

    if not os.path.exists(ENV_FILE):
        env_content = f"""# Pynst Environment Configuration
# Add real paths to use them. Non existent values are ignored by default.

{BLOB_COLLECT_DIR}1={PLACEHOLDERDIR_WIN}
{BLOB_COLLECT_DIR}2={PLACEHOLDERDIR_LIN}
{BLOB_SOURCE_PREFIX}1={PLACEHOLDERDIR_WIN}
{BLOB_SOURCE_PREFIX}2={PLACEHOLDERDIR_LIN}

# Copy mode: 'link' (default) or 'copy'
{COPYMODE_VAR}=link

# Match mode: 'filelistandsize' (default) or 'filelist'
{MATCHMODE_VAR}=filelistandsize
"""
        try:
            with open(ENV_FILE, 'w', encoding='utf-8') as f:
                f.write(env_content)
            log_subsubtask(f"Created missing {ENV_FILENAME} file at {ENV_FILE}")
        except Exception as e:
            log_warning(f"Could not create {ENV_FILENAME} at {ENV_FILE}: {e}")

    global OVERRIDE_COPYMODE, OVERRIDE_MATCHMODE
    OVERRIDE_COPYMODE = getattr(args, STARTOPTION_COPYMODE)
    OVERRIDE_MATCHMODE = getattr(args, STARTOPTION_MATCHMODE)

    if not getattr(args, STARTOPTION_INPUTFILE) or not getattr(args, STARTOPTION_INPUTDIR):
        parser.error("inputfile and targetdirectory are required")

    STARTER_NO_DESKTOP = getattr(args, STARTOPTION_NODESKTOP)
    DRYRUN = getattr(args, STARTOPTION_DRYRUN)
    VERBOSE = getattr(args, STARTOPTION_VERBOSE)
    BACKUP = getattr(args, STARTOPTION_BACKUP)

    raw_inputfile = getattr(args, STARTOPTION_INPUTFILE)
    installdir = Path(getattr(args, STARTOPTION_INPUTDIR)).expanduser().resolve()

    temp_input_file = None
    try:
        if re.match(r"^https?://", raw_inputfile, re.I):
            log_task(f"Downloading input file from URL: {raw_inputfile}")
            try:
                temp_input_file = download_to_temp(raw_inputfile, force_download=True)
                inputfile_path = temp_input_file.resolve()
            except Exception as e:
                abort(f"PRE_CHECK: failed to download input file from '{raw_inputfile}': {e}")
        else:
            inputfile_path = Path(raw_inputfile).expanduser().resolve()
            if not inputfile_path.is_file():
                abort(f"PRE_CHECK: input file not found: {inputfile_path}")

        if not installdir.parent.is_dir():
            abort(f"PRE_CHECK: Input directory not found: {installdir.parent}")
            
        allowed_keys={
            CMD_PYTHON,
            CMD_SETVENV,
            CMD_PIPREQFILE,
            CMD_PIPREQFILE_FORCE,
            CMD_PIPREQPACKAGE,
            CMD_XRUNCOMMAND_PIP,
            CMD_RFILTER,
            CMD_GITCLONE,
            CMD_BLOBCLONE,
            CMD_REQSCAN,
            CMD_GETFILE,
            CMD_GETBLOB,
            CMD_PRINT,
            CMD_PAUSE,
            CMD_SHORTCUT_DESK_ICON  ,
            CMD_SHORTCUT_DESK_SCRIPT,
            CMD_SHORTCUT_BASE_ICON  ,
            CMD_SHORTCUT_BASE_SCRIPT,
            CMD_COMMENTEDOUT_LINE,
            CMD_CONFIRM_FILE_OR_ABORT,
            CMD_EXEC,
            CMD_XRUNCOMMAND_GIT,
            CMD_PYNSTIT
            }
        restricted_keys={CMD_PYTHON: 1, CMD_PAUSE: 10}
        validate_file(inputfile_path,allowed_keywords=allowed_keys,limited_keywords=restricted_keys)
        
        
        fileget_text=""
        if getattr(args, STARTOPTION_NOBLOB):
            fileget_text="(Large File Download disabled)"
        log_app_section(f"=== STARTING CROSSOS {APP_NAME} {fileget_text} ===")
        if not installdir.exists():
            if DRYRUN:
                log_subsubtask(f"[DRYRUN] Would create base directory: {installdir}")
            else:
                log_subsubtask(f"Creating base directory: {installdir}")
                installdir.mkdir(parents=True, exist_ok=True)




        # Parse instructions
        commands = parse_inputfile(inputfile_path)
        if not commands:
            abort("No commands found in inputfile.")

        # Confirm git availability early (install requires, repair may ignore clones but still good to check)
        require_tool("git", "Install Git from https://git-scm.com/ and ensure it's on PATH.")

        operation_mode=STARTOPTION_MODE_INSTALL

        if getattr(args, STARTOPTION_MODE_SENSOINSTALL):
            operation_mode=STARTOPTION_MODE_SENSOINSTALL
        elif getattr(args, STARTOPTION_MODE_REBUILD):
            operation_mode=STARTOPTION_MODE_REBUILD
        
        
        
        process_input_script(
            in_commands=commands, 
            in_basedir= installdir, 
            in_python_embedded_mode= getattr(args, STARTOPTION_EMBEDDED), 
            in_custom_venv_name=getattr(args, STARTOPTION_VENVNAME), 
            noblob_mode=getattr(args, STARTOPTION_NOBLOB), 
            in_operation_mode=operation_mode, 
            force_gitpull_mode=getattr(args, STARTOPTION_FORCEGITLATEST),
            precheck_updatemode=getattr(args, STARTOPTION_SAFECHECK),
            pip_force_reinstall=getattr(args, STARTOPTION_FORCEUPGRADE),
            opt_update=getattr(args, STARTOPTION_FORCEUPDATE)
            )
        log_app_section(f"=== CrossOS {APP_NAME}: END ===")
    finally:
        if temp_input_file and temp_input_file.is_file():
            try:
                temp_input_file.unlink()
            except Exception:
                pass

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        abort("Aborted by user (Ctrl+C).", code=130)
