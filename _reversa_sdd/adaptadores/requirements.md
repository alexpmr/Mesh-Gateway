# Adaptadores (Meshtastic, MeshCore e MQTT)

> Unit `adaptadores` · módulo legado `adapters` (`mesh_gateway/adapters/`) · Redator (Reversa), 2026-11-27

## Visão Geral
Conectam o núcleo às redes: um rádio Meshtastic, um rádio MeshCore Companion ou um broker MQTT que liga gateways entre si. Cada adaptador traduz o formato da rede em `Message`, filtra o que não deve ser repassado e envia o que o núcleo mandar.

## Responsabilidades
- Contrato comum `Adapter` e fábrica por `type` com import tardio.
- Abrir e fechar a conexão; sinalizar queda (`failed`).
- Converter recepções em `(canal, Message)` e aplicar filtros de entrada.
- Formatar e transmitir mensagens de saída.

## Regras de Negócio
- RN-01: só texto de canal/broadcast 🟢
- RN-02: Meshtastic ignora pacotes do próprio nó 🟢
- RN-03: texto recebido por rádio com prefixo de ponte é descartado 🟢
- RN-05: autor Meshtastic = `longName` → `shortName` → `fromId` (ou `!%08x` de `from`) 🟢
- RN-06: autor MeshCore = parte antes do primeiro `": "`; sem separador → `?` 🟢 (frágil, A3)
- RN-07: `max_bytes` padrão 200 (Meshtastic) e 130 (MeshCore) 🟢 · limite real do MeshCore 🔴 Q-01
- RN-12: MQTT descarta o próprio eco (`gw == gateway_id`) 🟢
- RN-17: queda do broker não derruba o gateway; reconexão a cada 5 s; até 200 mensagens guardadas 🟢
- Payload MQTT malformado é ignorado em silêncio (log DEBUG) 🟢
- `origin` recebida pelo MQTT não é validada 🟢 (risco A2, R-01)

## Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | Contrato `Adapter(name, cfg)` com `on_message`, `failed`, `start`, `send`, `stop`, `preload`, `_emit` | Must | Subclasses só implementam `start`/`send` (e opcionais) |
| RF-02 | `create_adapter(name, cfg, gateway_id)` escolhe por `type` e só importa a biblioteca daquele tipo; tipo desconhecido → `ValueError` | Must | Config só com MQTT funciona sem `meshtastic` instalado |
| RF-03 | Meshtastic: conectar por `serial` (porta opcional) ou `tcp` (`host`, `tcp_port` 4403); `connection` inválida → `ValueError` | Must | — |
| RF-04 | Meshtastic: receber `meshtastic.receive.text` da thread da biblioteca e entregar ao laço asyncio | Must | `_emit` executa no laço |
| RF-05 | Meshtastic: `parse_packet` descarta sem texto, não-broadcast, do próprio nó e com prefixo | Must | Casos de `test_meshtastic_parse` |
| RF-06 | Meshtastic: `meshtastic.connection.lost` da própria interface sinaliza `failed` | Must | — |
| RF-07 | Meshtastic: enviar `sendText(format(max_bytes), channelIndex=int(canal))` fora do laço | Must | — |
| RF-08 | MeshCore: conectar por `serial` (`port`, `baudrate` 115200), `tcp` (`host`, `tcp_port` 5000) ou `ble` (`address`, `pin`); retorno `None` → `ConnectionError` | Must | — |
| RF-09 | MeshCore: assinar `CHANNEL_MSG_RECV` e `DISCONNECTED`; iniciar busca automática de mensagens | Must | — |
| RF-10 | MeshCore: `parse_channel_event` conforme RN-06 e prefixo | Must | Casos de `test_meshcore_parse` |
| RF-11 | MeshCore: `send_chan_msg(int(canal), format(max_bytes))`; resposta `ERROR` → exceção | Must | — |
| RF-12 | MQTT: conectar com `host`, `port` (1883 / 8883 com `tls`), `username`, `password`, `tls`; assinar `<topic>/#` | Must | Teste e2e com broker local |
| RF-13 | MQTT: publicar JSON `{gw, origin, sender, text}` em `<topic>/<canal>` via fila interna de 200 | Must | Gateway B recebe; A não recebe o eco |
| RF-14 | MQTT: na recepção, canal = sufixo do tópico; ignorar eco e payload inválido | Must | — |
| RF-15 | MQTT: reconectar a cada 5 s em `MqttError` | Must | Log WARNING e nova tentativa |
| RF-16 | MQTT: falha que não seja `MqttError` deve sinalizar `failed` | Should | **Não implementado** (A6) 🟢 |

## Requisitos Não Funcionais

| Tipo | Requisito inferido | Evidência no código | Confiança |
|------|--------------------|---------------------|-----------|
| Concorrência | Chamadas bloqueantes da lib meshtastic em `to_thread` | `meshtastic.py:41,74,77` | 🟢 |
| Disponibilidade | MQTT tolera quedas do broker | `mqtt.py:36-50` | 🟢 |
| Segurança | TLS opcional; credenciais do broker em texto no YAML | `mqtt.py:40-43` | 🟢 |
| Segurança | Mensagens MQTT sem autenticação/assinatura | `mqtt.py:52-63` | 🟢 · ver R-01 |
| Portabilidade | Funciona em Windows (COMx) e Linux (`/dev/tty*`) | README, `config.example.yaml` | 🟡 (não testado em hardware) |

## Critérios de Aceitação

```gherkin
Dado um pacote Meshtastic broadcast "oi" do nó !0000abcd (longName Alice) no canal 2
Quando o adaptador o recebe
Então emite (canal "2", Message("MT", "Alice", "oi"))

Dado um pacote Meshtastic para um nó específico (DM)
Quando o adaptador o recebe
Então nada é emitido

Dado o evento MeshCore "Gateway: [MT:Alice] oi"
Quando o adaptador o recebe
Então nada é emitido (já repassado)

Dado dois gateways gwA e gwB no mesmo broker e topic
Quando gwA publica uma mensagem no canal "publico"
Então gwB a emite no canal "publico" e gwA não a recebe de volta

Dado o broker fora do ar
Quando o núcleo envia uma mensagem ao MQTT
Então ela espera na fila interna e é publicada após a reconexão
```

## Prioridade (MoSCoW)

| Requisito | MoSCoW | Justificativa |
|-----------|--------|---------------|
| RF-01 a RF-11 | Must | Sem eles não há ponte local |
| RF-12 a RF-15 | Must | Ponte pela internet |
| RF-16 | Should | Corrige falha silenciosa (DT-02) |

## Rastreabilidade de Código

| Arquivo | Função / Classe | Cobertura |
|---------|-----------------|-----------|
| `mesh_gateway/adapters/base.py` | `Adapter`, `OnMessage` | 🟢 |
| `mesh_gateway/adapters/__init__.py` | `create_adapter` | 🟢 |
| `mesh_gateway/adapters/meshtastic.py` | `BROADCAST`, `parse_packet`, `MeshtasticAdapter` | 🟢 |
| `mesh_gateway/adapters/meshcore.py` | `parse_channel_event`, `MeshCoreAdapter` | 🟢 |
| `mesh_gateway/adapters/mqtt.py` | `MqttAdapter` | 🟢 |
