# Firmware dos rádios (OTA)

> Unit `firmware` · módulo legado `firmware` (`mesh_gateway/firmware.py`) · Redator (Reversa), 2026-11-27

## Visão Geral
Subcomando para atualizar o firmware de um rádio descrito no `config.yaml`, sem desmontar o gateway: OTA por Wi-Fi para Meshtastic ESP32 e modo DFU para Meshtastic nRF52. Para MeshCore, só orienta o uso do flasher web.

## Responsabilidades
- Localizar o adaptador na configuração e validar o tipo.
- Executar OTA Wi-Fi (Meshtastic ESP32, firmware ≥ 2.7.18, conexão TCP).
- Colocar Meshtastic nRF52 em DFU.
- Explicar alternativas quando não há OTA possível.

## Regras de Negócio
- RN-25: OTA só Meshtastic; ESP32 via Wi-Fi ≥ 2.7.18; nRF52 via DFU; MeshCore → https://flasher.meshcore.co.uk 🟢
- RN-26: gateway parado durante a atualização (avisado, não imposto) 🟢 / 🟡
- Firmware com versão desconhecida não bloqueia o OTA 🟢
- Até 5 tentativas de envio, 2 s entre elas; espera de 5 s após pedir o modo OTA 🟢
- O operador fornece o arquivo; o gateway não escolhe nem baixa firmware 🟢

## Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | `firmware ADAPTADOR` falha se o adaptador não existe, listando os existentes | Must | Código 1 |
| RF-02 | Tipo `meshcore` → mensagem do flasher web; outro tipo → "não é um rádio" | Must | `test_firmware_cli_errors` |
| RF-03 | Meshtastic sem arquivo nem `--dfu` → erro | Must | — |
| RF-04 | OTA Wi-Fi exige `connection: tcp`; senão orienta flasher web ou `--dfu` | Must | — |
| RF-05 | Lê `metadata.firmware_version`; se < 2.7.18 recusa e orienta USB | Must | — |
| RF-06 | `startOTA(OTA_WIFI, sha256 do arquivo)`, espera 5 s, envia com até 5 tentativas, progresso a cada 10% | Must | — |
| RF-07 | `--dfu`: `enterDFUMode()` e instrução de copiar o `.uf2` | Must | — |
| RF-08 | Falha de conexão sugere que o gateway ou outro app está usando o rádio | Should | — |

## Requisitos Não Funcionais

| Tipo | Requisito inferido | Evidência no código | Confiança |
|------|--------------------|---------------------|-----------|
| Segurança | O rádio confere o hash enviado no pedido de OTA | `firmware.py:84`, `meshtastic.ota` | 🟢 |
| Usabilidade | Mensagens de erro com o próximo passo | `firmware.py:26-29,47-56,64-68` | 🟢 |
| Confiabilidade | Não testado com hardware real | histórico | 🟢 (fato) |

## Critérios de Aceitação

```gherkin
Dado o adaptador mt com connection: tcp e firmware 2.7.18
Quando roda mesh-gateway firmware mt firmware-heltec-v3-2.7.20.bin
Então o rádio entra em modo OTA, recebe o arquivo e responde OK

Dado o adaptador mt com connection: serial
Quando roda mesh-gateway firmware mt arquivo.bin
Então falha explicando que o OTA é por Wi-Fi

Dado o adaptador mc (MeshCore)
Quando roda mesh-gateway firmware mc arquivo.bin
Então falha indicando https://flasher.meshcore.co.uk
```

## Prioridade (MoSCoW)

| Requisito | MoSCoW | Justificativa |
|-----------|--------|---------------|
| RF-01 a RF-07 | Must | Pedido explícito (OTA de firmware) |
| RF-08 | Should | Diagnóstico |

## Rastreabilidade de Código

| Arquivo | Função / Classe | Cobertura |
|---------|-----------------|-----------|
| `mesh_gateway/firmware.py` | `MIN_WIFI_OTA`, `_version`, `_connect_meshtastic`, `meshtastic_wifi_ota`, `meshtastic_dfu`, `cli` | 🟢 |
| `tests/test_update.py` | `test_firmware_cli_errors`, `test_firmware_version_parse` | 🟢 |
