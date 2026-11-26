import asyncio
import hashlib
import io
import json
import threading
import zipfile
from http.server import BaseHTTPRequestHandler, HTTPServer
from types import SimpleNamespace

import pytest

from mesh_gateway import firmware, update


def make_zip(exe_bytes: bytes) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("mesh-gateway.exe", exe_bytes)
        z.writestr("config.example.yaml", "adapters: {}\n")
    return buf.getvalue()


@pytest.fixture
def fake_github():
    """Servidor HTTP local que imita a API de releases e os downloads."""
    files: dict[str, bytes] = {}

    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            body = files.get(self.path)
            self.send_response(200 if body is not None else 404)
            self.end_headers()
            self.wfile.write(body or b"")

        def log_message(self, *a):
            pass

    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_port}"

    def publish(tag, zip_bytes, sums=None):
        sums = sums if sums is not None else f"{hashlib.sha256(zip_bytes).hexdigest()}  mesh-gateway-windows.zip\n"
        files["/dl/mesh-gateway-windows.zip"] = zip_bytes
        files["/dl/SHA256SUMS"] = sums.encode()
        files["/repos/o/r/releases/latest"] = json.dumps({
            "tag_name": tag,
            "html_url": f"https://github.com/o/r/releases/tag/{tag}",
            "assets": [
                {"name": "mesh-gateway-windows.zip", "browser_download_url": f"{base}/dl/mesh-gateway-windows.zip"},
                {"name": "SHA256SUMS", "browser_download_url": f"{base}/dl/SHA256SUMS"},
            ],
        }).encode()

    yield base, publish
    srv.shutdown()


def test_parse_version():
    assert update.parse_version("v1.2.10") == (1, 2, 10)
    assert update.parse_version("0.2") < update.parse_version("0.10")
    with pytest.raises(update.UpdateError):
        update.parse_version("latest")


def test_check_newer_and_same(fake_github, monkeypatch):
    base, publish = fake_github
    monkeypatch.setattr(update, "__version__", "0.2.0")
    publish("v0.3.0", make_zip(b"novo"))
    assert update.check("o/r", base).tag == "v0.3.0"
    publish("v0.2.0", make_zip(b"novo"))
    assert update.check("o/r", base) is None


def test_no_release_message(fake_github):
    base, _ = fake_github
    with pytest.raises(update.UpdateError, match="nenhuma release"):
        update.latest_release("o/r", base)


def test_apply_exe_replaces_and_keeps_old(fake_github, tmp_path):
    base, publish = fake_github
    exe = tmp_path / "mesh-gateway.exe"
    exe.write_bytes(b"antigo")
    publish("v9.0.0", make_zip(b"novo"))
    update.apply_exe(update.latest_release("o/r", base), str(exe))
    assert exe.read_bytes() == b"novo"
    assert (tmp_path / "mesh-gateway.exe.old").read_bytes() == b"antigo"
    assert sorted(p.name for p in tmp_path.iterdir()) == ["mesh-gateway.exe", "mesh-gateway.exe.old"]


def test_apply_exe_rejects_bad_checksum(fake_github, tmp_path):
    base, publish = fake_github
    exe = tmp_path / "mesh-gateway.exe"
    exe.write_bytes(b"antigo")
    publish("v9.0.0", make_zip(b"adulterado"), sums="0" * 64 + "  mesh-gateway-windows.zip\n")
    with pytest.raises(update.UpdateError, match="não confere"):
        update.apply_exe(update.latest_release("o/r", base), str(exe))
    assert exe.read_bytes() == b"antigo"


def test_apply_pip_command(monkeypatch):
    calls = []
    monkeypatch.setattr(update.subprocess, "run",
                        lambda cmd, **kw: calls.append(cmd) or SimpleNamespace(returncode=0, stderr=""))
    update.apply_pip(update.Release("v1.0.0", (1, 0, 0), {}, ""), "o/r")
    assert calls[0][-1] == "https://github.com/o/r/archive/refs/tags/v1.0.0.zip"
    assert calls[0][1:5] == ["-m", "pip", "install", "--upgrade"]


def test_docker_refuses(monkeypatch):
    monkeypatch.setattr(update, "install_kind", lambda: "docker")
    with pytest.raises(update.UpdateError, match="Docker"):
        update.apply(update.Release("v1", (1,), {}, ""))


async def test_auto_update_requests_restart(monkeypatch):
    rel = update.Release("v9.0.0", (9, 0, 0), {}, "")
    applied = []
    monkeypatch.setattr(update, "check", lambda repo: rel)
    monkeypatch.setattr(update, "apply", lambda r, repo: applied.append(r))
    monkeypatch.setattr(update, "install_kind", lambda: "pip")
    restart = asyncio.Event()
    await asyncio.wait_for(update.auto_update_loop({"auto": True}, restart), 2)
    assert restart.is_set() and applied == [rel]


async def test_notify_only_does_not_apply(monkeypatch, caplog):
    monkeypatch.setattr(update, "check", lambda repo: update.Release("v9.0.0", (9,), {}, "url"))
    monkeypatch.setattr(update, "apply", lambda *a: pytest.fail("não deveria aplicar"))
    restart = asyncio.Event()
    task = asyncio.create_task(update.auto_update_loop({}, restart))
    await asyncio.sleep(0.1)
    task.cancel()
    assert not restart.is_set()
    assert "nova versão disponível" in caplog.text


async def test_gateway_exits_with_restart_code(monkeypatch):
    from mesh_gateway import __main__ as m
    from tests.test_gateway import FakeAdapter

    async def fake_loop(cfg, restart):
        await asyncio.sleep(0.05)
        restart.set()

    monkeypatch.setattr(update, "auto_update_loop", fake_loop)
    monkeypatch.setattr(m, "create_adapter", lambda name, cfg, gw: FakeAdapter(name, cfg))
    cfg = {"adapters": {"mt": {}}, "routes": [["mt:0", "mt:1"]]}
    assert await asyncio.wait_for(m.run(cfg), 2) == update.RESTART_EXIT_CODE


def test_firmware_cli_errors(capsys):
    cfg = {"adapters": {"mc": {"type": "meshcore"}, "mt": {"type": "meshtastic", "connection": "serial"},
                        "net": {"type": "mqtt"}}}
    args = lambda adapter, file=None, dfu=False: SimpleNamespace(adapter=adapter, file=file, dfu=dfu)
    assert firmware.cli(args("xx"), cfg) == 1
    assert firmware.cli(args("mc", "f.bin"), cfg) == 1
    assert "flasher.meshcore" in capsys.readouterr().err
    assert firmware.cli(args("net", "f.bin"), cfg) == 1
    assert firmware.cli(args("mt"), cfg) == 1
    assert firmware.cli(args("mt", "f.bin"), cfg) == 1  # serial: OTA só por Wi-Fi
    assert "connection: tcp" in capsys.readouterr().err


def test_firmware_version_parse():
    assert firmware._version("2.7.18.a1b2c3d") == (2, 7, 18)
    assert firmware._version("2.6.11") < firmware.MIN_WIFI_OTA
