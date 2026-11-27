# Empacotamento, implantação e CI, Design Técnico

## Interface

| Artefato | Entrada | Saída |
|---|---|---|
| `build.ps1` | código-fonte, Python 3.12 no Windows | `dist\mesh-gateway.exe`, `dist\mesh-gateway-windows.zip`, `dist\SHA256SUMS` |
| `iniciar.bat` | `config.yaml` na mesma pasta | processo do gateway com reinício no código 3 |
| `mesh-gateway.service` | `/opt/mesh-gateway/.venv`, `/opt/mesh-gateway/config.yaml` | serviço systemd |
| `Dockerfile` | `pyproject.toml`, `README.md`, `mesh_gateway/` | imagem com `ENTRYPOINT mesh-gateway -c /config/config.yaml` |
| `ci.yml` | push `main`, PR, tag `v*`, manual | testes, artefato, release |

## Fluxo Principal (release)
1. Tag `v*` → job `test` (4 combinações).
2. Job `windows-exe`: `pip install . pyinstaller`; PyInstaller `--onefile --paths . --collect-submodules mesh_gateway --collect-all meshtastic --collect-all meshcore --collect-all bleak --collect-submodules winrt`.
3. Copia exe, `config.example.yaml`, `iniciar.bat`, `LEIA-ME.txt` para `dist\pacote`.
4. Fumaça: `mesh-gateway.exe --check -c config.example.yaml`.
5. `Compress-Archive` e `Get-FileHash` → `SHA256SUMS`.
6. `upload-artifact` e, em tag, `softprops/action-gh-release` com os dois arquivos.

## Fluxos Alternativos
- Push em `main`/PR: só artefato, sem release.
- Push em outra branch: CI não roda (gatilhos). 🟢

## Dependências
- GitHub Actions, PyInstaller, PowerShell, `winrt` (via bleak no Windows), Docker, systemd.

## Decisões de Design Identificadas

| Decisão | Evidência no código | Confiança |
|---------|---------------------|-----------|
| Exe único (`--onefile`) para facilitar troca na autoatualização | `build.ps1` | 🟢 |
| `--collect-all` para cobrir imports tardios | `build.ps1` | 🟢 |
| Reinício após atualização delegado ao `iniciar.bat`/NSSM/systemd | `iniciar.bat`, `.service` | 🟢 |
| `DynamicUser` (segurança) em detrimento da autoatualização | `.service`, README | 🟢 |

## Estado Interno
Não se aplica.

## Observabilidade
Logs do serviço via `journalctl -u mesh-gateway`; no Windows, a janela do `iniciar.bat`. 🟢

## Riscos e Lacunas
- 🔴 Imagem Docker nunca construída/testada (DT-07).
- 🟡 Exe nunca gerado de fato até o primeiro push para `main` ou tag.
- 🟡 Versões flutuantes (DT-06).
