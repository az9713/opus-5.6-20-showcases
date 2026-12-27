@echo off
rem Starts the walk with the installed Godot 4.7.2 (winget package). No export is necessary.
set "GODOT=%LOCALAPPDATA%\Microsoft\WinGet\Packages\GodotEngine.GodotEngine_Microsoft.Winget.Source_8wekyb3d8bbwe\Godot_v4.7.2-stable_win64.exe"
if not exist "%GODOT%" for /f "delims=" %%G in ('where godot 2^>nul') do set "GODOT=%%G"
if not exist "%GODOT%" echo Godot 4.7.2 was not found. Install it with: winget install GodotEngine.GodotEngine& pause& exit /b 1
start "" "%GODOT%" --path "%~dp0godot" %*
