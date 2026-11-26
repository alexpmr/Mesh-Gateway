"""Atualização do próprio Mesh Gateway a partir das Releases do GitHub.

- Executável Windows: baixa mesh-gateway-windows.zip, confere o SHA-256 com o
  arquivo SHA256SUMS da mesma release e troca o .exe (o antigo fica como
  mesh-gateway.exe.old até a próxima execução).
- Instalação com pip (Linux, macOS, Raspberry Pi): roda "pip install --upgrade"
  com o código da tag da release.
- Docker: não se atualiza sozinho; gere a imagem de novo.

Depois de atualizar, o programa precisa ser reiniciado. No modo automático ele
encerra com o código RESTART_EXIT_CODE e o systemd, o NSSM ou o iniciar.bat o
iniciam de novo.
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import os
import re
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import zipfile
from dataclasses import dataclass

from . import __version__

log = logging.getLogger(__name__)

DEFAULT_REPO = "alexpmr/Mesh-Gateway"
API = "https://api.github.com"
WINDOWS_ASSET = "mesh-gateway-windows.zip"
SUMS_ASSET = "SHA256SUMS"
EXE_NAME = "mesh-gateway.exe"
RESTART_EXIT_CODE = 3
TIMEOUT = 30


class UpdateError(Exception):
    pass


@dataclass
class Release:
    tag: str
    version: tuple[int, ...]
    assets: dict[str, str]  # nome -> URL de download
    url: str  # página da release


def parse_version(s: str) -> tuple[int, ...]:
    m = re.fullmatch(r"v?(\d+(?:\.\d+)*)", s.strip())
    if not m:
        raise UpdateError(f"versão inválida: {s!r}")
    return tuple(int(x) for x in m.group(1).split("."))


def current_version() -> tuple[int, ...]:
    return parse_version(__version__)


def install_kind() -> str:
    if getattr(sys, "frozen", False):
        return "exe"
    if os.path.exists("/.dockerenv"):
        return "docker"
    return "pip"


def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "mesh-gateway-updater", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return r.read()


def latest_release(repo: str = DEFAULT_REPO, api: str = API) -> Release:
    """Última release publicada (rascunhos e pré-releases ficam de fora)."""
    try:
        d = json.loads(_get(f"{api}/repos/{repo}/releases/latest"))
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise UpdateError(f"{repo} ainda não tem nenhuma release publicada") from e
        raise UpdateError(f"não foi possível consultar as releases de {repo}: {e}") from e
    except OSError as e:
        raise UpdateError(f"não foi possível consultar as releases de {repo}: {e}") from e
    return Release(
        tag=d["tag_name"],
        version=parse_version(d["tag_name"]),
        assets={a["name"]: a["browser_download_url"] for a in d.get("assets", [])},
        url=d.get("html_url", ""),
    )


def check(repo: str = DEFAULT_REPO, api: str = API) -> Release | None:
    """Retorna a release se ela for mais nova que a versão em execução."""
    rel = latest_release(repo, api)
    return rel if rel.version > current_version() else None


def _expected_sha256(sums: str, name: str) -> str:
    for line in sums.splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1].lstrip("*") == name:
            return parts[0].lower()
    raise UpdateError(f"{name} não está listado em {SUMS_ASSET}")


def apply_exe(rel: Release, exe_path: str | None = None) -> None:
    """Troca o executável em uso pelo da release, conferindo o SHA-256."""
    exe_path = exe_path or sys.executable
    for name in (WINDOWS_ASSET, SUMS_ASSET):
        if name not in rel.assets:
            raise UpdateError(f"a release {rel.tag} não tem o arquivo {name}")
    data = _get(rel.assets[WINDOWS_ASSET])
    expected = _expected_sha256(_get(rel.assets[SUMS_ASSET]).decode(), WINDOWS_ASSET)
    if hashlib.sha256(data).hexdigest() != expected:
        raise UpdateError("o arquivo baixado não confere com o SHA256SUMS; nada foi alterado")

    folder = os.path.dirname(os.path.abspath(exe_path))
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        zpath = os.path.join(tmp, WINDOWS_ASSET)
        with open(zpath, "wb") as f:
            f.write(data)
        with zipfile.ZipFile(zpath) as z:
            if EXE_NAME not in z.namelist():
                raise UpdateError(f"{WINDOWS_ASSET} não contém {EXE_NAME}")
            new_exe = z.extract(EXE_NAME, tmp)
        # O Windows não deixa sobrescrever um .exe em execução, mas deixa renomeá-lo.
        old = exe_path + ".old"
        if os.path.exists(old):
            os.remove(old)
        os.replace(exe_path, old)
        try:
            os.replace(new_exe, exe_path)
        except OSError:
            os.replace(old, exe_path)  # desfaz
            raise


def apply_pip(rel: Release, repo: str = DEFAULT_REPO) -> None:
    url = f"https://github.com/{repo}/archive/refs/tags/{rel.tag}.zip"
    cmd = [sys.executable, "-m", "pip", "install", "--upgrade", "--quiet", url]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise UpdateError(f"pip falhou:\n{r.stderr.strip()}")


def apply(rel: Release, repo: str = DEFAULT_REPO) -> None:
    kind = install_kind()
    if kind == "docker":
        raise UpdateError("dentro do Docker, atualize gerando a imagem de novo (docker compose build)")
    if kind == "exe":
        apply_exe(rel)
    else:
        apply_pip(rel, repo)
    log.info("atualizado para %s; reinicie o Mesh Gateway para usar a nova versão", rel.tag)


def cleanup_old_exe() -> None:
    """Apaga o .exe antigo deixado pela última atualização."""
    if getattr(sys, "frozen", False):
        try:
            os.remove(sys.executable + ".old")
        except OSError:
            pass


async def auto_update_loop(cfg: dict, restart: asyncio.Event) -> None:
    """Verifica novas versões periodicamente.

    cfg (seção "update" da configuração):
      notify: avisa no log quando houver versão nova (padrão: sim)
      auto: baixa, instala e pede reinício (padrão: não)
      check_hours: intervalo entre verificações (padrão: 24)
    """
    repo = cfg.get("repo", DEFAULT_REPO)
    auto = bool(cfg.get("auto", False))
    if not (auto or cfg.get("notify", True)):
        return
    if auto and install_kind() == "docker":
        log.warning("update.auto ignorado dentro do Docker")
        auto = False
    hours = float(cfg.get("check_hours", 24))
    while True:
        try:
            rel = await asyncio.to_thread(check, repo)
            if rel and auto:
                log.info("nova versão %s encontrada; atualizando...", rel.tag)
                await asyncio.to_thread(apply, rel, repo)
                restart.set()
                return
            if rel:
                log.warning("nova versão disponível: %s (atual %s). Rode: mesh-gateway update  %s",
                            rel.tag, __version__, rel.url)
        except Exception as e:
            log.info("verificação de atualização falhou: %s", e)
        await asyncio.sleep(max(hours, 1) * 3600)


def cli(args) -> int:
    """mesh-gateway update [--check] [--repo dono/repo]"""
    try:
        rel = latest_release(args.repo)
    except UpdateError as e:
        print(e, file=sys.stderr)
        return 1
    print(f"versão instalada: {__version__}   última release: {rel.tag}")
    if rel.version <= current_version():
        print("já está na versão mais recente.")
        return 0
    if args.check:
        print(f"há uma versão nova: {rel.url}")
        return 0
    try:
        apply(rel, args.repo)
    except (UpdateError, OSError) as e:
        print(f"falha ao atualizar: {e}", file=sys.stderr)
        return 1
    print(f"atualizado para {rel.tag}. Reinicie o Mesh Gateway.")
    return 0
