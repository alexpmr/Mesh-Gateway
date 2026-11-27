# Linha de comando, Contratos externos

## 1. Comandos 🟢

| Comando | Opções | Efeito |
|---|---|---|
| `mesh-gateway` | `-c/--config ARQ`, `-v/--verbose`, `--check`, `--version` | Roda o gateway; `--check` só valida |
| `mesh-gateway update` | `--check`, `--repo DONO/NOME` (padrão `alexpmr/Mesh-Gateway`) | Verifica / instala a última release |
| `mesh-gateway firmware ADAPTADOR [ARQUIVO]` | `--dfu`, `-c/--config ARQ` | OTA Wi-Fi Meshtastic (com ARQUIVO) ou modo DFU (`--dfu`) |
| `python -m mesh_gateway` | igual a `mesh-gateway` | — |

## 2. Códigos de saída 🟢

| Código | Quando | Quem reage |
|---|---|---|
| 0 | `--check` ok, `--version`, `update` ok/atualizado, `firmware` ok | — |
| 1 | Rádio caiu com `reconnect_seconds: 0`; `update`/`firmware` com erro | systemd (`on-failure`), NSSM |
| 3 | Autoatualização instalou versão nova | `iniciar.bat` (reinicia só com 3), systemd, NSSM |
| ≠ 0 com mensagem | Config ausente, YAML inválido, configuração inválida | operador |

## 3. Arquivo de configuração 🟢

Schema completo em [`../data-dictionary.md`](../data-dictionary.md). Exemplo mínimo:

```yaml
gateway_id: gw-casa
adapters:
  mt:  {type: meshtastic, connection: serial, port: COM3}
  mc:  {type: meshcore,   connection: serial, port: COM4}
  net: {type: mqtt, host: broker.example.com, topic: meshgateway/minha-rede}
routes:
  - [mt:0, mc:0, net:publico]
  - {from: mc:1, to: mt:1}
update: {notify: true, auto: false, check_hours: 24}
```

## 4. Busca do arquivo 🟢
1. Valor de `-c`.
2. `./config.yaml`.
3. `config.yaml` na pasta do executável (frozen) ou do script.
4. Senão, `config.yaml` (gera erro "não encontrado").
