@echo off
chcp 65001 >nul
cd /d "%~dp0"
where py >nul 2>nul && (py -3 instalar.py %* & goto :eof)
where python >nul 2>nul && (python instalar.py %* & goto :eof)
echo Python nao encontrado.
echo Baixe o instalador .exe na pagina de Releases do repositorio
echo ou instale o Python em https://www.python.org/downloads/
pause
