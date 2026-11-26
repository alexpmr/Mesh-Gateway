@echo off
rem Inicia o Mesh Gateway com o config.yaml desta pasta e mantém a janela aberta.
cd /d "%~dp0"
if not exist config.yaml (
  echo config.yaml nao encontrado. Copie config.example.yaml para config.yaml e ajuste.
  pause
  exit /b 1
)
:inicio
mesh-gateway.exe -c config.yaml
rem Codigo 3 = atualizou para uma versao nova: inicia de novo.
if errorlevel 3 if not errorlevel 4 goto inicio
pause
