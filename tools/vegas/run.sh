#!/bin/sh
# run.sh <script.py> [arguments]: Blender with the folders of this computer. VISIONARY_TEXTURES and VISIONARY_LIB say where the heavy files are;
# VISIONARY_TOOLS, if tools/reactor is not here, where that and tools/airbase are.
here="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"
BLENDER="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
script="$1"
shift
"$BLENDER" -b --factory-startup -noaudio -P "$here/$script" -- "$@" 2>&1 | grep -avE '^(Fra:|Saved:|Time:|$)|Blender 5|Read prefs|^Blender quit'
