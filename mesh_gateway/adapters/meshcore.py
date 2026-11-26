from __future__ import annotations

import logging

from ..message import Message, is_bridged
from .base import Adapter

log = logging.getLogger(__name__)


def parse_channel_event(payload: dict) -> tuple[int, Message] | None:
    """Converte uma mensagem de canal MeshCore em (canal, Message).

    No MeshCore o texto de canal chega como "Nome: mensagem".
    """
    sender, sep, text = payload.get("text", "").partition(": ")
    if not sep:
        sender, text = "?", sender
    if not text or is_bridged(text):
        return None
    return payload.get("channel_idx", 0), Message("MC", sender, text)


class MeshCoreAdapter(Adapter):
    def preload(self) -> None:
        import meshcore  # noqa: F401

    async def start(self) -> None:
        from meshcore import EventType, MeshCore

        conn = self.cfg.get("connection", "serial")
        if conn == "serial":
            self._mc = await MeshCore.create_serial(self.cfg["port"], self.cfg.get("baudrate", 115200))
        elif conn == "tcp":
            self._mc = await MeshCore.create_tcp(self.cfg["host"], self.cfg.get("tcp_port", 5000))
        elif conn == "ble":
            self._mc = await MeshCore.create_ble(self.cfg.get("address"), pin=self.cfg.get("pin"))
        else:
            raise ValueError(f"{self.name}: connection inválida: {conn!r} (use serial, tcp ou ble)")
        if self._mc is None:
            raise ConnectionError(f"{self.name}: não foi possível conectar ao rádio MeshCore")

        self._mc.subscribe(EventType.CHANNEL_MSG_RECV, self._on_channel_msg)
        self._mc.subscribe(EventType.DISCONNECTED, self._on_disconnected)
        await self._mc.start_auto_message_fetching()
        name = (self._mc.self_info or {}).get("name", "?")
        log.info("%s: conectado ao nó MeshCore %s", self.name, name)

    async def _on_channel_msg(self, event) -> None:
        parsed = parse_channel_event(event.payload)
        if parsed:
            await self._emit(*parsed)

    async def _on_disconnected(self, event) -> None:
        log.error("%s: conexão com o rádio perdida", self.name)
        self.failed.set()

    async def send(self, channel: str, msg: Message) -> None:
        from meshcore import EventType

        text = msg.format(self.cfg.get("max_bytes", 130))
        result = await self._mc.commands.send_chan_msg(int(channel), text)
        if result.type == EventType.ERROR:
            raise RuntimeError(f"rádio recusou a mensagem: {result.payload}")

    async def stop(self) -> None:
        await self._mc.disconnect()
