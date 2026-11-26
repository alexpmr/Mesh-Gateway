"""Atualização do firmware dos rádios ligados ao gateway.

O gateway precisa estar parado durante a atualização, porque a porta serial ou
a conexão TCP do rádio só pode ser usada por um programa de cada vez.

Meshtastic
  - ESP32 (Heltec, T-Beam, Station G2...) com firmware 2.7.18 ou mais novo,
    conectado por Wi-Fi/TCP: OTA completo pela rede, com o arquivo
    firmware-<placa>-<versão>.bin baixado de https://flasher.meshtastic.org
    ou das releases do Meshtastic.
  - nRF52 (RAK4631, T-Echo...): o gateway põe o rádio em modo DFU; ele aparece
    como um pendrive e você copia o arquivo .uf2 para ele.

MeshCore
  - O protocolo Companion não tem comando de atualização. Atualize pelo USB em
    https://flasher.meshcore.co.uk (com o gateway parado).
"""

from __future__ import annotations

import sys
import time

MIN_WIFI_OTA = (2, 7, 18)
MESHCORE_HELP = (
    "o MeshCore Companion não permite atualização pelo gateway.\n"
    "Pare o gateway e atualize pelo USB em https://flasher.meshcore.co.uk"
)


class FirmwareError(Exception):
    pass


def _version(s: str) -> tuple[int, ...]:
    out = []
    for part in s.split(".")[:3]:
        digits = "".join(c for c in part if c.isdigit())
        out.append(int(digits or 0))
    return tuple(out)


def _connect_meshtastic(cfg: dict):
    try:
        if cfg.get("connection", "serial") == "tcp":
            from meshtastic.tcp_interface import TCPInterface

            return TCPInterface(cfg["host"], portNumber=cfg.get("tcp_port", 4403))
        from meshtastic.serial_interface import SerialInterface

        return SerialInterface(cfg.get("port"))
    except Exception as e:
        raise FirmwareError(
            f"não foi possível conectar ao rádio ({e}).\n"
            "O Mesh Gateway (ou outro app) está usando o rádio? Pare-o antes de atualizar."
        ) from e


def meshtastic_wifi_ota(cfg: dict, firmware_file: str, progress=print) -> None:
    """OTA por Wi-Fi de um rádio Meshtastic ESP32 (firmware >= 2.7.18)."""
    from meshtastic.ota import ESP32WiFiOTA
    from meshtastic.protobuf import admin_pb2

    if cfg.get("connection") != "tcp":
        raise FirmwareError(
            "o OTA do Meshtastic é feito pelo Wi-Fi: o adaptador precisa ter connection: tcp e host.\n"
            "Rádio só no USB: use https://flasher.meshtastic.org, ou --dfu em placas nRF52."
        )
    host = cfg["host"]
    try:
        ota = ESP32WiFiOTA(firmware_file, host)
    except FileNotFoundError as e:
        raise FirmwareError(str(e)) from e

    iface = _connect_meshtastic(cfg)
    try:
        meta = getattr(iface, "metadata", None)
        current = getattr(meta, "firmware_version", "") if meta else ""
        if current and _version(current) < MIN_WIFI_OTA:
            raise FirmwareError(
                f"o rádio está com o firmware {current}; o OTA por Wi-Fi exige 2.7.18 ou mais novo.\n"
                "Faça esta atualização pelo USB em https://flasher.meshtastic.org"
            )
        progress(f"firmware atual: {current or 'desconhecido'}; pedindo modo OTA a {host}...")
        iface.localNode.startOTA(ota_mode=admin_pb2.OTAMode.OTA_WIFI, ota_file_hash=ota.hash_bytes())
    finally:
        iface.close()

    progress("aguardando o rádio reiniciar em modo OTA...")
    time.sleep(5)
    last_pct = -1

    def show(sent: int, total: int) -> None:
        nonlocal last_pct
        pct = sent * 100 // total
        if pct // 10 != last_pct // 10:
            progress(f"  {pct}% ({sent}/{total} bytes)")
        last_pct = pct

    for attempt in range(5):
        try:
            ota.update(progress_callback=show)
            break
        except Exception as e:
            if attempt == 4:
                raise FirmwareError(f"OTA falhou: {e}") from e
            time.sleep(2)
    progress("firmware enviado e verificado; o rádio vai reiniciar com a nova versão.")


def meshtastic_dfu(cfg: dict, progress=print) -> None:
    """Põe um rádio Meshtastic nRF52 em modo DFU (pendrive para o .uf2)."""
    iface = _connect_meshtastic(cfg)
    try:
        iface.localNode.enterDFUMode()
        time.sleep(1)
    finally:
        iface.close()
    progress(
        "pedido enviado. Em placas nRF52 o rádio aparece como um pendrive em alguns segundos:\n"
        "copie para ele o arquivo firmware-<placa>-<versão>.uf2. Ele reinicia sozinho ao terminar."
    )


def cli(args, cfg: dict) -> int:
    """mesh-gateway firmware ADAPTADOR (ARQUIVO | --dfu)"""
    adapters = (cfg or {}).get("adapters") or {}
    a = adapters.get(args.adapter)
    if a is None:
        print(f"adaptador '{args.adapter}' não existe na configuração (há: {', '.join(adapters) or 'nenhum'})",
              file=sys.stderr)
        return 1
    try:
        kind = a.get("type")
        if kind == "meshcore":
            raise FirmwareError(MESHCORE_HELP)
        if kind != "meshtastic":
            raise FirmwareError(f"'{args.adapter}' é do tipo {kind!r}, não é um rádio")
        if args.dfu:
            meshtastic_dfu(a)
        elif args.file:
            meshtastic_wifi_ota(a, args.file)
        else:
            raise FirmwareError("informe o arquivo de firmware (.bin) ou --dfu")
    except FirmwareError as e:
        print(e, file=sys.stderr)
        return 1
    return 0
