# Adaptadores, Tarefas de Implementação

## Pré-requisitos
- [ ] `Message` e `is_bridged` (unit `nucleo`, T-01/T-02)
- [ ] Bibliotecas `meshtastic`, `meshcore`, `aiomqtt` nas versões de `dependencies.md`

## Tarefas

- [ ] T-01, Contrato `Adapter` e fábrica `create_adapter` com import tardio
  - Origem no legado: `mesh_gateway/adapters/base.py:13-38`, `adapters/__init__.py:6-19`
  - Critério de pronto: RF-01, RF-02
  - Confiança: 🟢

- [ ] T-02, `parse_packet` (Meshtastic) como função pura
  - Origem no legado: `mesh_gateway/adapters/meshtastic.py:14-28`
  - Critério de pronto: RF-05
  - Confiança: 🟢

- [ ] T-03, `MeshtasticAdapter` com conexão em thread e ponte pubsub → asyncio
  - Origem no legado: `mesh_gateway/adapters/meshtastic.py:31-77`
  - Critério de pronto: RF-03, RF-04, RF-06, RF-07
  - Confiança: 🟢

- [ ] T-04, `parse_channel_event` (MeshCore)
  - Origem no legado: `mesh_gateway/adapters/meshcore.py:11-21`
  - Critério de pronto: RF-10; avaliar separador mais robusto que o primeiro `": "` (A3)
  - Confiança: 🟢

- [ ] T-05, `MeshCoreAdapter` (serial/tcp/ble, eventos, envio, limpeza em falha de `start`)
  - Origem no legado: `mesh_gateway/adapters/meshcore.py:24-67`
  - Critério de pronto: RF-08, RF-09, RF-11; fechar a conexão se `start` falhar no meio (A7)
  - Confiança: 🟢

- [ ] T-06, `MqttAdapter` (reconexão, fila interna, eco, payload) conforme `contracts.md`
  - Origem no legado: `mesh_gateway/adapters/mqtt.py:13-79`
  - Critério de pronto: RF-12 a RF-15; sinalizar `failed` em exceção inesperada (RF-16, A6)
  - Confiança: 🟢

## Tarefas de Teste

- [ ] TT-01, `parse_packet`: broadcast, DM, próprio nó, prefixo, sem `fromId`
- [ ] TT-02, `parse_channel_event`: com e sem `": "`, prefixo após o nome do nó
- [ ] TT-03, MQTT e2e com broker local (amqtt/mosquitto): entrega entre dois gateways e ausência de eco
- [ ] TT-04, MQTT com broker fora do ar: mensagens guardadas e publicadas depois
- [ ] TT-05 (novo), MQTT sem `host`: `failed` sinalizado (após RF-16)
- [ ] TT-06 (novo), Teste com rádios reais de cada rede (Q-08)

## Ordem Sugerida
1. T-01, T-02, T-04 (puros)
2. T-06 (testável sem hardware)
3. T-03, T-05 (exigem hardware ou dublês das bibliotecas)

## Lacunas Pendentes (🔴)
- Q-01 limite de bytes do MeshCore · Q-07 confiança no broker · Q-08 hardware-alvo
