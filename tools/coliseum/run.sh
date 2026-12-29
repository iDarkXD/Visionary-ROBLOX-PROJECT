#!/bin/sh
# run.sh <script.py> [arguments]: Blender with the folders of this computer. VISIONARY_TEXTURES says where the texture packs
# are, unpacked in one folder; VISIONARY_AIRBASE, if it is not ../airbase, where the generator of the air base is.
here="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"
BLENDER="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
script="$1"
shift
"$BLENDER" -b --factory-startup -noaudio -P "$here/$script" -- "$@" 2>&1 | grep -vE '^(Fra:|Saved:|Time:|$)|Blender 5|Read prefs|quit'
