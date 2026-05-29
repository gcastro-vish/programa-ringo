@echo off
REM Gera programa-ringo.exe no Windows (execute na pasta do projeto).
where uv >nul 2>&1 || (
    echo Instale o uv: https://docs.astral.sh/uv/
    exit /b 1
)
uv sync --group dev
uv run pyinstaller programa-ringo.spec --noconfirm
echo.
echo Pronto: dist\programa-ringo.exe
pause
