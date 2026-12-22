@echo off
setlocal
set "OPENFORGE_LOCAL=1"
python "%~dp0openmeld_cli.py" %*
