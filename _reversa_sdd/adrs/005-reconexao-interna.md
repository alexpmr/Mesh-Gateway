# ADR-005 — Reconexão dentro do processo

> ADR retroativo gerado pelo Detetive (Reversa) em 2026-11-27 · Confiança: 🟢

- **Status:** Aceito
- **Origem:** commit 1662abd

## Contexto
Na primeira versão o processo encerrava quando um rádio caía, dependendo de systemd/Docker. No Windows não há supervisor padrão.

## Decisão
O laço principal recria todos os adaptadores após `reconnect_seconds` (15 s); `0` mantém o comportamento antigo (sai com código 1).

## Consequências
Funciona com dois cliques no Windows. A queda de um rádio interrompe também os outros adaptadores durante a reconexão.
