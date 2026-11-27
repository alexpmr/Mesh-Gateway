# Firmware dos rádios, Design Técnico

## Interface

| Símbolo | Assinatura | Retorno | Observação |
|---------|-----------|---------|------------|
| `MIN_WIFI_OTA` | `(2, 7, 18)` | — | `firmware.py:24` |
| `_version` | `(s: str)` | `tuple[int, ...]` | 3 primeiros componentes, só dígitos |
| `_connect_meshtastic` | `(cfg: dict)` | interface | `FirmwareError` |
| `meshtastic_wifi_ota` | `(cfg, firmware_file, progress=print)` | `None` | síncrono |
| `meshtastic_dfu` | `(cfg, progress=print)` | `None` | síncrono |
| `cli` | `(args: Namespace(adapter, file, dfu), cfg: dict)` | `int` | — |

## Fluxo Principal (OTA Wi-Fi)
1. Exige `connection == "tcp"`; cria `ESP32WiFiOTA(arquivo, host)` (calcula SHA-256; arquivo inexistente → erro).
2. Conecta por TCP; lê `metadata.firmware_version`; recusa se < 2.7.18.
3. `localNode.startOTA(ota_mode=OTA_WIFI, ota_file_hash=hash)`; fecha a interface.
4. Dorme 5 s (reinício do rádio).
5. `ota.update(progress_callback)` na porta 3232; até 5 tentativas com 2 s de pausa.
6. Mensagem final de sucesso.

## Fluxos Alternativos
- **DFU:** conecta (serial ou TCP), `enterDFUMode()`, espera 1 s, fecha, instrui copiar o `.uf2`.
- **MeshCore / outro tipo / sem arquivo:** `FirmwareError` com orientação.

## Dependências
- `meshtastic.ota.ESP32WiFiOTA`, `meshtastic.protobuf.admin_pb2.OTAMode`, interfaces serial/TCP.

## Decisões de Design Identificadas

| Decisão | Evidência no código | Confiança |
|---------|---------------------|-----------|
| Não gravar firmware por USB (esptool/offsets) | `firmware.py:1-20`, ADR-008 | 🟢 |
| Reaproveitar a configuração do gateway para achar o rádio | `firmware.py:125-133` | 🟢 |
| Execução síncrona fora do laço asyncio | `firmware.py` | 🟢 |

## Estado Interno
Nenhum.

## Observabilidade
Mensagens no terminal via `progress` (padrão `print`). 🟢

## Riscos e Lacunas
- 🟡 Nada impede rodar com o gateway ativo; depende do erro de conexão.
- 🟡 Escolha errada do arquivo de firmware é responsabilidade do operador (não há checagem de placa).
- 🔴 Q-08 placas-alvo.
