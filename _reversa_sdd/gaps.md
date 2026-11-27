# Lacunas e problemas — mesh-gateway

> Gerado pelo Revisor (Reversa) em 2026-11-27. Consolida o que falta ou está frágil, por tipo. Achados A1–A8 vêm do Arqueólogo (todos verificados por execução ou leitura direta); DT-01–DT-10 do Arquiteto; R-01–R-05 do Detetive.

## 1. Defeitos de comportamento (corrigir no código)

| ID | Problema | Origem | Severidade | Unit |
|---|---|---|---|---|
| A6 / DT-02 | Exceção não-MQTT mata a tarefa MQTT sem sinalizar `failed`; o enlace some sem erro visível | `mqtt.py:32-50` | **Alta** | `adaptadores` |
| A1 / A2 / A3 / DT-03 | Prefixo anti-loop não reconhece autor com `]`, `origin` minúscula vinda do MQTT, nem nome MeshCore com `": "` | `message.py:9`, `mqtt.py:59`, `meshcore.py:16` | Média | `nucleo`, `adaptadores` |
| A5 / DT-01 | `--check` e `build` não validam campos obrigatórios por tipo (`port`, `host`) | `__main__.py:21-28` | Média | `linha-de-comando` |
| A7 / DT-04 | Conexão MeshCore não é fechada se `start` falhar após conectar | `meshcore.py:33-45` | Baixa | `adaptadores` |
| A4 | `max_bytes < 3` gera corte com índice negativo | `message.py:22` | Baixa | `nucleo` |
| A8 / DT-08 | Comentário desatualizado sobre encerramento | `base.py:20-21` | Cosmética | `adaptadores` |

## 2. Segurança

| ID | Risco | Severidade |
|---|---|---|
| R-01 | Mensagens MQTT sem autenticação: injeção e autor falso em broker compartilhado | Alta se o broker for público (Q-07) |
| R-02 / R-03 / DT-10 | Autoatualização sem assinatura; pip sem hash | Média |
| R-04 | Senha do broker em texto puro | Baixa (arquivo local) |
| R-05 | Conteúdo das mensagens no log INFO | Depende de Q-04 |

## 3. Verificação ausente

| Item | Situação |
|---|---|
| Rádios reais (Meshtastic e MeshCore) | Nunca testado (Q-08) |
| Executável Windows | Build só validado no Linux; exe real depende do CI |
| Imagem Docker | Nunca construída (DT-07) |
| Autoatualização contra o GitHub real | Sem release publicada; testado só com servidor falso |
| OTA de firmware | Sem hardware |

## 4. Decisões de negócio em aberto

Q-01 a Q-08 em [`questions.md`](questions.md).

## 5. Consistência das specs (revisão)

- As 6 units têm os 3 arquivos canônicos; `adaptadores` e `linha-de-comando` têm `contracts.md`. ✅
- Nenhuma contradição entre units encontrada; dependências declaradas conferem com os imports. ✅
- Matriz code↔spec: contagem corrigida (24/27). Matriz de impacto: acrescentado o mapa módulo→unit. ✅
- Duas afirmações 🟡 promovidas a 🟢 após leitura do código das bibliotecas (QoS 0; varredura BLE). ✅
