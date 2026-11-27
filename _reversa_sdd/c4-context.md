# C4 — Nível 1: Contexto

> Gerado pelo Arquiteto (Reversa) em 2026-11-27. Escala: 🟢 · 🟡 · 🔴

```mermaid
flowchart TB
  op(["👤 Operador do gateway<br/>configura, roda e atualiza"])
  mt(["👥 Usuários Meshtastic<br/>canais de texto LoRa"])
  mc(["👥 Usuários MeshCore<br/>canais de texto LoRa"])
  gw["<b>Mesh Gateway</b><br/>Python · repassa texto entre as redes"]
  rmt["Rádio Meshtastic local<br/>USB serial ou TCP/Wi-Fi"]
  rmc["Rádio MeshCore Companion<br/>USB, TCP ou BLE"]
  broker[("Broker MQTT<br/>externo")]
  other["Outros Mesh Gateways"]
  gh["GitHub Releases<br/>api.github.com"]
  mt -- LoRa --> rmt
  mc -- LoRa --> rmc
  rmt <-- "protobuf (lib meshtastic)" --> gw
  rmc <-- "Companion (lib meshcore)" --> gw
  gw <-- "MQTT JSON · TLS opcional" --> broker
  broker <-- MQTT --> other
  gw -- "HTTPS: versão e downloads" --> gh
  op -- "config.yaml, CLI" --> gw
```

| Elemento | Tipo | Relação | Conf. |
|---|---|---|---|
| Usuários Meshtastic / MeshCore | Pessoas | Enviam e leem mensagens de canal | 🟢 |
| Operador | Pessoa | Edita `config.yaml`, executa, atualiza gateway e firmware | 🟢 |
| Rádios locais | Sistema externo (hardware) | Modem LoRa de cada rede | 🟢 |
| Broker MQTT | Sistema externo | Enlace entre gateways | 🟢 |
| Outros gateways | Mesmo sistema, outras instâncias | Pares no tópico MQTT | 🟢 |
| GitHub Releases | Sistema externo | Fonte das atualizações | 🟢 |
