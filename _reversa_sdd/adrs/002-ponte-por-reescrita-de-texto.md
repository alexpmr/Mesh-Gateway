# ADR-002 — Ponte no nível de aplicação com prefixo anti-loop

> ADR retroativo gerado pelo Detetive (Reversa) em 2026-11-27 · Confiança: 🟢

- **Status:** Aceito
- **Origem:** commit ef6b2e9

## Contexto
Meshtastic e MeshCore têm modulação, criptografia e formatos diferentes; não há como encaminhar pacotes LoRa entre elas.

## Decisão
O gateway usa um rádio de cada rede como modem, lê o texto do canal e o reescreve na outra rede com o prefixo `[MT:autor]`/`[MC:autor]`. Texto recebido já com o prefixo é ignorado.

## Consequências
Simples e independente de firmware. Perde-se a identidade criptográfica do autor (o remetente real passa a ser o nó do gateway), confirmações de entrega e DMs. O prefixo consome bytes do limite da mensagem e pode falhar com nomes atípicos (achados A1-A3).
