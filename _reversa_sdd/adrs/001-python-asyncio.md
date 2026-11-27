# ADR-001 — Python com asyncio como base

> ADR retroativo gerado pelo Detetive (Reversa) em 2026-11-27 · Confiança: 🟢

- **Status:** Aceito
- **Origem:** commit ef6b2e9 (2026-11-12)

## Contexto
O projeto começou do zero e o usuário escolheu Python. As bibliotecas oficiais das duas redes (`meshtastic`, `meshcore`) e um cliente MQTT assíncrono (`aiomqtt`) existem em Python.

## Decisão
Um único processo com laço `asyncio`; a biblioteca `meshtastic`, que é síncrona e usa threads, é integrada com `asyncio.to_thread` e `run_coroutine_threadsafe`.

## Consequências
Reaproveita bibliotecas oficiais e funciona em Linux, Windows e Raspberry Pi. Exige cuidado na fronteira thread ↔ laço e o `SelectorEventLoop` no Windows (paho-mqtt). Distribuição sem Python requer empacotamento (ADR-006).
