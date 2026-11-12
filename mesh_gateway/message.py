from __future__ import annotations

import re
from dataclasses import dataclass

# Prefixo colocado nas mensagens retransmitidas por rádio, ex.: "[MT:Alice] oi".
# Qualquer texto recebido por rádio que já comece assim foi retransmitido por um
# gateway e é descartado, para que dois gateways nunca fiquem em loop.
BRIDGE_PREFIX = re.compile(r"^\[[A-Z]{2,4}:[^\]]*\] ")


@dataclass(frozen=True)
class Message:
    origin: str  # rede de origem: "MT" (Meshtastic) ou "MC" (MeshCore)
    sender: str  # nome de quem enviou, na rede de origem
    text: str

    def format(self, max_bytes: int) -> str:
        """Texto para transmitir por rádio, cortado em max_bytes de UTF-8."""
        out = f"[{self.origin}:{self.sender}] {self.text}".encode()
        if len(out) > max_bytes:
            out = out[: max_bytes - 3]
            return out.decode("utf-8", "ignore") + "…"
        return out.decode()


def is_bridged(text: str) -> bool:
    return bool(BRIDGE_PREFIX.match(text))
