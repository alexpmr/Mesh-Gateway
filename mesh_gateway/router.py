from __future__ import annotations

import logging
import time
from collections import OrderedDict

from .adapters.base import Adapter
from .message import Message

log = logging.getLogger(__name__)


def parse_routes(routes: list, adapters: dict[str, Adapter]) -> dict[tuple[str, str], list[tuple[str, str]]]:
    """Transforma a lista de grupos da configuração em um mapa de destinos.

    Cada grupo é uma lista de pontos "adaptador:canal". O que chega em um ponto
    é enviado para todos os outros pontos do mesmo grupo.
    """
    table: dict[tuple[str, str], list[tuple[str, str]]] = {}
    for i, group in enumerate(routes):
        points = []
        for item in group:
            name, sep, channel = str(item).partition(":")
            if not sep or not channel:
                raise ValueError(f"rota {i + 1}: '{item}' deve ser 'adaptador:canal'")
            if name not in adapters:
                raise ValueError(f"rota {i + 1}: adaptador desconhecido '{name}'")
            points.append((name, channel))
        for p in points:
            table.setdefault(p, []).extend(q for q in points if q != p)
    return table


class Router:
    def __init__(self, adapters: dict[str, Adapter], routes: list, dedup_seconds: float = 60):
        self.adapters = adapters
        self.table = parse_routes(routes, adapters)
        self.dedup_seconds = dedup_seconds
        self._seen: OrderedDict[Message, float] = OrderedDict()
        for a in adapters.values():
            a.on_message = self.handle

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
            try:
                await self.adapters[name].send(ch, msg)
            except Exception:
                log.exception("falha ao enviar para %s:%s", name, ch)
