# ADR-004 — Limite de envio por balde de fichas e fila limitada

> ADR retroativo gerado pelo Detetive (Reversa) em 2026-11-27 · Confiança: 🟢

- **Status:** Aceito
- **Origem:** commit 1662abd (2026-11-26)

## Contexto
Cada mensagem repassada consome tempo no ar da rede de destino; um canal movimentado ou vários gateways poderiam saturar a outra rede.

## Decisão
Fila de saída por adaptador com balde de fichas (padrão 10/min, rajada 3, fila 20 nos rádios) e descarte da mensagem nova quando a fila enche.

## Consequências
Protege redes públicas e evita crescimento de memória. Sob abuso, mensagens legítimas também são descartadas; não há prioridade.
