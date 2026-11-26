import asyncio
import time

import pytest

from mesh_gateway.adapters.base import Adapter
from mesh_gateway.adapters.meshcore import parse_channel_event
from mesh_gateway.adapters.meshtastic import BROADCAST, parse_packet
from mesh_gateway.message import Message, is_bridged
from mesh_gateway.router import Router, parse_routes


class FakeAdapter(Adapter):
    def __init__(self, name, cfg=None):
        super().__init__(name, cfg or {})
        self.sent = []

    async def start(self):
        pass

    async def send(self, channel, msg):
        self.sent.append((channel, msg))


def make(*names):
    return {n: FakeAdapter(n) for n in names}


def test_format_and_truncate():
    m = Message("MT", "Alice", "olá mundo")
    assert m.format(200) == "[MT:Alice] olá mundo"
    short = Message("MT", "A", "ç" * 100).format(20)
    assert len(short.encode()) <= 20 and short.endswith("…")


def test_bridged_prefix_detected():
    assert is_bridged("[MC:Bob] oi")
    assert not is_bridged("oi [MC:Bob]")
    assert not is_bridged("[nota] oi")


def test_routes_bidirectional():
    a = make("mt", "mc", "net")
    t = parse_routes([["mt:0", "mc:0", "net:pub"]], a)
    assert t[("mt", "0")] == [("mc", "0"), ("net", "pub")]
    assert t[("net", "pub")] == [("mt", "0"), ("mc", "0")]


@pytest.mark.parametrize("bad", [["mt"], ["xx:0"], ["mt:"]])
def test_routes_invalid(bad):
    with pytest.raises(ValueError):
        parse_routes([bad], make("mt"))


async def test_router_forwards_and_dedups():
    a = make("mt", "mc")
    r = Router(a, [["mt:0", "mc:1"]])
    r.start()
    msg = Message("MT", "Alice", "oi")
    await a["mt"]._emit(0, msg)
    await a["mt"]._emit(0, msg)  # repetida: ignorada
    await a["mt"]._emit(5, Message("MT", "Alice", "outro canal"))  # sem rota
    await r.drain()
    assert a["mc"].sent == [("1", msg)]
    assert a["mt"].sent == []
    await r.stop()


async def test_router_survives_send_error():
    a = make("mt", "mc", "net")

    async def boom(ch, msg):
        raise RuntimeError("rádio fora")

    a["mc"].send = boom
    r = Router(a, [["mt:0", "mc:0", "net:x"]])
    r.start()
    await a["mt"]._emit(0, Message("MT", "A", "oi"))
    await a["mt"]._emit(0, Message("MT", "A", "de novo"))
    await r.drain()
    assert len(a["net"].sent) == 2
    await r.stop()


def test_one_way_route():
    a = make("mt", "mc", "net")
    t = parse_routes([{"from": "mc:0", "to": ["mt:1", "net:x"]}], a)
    assert t == {("mc", "0"): [("mt", "1"), ("net", "x")]}


def test_mixed_routes_merge_without_duplicates():
    a = make("mt", "mc")
    t = parse_routes([["mt:0", "mc:0"], {"from": "mt:0", "to": "mc:0"}], a)
    assert t[("mt", "0")] == [("mc", "0")]


@pytest.mark.parametrize("bad", [None, [], [{"from": "mt:0"}], ["mt:0"], [{"from": "x:0", "to": "mt:0"}]])
def test_invalid_route_shapes(bad):
    with pytest.raises(ValueError):
        parse_routes(bad, make("mt"))


async def test_rate_limit_spaces_messages():
    a = {"mt": FakeAdapter("mt"), "mc": FakeAdapter("mc", {"max_per_minute": 600, "burst": 2})}
    r = Router(a, [["mt:0", "mc:0"]])
    r.start()
    t0 = time.monotonic()
    for i in range(4):
        await a["mt"]._emit(0, Message("MT", "A", f"m{i}"))
    await r.drain()
    # 2 saem na hora (burst), as outras 2 a 10/s: ~0,2 s no total
    assert len(a["mc"].sent) == 4
    assert 0.15 < time.monotonic() - t0 < 1
    await r.stop()


async def test_full_queue_drops_new_messages():
    a = {"mt": FakeAdapter("mt"), "mc": FakeAdapter("mc", {"max_per_minute": 1, "burst": 1, "queue_size": 2})}
    r = Router(a, [["mt:0", "mc:0"]])  # sem start(): nada sai da fila
    for i in range(5):
        await a["mt"]._emit(0, Message("MT", "A", f"m{i}"))
    assert r.outboxes["mc"].queue.qsize() == 2
    assert r.outboxes["mc"].dropped == 3


def test_default_limits_by_type():
    a = {"mt": FakeAdapter("mt", {"type": "meshtastic"}), "net": FakeAdapter("net", {"type": "mqtt"})}
    r = Router(a, [["mt:0", "net:x"]])
    assert r.outboxes["mt"].rate == 10 / 60
    assert r.outboxes["net"].rate == 0


def test_meshtastic_parse():
    nodes = {"!0000abcd": {"user": {"longName": "Alice"}}}
    pkt = {"from": 0xABCD, "fromId": "!0000abcd", "to": BROADCAST, "channel": 2,
           "decoded": {"text": "oi"}}
    assert parse_packet(pkt, 1, nodes) == (2, Message("MT", "Alice", "oi"))
    assert parse_packet({**pkt, "to": 1}, 1, nodes) is None  # mensagem direta
    assert parse_packet(pkt, 0xABCD, nodes) is None  # nosso próprio nó
    assert parse_packet({**pkt, "decoded": {"text": "[MC:Bob] x"}}, 1, nodes) is None
    assert parse_packet({**pkt, "fromId": None}, 1, {})[1].sender == "!0000abcd"


def test_meshcore_parse():
    assert parse_channel_event({"channel_idx": 1, "text": "Bob: oi: tudo bem"}) == (
        1, Message("MC", "Bob", "oi: tudo bem"))
    assert parse_channel_event({"channel_idx": 0, "text": "sem autor"}) == (
        0, Message("MC", "?", "sem autor"))
    assert parse_channel_event({"channel_idx": 0, "text": "Gw: [MT:Alice] oi"}) is None


async def test_reconnects_after_radio_failure(monkeypatch):
    from mesh_gateway import __main__ as m

    starts = []

    class Flaky(FakeAdapter):
        async def start(self):
            starts.append(1)
            if len(starts) == 1:
                raise ConnectionError("rádio não encontrado")
            if len(starts) == 2:
                self.failed.set()  # conectou e caiu
            else:
                raise asyncio.CancelledError  # 3a tentativa: encerra o teste

    monkeypatch.setattr(m, "create_adapter", lambda name, cfg, gw: Flaky(name, cfg))
    cfg = {"adapters": {"mt": {}}, "routes": [["mt:0", "mt:1"]], "reconnect_seconds": 0.01}
    with pytest.raises(asyncio.CancelledError):
        await m.run(cfg)
    assert len(starts) == 3


async def test_no_reconnect_exits_1(monkeypatch):
    from mesh_gateway import __main__ as m

    class Dead(FakeAdapter):
        async def start(self):
            raise ConnectionError("sem rádio")

    monkeypatch.setattr(m, "create_adapter", lambda name, cfg, gw: Dead(name, cfg))
    cfg = {"adapters": {"mt": {}}, "routes": [["mt:0", "mt:1"]], "reconnect_seconds": 0}
    assert await m.run(cfg) == 1


def test_check_example_config(capsys, monkeypatch):
    from pathlib import Path

    from mesh_gateway import __main__ as m

    example = Path(__file__).parent.parent / "config.example.yaml"
    monkeypatch.setattr("sys.argv", ["mesh-gateway", "--check", "-c", str(example)])
    m.main()
    assert "OK" in capsys.readouterr().out
