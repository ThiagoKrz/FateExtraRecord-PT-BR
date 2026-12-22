@echo off
setlocal
cd /d "%~dp0"
title Fate Cafe - Revisao local
echo Abrindo a revisao. Deixe esta janela aberta enquanto usa o painel.
:abrir
where python.exe >nul 2>&1
if errorlevel 1 (
  py -3 -X utf8 apoio\painel.py --reiniciar
) else (
  python -X utf8 apoio\painel.py --reiniciar
)
if "%errorlevel%"=="42" goto abrir
if errorlevel 1 pause
