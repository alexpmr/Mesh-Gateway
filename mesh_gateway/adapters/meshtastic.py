from __future__ import annotations

import asyncio
import logging

from ..message import Message, is_bridged
from .base import Adapter

log = logging.getLogger(__name__)

BROADCAST = 0xFFFFFFFF


def parse_packet(packet: dict, my_num: int | None, nodes: dict) -> tuple[int, Message] | None:
    """Converte um pacote de texto Meshtastic em (canal, Message).

    Retorna None para o que não deve ser retransmitido: mensagens diretas,
    as do próprio nó e as que já vieram de um gateway.
    """
    text = packet.get("decoded", {}).get("text")
    if not text or packet.get("to") != BROADCAST or packet.get("from") == my_num:
        return None
    if is_bridged(text):
        return None
    from_id = packet.get("fromId") or f"!{packet.get('from', 0):08x}"
    user = (nodes.get(from_id) or {}).get("user", {})
    sender = user.get("longName") or user.get("shortName") or from_id
    return packet.get("channel", 0), Message("MT", sender, text)


class MeshtasticAdapter(Adapter):
    def preload(self) -> None:
        import meshtastic.serial_interface  # noqa: F401
        import meshtastic.tcp_interface  # noqa: F401
        import pubsub  # noqa: F401

    async def start(self) -> None:
        from pubsub import pub

        self._loop = asyncio.get_running_loop()
        self._iface = await asyncio.to_thread(self._connect)
        pub.subscribe(self._on_receive, "meshtastic.receive.text")
        pub.subscribe(self._on_lost, "meshtastic.connection.lost")
        log.info("%s: conectado ao nó Meshtastic %s", self.name, self._iface.getLongName())

    def _connect(self):
        conn = self.cfg.get("connection", "serial")
        if conn == "serial":
            from meshtastic.serial_interface import SerialInterface

            return SerialInterface(self.cfg.get("port"))  # None = detecta sozinho
        if conn == "tcp":
            from meshtastic.tcp_interface import TCPInterface

            return TCPInterface(self.cfg["host"], portNumber=self.cfg.get("tcp_port", 4403))
        raise ValueError(f"{self.name}: connection inválida: {conn!r} (use serial ou tcp)")

    # Os dois callbacks abaixo rodam na thread da biblioteca meshtastic.
    def _on_receive(self, packet, interface) -> None:
        if interface is not self._iface:
            return
        my_num = getattr(interface.myInfo, "my_node_num", None)
        parsed = parse_packet(packet, my_num, interface.nodes or {})
        if parsed:
            asyncio.run_coroutine_threadsafe(self._emit(*parsed), self._loop)

    def _on_lost(self, interface) -> None:
        if interface is self._iface:
            log.error("%s: conexão com o rádio perdida", self.name)
            self._loop.call_soon_threadsafe(self.failed.set)

    async def send(self, channel: str, msg: Message) -> None:
        text = msg.format(self.cfg.get("max_bytes", 200))
        await asyncio.to_thread(self._iface.sendText, text, channelIndex=int(channel))

    async def stop(self) -> None:
        await asyncio.to_thread(self._iface.close)
