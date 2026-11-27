# Núcleo, Design Técnico

## Interface

| Símbolo | Assinatura | Retorno | Observação |
|---------|-----------|---------|------------|
| `BRIDGE_PREFIX` | regex `^\[[A-Z]{2,4}:[^\]]*\] ` | — | `message.py:9` |
| `Message` | `@dataclass(frozen=True) (origin: str, sender: str, text: str)` | — | hashable |
| `Message.format` | `(max_bytes: int)` | `str` | `message.py:18-24` |
| `is_bridged` | `(text: str)` | `bool` | `re.match` |
| `Point` | `tuple[str, str]` | — | `(adaptador, canal)` |
| `DEFAULT_LIMITS` | `dict[type, {max_per_minute, burst, queue_size}]` | — | `router.py:17-21` |
| `parse_routes` | `(routes: list, adapters: dict[str, Adapter])` | `dict[Point, list[Point]]` | `ValueError` em erro |
| `Outbox` | `(adapter, max_per_minute=0, burst=0, queue_size=20)` | — | `put(channel, msg) -> bool`, `async run()` |
| `Router` | `(adapters, routes, dedup_seconds=60)` | — | instala `a.on_message = self.handle` |
| `Router.handle` | `async (source: str, channel: str, msg: Message)` | `None` | entrada de todos os adaptadores |
| `Router.start/stop/drain` | — | — | ciclo de vida das tarefas |

## Fluxo Principal
1. `Router.__init__` monta a tabela (`parse_routes`) e cria uma `Outbox` por adaptador, mesclando `DEFAULT_LIMITS[cfg.type]` com o próprio `cfg` (`router.py:120-135`).
2. Um adaptador chama `handle(nome, canal, msg)`.
3. `targets = table.get((source, channel))`; vazio → retorna (`:161-163`).
4. `_is_duplicate`: remove do início do `OrderedDict` entradas com instante `< agora - dedup_seconds`; se `msg` estiver presente → duplicada; senão grava `agora` (`:150-158`).
5. Log INFO `"src:ch -> dst1, dst2 | autor: texto"` (`:164`).
6. Para cada destino, `outboxes[nome].put(canal, msg)` (`:166-167`).
7. `Outbox.run`: retira da fila, `_take_token`, `adapter.send`, `task_done` (`:107-116`).

### Algoritmo do balde de fichas (`router.py:95-105`)
```
se rate == 0: retorna
repete:
  tokens = min(capacity, tokens + (agora - último) * rate); último = agora
  se tokens >= 1: tokens -= 1; retorna
  dorme (1 - tokens) / rate
```

### Algoritmo de `parse_routes` (`router.py:37-66`)
```
para cada rota (numerada a partir de 1):
  lista  → pontos = parse(cada item); para cada p: link(p, pontos)
  mapa com chaves exatamente {from, to} → link(cada from, todos os to)
  outro  → ValueError
link(src, dsts): acrescenta d ∉ {src} ∪ já presentes, mantendo ordem
```

## Fluxos Alternativos
- **Fila cheia:** `put` retorna `False`, `dropped += 1`, WARNING com total.
- **Falha no `send`:** `log.exception`, mensagem perdida, fila segue.
- **`burst = 0`:** capacidade vira 1 (uma mensagem imediata).
- **`queue_size <= 0`:** vira 1.
- **`max_bytes < 3`:** `out[:max_bytes-3]` usa índice negativo e devolve quase todo o texto (achado A4) 🟢 — reimplementação deve exigir `max_bytes >= 4` ou tratar.

## Dependências
- `adapters.base.Adapter` (atributos `name`, `cfg`, `on_message`, método `send`).
- Biblioteca padrão: `asyncio`, `time.monotonic`, `collections.OrderedDict`, `re`, `dataclasses`, `logging`.

## Decisões de Design Identificadas

| Decisão | Evidência no código | Confiança |
|---------|---------------------|-----------|
| Identidade da mensagem = conteúdo completo, sem id nem canal | `router.py:124,155` | 🟢 |
| Deduplicação só após confirmar que há rota (não "gasta" o cache) | `router.py:162` | 🟢 |
| Política de descarte "drop-newest" | `router.py:88-93` | 🟢 |
| Uma outbox por adaptador (não por destino/canal): canais do mesmo rádio compartilham o limite | `router.py:126-133` | 🟢 |
| Sem retentativa nem prioridade | `router.py:107-116` | 🟢 |

## Estado Interno

| Campo | Onde | Evolução |
|---|---|---|
| `table` | `Router` | Fixo após construção |
| `_seen: OrderedDict[Message, float]` | `Router` | Cresce por mensagem nova; podado por idade a cada `handle` com rota |
| `outboxes[nome].tokens` | `Outbox` | Repõe com o tempo; consome por envio |
| `outboxes[nome].queue` | `Outbox` | FIFO limitada |
| `outboxes[nome].dropped` | `Outbox` | Só cresce |

Nada é persistido. 🟢

## Observabilidade
- INFO por mensagem roteada (`router.py:164`).
- WARNING por descarte em fila cheia, com contador acumulado (`:92`).
- ERROR com traceback por falha de envio (`:114`).
- Não há métricas expostas nem contador de duplicadas. 🟢

## Riscos e Lacunas
- 🔴 Q-02: deduplicação entre canais diferentes é intencional?
- 🔴 Q-05/Q-06: perda em falha de envio e descarte de repetições legítimas.
- 🟡 Prefixo frágil a nomes com `]` e a `origin` não maiúscula (achados A1, A2).
- 🟡 Cache de deduplicação sem limite de tamanho: sob fluxo muito alto cresce até `dedup_seconds × taxa de entrada`.
