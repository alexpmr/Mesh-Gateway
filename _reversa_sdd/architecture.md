# Arquitetura — mesh-gateway

> Gerado pelo Arquiteto (Reversa) em 2026-11-27 · nível completo. Escala: 🟢 · 🟡 · 🔴
> Diagramas: [`c4-context.md`](c4-context.md) · [`c4-containers.md`](c4-containers.md) · [`c4-components.md`](c4-components.md) · [`erd-complete.md`](erd-complete.md)

## 1. Estilo arquitetural

- **Processo único orientado a eventos** sobre `asyncio`, sem servidor HTTP, banco ou fila externa. 🟢
- **Portas e adaptadores**: o núcleo (`Router`, `Outbox`, `Message`) não conhece rádios nem MQTT; cada rede implementa o contrato `Adapter` (`start`, `send`, `stop`, `on_message`, `failed`). 🟢
- **Configuração declarativa** (YAML) define topologia: adaptadores + rotas. 🟢
- **Malha de pares via MQTT**: gateways são iguais entre si; não há coordenador. 🟢
- **Supervisão em camadas**: reconexão interna para rádios, reconexão própria para MQTT, e supervisor externo apenas para reinício após atualização (código 3). 🟢

## 2. Fluxo principal

1. Rádio ou broker entrega texto ao adaptador.
2. O adaptador filtra (DM, próprio nó, prefixo de ponte, eco MQTT) e chama `Router.handle`.
3. O roteador consulta a tabela, deduplica e coloca uma cópia na `Outbox` de cada destino.
4. Cada `Outbox` libera mensagens conforme o balde de fichas e chama `send`.
5. O adaptador de destino formata (`[MT:autor] …`, corte em bytes) ou serializa em JSON (MQTT).

## 3. Concorrência

| Contexto | Onde | Observação |
|---|---|---|
| Laço asyncio principal | todo o núcleo | Sem locks: o roteador só é tocado no laço 🟢 |
| Thread da lib meshtastic | `_on_receive`, `_on_lost` | Encaminhados com `run_coroutine_threadsafe` / `call_soon_threadsafe` 🟢 |
| `asyncio.to_thread` | conexão e `sendText` Meshtastic, `check`/`apply` de update | Evita bloquear o laço 🟢 |
| Tarefa MQTT | `MqttAdapter._run` | Leitor e escritor em `gather`; exceção não-MQTT mata a tarefa (A6) 🟢 |

## 4. Integrações externas

| Integração | Protocolo / formato | Direção | Biblioteca | Conf. |
|---|---|---|---|---|
| Rádio Meshtastic | Serial ou TCP 4403, protobuf | bidirecional | `meshtastic` ≥ 2.5 | 🟢 |
| Rádio MeshCore | Serial 115200, TCP 5000 ou BLE, protocolo Companion | bidirecional | `meshcore` ≥ 2.3 | 🟢 |
| Broker MQTT | MQTT 3.1.1/5 (aiomqtt), 1883/8883, JSON UTF-8 | bidirecional | `aiomqtt` ≥ 2.3 | 🟢 / versão de protocolo 🟡 |
| GitHub REST | `GET /repos/{repo}/releases/latest`, JSON | consumo | `urllib` | 🟢 |
| GitHub downloads | HTTPS, zip + `SHA256SUMS`; zip da tag para pip | consumo | `urllib`, `pip` | 🟢 |
| OTA Meshtastic ESP32 | TCP 3232, protocolo `OTA <size> <sha256>` | produção | `meshtastic.ota` | 🟢 |

## 5. Implantação

| Alvo | Mecanismo | Reinício após atualização |
|---|---|---|
| Windows | `mesh-gateway.exe` + `iniciar.bat` ou NSSM | `iniciar.bat` (código 3) / NSSM 🟢 |
| Linux / Raspberry Pi | venv + `deploy/mesh-gateway.service` | `Restart=on-failure` 🟢 (autoatualização bloqueada por `DynamicUser` 🟢) |
| Docker | `Dockerfile` + `docker-compose.yml` | `restart: unless-stopped`; sem autoatualização 🟢 |

## 6. Dívidas técnicas

| ID | Dívida | Evidência | Severidade |
|---|---|---|---|
| DT-01 | Validação de configuração incompleta: campos obrigatórios por tipo (`port`, `host`) só falham ao iniciar; `--check` dá OK | A5, A6 | Média |
| DT-02 | Tarefa MQTT pode morrer em silêncio | A6 | **Alta** (perda total do enlace sem aviso) |
| DT-03 | Prefixo anti-loop frágil a nomes com `]`, `": "` e a `origin` não validada | A1-A3 | Média (atenuado pela dedup) |
| DT-04 | Conexão MeshCore não é fechada se `start` falhar no meio | A7 | Baixa |
| DT-05 | Sem testes de integração com as bibliotecas de rádio (só funções puras e dublês) | `tests/` | Média |
| DT-06 | Sem lockfile; PyInstaller, actions e imagem base com versões flutuantes | `pyproject.toml`, `ci.yml`, `Dockerfile` | Média |
| DT-07 | Imagem Docker não foi construída nem testada | histórico | Baixa |
| DT-08 | Comentário desatualizado em `base.py` | A8 | Baixa |
| DT-09 | Reconexão derruba todos os adaptadores quando só um cai | `__main__.py:54-71` | Baixa (decisão ADR-005) |
| DT-10 | Release sem assinatura; pip sem verificação de hash | R-02, R-03 | Média |

Não há código duplicado relevante; padrões de tratamento de erro são consistentes (`ValueError` para configuração, log + continuar para rede). 🟢
