# Firmware dos rádios, Tarefas de Implementação

## Pré-requisitos
- [ ] `meshtastic` ≥ 2.7 com `meshtastic.ota`
- [ ] Rádio Meshtastic ESP32 com firmware ≥ 2.7.18 e Wi-Fi (para TT de hardware)

## Tarefas

- [ ] T-01, `_version` e `MIN_WIFI_OTA`
  - Origem no legado: `mesh_gateway/firmware.py:24,35-40`
  - Critério de pronto: `"2.7.18.a1b2"` → `(2,7,18)`
  - Confiança: 🟢

- [ ] T-02, `_connect_meshtastic` com erro orientado
  - Origem no legado: `mesh_gateway/firmware.py:43-56`
  - Critério de pronto: RF-08
  - Confiança: 🟢

- [ ] T-03, `meshtastic_wifi_ota`
  - Origem no legado: `mesh_gateway/firmware.py:59-108`
  - Critério de pronto: RF-04 a RF-06
  - Confiança: 🟢

- [ ] T-04, `meshtastic_dfu`
  - Origem no legado: `mesh_gateway/firmware.py:111-122`
  - Critério de pronto: RF-07
  - Confiança: 🟢

- [ ] T-05, `cli` com validações e mensagem MeshCore
  - Origem no legado: `mesh_gateway/firmware.py:125-148`
  - Critério de pronto: RF-01 a RF-03
  - Confiança: 🟢

## Tarefas de Teste

- [ ] TT-01, Erros da CLI (adaptador inexistente, MeshCore, MQTT, sem arquivo, serial)
- [ ] TT-02, Parse de versão
- [ ] TT-03 (novo), OTA real em ESP32 e DFU real em nRF52 (Q-08)

## Ordem Sugerida
T-01 → T-02 → T-05 → T-03/T-04

## Lacunas Pendentes (🔴)
- Q-08 placas e versões de firmware-alvo
