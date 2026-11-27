# Inventário do projeto — mesh-gateway

> Gerado pelo Scout (Reversa) em 2026-11-27. Escala: 🟢 CONFIRMADO · 🟡 INFERIDO · 🔴 LACUNA

## Visão geral

| Item | Valor |
|---|---|
| Propósito | Ponte de mensagens de texto entre redes LoRa **Meshtastic** e **MeshCore**, por rádio local e por internet (MQTT) 🟢 |
| Linguagem principal | Python ≥ 3.10 🟢 (`pyproject.toml`) |
| Tipo de aplicação | Processo de linha de comando de longa duração (daemon) + subcomandos `update` e `firmware` 🟢 |
| Versão | 0.3.0 🟢 (`mesh_gateway/__init__.py`) |
| Tamanho | 28 arquivos versionados (fora `.reversa`, `.claude`, `.agents`); 1.035 linhas de código Python de produção e 362 de testes 🟢 |
| Histórico Git | 4 commits, de 2026-11-12 a 2026-11-27 🟢 |
| Interface gráfica | Nenhuma 🟢 |
| Banco de dados | Nenhum 🟢 (estado só em memória) |

## Árvore de diretórios

```
mesh-gateway/
├── mesh_gateway/               pacote Python da aplicação
│   ├── __init__.py             versão (__version__)
│   ├── __main__.py             CLI, ciclo de vida e reconexão
│   ├── message.py              modelo Message, prefixo de ponte
│   ├── router.py               rotas, deduplicação, filas com limite de envio
│   ├── update.py               autoatualização via GitHub Releases
│   ├── firmware.py             atualização de firmware dos rádios
│   └── adapters/
│       ├── __init__.py         fábrica create_adapter
│       ├── base.py             classe abstrata Adapter
│       ├── meshtastic.py       rádio Meshtastic (serial/TCP)
│       ├── meshcore.py         rádio MeshCore Companion (serial/TCP/BLE)
│       └── mqtt.py             enlace entre gateways via broker MQTT
├── tests/                      pytest (test_gateway.py, test_update.py)
├── packaging/windows/          executável PyInstaller, iniciar.bat, LEIA-ME.txt
├── deploy/mesh-gateway.service unidade systemd
├── .github/workflows/ci.yml    CI: testes Linux/Windows, build .exe, release
├── Dockerfile, docker-compose.yml, .dockerignore
├── config.example.yaml         configuração de exemplo comentada
├── pyproject.toml              metadados, dependências, script de console
└── README.md                   documentação de uso (pt-BR)
```

## Linguagens (por extensão)

| Linguagem | Arquivos |
|---|---|
| Python (`.py`) | 15 |
| YAML (`.yml`, `.yaml`) | 3 |
| Markdown | 2 |
| TOML, PowerShell, Batch, systemd unit, texto | 1 cada |

## Módulos identificados

| Módulo | Arquivo(s) | Linhas | Responsabilidade |
|---|---|---|---|
| `cli` | `__main__.py`, `__init__.py` | 187 | CLI, carregamento de configuração, laço de execução e reconexão, código de saída |
| `core` | `message.py`, `router.py` | 195 | Modelo de mensagem, prevenção de loops, tabela de rotas, deduplicação, filas com balde de fichas |
| `adapters` | `adapters/*.py` | 280 | Integração com rádios Meshtastic e MeshCore e com broker MQTT |
| `update` | `update.py` | 225 | Autoatualização do próprio gateway a partir das Releases do GitHub |
| `firmware` | `firmware.py` | 148 | OTA Wi-Fi Meshtastic ESP32 e modo DFU nRF52 |
| `packaging` | `packaging/`, `deploy/`, Docker, CI | — | Distribuição: Windows .exe, systemd, Docker, GitHub Actions |

## Pontos de entrada

| Caminho | Tipo |
|---|---|
| `mesh_gateway/__main__.py:main` | Entrada principal; script de console `mesh-gateway` (`pyproject.toml`) 🟢 |
| `python -m mesh_gateway` | Equivalente 🟢 |
| `packaging/windows/entry.py` | Entrada do executável Windows (PyInstaller) 🟢 |
| Subcomando `mesh-gateway update` | `main_update` → `update.cli` 🟢 |
| Subcomando `mesh-gateway firmware` | `main_firmware` → `firmware.cli` 🟢 |

## Configuração

| Arquivo | Papel |
|---|---|
| `config.yaml` (não versionado, `.gitignore`) | Configuração real, YAML 🟢 |
| `config.example.yaml` | Modelo comentado: `gateway_id`, `dedup_seconds`, `reconnect_seconds`, `update`, `adapters`, `routes` 🟢 |
| Sem variáveis de ambiente | 🟢 |

## CI/CD e distribuição

| Item | Detalhe |
|---|---|
| `.github/workflows/ci.yml` | Job `test` (matriz ubuntu/windows × Python 3.10/3.13) e job `windows-exe` (PyInstaller, artefato, release em tags `v*`) 🟢 |
| `Dockerfile` | `python:3.12-slim`, usuário `gateway` no grupo `dialout` 🟢 |
| `docker-compose.yml` | Monta `config.yaml` e repassa `/dev/ttyUSB0`, `/dev/ttyACM0` 🟢 |
| `deploy/mesh-gateway.service` | systemd, `DynamicUser`, `Restart=on-failure` 🟢 |
| `packaging/windows/build.ps1` | Gera `mesh-gateway-windows.zip` e `SHA256SUMS` 🟢 |

## Banco de dados

Nenhum arquivo DDL, migration, ORM ou schema. 🟢 Estado volátil: cache de deduplicação e filas em memória.

## Testes

| Item | Valor |
|---|---|
| Framework | pytest + pytest-asyncio (`asyncio_mode = auto`) 🟢 |
| Arquivos | `tests/test_gateway.py`, `tests/test_update.py` 🟢 |
| Casos | 35 (todos passando na última execução) 🟢 |
| Cobertura de módulos | `message`, `router`, parsers dos adaptadores, laço de execução, `update`, CLI de `firmware`. Sem teste de integração com rádio real nem com `meshtastic`/`meshcore` conectados 🟡 |
