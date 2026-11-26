from __future__ import annotations

import asyncio
import logging
import time
from collections import OrderedDict

from .adapters.base import Adapter
from .message import Message

log = logging.getLogger(__name__)

Point = tuple[str, str]  # (adaptador, canal)

# Limite padrão de envio por tipo de adaptador. Os rádios dividem o tempo de
# transmissão com toda a rede, então o padrão é conservador; o MQTT não tem limite.
DEFAULT_LIMITS = {
    "meshtastic": {"max_per_minute": 10, "burst": 3, "queue_size": 20},
    "meshcore": {"max_per_minute": 10, "burst": 3, "queue_size": 20},
    "mqtt": {"max_per_minute": 0, "burst": 0, "queue_size": 200},
}


def _parse_point(item, adapters: dict[str, Adapter], where: str) -> Point:
    name, sep, channel = str(item).partition(":")
    if not sep or not channel:
        raise ValueError(f"{where}: '{item}' deve ser 'adaptador:canal'")
    if name not in adapters:
        raise ValueError(f"{where}: adaptador desconhecido '{name}'")
    return name, channel


def _as_list(v) -> list:
    return v if isinstance(v, list) else [v]


def parse_routes(routes: list, adapters: dict[str, Adapter]) -> dict[Point, list[Point]]:
    """Transforma as rotas da configuração em um mapa origem -> destinos.

    Cada rota é uma das duas formas:
      - lista  [a:0, b:0, c:x]           grupo nos dois sentidos: o que chega
                                         em um ponto vai para todos os outros;
      - mapa   {from: [a:0], to: [b:0]}  mão única: só de "from" para "to".
    """
    table: dict[Point, list[Point]] = {}

    def link(src: Point, dsts: list[Point]) -> None:
        out = table.setdefault(src, [])
        out.extend(d for d in dsts if d != src and d not in out)

    if not isinstance(routes, list) or not routes:
        raise ValueError("'routes' deve ser uma lista com pelo menos uma rota")
    for i, route in enumerate(routes, 1):
        where = f"rota {i}"
        if isinstance(route, list):
            points = [_parse_point(p, adapters, where) for p in route]
            for p in points:
                link(p, points)
        elif isinstance(route, dict) and set(route) == {"from", "to"}:
            srcs = [_parse_point(p, adapters, where) for p in _as_list(route["from"])]
            dsts = [_parse_point(p, adapters, where) for p in _as_list(route["to"])]
            for s in srcs:
                link(s, dsts)
        else:
            raise ValueError(f"{where}: use uma lista [a:0, b:0] ou {{from: ..., to: ...}}")
    return table


class Outbox:
    """Fila de saída de um adaptador, com limite de mensagens por minuto.

    Usa um balde de fichas: até `burst` mensagens saem de imediato e depois
    no máximo `max_per_minute` por minuto. O excesso espera na fila; com a
    fila cheia, a mensagem nova é descartada (com aviso no log).
    """

    def __init__(self, adapter: Adapter, max_per_minute: float = 0, burst: int = 0, queue_size: int = 20):
        self.adapter = adapter
        self.rate = max_per_minute / 60  # fichas por segundo; 0 = sem limite
        self.capacity = max(1, burst)
        self.tokens = float(self.capacity)
        self.queue: asyncio.Queue[tuple[str, Message]] = asyncio.Queue(maxsize=max(1, queue_size))
        self._last = time.monotonic()
        self.dropped = 0

    def put(self, channel: str, msg: Message) -> bool:
        try:
            self.queue.put_nowait((channel, msg))
            return True
        except asyncio.QueueFull:
            self.dropped += 1
            log.warning("%s: fila cheia, mensagem descartada (%d no total)", self.adapter.name, self.dropped)
            return False

    async def _take_token(self) -> None:
        if not self.rate:
            return
        while True:
            now = time.monotonic()
            self.tokens = min(self.capacity, self.tokens + (now - self._last) * self.rate)
            self._last = now
            if self.tokens >= 1:
                self.tokens -= 1
                return
            await asyncio.sleep((1 - self.tokens) / self.rate)

    async def run(self) -> None:
        while True:
            channel, msg = await self.queue.get()
            try:
                await self._take_token()
                await self.adapter.send(channel, msg)
            except Exception:
                log.exception("falha ao enviar para %s:%s", self.adapter.name, channel)
            finally:
                self.queue.task_done()


class Router:
    def __init__(self, adapters: dict[str, Adapter], routes: list, dedup_seconds: float = 60):
        self.adapters = adapters
        self.table = parse_routes(routes, adapters)
        self.dedup_seconds = dedup_seconds
        self._seen: OrderedDict[Message, float] = OrderedDict()
        self.outboxes: dict[str, Outbox] = {}
        for name, a in adapters.items():
            limits = {**DEFAULT_LIMITS.get(a.cfg.get("type"), {}), **a.cfg}
            self.outboxes[name] = Outbox(
                a,
                float(limits.get("max_per_minute", 0)),
                int(limits.get("burst", 0)),
                int(limits.get("queue_size", 20)),
            )
            a.on_message = self.handle
        self._tasks: list[asyncio.Task] = []

    def start(self) -> None:
        self._tasks = [asyncio.create_task(o.run()) for o in self.outboxes.values()]

    async def stop(self) -> None:
        for t in self._tasks:
            t.cancel()
        await asyncio.gather(*self._tasks, return_exceptions=True)

    async def drain(self) -> None:
        """Espera todas as filas esvaziarem (usado nos testes)."""
        for o in self.outboxes.values():
            await o.queue.join()

    def _is_duplicate(self, msg: Message) -> bool:
        """Mesma mensagem já vista há pouco (ex.: dois gateways ouvindo o mesmo nó)."""
        now = time.monotonic()
        while self._seen and next(iter(self._seen.values())) < now - self.dedup_seconds:
            self._seen.popitem(last=False)
        if msg in self._seen:
            return True
        self._seen[msg] = now
        return False

    async def handle(self, source: str, channel: str, msg: Message) -> None:
        targets = self.table.get((source, channel))
        if not targets or self._is_duplicate(msg):
            return
        log.info("%s:%s -> %s | %s: %s", source, channel,
                 ", ".join(f"{n}:{c}" for n, c in targets), msg.sender, msg.text)
        for name, ch in targets:
            self.outboxes[name].put(ch, msg)
