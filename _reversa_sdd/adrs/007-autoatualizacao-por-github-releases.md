# ADR-007 — Autoatualização a partir de GitHub Releases com código de saída 3

> ADR retroativo gerado pelo Detetive (Reversa) em 2026-11-27 · Confiança: 🟢

- **Status:** Aceito
- **Origem:** commit 0d1c20f (2026-11-26)

## Contexto
O usuário pediu OTA do gateway.

## Decisão
Consultar `releases/latest`; no exe, baixar o zip, conferir SHA-256 com `SHA256SUMS` e trocar o executável renomeando o atual; no pip, instalar o zip da tag. No modo automático, sair com código 3 para o supervisor (iniciar.bat, NSSM, systemd) reiniciar.

## Consequências
Sem infraestrutura própria. Segurança limitada à confiança no repositório (R-02, R-03). Não funciona sob systemd com `DynamicUser` nem em pastas sem permissão de escrita; Docker é excluído de propósito.
