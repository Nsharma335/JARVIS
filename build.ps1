param($python="python")
$ErrorActionPreference="Stop"
Set-Location $PSScriptRoot
$base=$PSScriptRoot
$w="$base\work"
$m="vosk-model-small-en-us-0.15"
if(!(Test-Path "$w\speaker.onnx") -or (Get-FileHash "$w\speaker.onnx").Hash -ne "98DAF9BCF1C8ABF3DB374FEC4C27A5EDA7C58705BB3F180D057B085A72A88BB5"){throw "See README.md for the required speaker model."}
& "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /target:library /out:Native.dll Native.cs
if($LASTEXITCODE){throw "Native bridge compilation failed"}
if(!(Test-Path "$w\$m")){
 New-Item -ItemType Directory -Force $w
 Invoke-WebRequest "https://alphacephei.com/vosk/models/$m.zip" -OutFile "$w\model.zip"
 Expand-Archive "$w\model.zip" $w
}
& $python -m PyInstaller --noconfirm --onedir --contents-directory "JARVIS Runtime" --windowed --name JARVIS --icon "$PSScriptRoot\Jarvis.ico" --distpath "$base\dist" --workpath "$w\build" --specpath "$w" --add-data "$PSScriptRoot\ui.html;." --add-data "$PSScriptRoot\Jarvis.ico;." --add-binary "$PSScriptRoot\Native.dll;." --add-data "$w\$m;$m" --collect-all vosk --collect-all pythonnet --collect-all clr_loader --collect-all webview --hidden-import _cffi_backend --exclude-module PySide6 --collect-all sherpa_onnx --add-data "$w\speaker.onnx;." --exclude-module matplotlib main.py




if($LASTEXITCODE){throw "Packaging failed"}
