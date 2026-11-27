# Dicionário de dados — mesh-gateway

> Gerado pelo Arqueólogo (Reversa) em 2026-11-27. Não há banco de dados; os dados são a configuração YAML, as estruturas em memória e o formato de troca MQTT.
> Escala: 🟢 CONFIRMADO · 🟡 INFERIDO · 🔴 LACUNA

## 1. Configuração (`config.yaml`)

### Raiz

| Campo | Tipo | Obrig. | Padrão | Descrição | Fonte |
|---|---|---|---|---|---|
| `gateway_id` | string | não | hostname | Identidade no MQTT; deve ser única por gateway | `__main__.py:25` 🟢 |
| `dedup_seconds` | número | não | 60 | Janela de deduplicação | `__main__.py:27`, `router.py:120` 🟢 |
| `reconnect_seconds` | número | não | 15 | Espera entre tentativas; `0` encerra com código 1 | `__main__.py:35` 🟢 |
| `update` | mapa | não | `{}` | Ver seção `update` | `__main__.py:37` 🟢 |
| `adapters` | mapa nome → adaptador | **sim** | — | Pelo menos um | `__main__.py:23` 🟢 |
| `routes` | lista | **sim** | — | Pelo menos uma rota | `router.py:51` 🟢 |

### `update`

| Campo | Tipo | Padrão | Descrição |
|---|---|---|---|
| `notify` | bool | `true` | Loga aviso de versão nova 🟢 |
| `auto` | bool | `false` | Instala e encerra com código 3 🟢 |
| `check_hours` | número | 24 (mín. 1) | Intervalo de verificação 🟢 |
| `repo` | string | `alexpmr/Mesh-Gateway` | Repositório das releases 🟢 |

### Adaptador — campos comuns

| Campo | Tipo | Obrig. | Descrição |
|---|---|---|---|
| `type` | `meshtastic` \| `meshcore` \| `mqtt` | **sim** | Outro valor → `ValueError` 🟢 |
| `max_per_minute` | número | não | Limite de envio; padrão 10 (rádios) / 0 (MQTT) 🟢 |
| `burst` | inteiro | não | Rajada; padrão 3 / 0 🟢 |
| `queue_size` | inteiro | não | Tamanho da fila; padrão 20 / 200 🟢 |

### `type: meshtastic`

| Campo | Tipo | Obrig. | Padrão |
|---|---|---|---|
| `connection` | `serial` \| `tcp` | não | `serial` 🟢 |
| `port` | string (ex. `/dev/ttyUSB0`, `COM3`) | não | autodetecção 🟢 |
| `host` | string | sim se `tcp` | — 🟢 |
| `tcp_port` | inteiro | não | 4403 🟢 |
| `max_bytes` | inteiro | não | 200 🟢 |

### `type: meshcore`

| Campo | Tipo | Obrig. | Padrão |
|---|---|---|---|
| `connection` | `serial` \| `tcp` \| `ble` | não | `serial` 🟢 |
| `port` | string | sim se `serial` | — 🟢 |
| `baudrate` | inteiro | não | 115200 🟢 |
| `host` | string | sim se `tcp` | — 🟢 |
| `tcp_port` | inteiro | não | 5000 🟢 |
| `address` | MAC BLE | não (`None` = busca por varredura, `meshcore/ble_cx.py`) | — 🟢 [Revisor] |
| `pin` | string | não | — 🟢 |
| `max_bytes` | inteiro | não | 130 🟢 · limite real do firmware: 🔴 LACUNA (Q-01) |

### `type: mqtt`

| Campo | Tipo | Obrig. | Padrão |
|---|---|---|---|
| `host` | string | **sim** (não validado antes de iniciar — achado A6) | — 🟢 |
| `port` | inteiro | não | 1883, ou 8883 com `tls` 🟢 |
| `tls` | bool | não | `false` 🟢 |
| `username`, `password` | string | não | — (texto puro no YAML) 🟢 |
| `topic` | string | não | `meshgateway` (barra final removida) 🟢 |

### Rota

| Forma | Exemplo | Semântica |
|---|---|---|
| Lista de pontos | `[mt:0, mc:0, net:publico]` | Bidirecional entre todos 🟢 |
| Mapa | `{from: mc:1, to: [mt:1]}` | Mão única; `from`/`to` aceitam escalar ou lista 🟢 |
| Ponto | `adaptador:canal` | Canal = índice no rádio (convertido com `int()` no envio) ou nome livre no MQTT 🟢 |

## 2. Estruturas em memória

| Estrutura | Campos | Fonte |
|---|---|---|
| `Message` | `origin: str` ("MT"/"MC"), `sender: str`, `text: str` — imutável, hashable | `message.py:12` 🟢 |
| `Point` | `(adaptador: str, canal: str)` | `router.py:13` 🟢 |
| Tabela de rotas | `dict[Point, list[Point]]` | `router.py:45` 🟢 |
| Cache de dedup | `OrderedDict[Message, float monotonic]` | `router.py:124` 🟢 |
| `Outbox` | `rate`, `capacity`, `tokens`, `queue (canal, Message)`, `dropped` | `router.py:77-84` 🟢 |
| `Release` | `tag`, `version: tuple[int]`, `assets: nome → URL`, `url` | `update.py:48-53` 🟢 |

## 3. Formato de troca MQTT

Tópico: `<topic>/<canal>` · QoS 0 (padrão de `aiomqtt.Client.publish`) 🟢 [Revisor] · sem `retain` 🟢

| Campo JSON | Tipo | Descrição |
|---|---|---|
| `gw` | string | `gateway_id` do publicador; usado para ignorar o próprio eco 🟢 |
| `origin` | string | Rede de origem; não validado na recepção (achado A2) 🟢 |
| `sender` | string | Autor original 🟢 |
| `text` | string | Texto sem prefixo 🟢 |

## 4. Formato no rádio

`[<origin>:<sender>] <text>`, cortado em `max_bytes` bytes UTF-8 com `…`. No MeshCore, o firmware Companion prefixa ainda `"<nome do nó>: "`. 🟢 / 🟡

## 5. Constantes de domínio

| Constante | Valor | Fonte |
|---|---|---|
| `BROADCAST` | `0xFFFFFFFF` | `meshtastic.py:11` 🟢 |
| `BRIDGE_PREFIX` | `^\[[A-Z]{2,4}:[^\]]*\] ` | `message.py:9` 🟢 |
| `DEFAULT_LIMITS` | rádios 10/min, burst 3, fila 20; MQTT sem limite, fila 200 | `router.py:17-21` 🟢 |
| `RESTART_EXIT_CODE` | 3 | `update.py:40` 🟢 |
| `MIN_WIFI_OTA` | 2.7.18 | `firmware.py:24` 🟢 |
| `TIMEOUT` HTTP | 30 s | `update.py:41` 🟢 |
| Reconexão MQTT | 5 s fixos | `mqtt.py:50` 🟢 |
