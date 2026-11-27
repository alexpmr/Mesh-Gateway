# ERD — modelo de dados lógico

> Gerado pelo Arquiteto (Reversa) em 2026-11-27. **Não há banco de dados** 🟢. O diagrama mostra o modelo lógico da configuração e das estruturas em memória; as "chaves" são identificadores lógicos.

```mermaid
erDiagram
  GATEWAY ||--|{ ADAPTER : "configura (adapters)"
  GATEWAY ||--|{ ROUTE : "configura (routes)"
  GATEWAY ||--o| UPDATE_POLICY : "update"
  ROUTE }|--|{ POINT : "liga"
  ADAPTER ||--o{ POINT : "expõe canais"
  ADAPTER ||--|| OUTBOX : "tem uma"
  OUTBOX ||--o{ MESSAGE : "enfileira (≤ queue_size)"
  ROUTER ||--o{ MESSAGE : "cache dedup (dedup_seconds)"
  UPDATE_POLICY ||--o{ RELEASE : "consulta"

  GATEWAY {
    string gateway_id PK "padrão: hostname"
    float dedup_seconds "60"
    float reconnect_seconds "15"
  }
  ADAPTER {
    string name PK "chave em adapters"
    string type "meshtastic|meshcore|mqtt"
    string connection "serial|tcp|ble"
    int max_bytes
    float max_per_minute
    int burst
    int queue_size
  }
  POINT {
    string adapter FK
    string channel "índice ou nome MQTT"
  }
  ROUTE {
    int index PK "posição na lista"
    string kind "grupo|mão única"
  }
  OUTBOX {
    string adapter FK
    float rate
    float tokens
    int dropped
  }
  MESSAGE {
    string origin "MT|MC"
    string sender
    string text
  }
  UPDATE_POLICY {
    bool notify "true"
    bool auto "false"
    float check_hours "24"
    string repo
  }
  RELEASE {
    string tag PK
    string zip_url
    string sha256sums_url
  }
```

| Relação | Cardinalidade | Regra |
|---|---|---|
| Gateway → Adapter | 1 : N (N ≥ 1) | `build()` exige ao menos um 🟢 |
| Gateway → Route | 1 : N (N ≥ 1) | `parse_routes` exige ao menos uma 🟢 |
| Route ↔ Point | N : M | um ponto pode estar em várias rotas; destinos são mesclados 🟢 |
| Adapter → Outbox | 1 : 1 | criada para todo adaptador, mesmo sem rota de saída 🟢 |
| Message (identidade) | (origin, sender, text) | chave do cache de deduplicação 🟢 |
