@echo off
chcp 65001 >nul
echo ============================================
echo  Instalador - Skill Mirror Selfie (Veta IA)
echo ============================================
python "%~dp0scripts\setup_environment.py" --interactive
echo.
pause
