#!/bin/bash
# bash tools/gd.sh SECONDS PROJECT args... : start Godot on the hidden desktop, print its log without the start lines
D=$(cd "$(dirname "$0")" && pwd -W); G=C:/Users/YOU/AppData/Local/Microsoft/WinGet/Packages/GodotEngine.GodotEngine_Microsoft.Winget.Source_8wekyb3d8bbwe/Godot_v4.7.2-stable_win64.exe
T=$1; P=$2; shift 2; L=$(mktemp -u "$TEMP/gd15_XXXXXX").log; L=$(cygpath -m "$L")
python "$D/hidden.py" $T "$G" --path "$P" --audio-driver Dummy --log-file "$L" "$@" >/dev/null; C=$?; grep -v -E "^Godot Engine|^Vulkan|^$|^pid|^OpenGL" "$L" | cut -c1-900 | head -${LINES_MAX:-60}; rm -f "$L"; echo "exit $C"
