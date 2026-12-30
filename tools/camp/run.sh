#!/bin/sh
# run.sh <script.py> [arguments]: Blender with the folders of this computer. VISIONARY_TEXTURES, VISIONARY_LIB and, if tools/reactor is not here, VISIONARY_TOOLS say where the rest is.
here="$(cd "$(dirname "$0")" && pwd)"
BLENDER="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
script="$1"
shift
"$BLENDER" -b --factory-startup -noaudio -P "$here/$script" -- "$@" 2>&1 | grep -vE '^(Fra:|Saved:|Time:|$)|Blender 5|Read prefs|quit'
