# ADR-006 — Executável Windows com PyInstaller gerado no GitHub Actions

> ADR retroativo gerado pelo Detetive (Reversa) em 2026-11-27 · Confiança: 🟢

- **Status:** Aceito
- **Origem:** commit 1662abd

## Contexto
O usuário pediu versão Windows; o ambiente de desenvolvimento é Linux.

## Decisão
`build.ps1` gera um `.exe` único com PyInstaller num runner `windows-latest`; o CI testa em Linux e Windows e publica o zip em releases de tags `v*`.

## Consequências
Usuário Windows não precisa de Python. Versões do PyInstaller e das actions não são fixadas (builds não reprodutíveis). O `.exe` só existe depois do push para `main` ou de uma tag.
