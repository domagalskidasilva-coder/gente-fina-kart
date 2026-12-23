@echo off
rem Arrasta a foto de uma pessoa em cima deste arquivo. Ela vira um piloto do jogo.
title Escanear pessoa
cd /d "%~dp0"
python arte\escanear.py %1
echo.
pause
