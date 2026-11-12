from __future__ import annotations

from .base import Adapter


def create_adapter(name: str, cfg: dict, gateway_id: str) -> Adapter:
    kind = cfg.get("type")
    # Importação tardia: só exige a biblioteca do tipo realmente usado.
    if kind == "meshtastic":
        from .meshtastic import MeshtasticAdapter as cls
    elif kind == "meshcore":
        from .meshcore import MeshCoreAdapter as cls
    elif kind == "mqtt":
        from .mqtt import MqttAdapter

        return MqttAdapter(name, cfg, gateway_id)
    else:
        raise ValueError(f"adaptador '{name}': type desconhecido: {kind!r}")
    return cls(name, cfg)
