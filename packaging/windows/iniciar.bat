@echo off
rem Inicia o Mesh Gateway com o config.yaml desta pasta e mantém a janela aberta.
cd /d "%~dp0"
if not exist config.yaml (
  echo config.yaml nao encontrado. Copie config.example.yaml para config.yaml e ajuste.
  pause
  exit /b 1
)
mesh-gateway.exe -c config.yaml
pause
