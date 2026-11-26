from __future__ import annotations

import asyncio
import json
import logging

from ..message import Message
from .base import Adapter

log = logging.getLogger(__name__)


class MqttAdapter(Adapter):
    """Enlace por internet entre gateways.

    Cada mensagem é publicada como JSON em "<topic>/<canal>". Todos os gateways
    que usam o mesmo broker e o mesmo topic trocam mensagens entre si.
    """

    def __init__(self, name: str, cfg: dict, gateway_id: str = ""):
        super().__init__(name, cfg)
        self.gateway_id = gateway_id
        self._topic = cfg.get("topic", "meshgateway").rstrip("/")
        self._outbox: asyncio.Queue[tuple[str, str]] = asyncio.Queue(maxsize=200)

    def preload(self) -> None:
        import aiomqtt  # noqa: F401

    async def start(self) -> None:
        self._task = asyncio.create_task(self._run())

    async def _run(self) -> None:
        import aiomqtt

        cfg = self.cfg
        while True:  # reconecta sozinho se o broker cair
            try:
                async with aiomqtt.Client(
                    cfg["host"],
                    cfg.get("port", 8883 if cfg.get("tls") else 1883),
                    username=cfg.get("username"),
                    password=cfg.get("password"),
                    tls_params=aiomqtt.TLSParameters() if cfg.get("tls") else None,
                ) as client:
                    await client.subscribe(f"{self._topic}/#")
                    log.info("%s: conectado ao broker %s", self.name, cfg["host"])
                    await asyncio.gather(self._reader(client), self._writer(client))
            except aiomqtt.MqttError as e:
                log.warning("%s: MQTT caiu (%s); tentando de novo em 5 s", self.name, e)
                await asyncio.sleep(5)

    async def _reader(self, client) -> None:
        async for m in client.messages:
            channel = m.topic.value[len(self._topic) + 1 :]
            try:
                d = json.loads(m.payload)
                if d["gw"] == self.gateway_id:
                    continue  # eco da nossa própria publicação
                msg = Message(str(d["origin"]), str(d["sender"]), str(d["text"]))
            except (ValueError, KeyError, TypeError):
                log.debug("%s: payload ignorado em %s", self.name, m.topic.value)
                continue
            await self._emit(channel, msg)

    async def _writer(self, client) -> None:
        while True:
            topic, payload = await self._outbox.get()
            await client.publish(topic, payload)

    async def send(self, channel: str, msg: Message) -> None:
        payload = json.dumps(
            {"gw": self.gateway_id, "origin": msg.origin, "sender": msg.sender, "text": msg.text},
            ensure_ascii=False,
        )
        # Sem conexão as mensagens esperam na fila; cheia, a nova é descartada.
        self._outbox.put_nowait((f"{self._topic}/{channel}", payload))

    async def stop(self) -> None:
        self._task.cancel()
