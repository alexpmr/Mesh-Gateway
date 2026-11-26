from __future__ import annotations

import asyncio
from abc import ABC, abstractmethod
from typing import Awaitable, Callable

from ..message import Message

# on_message(nome_do_adaptador, canal, mensagem)
OnMessage = Callable[[str, str, Message], Awaitable[None]]


class Adapter(ABC):
    """Uma conexão com uma rede: um rádio Meshtastic, um rádio MeshCore ou MQTT."""

    def __init__(self, name: str, cfg: dict):
        self.name = name
        self.cfg = cfg
        self.on_message: OnMessage | None = None
        # Sinalizado quando a conexão cai sem recuperação; o processo então
        # encerra para ser reiniciado pelo supervisor (systemd, docker...).
        self.failed = asyncio.Event()

    @abstractmethod
    async def start(self) -> None: ...

    @abstractmethod
    async def send(self, channel: str, msg: Message) -> None: ...

    async def stop(self) -> None:
        pass

    def preload(self) -> None:
        """Importa as bibliotecas do adaptador (usado por --check)."""

    async def _emit(self, channel, msg: Message) -> None:
        if self.on_message:
            await self.on_message(self.name, str(channel), msg)
