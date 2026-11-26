# Gera dist\mesh-gateway-windows.zip com o executável (rode no Windows, PowerShell).
$ErrorActionPreference = "Stop"
python -m pip install --upgrade pip
python -m pip install . pyinstaller
python -m PyInstaller --noconfirm --clean --onefile --name mesh-gateway --paths . `
  --collect-submodules mesh_gateway `
  --collect-all meshtastic --collect-all meshcore --collect-all bleak `
  --collect-submodules winrt `
  packaging/windows/entry.py
New-Item -ItemType Directory -Force dist\pacote | Out-Null
Copy-Item dist\mesh-gateway.exe, config.example.yaml, packaging\windows\iniciar.bat, packaging\windows\LEIA-ME.txt dist\pacote\
.\dist\mesh-gateway.exe --check -c config.example.yaml
Compress-Archive -Force dist\pacote\* dist\mesh-gateway-windows.zip
# Soma de verificação usada pelo "mesh-gateway update" para conferir o download.
$hash = (Get-FileHash dist\mesh-gateway-windows.zip -Algorithm SHA256).Hash.ToLower()
"$hash  mesh-gateway-windows.zip" | Out-File -Encoding ascii -NoNewline dist\SHA256SUMS
Write-Host "Pronto: dist\mesh-gateway-windows.zip"
