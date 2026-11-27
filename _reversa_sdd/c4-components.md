# C4 — Nível 3: Componentes do processo `mesh-gateway`

> Gerado pelo Arquiteto (Reversa) em 2026-11-27.

```mermaid
flowchart LR
  subgraph cli["cli (__main__.py)"]
    main["main / argparse"]
    loop["run / _run_loop<br/>ciclo de vida e reconexão"]
    build["build<br/>config → objetos"]
  end
  subgraph core["core"]
    router["Router<br/>tabela de rotas + dedup"]
    outbox["Outbox ×N<br/>balde de fichas + fila"]
    msg["Message<br/>formato e prefixo"]
  end
  subgraph adapters["adapters"]
    factory["create_adapter"]
    amt["MeshtasticAdapter"]
    amc["MeshCoreAdapter"]
    amq["MqttAdapter<br/>fila interna 200"]
  end
  upd["update<br/>auto_update_loop · apply_exe/pip"]
  fw["firmware<br/>OTA Wi-Fi · DFU"]
  main --> build --> factory
  build --> router
  main --> loop
  loop --> upd
  main -- "subcomando firmware" --> fw
  main -- "subcomando update" --> upd
  factory --> amt & amc & amq
  amt & amc & amq -- "on_message (_emit)" --> router
  router --> outbox
  outbox -- send --> amt & amc & amq
  amt & amc -. format .-> msg
  upd -- "restart (Event)" --> loop
  amt & amc -- "failed (Event)" --> loop
```

| Componente | Responsabilidade | Interfaces | Conf. |
|---|---|---|---|
| `main` | Despacho de subcomandos, `--check`, logging | CLI | 🟢 |
| `build` | Valida a raiz da config, cria adaptadores e roteador | `ValueError` | 🟢 |
| `_run_loop` | Conectar → operar → reconectar; códigos de saída | `failed`, `restart` | 🟢 |
| `Router` | Rotas, deduplicação, distribuição | `handle(source, channel, msg)` | 🟢 |
| `Outbox` | Limite de envio e fila limitada por adaptador | `put`, `run` | 🟢 |
| `Message` | Modelo imutável, prefixo e corte em bytes | `format`, `is_bridged` | 🟢 |
| `create_adapter` | Fábrica por `type`, import tardio | — | 🟢 |
| `MeshtasticAdapter` | Rádio Meshtastic; ponte thread→asyncio | `start/send/stop`, pubsub | 🟢 |
| `MeshCoreAdapter` | Rádio MeshCore Companion | eventos `CHANNEL_MSG_RECV`, `DISCONNECTED` | 🟢 |
| `MqttAdapter` | Enlace entre gateways, reconexão própria | tópico `<topic>/<canal>` | 🟢 |
| `update` | Verificar, baixar, conferir e aplicar releases | `restart` | 🟢 |
| `firmware` | OTA Meshtastic, orientação MeshCore | CLI | 🟢 |
