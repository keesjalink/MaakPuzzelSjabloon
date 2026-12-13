@echo off
cd /d "%~dp0"
echo Puzzel maken - laat leeg voor 300 x 233 mm
set "B="
set "H="
set /p "B=Breedte in mm: "
set /p "H=Hoogte in mm: "
if not defined B goto standaard
if not defined H goto standaard
python maak_puzzel.py "%B%" "%H%"
goto klaar
:standaard
python maak_puzzel.py
:klaar
pause
