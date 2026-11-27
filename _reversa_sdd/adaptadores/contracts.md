# Adaptadores, Contratos externos

## 1. Enlace MQTT entre gateways 🟢

| Item | Valor |
|---|---|
| Tópico de publicação | `<topic>/<canal>` (`topic` padrão `meshgateway`, sem barra final) |
| Assinatura | `<topic>/#` |
| QoS / retain | QoS 0, padrão de `aiomqtt.Client.publish` 🟢 [Revisor] / sem retain 🟢 |
| Codificação | JSON UTF-8, `ensure_ascii=False` |

```json
{
  "gw": "gw-casa",
  "origin": "MT",
  "sender": "Alice",
  "text": "bom dia"
}
```

| Campo | Tipo | Obrigatório | Regra |
|---|---|---|---|
| `gw` | string | sim | `gateway_id` do publicador; mensagem com o próprio id é ignorada |
| `origin` | string | sim | Esperado `MT` ou `MC` (não validado) |
| `sender` | string | sim | Autor original |
| `text` | string | sim | Texto sem prefixo de ponte |

Payload que não seja JSON, não seja objeto ou não tenha os quatro campos é ignorado. Qualquer valor é convertido com `str()`. 🟢

**Compatibilidade:** todo gateway da malha precisa falar exatamente este formato; mudá-lo exige versão nova coordenada (ver `traceability/spec-impact-matrix.md`). 🟢

## 2. Formato transmitido por rádio 🟢

```
[<origin>:<sender>] <text>
```
Cortado em `max_bytes` bytes UTF-8, terminando em `…` quando cortado. No MeshCore o firmware Companion acrescenta `"<nome do nó>: "` na frente. 🟡

## 3. Bibliotecas de rádio (contratos consumidos) 🟢

| Biblioteca | Chamadas usadas |
|---|---|
| `meshtastic` | `SerialInterface(devPath)`, `TCPInterface(host, portNumber)`, `.sendText(text, channelIndex=)`, `.close()`, `.getLongName()`, `.myInfo.my_node_num`, `.nodes`; pubsub `meshtastic.receive.text(packet, interface)`, `meshtastic.connection.lost(interface)` |
| `meshcore` | `MeshCore.create_serial(port, baudrate)`, `create_tcp(host, port)`, `create_ble(address, pin=)`, `.subscribe(EventType.CHANNEL_MSG_RECV / DISCONNECTED, cb)`, `.start_auto_message_fetching()`, `.commands.send_chan_msg(idx, text)`, `.self_info`, `.disconnect()`; payload `{channel_idx, text, ...}` |
| `aiomqtt` | `Client(host, port, username=, password=, tls_params=)`, `.subscribe`, `.messages`, `.publish`, `MqttError`, `TLSParameters` |
