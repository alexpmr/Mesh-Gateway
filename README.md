# Mesh Gateway

Ponte entre redes **Meshtastic** e **MeshCore**, por rádio e pela internet.

Um gateway é um computador (Raspberry Pi, PC, servidor) com um ou mais rádios
ligados por USB, TCP/Wi-Fi ou Bluetooth. Ele repassa as mensagens de canal de
uma rede para a outra:

```
 Meshtastic ──rádio──┐                       ┌──rádio── MeshCore
                     ├── gateway ── MQTT ── gateway ──┤
 MeshCore  ──rádio──┘     (internet)         └──rádio── Meshtastic
```

- **Local:** dois rádios LoRa no mesmo gateway, um com firmware Meshtastic e
  outro com MeshCore. Afaste as antenas (de preferência 1 m ou mais) para que um
  rádio não "ensurdeça" o outro quando transmitir.
- **Pela internet:** gateways em lugares diferentes ligados por um broker MQTT;
  cada um pode ter só um rádio, de qualquer uma das duas redes.

As mensagens repassadas chegam com a origem e o autor, por exemplo
`[MT:Alice] bom dia` numa rede MeshCore ou `[MC:Bob] oi` numa rede Meshtastic.

## Instalação

### Windows

Baixe `mesh-gateway-windows.zip` na página de
[Releases](https://github.com/alexpmr/Mesh-Gateway/releases) (ou nos artefatos
do GitHub Actions) e extraia numa pasta. Siga o `LEIA-ME.txt`: copie
`config.example.yaml` para `config.yaml`, coloque as portas COM dos rádios
(`COM3`, `COM4`...) e abra `iniciar.bat`. Não precisa instalar o Python.

Para gerar o executável você mesmo, no PowerShell: `./packaging/windows/build.ps1`.

### Linux, macOS e Raspberry Pi

Requer Python 3.10 ou mais novo.

```bash
git clone https://github.com/alexpmr/Mesh-Gateway.git
cd Mesh-Gateway
python3 -m venv .venv
.venv/bin/pip install -e .
```

## Configuração

```bash
cp config.example.yaml config.yaml
```

Em `config.yaml` você declara os **adaptadores** (cada rádio ou broker) e as
**rotas** (quais canais ficam ligados entre si). Exemplo com os dois rádios no
mesmo gateway e cópia para a internet:

```yaml
adapters:
  mt:  {type: meshtastic, connection: serial, port: /dev/ttyUSB0}
  mc:  {type: meshcore,   connection: serial, port: /dev/ttyACM0}
  net: {type: mqtt, host: broker.example.com, topic: meshgateway/minha-rede}
routes:
  - [mt:0, mc:0, net:publico]
```

O número depois de `mt:` e `mc:` é o índice do canal no rádio; no MQTT o canal
é um nome livre. Há dois tipos de rota:

- **Lista** `[mt:0, mc:0, net:publico]`: nos dois sentidos; o que chega em
  qualquer ponto vai para todos os outros.
- **Mão única** `{from: mc:1, to: mt:1}`: só de `from` para `to`.

### Limite de tráfego

Para não congestionar a rede de destino, cada rádio envia no máximo
**10 mensagens por minuto** (até 3 seguidas). O excesso espera numa fila de 20
mensagens; com a fila cheia, as novas são descartadas e o log avisa. Ajuste por
adaptador com `max_per_minute`, `burst` e `queue_size` (`max_per_minute: 0`
remove o limite). O MQTT não tem limite por padrão.

Conexões suportadas:

| Tipo         | `connection`         | Campos                                  |
|--------------|----------------------|-----------------------------------------|
| `meshtastic` | `serial`, `tcp`      | `port` (opcional), `host`, `tcp_port`    |
| `meshcore`   | `serial`, `tcp`, `ble` | `port`, `baudrate`, `host`, `tcp_port`, `address`, `pin` |
| `mqtt`       | —                    | `host`, `port`, `tls`, `username`, `password`, `topic` |

O rádio MeshCore precisa estar com o firmware **Companion** (USB, Wi-Fi ou BLE).

## Uso

```bash
.venv/bin/mesh-gateway --check -c config.yaml   # valida a configuração
.venv/bin/mesh-gateway -c config.yaml
```

Use `-v` para log detalhado. Se um rádio desconectar ou não for encontrado, o
gateway tenta de novo a cada `reconnect_seconds` (padrão 15 s). A conexão MQTT
se reconecta sozinha.

### Como serviço no Linux (systemd)

```bash
sudo git clone https://github.com/alexpmr/Mesh-Gateway.git /opt/mesh-gateway
cd /opt/mesh-gateway
sudo python3 -m venv .venv && sudo .venv/bin/pip install .
sudo cp config.example.yaml config.yaml   # e edite
sudo cp deploy/mesh-gateway.service /etc/systemd/system/
sudo systemctl daemon-reload && sudo systemctl enable --now mesh-gateway
journalctl -u mesh-gateway -f
```

### Docker

Ajuste as portas seriais em `docker-compose.yml` e rode `docker compose up -d`.
O rádio por Bluetooth não funciona dentro do Docker sem configuração extra; use
USB ou TCP.

## Como os loops são evitados

- Toda mensagem transmitida por rádio leva o prefixo `[MT:…]` ou `[MC:…]`;
  mensagens recebidas por rádio que já começam assim são ignoradas. Assim, dois
  gateways que se ouvem pelo rádio não ficam repassando a mesma mensagem.
- No MQTT cada gateway ignora o que ele mesmo publicou (`gateway_id`, que deve
  ser diferente em cada gateway).
- A mesma mensagem (origem, autor e texto) recebida de novo dentro de
  `dedup_seconds` é ignorada, para quando dois gateways ouvem o mesmo nó.

## Limitações atuais

- Só mensagens de texto em canais; mensagens diretas, posições e telemetria
  não são repassadas.
- Rádio por Bluetooth só no MeshCore (o Meshtastic usa USB ou TCP).
- Textos longos são cortados no limite de cada rede (`max_bytes`, padrão 200
  no Meshtastic e 130 no MeshCore).

## Desenvolvimento

```bash
.venv/bin/pip install -e '.[dev]'
.venv/bin/pytest
```
