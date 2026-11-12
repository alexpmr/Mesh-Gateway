import pytest

from mesh_gateway.adapters.base import Adapter
from mesh_gateway.adapters.meshcore import parse_channel_event
from mesh_gateway.adapters.meshtastic import BROADCAST, parse_packet
from mesh_gateway.message import Message, is_bridged
from mesh_gateway.router import Router, parse_routes


class FakeAdapter(Adapter):
    def __init__(self, name):
        super().__init__(name, {})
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
    msg = Message("MT", "Alice", "oi")
    await a["mt"]._emit(0, msg)
    await a["mt"]._emit(0, msg)  # repetida: ignorada
    await a["mt"]._emit(5, Message("MT", "Alice", "outro canal"))  # sem rota
    assert a["mc"].sent == [("1", msg)]
    assert a["mt"].sent == []


async def test_router_survives_send_error():
    a = make("mt", "mc", "net")

    async def boom(ch, msg):
        raise RuntimeError("rádio fora")

    a["mc"].send = boom
    Router(a, [["mt:0", "mc:0", "net:x"]])
    await a["mt"]._emit(0, Message("MT", "A", "oi"))
    assert len(a["net"].sent) == 1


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
