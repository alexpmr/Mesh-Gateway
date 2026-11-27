# Dependências — mesh-gateway

> Gerado pelo Scout (Reversa) em 2026-11-27. Versões "instaladas" referem-se ao ambiente de análise.

## Gerenciador de pacotes

pip / setuptools (`pyproject.toml`, backend `setuptools.build_meta`). Sem lockfile 🟢 — as versões são só limites mínimos.

## Dependências de execução

| Pacote | Restrição | Instalada | Uso no projeto |
|---|---|---|---|
| `meshtastic` | `>=2.5` | 2.7.11 | `SerialInterface`, `TCPInterface`, `pubsub`, `ota.ESP32WiFiOTA`, `admin_pb2.OTAMode` 🟢 |
| `meshcore` | `>=2.3` | 2.3.19 | `MeshCore.create_serial/tcp/ble`, `EventType`, `commands.send_chan_msg` 🟢 |
| `aiomqtt` | `>=2.3` | 2.5.1 | Cliente MQTT assíncrono (sobre `paho-mqtt` 2.2.0) 🟢 |
| `pyyaml` | `>=6` | 6.0.3 | Leitura do `config.yaml` (`safe_load`) 🟢 |

### Transitivas relevantes

| Pacote | Vem de | Observação |
|---|---|---|
| `bleak` 3.1.0 | meshtastic, meshcore | Bluetooth LE; no Windows usa WinRT (`--collect-submodules winrt` no build) 🟢 |
| `pyserial` 3.5 / `pyserial-asyncio-fast` | meshtastic / meshcore | Portas seriais 🟢 |
| `protobuf` 7.x | meshtastic | Protocolo do Meshtastic 🟢 |
| `Pypubsub` 4.0.7 | meshtastic | Eventos `meshtastic.receive.text`, `meshtastic.connection.lost` 🟢 |
| `pycryptodome` | meshcore | Hash de mensagens de canal 🟢 |
| `paho-mqtt` 2.2.0 | aiomqtt | Exige `SelectorEventLoop` no Windows (tratado em `asyncio_run`) 🟢 |

## Dependências de desenvolvimento (`[dev]`)

| Pacote | Restrição | Instalada |
|---|---|---|
| `pytest` | `>=8` | 9.2.0 |
| `pytest-asyncio` | `>=0.24` | 1.5.0 |

## Ferramentas de build

| Ferramenta | Onde | Observação |
|---|---|---|
| PyInstaller | `packaging/windows/build.ps1`, CI | Instalada sem versão fixa 🟡 (builds não reprodutíveis) |
| GitHub Actions | `actions/checkout@v4`, `setup-python@v5`, `upload-artifact@v4`, `softprops/action-gh-release@v2` | Fixadas por tag maior, não por SHA 🟡 |
| Imagem Docker | `python:3.12-slim` | Tag flutuante 🟡 |

## Serviços externos

| Serviço | Uso |
|---|---|
| Broker MQTT (configurável) | Enlace entre gateways 🟢 |
| `api.github.com` / `github.com` | Consulta e download de releases (`update.py`) 🟢 |
| flasher.meshtastic.org, flasher.meshcore.co.uk | Apenas citados em mensagens de ajuda 🟢 |
