"""Mesh Gateway: ponte entre redes Meshtastic e MeshCore, por rádio e internet."""

from __future__ import annotations

import argparse
import asyncio
import logging
import os
import socket
import sys

import yaml

from . import __version__, update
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
    de `reconnect_seconds` (0 = encerra com código 1). Se a atualização
    automática instalar uma versão nova, encerra com update.RESTART_EXIT_CODE."""
    reconnect = float(cfg.get("reconnect_seconds", 15))
    restart = asyncio.Event()
    updater = asyncio.create_task(update.auto_update_loop(cfg.get("update") or {}, restart))
    try:
        return await _run_loop(cfg, reconnect, restart)
    finally:
        updater.cancel()


async def _run_loop(cfg: dict, reconnect: float, restart: asyncio.Event) -> int:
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
            waits.append(asyncio.create_task(restart.wait()))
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
        if restart.is_set():
            log.info("reiniciando para usar a nova versão")
            return update.RESTART_EXIT_CODE
        if reconnect <= 0:
            return 1
        log.info("reconectando em %g s...", reconnect)
        try:
            await asyncio.wait_for(restart.wait(), reconnect)
            return update.RESTART_EXIT_CODE
        except asyncio.TimeoutError:
            pass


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


def _load(path: str) -> dict:
    try:
        with open(path, encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    except FileNotFoundError:
        sys.exit(f"arquivo de configuração não encontrado: {path}\n"
                 "copie config.example.yaml para config.yaml e ajuste.")
    except yaml.YAMLError as e:
        sys.exit(f"{path}: {e}")


def main_update(argv: list[str]) -> None:
    p = argparse.ArgumentParser(prog="mesh-gateway update",
                                description="Atualiza o Mesh Gateway para a última release do GitHub.")
    p.add_argument("--check", action="store_true", help="só verifica se há versão nova")
    p.add_argument("--repo", default=update.DEFAULT_REPO, help="repositório GitHub (dono/nome)")
    sys.exit(update.cli(p.parse_args(argv)))


def main_firmware(argv: list[str]) -> None:
    from . import firmware

    p = argparse.ArgumentParser(
        prog="mesh-gateway firmware",
        description="Atualiza o firmware de um rádio da configuração. Pare o gateway antes.",
        epilog="Meshtastic ESP32 por Wi-Fi: mesh-gateway firmware mt firmware-heltec-v3-2.7.18.bin\n"
               "Meshtastic nRF52 (modo DFU): mesh-gateway firmware mt --dfu",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument("adapter", help="nome do adaptador do rádio no config.yaml")
    p.add_argument("file", nargs="?", help="arquivo de firmware (.bin) para OTA por Wi-Fi")
    p.add_argument("--dfu", action="store_true", help="põe um rádio nRF52 em modo DFU (copiar o .uf2)")
    p.add_argument("-c", "--config", help="arquivo de configuração YAML (padrão: config.yaml)")
    args = p.parse_args(argv)
    sys.exit(firmware.cli(args, _load(find_config(args.config))))


def main() -> None:
    commands = {"update": main_update, "firmware": main_firmware}
    if len(sys.argv) > 1 and sys.argv[1] in commands:
        logging.basicConfig(level=logging.INFO, format="%(message)s")
        return commands[sys.argv[1]](sys.argv[2:])

    p = argparse.ArgumentParser(
        prog="mesh-gateway", description=__doc__,
        epilog="outros comandos: mesh-gateway update --help | mesh-gateway firmware --help",
    )
    p.add_argument("-c", "--config", help="arquivo de configuração YAML (padrão: config.yaml)")
    p.add_argument("-v", "--verbose", action="store_true", help="log detalhado")
    p.add_argument("--check", action="store_true", help="só valida a configuração e sai")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    args = p.parse_args()
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    update.cleanup_old_exe()
    path = find_config(args.config)
    cfg = _load(path)
    try:
        adapters, router = build(cfg)
        if args.check:
            for a in adapters.values():
                a.preload()
            print(f"{path}: OK ({len(adapters)} adaptador(es), {len(router.table)} ponto(s) de entrada)")
            return
    except ValueError as e:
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
