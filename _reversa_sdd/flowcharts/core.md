# Fluxograma — módulo `core` (roteamento de uma mensagem)

```mermaid
flowchart TD
  A([Adapter._emit canal, msg]) --> B{há rota para adaptador:canal?}
  B -- não --> X1([ignora])
  B -- sim --> C{mesma Message nos últimos dedup_seconds?}
  C -- sim --> X2([ignora])
  C -- não --> D[registra no cache e loga]
  D --> E[para cada destino: Outbox.put]
  E --> F{fila cheia?}
  F -- sim --> X3([descarta e conta dropped])
  F -- não --> G[fila]
  G --> H[Outbox.run: pega da fila]
  H --> I{limite ativo?}
  I -- não --> K
  I -- sim --> J{ficha disponível?}
  J -- não --> J1[dorme até repor] --> J
  J -- sim --> K[Adapter.send]
  K -- exceção --> X4([loga; mensagem perdida])
  K --> X5([enviada])
```
