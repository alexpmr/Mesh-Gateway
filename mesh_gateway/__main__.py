"""Mesh Gateway: ponte entre redes Meshtastic e MeshCore, por rádio e internet."""

from __future__ import annotations

import argparse
import asyncio
import logging
import os
import socket
import sys

import yaml

from . import __version__
from .adapters import create_adapter
from .router import Router

log = logging.getLogger("mesh_gateway")


def build(cfg: dict) -> tuple[dict, Router]:
    """Cria os adaptadores e o roteador. Erros de configuração viram ValueError."""
    if not isinstance(cfg, dict) or not isinstance(cfg.get("adapters"), dict) or not cfg["adapters"]:
        raise ValueError("a configuração precisa de uma seção 'adapters' com pelo menos um adaptador")
    gateway_id = str(cfg.get("gateway_id") or socket.gethostname())
    adapters = {name: create_adapter(name, c or {}, gateway_id) for name, c in cfg["adapters"].items()}
    router = Router(adapters, cfg.get("routes"), cfg.get("dedup_seconds", 60))
    return adapters, router


async def run(cfg: dict) -> int:
    """Roda o gateway. Se um rádio cair ou não conectar, tenta de novo depois
    de `reconnect_seconds` (0 = encerra com código 1)."""
    reconnect = float(cfg.get("reconnect_seconds", 15))
    while True:
        adapters, router = build(cfg)
        started = []
        try:
            for a in adapters.values():
                await a.start()
                started.append(a)
            router.start()
            log.info("gateway ativo com %d adaptador(es) e %d rota(s)", len(adapters), len(cfg["routes"]))
            waits = [asyncio.create_task(a.failed.wait()) for a in adapters.values()]
            try:
                await asyncio.wait(waits, return_when=asyncio.FIRST_COMPLETED)
            finally:
                for w in waits:
                    w.cancel()
        except (ValueError, KeyError) as e:
            raise ValueError(f"configuração inválida: {e}") from e
        except Exception as e:
            log.error("falha ao conectar: %s", e)
        finally:
            await router.stop()
            for a in started:
                try:
                    await a.stop()
                except Exception:
                    log.debug("erro ao encerrar %s", a.name, exc_info=True)
        if reconnect <= 0:
            return 1
        log.info("reconectando em %g s...", reconnect)
        await asyncio.sleep(reconnect)


def find_config(path: str | None) -> str:
    """Sem -c, procura config.yaml na pasta atual e depois ao lado do programa
    (no Windows, o .exe costuma ser aberto com dois cliques)."""
    if path:
        return path
    here = os.path.dirname(sys.executable if getattr(sys, "frozen", False) else os.path.abspath(sys.argv[0]))
    for candidate in ("config.yaml", os.path.join(here, "config.yaml")):
        if os.path.exists(candidate):
            return candidate
    return "config.yaml"


def asyncio_run(coro):
    # No Windows o MQTT (paho) precisa do SelectorEventLoop; o padrão lá é o Proactor.
    if sys.platform == "win32":
        if sys.version_info >= (3, 12):
            return asyncio.run(coro, loop_factory=asyncio.SelectorEventLoop)
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    return asyncio.run(coro)


def main() -> None:
    p = argparse.ArgumentParser(prog="mesh-gateway", description=__doc__)
    p.add_argument("-c", "--config", help="arquivo de configuração YAML (padrão: config.yaml)")
    p.add_argument("-v", "--verbose", action="store_true", help="log detalhado")
    p.add_argument("--check", action="store_true", help="só valida a configuração e sai")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    args = p.parse_args()
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    path = find_config(args.config)
    try:
        with open(path, encoding="utf-8") as f:
            cfg = yaml.safe_load(f)
        adapters, router = build(cfg)
        if args.check:
            for a in adapters.values():
                a.preload()
            print(f"{path}: OK ({len(adapters)} adaptador(es), {len(router.table)} ponto(s) de entrada)")
            return
    except FileNotFoundError:
        sys.exit(f"arquivo de configuração não encontrado: {path}\n"
                 "copie config.example.yaml para config.yaml e ajuste.")
    except (ValueError, yaml.YAMLError) as e:
        sys.exit(f"{path}: {e}")
    log.info("Mesh Gateway %s, configuração %s", __version__, os.path.abspath(path))
    try:
        sys.exit(asyncio_run(run(cfg)))
    except KeyboardInterrupt:
        pass
    except ValueError as e:
        sys.exit(str(e))


if __name__ == "__main__":
    main()
