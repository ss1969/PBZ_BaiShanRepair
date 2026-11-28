@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
set "PYTHONHOME="
set "PYTHONPATH="
set "PYTHONNOUSERSITE=1"
if exist ".python\python.exe" (
  ".python\python.exe" -I -m venv --without-pip .venv
  if errorlevel 1 goto failed
)
if not exist ".venv\Scripts\python.exe" (
  powershell -NoProfile -Command "if ((Get-UICulture).TwoLetterISOLanguageName -eq 'zh') { Write-Host '内置运行环境缺失，请重新完整解压离线包。' } else { Write-Host 'Bundled environment missing. Extract the complete portable package again.' }"
  pause
  exit /b 1
)
".venv\Scripts\python.exe" repair.py %*
pause
exit /b
:failed
powershell -NoProfile -Command "if ((Get-UICulture).TwoLetterISOLanguageName -eq 'zh') { Write-Host '内置 Python 环境初始化失败。' } else { Write-Host 'Failed to initialize bundled Python environment.' }"
pause
exit /b 1