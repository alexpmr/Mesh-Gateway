from __future__ import annotations

import argparse
import asyncio
import logging
import socket
import sys

import yaml

from .adapters import create_adapter
from .router import Router

log = logging.getLogger("mesh_gateway")


async def run(cfg: dict) -> int:
    gateway_id = cfg.get("gateway_id") or socket.gethostname()
    adapters = {name: create_adapter(name, c, gateway_id) for name, c in cfg["adapters"].items()}
    router = Router(adapters, cfg["routes"], cfg.get("dedup_seconds", 60))
    started = []
    try:
        for a in adapters.values():
            await a.start()
            started.append(a)
        log.info("gateway '%s' ativo com %d rota(s)", gateway_id, len(cfg["routes"]))
        waits = [asyncio.create_task(a.failed.wait()) for a in adapters.values()]
        await asyncio.wait(waits, return_when=asyncio.FIRST_COMPLETED)
        return 1  # algum rádio caiu; o supervisor reinicia o processo
    finally:
        for a in started:
            try:
                await a.stop()
            except Exception:
                log.exception("erro ao encerrar %s", a.name)


def main() -> None:
    p = argparse.ArgumentParser(prog="mesh-gateway", description=__doc__)
    p.add_argument("-c", "--config", default="config.yaml", help="arquivo de configuração YAML")
    p.add_argument("-v", "--verbose", action="store_true", help="log detalhado")
    args = p.parse_args()
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    with open(args.config, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    try:
        sys.exit(asyncio.run(run(cfg)))
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
