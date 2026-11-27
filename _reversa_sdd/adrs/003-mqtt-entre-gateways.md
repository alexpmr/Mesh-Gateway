# ADR-003 — MQTT com JSON como enlace entre gateways

> ADR retroativo gerado pelo Detetive (Reversa) em 2026-11-27 · Confiança: 🟢

- **Status:** Aceito
- **Origem:** commit ef6b2e9

## Contexto
O usuário pediu ligação por rádio e por internet; gateways podem ter só um dos rádios.

## Decisão
Cada gateway publica em `<topic>/<canal>` um JSON `{gw, origin, sender, text}` e assina `<topic>/#`, ignorando o próprio `gw`.

## Consequências
Malha de gateways sem servidor próprio, usando qualquer broker. Sem autenticação de mensagem (risco R-01) e sem ordenação ou garantia de entrega (QoS 0, confirmado no aiomqtt pelo Revisor).
