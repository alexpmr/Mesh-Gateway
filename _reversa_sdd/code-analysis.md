# Análise de código — mesh-gateway

> Gerado pelo Arqueólogo (Reversa) em 2026-11-27 · nível **completo** · versão analisada 0.3.0 (commit `88bbe01`)
> Escala: 🟢 CONFIRMADO · 🟡 INFERIDO · 🔴 LACUNA

## 1. Visão geral da execução

O processo é um único laço `asyncio` (`__main__.py:run`). A configuração YAML é convertida em **adaptadores** (um por rádio/broker) e num **roteador**. Cada adaptador entrega mensagens recebidas ao roteador via callback `on_message`; o roteador decide os destinos pela tabela de rotas, descarta duplicadas e enfileira em **outboxes** (uma por adaptador) que respeitam um limite de envio. 🟢

```
config.yaml → build() → {Adapter…} + Router
Adapter._emit → Router.handle → (dedup) → Outbox.put → Outbox.run → Adapter.send
```

---

## 2. Módulo `cli` — `mesh_gateway/__main__.py`, `__init__.py`

| Função | Assinatura | Papel |
|---|---|---|
| `build` | `(cfg: dict) -> (dict[str, Adapter], Router)` | Valida `adapters`, resolve `gateway_id` (padrão: hostname), instancia adaptadores e roteador (`:21-28`) 🟢 |
| `run` | `async (cfg) -> int` | Inicia o laço de autoatualização em paralelo e delega a `_run_loop` (`:31-41`) 🟢 |
| `_run_loop` | `async (cfg, reconnect, restart) -> int` | Ciclo conectar → operar → desconectar → esperar → reconectar (`:44-82`) 🟢 |
| `find_config` | `(path) -> str` | `-c` explícito; senão `./config.yaml`; senão ao lado do executável (`:85-94`) 🟢 |
| `asyncio_run` | `(coro)` | No Windows força `SelectorEventLoop` (exigência do paho-mqtt) (`:97-103`) 🟢 |
| `_load` | `(path) -> dict` | `yaml.safe_load`; arquivo vazio vira `{}`; ausente/YAML inválido encerra com mensagem (`:106-114`) 🟢 |
| `main_update`, `main_firmware` | `(argv)` | Subcomandos `update` e `firmware` (`:117-140`) 🟢 |
| `main` | `()` | Despacho de subcomandos, `--check`, `--version`, `-v` (`:143-180`) 🟢 |

### Algoritmo do ciclo de vida (`_run_loop`)

1. Recria adaptadores e roteador a cada tentativa (estado de conexão nunca é reaproveitado). 🟢
2. Inicia adaptadores **sequencialmente**; o primeiro que falhar interrompe o ciclo (`:49-51`). 🟢
3. Aguarda o **primeiro** de: qualquer `adapter.failed` ou `restart` (`:54-57`). 🟢
4. `ValueError`/`KeyError` durante o ciclo são tratados como erro de configuração → encerra o processo (`:61-62`). Demais exceções são logadas e o ciclo é refeito (`:63-64`). 🟢
5. Sempre para o roteador e os adaptadores já iniciados (`:65-71`). 🟢
6. Decide: `restart` → código 3; `reconnect_seconds <= 0` → código 1; senão aguarda `reconnect_seconds` (interrompível por `restart`) e repete (`:72-82`). 🟢

### Códigos de saída

| Código | Situação |
|---|---|
| 0 | `--check` bem-sucedido, `--version`, `update` sem erro 🟢 |
| 1 | Rádio caiu com `reconnect_seconds: 0`; falha de `update`/`firmware` 🟢 |
| 3 | Autoatualização instalou versão nova (`update.RESTART_EXIT_CODE`) 🟢 |
| mensagem (≠0) | Configuração ausente/inválida via `sys.exit(str)` 🟢 |

---

## 3. Módulo `core` — `message.py`, `router.py`

### `Message` (dataclass imutável, `message.py:12-24`) 🟢

Campos `origin`, `sender`, `text`. Por ser `frozen`, é *hashable* e serve de chave do cache de deduplicação.

`format(max_bytes)`: monta `"[<origin>:<sender>] <text>"` e, se exceder `max_bytes` em UTF-8, corta em `max_bytes-3` bytes (descartando caractere multibyte partido) e acrescenta `…` (3 bytes). 🟢

### Prevenção de loop por prefixo (`message.py:9, 27-28`) 🟢

Regex `^\[[A-Z]{2,4}:[^\]]*\] `. Texto recebido por rádio que case é considerado já retransmitido e **não** é repassado.

### `parse_routes` (`router.py:37-66`) 🟢

Converte a lista `routes` num mapa `(adaptador, canal) → [destinos]`:
- **lista** `[a:0, b:0, c:x]`: grupo bidirecional; cada ponto liga-se a todos os outros.
- **mapa** `{from, to}` (exatamente essas duas chaves; valores escalar ou lista): mão única.
- Destinos repetidos e auto-laço (`src == dst`) são eliminados; rotas sobrepostas são **mescladas**.
- Erros: lista vazia/não lista, ponto sem `:` ou canal vazio, adaptador inexistente, forma desconhecida → `ValueError` com número da rota.

### `Outbox` — balde de fichas (`router.py:69-116`) 🟢

| Parâmetro | Efeito |
|---|---|
| `rate = max_per_minute / 60` | Fichas por segundo; `0` desliga o limite |
| `capacity = max(1, burst)` | Rajada inicial; começa cheio |
| `queue maxsize = max(1, queue_size)` | Fila limitada; cheia → **descarta a nova** e incrementa `dropped` |

`_take_token`: repõe `elapsed × rate` (até `capacity`); se houver ≥ 1 ficha, consome; senão dorme `(1 - tokens) / rate`. Falha de `send` é logada e a fila segue (a mensagem é perdida, sem nova tentativa). 🟢

### `Router` (`router.py:119-167`) 🟢

- Cria uma `Outbox` por adaptador, com limites = `DEFAULT_LIMITS[type]` sobrescritos pelas chaves do próprio adaptador (`:127`).
- `handle(source, channel, msg)`: sem rota → ignora **antes** da deduplicação; duplicada → ignora; senão loga e enfileira em cada destino (`:160-167`).
- `_is_duplicate`: `OrderedDict` em ordem de chegada; remove do início enquanto mais velho que `dedup_seconds`; a chave é a `Message` inteira (origem + autor + texto), **independente de canal e de adaptador de origem** (`:150-158`).

---

## 4. Módulo `adapters` — `adapters/`

### Contrato `Adapter` (`base.py:13-38`) 🟢

| Membro | Descrição |
|---|---|
| `name`, `cfg` | Nome do adaptador na configuração e seu dicionário |
| `on_message` | Callback `(nome, canal:str, Message)` instalado pelo `Router` |
| `failed` | `asyncio.Event` sinalizado quando a conexão cai |
| `start()` / `send()` | Abstratos |
| `stop()`, `preload()` | Opcionais (padrão: nada) |
| `_emit(channel, msg)` | Converte canal para `str` e chama `on_message` |

`create_adapter` (`adapters/__init__.py:6-19`) escolhe a classe por `type` com **import tardio** (só a biblioteca do tipo usado é exigida). 🟢

### `MeshtasticAdapter` (`meshtastic.py`) 🟢

- Conexão: `serial` (porta opcional = autodetecção) ou `tcp` (`host`, `tcp_port` 4403), aberta em thread (`asyncio.to_thread`).
- Recepção via pubsub `meshtastic.receive.text` **em thread da biblioteca**; repassada ao laço com `run_coroutine_threadsafe` (`:59-65`).
- `parse_packet` (`:14-28`) descarta: sem texto; destino ≠ broadcast `0xFFFFFFFF` (DM); vindo do próprio nó; texto com prefixo de ponte. Autor = `longName` → `shortName` → `!xxxxxxxx`.
- Queda: `meshtastic.connection.lost` → `failed.set()`.
- Envio: `sendText(format(max_bytes=200), channelIndex=int(canal))`.

### `MeshCoreAdapter` (`meshcore.py`) 🟢

- Conexão: `serial` (`port` obrigatório, `baudrate` 115200), `tcp` (`host`, `tcp_port` 5000) ou `ble` (`address`, `pin`).
- Assina `CHANNEL_MSG_RECV` e `DISCONNECTED`; liga a busca automática de mensagens.
- `parse_channel_event` (`:11-21`): separa `"Nome: texto"` no **primeiro** `": "`; sem separador → autor `?`; descarta vazio ou com prefixo de ponte.
- Envio: `send_chan_msg(int(canal), format(max_bytes=130))`; resposta `ERROR` vira exceção.
- Só mensagens de **canal**; mensagens de contato (DM) não são assinadas.

### `MqttAdapter` (`mqtt.py`) 🟢

- Tarefa própria `_run` com reconexão a cada 5 s em `MqttError`; porta padrão 1883 ou 8883 com `tls`.
- Assina `<topic>/#`; canal = sufixo do tópico.
- Payload JSON `{gw, origin, sender, text}`; ignora o próprio `gw` (eco) e payload malformado (log em DEBUG).
- `send` não publica direto: põe numa fila interna de 200 (sobrevive a quedas do broker); fila cheia → `QueueFull` → logado pela `Outbox`.
- Não sinaliza `failed` — quedas do broker nunca derrubam o gateway.

---

## 5. Módulo `update` — `update.py` 🟢

| Função | Papel |
|---|---|
| `parse_version` | `v?N(.N)*` → tupla de inteiros; outro formato → `UpdateError` (`:56-60`) |
| `install_kind` | `exe` (PyInstaller, `sys.frozen`), `docker` (`/.dockerenv`) ou `pip` (`:67-72`) |
| `latest_release` | `GET /repos/{repo}/releases/latest`; 404 → "nenhuma release" (`:81-96`) |
| `check` | Release mais nova que `__version__`, ou `None` (`:99-102`) |
| `apply_exe` | Baixa zip + `SHA256SUMS`, compara SHA-256, extrai `mesh-gateway.exe`, renomeia o atual para `.old` e troca, desfazendo em erro (`:113-142`) |
| `apply_pip` | `pip install --upgrade https://github.com/{repo}/archive/refs/tags/{tag}.zip` (`:145-150`) |
| `apply` | Recusa Docker; escolhe exe/pip (`:153-161`) |
| `cleanup_old_exe` | Apaga `.old` na partida do exe (`:164-170`) |
| `auto_update_loop` | `notify` (padrão sim) / `auto` (padrão não) / `check_hours` (padrão 24, mínimo 1) (`:173-202`) |
| `cli` | Subcomando `update [--check] [--repo]` (`:205-225`) |

---

## 6. Módulo `firmware` — `firmware.py` 🟢

| Função | Papel |
|---|---|
| `_version` | Primeiros 3 componentes numéricos de `"2.7.18.abc"` (`:35-40`) |
| `_connect_meshtastic` | Abre serial/TCP; erro vira `FirmwareError` sugerindo parar o gateway (`:43-56`) |
| `meshtastic_wifi_ota` | Exige `connection: tcp`; valida firmware ≥ 2.7.18 se conhecido; `startOTA(OTA_WIFI, hash)`; espera 5 s; envia com até 5 tentativas, progresso a cada 10% (`:59-108`) |
| `meshtastic_dfu` | `enterDFUMode()` e instrui copiar o `.uf2` (`:111-122`) |
| `cli` | Valida adaptador e tipo; MeshCore → mensagem fixa com o flasher web (`:125-148`) |

---

## 7. Módulo `packaging`

| Artefato | Comportamento |
|---|---|
| `packaging/windows/build.ps1` | PyInstaller `--onefile` com `--collect-all` de meshtastic/meshcore/bleak e `--collect-submodules winrt`; roda `--check` no exe como teste de fumaça; gera zip e `SHA256SUMS` 🟢 |
| `packaging/windows/iniciar.bat` | Executa o exe; reinicia se o código de saída for exatamente 3 🟢 |
| `deploy/mesh-gateway.service` | `DynamicUser=yes`, grupo `dialout`, `Restart=on-failure` (cobre o código 3) 🟢 |
| `Dockerfile` / `docker-compose.yml` | Usuário não-root no grupo `dialout`; config montada só-leitura 🟢 |
| `.github/workflows/ci.yml` | Testes em 4 combinações; exe em Windows; release em tag `v*` 🟢 |

---

## 8. Achados técnicos (verificados por execução)

| # | Achado | Onde | Evidência | Impacto |
|---|---|---|---|---|
| A1 | Autor com `]` no nome gera prefixo que **não** é reconhecido como ponte | `message.py:9` | `"[MT:Ali]ce] oi"` → `is_bridged = False` 🟢 | Possível loop entre gateways que se ouvem pelo rádio (mitigado pela deduplicação de 60 s) |
| A2 | `origin` vindo do MQTT não é validado; minúsculas quebram o prefixo | `mqtt.py:59`, `message.py:9` | `"[mt:Alice] oi"` → `False` 🟢 | Loop/eco se outro gateway publicar origem fora do padrão |
| A3 | Nome MeshCore com `": "` desloca autor e texto | `meshcore.py:16` | `"Bob: x: [MT:Alice] oi"` → autor `Bob`, texto `x: [MT:…]`, prefixo não detectado 🟢 | Raro; mesmo risco de A1 |
| A4 | `max_bytes < 3` produz corte com índice negativo | `message.py:22` | `format(2)` → `"[MT:A] text…"` 🟢 | Só com configuração absurda |
| A5 | `--check` não valida campos obrigatórios por adaptador (`port`, `host`) | `__main__.py:21-28` | MeshCore serial sem `port` passa no build 🟢 | Erro só aparece ao iniciar (vira "configuração inválida") |
| A6 | Falha não-MQTT na tarefa MQTT (ex.: sem `host`) mata a tarefa em silêncio | `mqtt.py:32-50` | `KeyError('host')`, `failed` não sinalizado 🟢 | Gateway segue sem enlace de internet, sem erro visível além do log do asyncio |
| A7 | Se `MeshCoreAdapter.start` falhar após conectar (ex.: em `start_auto_message_fetching`), a conexão não é fechada | `meshcore.py:33-45`, `__main__.py:67` | Adaptador não entra em `started` 🟡 | Porta serial pode ficar presa até a próxima tentativa |
| A8 | Comentário desatualizado: diz que o processo encerra ao perder conexão | `base.py:20-21` | Hoje há reconexão interna 🟢 | Só documentação |
