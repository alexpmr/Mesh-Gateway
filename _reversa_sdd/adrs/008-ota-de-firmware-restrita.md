# ADR-008 — OTA de firmware só para Meshtastic

> ADR retroativo gerado pelo Detetive (Reversa) em 2026-11-27 · Confiança: 🟢

- **Status:** Aceito
- **Origem:** commit 0d1c20f

## Contexto
O usuário pediu OTA do firmware dos rádios. A biblioteca `meshtastic` oferece OTA por Wi-Fi (ESP32, ≥ 2.7.18) e modo DFU (nRF52); o protocolo Companion do MeshCore não tem comando de atualização.

## Decisão
Subcomando `firmware` com OTA Wi-Fi e DFU para Meshtastic; MeshCore apenas orientado para o flasher web. O arquivo de firmware é fornecido pelo operador.

## Consequências
Evita gravação por USB (offsets e variações de placa arriscados). Parte dos rádios fica sem OTA pelo gateway. Nada impede rodar com o gateway ativo (o erro de conexão é que avisa).
