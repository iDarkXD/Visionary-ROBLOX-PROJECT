#!/bin/sh
# run.sh <script.py> [arguments]: Blender with the folders of this computer. VISIONARY_TEXTURES and VISIONARY_LIB say where the heavy files are;
# VISIONARY_TOOLS, if tools/reactor is not here, where that and tools/airbase are.
here="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"
BLENDER="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
export VISIONARY_TOOLS="${VISIONARY_TOOLS:-C:/Users/gtmur/OneDrive/Escritorio/Visionary ROBLOX PROJECT - reactor/tools}"
export VISIONARY_LIB="${VISIONARY_LIB:-$here/../../previews/Base_Militar/fuentes}"
export VISIONARY_TEXTURES="${VISIONARY_TEXTURES:-C:/Users/gtmur/AppData/Local/Temp/claude/s/117259613842/scratchpad/tex}"
script="$1"
shift
"$BLENDER" -b --factory-startup -noaudio -P "$here/$script" -- "$@" 2>&1 | grep -vE '^(Fra:|Saved:|Time:|$)|Blender 5|Read prefs|quit'
