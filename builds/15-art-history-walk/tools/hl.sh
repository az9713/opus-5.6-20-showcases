#!/bin/bash
# bash tools/hl.sh args... : Godot without a window (geometry, sound, script checks)
G=C:/Users/YOU/AppData/Local/Microsoft/WinGet/Packages/GodotEngine.GodotEngine_Microsoft.Winget.Source_8wekyb3d8bbwe/Godot_v4.7.2-stable_win64_console.exe; [ -f "$G" ] || G=${G/_console/}
D=$(cd "$(dirname "$0")/../godot" && pwd -W); "$G" --headless --path "$D" "$@" 2>&1 | grep -v -E "^Godot Engine|^$" | cut -c1-600 | head -${LINES_MAX:-60}
