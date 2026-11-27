# Fluxograma — módulo `cli` (ciclo de vida)

```mermaid
flowchart TD
  A([main]) --> B{subcomando?}
  B -- update --> U[update.cli]
  B -- firmware --> F[firmware.cli]
  B -- não --> C[lê config.yaml]
  C --> D[build: adaptadores + roteador]
  D -- ValueError --> X1([sai com mensagem])
  D --> E{--check?}
  E -- sim --> E1[preload das bibliotecas] --> E2([OK, código 0])
  E -- não --> R[run: inicia auto_update_loop]
  R --> L[build]
  L --> S[start de cada adaptador, em sequência]
  S -- erro de config --> X2([sai: configuração inválida])
  S -- outro erro --> Z[log falha ao conectar]
  S --> W[router.start; espera failed ou restart]
  W --> Z
  Z --> T[router.stop e stop dos iniciados]
  T --> Q{restart?}
  Q -- sim --> X3([código 3])
  Q -- não --> P{reconnect_seconds > 0?}
  P -- não --> X4([código 1])
  P -- sim --> V[espera reconnect_seconds ou restart]
  V -- restart --> X3
  V -- tempo esgotado --> L
```
