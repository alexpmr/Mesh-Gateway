# Adaptadores, Design Técnico

## Interface

| Símbolo | Assinatura | Retorno | Observação |
|---------|-----------|---------|------------|
| `Adapter.__init__` | `(name: str, cfg: dict)` | — | cria `failed = asyncio.Event()` |
| `Adapter.start` / `send` | `async ()` / `async (channel: str, msg: Message)` | `None` | abstratos |
| `Adapter.stop` / `preload` | `async ()` / `()` | `None` | padrão: nada |
| `Adapter._emit` | `async (channel, msg)` | `None` | `on_message(name, str(channel), msg)` |
| `create_adapter` | `(name, cfg, gateway_id)` | `Adapter` | `gateway_id` só para MQTT |
| `parse_packet` | `(packet: dict, my_num: int|None, nodes: dict)` | `(int, Message) | None` | função pura |
| `parse_channel_event` | `(payload: dict)` | `(int, Message) | None` | função pura |
| `MqttAdapter.__init__` | `(name, cfg, gateway_id="")` | — | `topic` sem barra final |

## Fluxo Principal

**Meshtastic** (`meshtastic.py`)
1. `start`: guarda o laço; abre a interface em thread; assina pubsub `receive.text` e `connection.lost`; loga `getLongName()`.
2. `_on_receive` (thread da lib): ignora outra interface; `parse_packet` com `myInfo.my_node_num` e `interface.nodes`; agenda `_emit` no laço.
3. `send`: `format(max_bytes)` e `sendText(..., channelIndex=int(canal))` em thread.
4. `stop`: `close()` em thread.

**MeshCore** (`meshcore.py`)
1. `start`: `create_serial/tcp/ble`; `None` → `ConnectionError`; assina eventos; `start_auto_message_fetching`; loga `self_info.name`.
2. `_on_channel_msg`: `parse_channel_event(event.payload)` → `_emit`.
3. `send`: `send_chan_msg`; `EventType.ERROR` → `RuntimeError`.
4. `stop`: `disconnect()`.

**MQTT** (`mqtt.py`)
1. `start`: cria a tarefa `_run`.
2. `_run`: laço infinito `async with aiomqtt.Client(...)`, `subscribe("<topic>/#")`, `gather(_reader, _writer)`; `MqttError` → espera 5 s.
3. `_reader`: para cada mensagem, canal = `topic[len(base)+1:]`; `json.loads`; pula eco; monta `Message` com `str()` dos campos; `_emit`.
4. `_writer`: consome a fila interna e publica.
5. `send`: serializa e `put_nowait` na fila interna.
6. `stop`: cancela a tarefa.

## Fluxos Alternativos
- **Tipo de conexão inválido:** `ValueError` → o ciclo de vida trata como erro de configuração e encerra.
- **Campo obrigatório ausente** (`host`, `port`): `KeyError` no `start` → também encerra como configuração inválida; no MQTT, mata a tarefa em silêncio (A6).
- **Fila interna MQTT cheia:** `asyncio.QueueFull` no `send` → logada pela `Outbox` como falha de envio.
- **`start` MeshCore falha após conectar:** conexão não é fechada (A7) 🟡.
- **Tópico fora da base** (não ocorre com a assinatura `base/#`).

## Dependências
- `meshtastic` (`serial_interface`, `tcp_interface`), `pypubsub`.
- `meshcore` (`MeshCore`, `EventType`).
- `aiomqtt` (sobre `paho-mqtt`).
- `core.Message`, `core.is_bridged`.

## Decisões de Design Identificadas

| Decisão | Evidência no código | Confiança |
|---------|---------------------|-----------|
| Import tardio por tipo de adaptador | `adapters/__init__.py:8-16` | 🟢 |
| Canal sempre `str` no núcleo; convertido com `int()` só no envio por rádio | `base.py:38`, `meshtastic.py:74`, `meshcore.py:62` | 🟢 |
| MQTT sem prefixo no payload (campos separados) | `mqtt.py:71-74` | 🟢 |
| MQTT com fila e reconexão próprias, sem `failed` | `mqtt.py:24,36-50` | 🟢 |
| Filtragem de interface por identidade (`interface is self._iface`) para permitir reconexão com nova instância | `meshtastic.py:60,68` | 🟢 |

## Estado Interno
- Meshtastic: `_loop`, `_iface`.
- MeshCore: `_mc`.
- MQTT: `gateway_id`, `_topic`, `_outbox` (fila 200), `_task`.

## Observabilidade
- INFO na conexão (nome do nó / host do broker).
- ERROR na perda de conexão do rádio.
- WARNING em queda do MQTT.
- DEBUG em payload MQTT ignorado.

## Riscos e Lacunas
- 🔴 Q-01 limite real de bytes do MeshCore após o prefixo do firmware.
- 🔴 Q-07 broker público ou privado (injeção de mensagens).
- 🟡 Validação de `origin` e do formato do payload MQTT (A2).
- 🟡 Comportamento com rádios reais nunca verificado (Q-08).
