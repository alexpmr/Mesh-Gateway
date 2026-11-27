# Code/Spec Matrix — mesh-gateway

> Redator (Reversa), 2026-11-27. Lista, por arquivo do legado, a unit que o especifica.

| Arquivo do legado | Unit correspondente | Cobertura |
|---|---|---|
| `mesh_gateway/__init__.py` | `linha-de-comando/` | 🟢 |
| `mesh_gateway/__main__.py` | `linha-de-comando/` | 🟢 |
| `mesh_gateway/message.py` | `nucleo/` | 🟢 |
| `mesh_gateway/router.py` | `nucleo/` | 🟢 |
| `mesh_gateway/adapters/__init__.py` | `adaptadores/` | 🟢 |
| `mesh_gateway/adapters/base.py` | `adaptadores/` | 🟢 |
| `mesh_gateway/adapters/meshtastic.py` | `adaptadores/` | 🟢 |
| `mesh_gateway/adapters/meshcore.py` | `adaptadores/` | 🟢 |
| `mesh_gateway/adapters/mqtt.py` | `adaptadores/` | 🟢 |
| `mesh_gateway/update.py` | `atualizacao/` | 🟢 |
| `mesh_gateway/firmware.py` | `firmware/` | 🟢 |
| `packaging/windows/build.ps1` | `empacotamento/` | 🟢 |
| `packaging/windows/entry.py` | `empacotamento/`, `linha-de-comando/` | 🟢 |
| `packaging/windows/iniciar.bat` | `empacotamento/` | 🟢 |
| `packaging/windows/LEIA-ME.txt` | `empacotamento/` | 🟢 |
| `deploy/mesh-gateway.service` | `empacotamento/` | 🟢 |
| `Dockerfile` | `empacotamento/` | 🟢 (conteúdo) / 🔴 (funcionamento) |
| `docker-compose.yml` | `empacotamento/` | 🟢 |
| `.dockerignore` | `empacotamento/` | 🟢 |
| `.github/workflows/ci.yml` | `empacotamento/` | 🟢 |
| `config.example.yaml` | `linha-de-comando/contracts.md`, `data-dictionary.md` | 🟢 |
| `pyproject.toml` | `dependencies.md` | 🟢 |
| `README.md` | documentação de uso (fonte de RN) | n/a |
| `.gitignore` | — | n/a |
| `tests/test_gateway.py` | `nucleo/`, `adaptadores/`, `linha-de-comando/` (TT) | 🟢 |
| `tests/test_update.py` | `atualizacao/`, `firmware/` (TT) | 🟢 |
| `tests/__init__.py` | — | n/a |

**Cobertura:** 24 de 27 arquivos versionados (fora `.reversa`, `.claude`, `.agents` e `CLAUDE.md`) mapeados a uma unit (89%); os 3 restantes (`README.md`, `.gitignore`, `tests/__init__.py`) não têm comportamento. [Revisor: contagem corrigida de 24/28 para 24/27] Todo o código Python de produção está coberto (11/11). 🟢
