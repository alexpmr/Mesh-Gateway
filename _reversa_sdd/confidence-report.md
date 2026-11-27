# Relatório de Confiança — mesh-gateway

> Gerado pelo Revisor (Reversa) em 2026-11-27 · nível completo · modo autônomo · revisão cruzada externa: não disponível nesta sessão

---

## Resumo Geral

| Nível | Quantidade | Percentual |
|-------|-----------|------------|
| 🟢 CONFIRMADO | 481 | 88% |
| 🟡 INFERIDO   | 37 | 7% |
| 🔴 LACUNA     | 26 | 5% |
| **Total**     | 544 | 100% |

**Confiança geral:** 92% (🟢 + metade dos 🟡)

A confiança é alta porque o projeto é pequeno (1.035 linhas), tem 35 testes automatizados e seis comportamentos suspeitos foram **confirmados por execução**. As lacunas concentram-se em decisões de produto e em comportamento com hardware real, que o código não pode responder.

---

## Por Spec

| Spec | 🟢 | 🟡 | 🔴 | Confiança |
|------|----|----|-----|-----------|
| `nucleo/` | 29 | 4 | 6 | 79% |
| `adaptadores/` | 38 | 5 | 4 | 86% |
| `linha-de-comando/` | 26 | 3 | 1 | 92% |
| `atualizacao/` | 26 | 3 | 1 | 92% |
| `firmware/` | 19 | 3 | 2 | 85% |
| `empacotamento/` | 28 | 2 | 4 | 85% |
| `adrs/` | 8 | 0 | 0 | 100% |
| `architecture.md` | 20 | 1 | 0 | 98% |
| `c4-components.md` | 12 | 0 | 0 | 100% |
| `c4-containers.md` | 7 | 0 | 0 | 100% |
| `c4-context.md` | 6 | 0 | 0 | 100% |
| `code-analysis.md` | 45 | 1 | 0 | 99% |
| `data-dictionary.md` | 55 | 1 | 1 | 97% |
| `dependencies.md` | 14 | 3 | 0 | 91% |
| `domain.md` | 50 | 4 | 4 | 90% |
| `erd-complete.md` | 6 | 0 | 0 | 100% |
| `inventory.md` | 25 | 1 | 0 | 98% |
| `permissions.md` | 23 | 4 | 1 | 89% |
| `state-machines.md` | 9 | 0 | 0 | 100% |
| `traceability/` | 26 | 0 | 1 | 96% |
| `user-stories/` | 9 | 2 | 1 | 83% |

> Marcadores contados por ocorrência nas specs, excluindo as linhas de legenda. Fluxogramas não levam marcador (derivados diretamente do código).

---

## Lacunas Pendentes 🔴

### `adaptadores/`
- **Limite real de bytes do MeshCore** após o prefixo do firmware — não está no código do gateway nem documentado na biblioteca.
  - Pergunta correspondente: `questions.md#pergunta-1`
- **Confiança no broker MQTT** (público ou privado) — define se falta autenticação de mensagem.
  - `questions.md#pergunta-7`

### `nucleo/`
- **Deduplicação entre canais** e **descarte de repetições legítimas** — comportamento confirmado, intenção desconhecida.
  - `questions.md#pergunta-2`, `questions.md#pergunta-6`
- **Perda em falha de envio** — sem retentativa por desenho; aceitação desconhecida.
  - `questions.md#pergunta-5`

### Domínio / privacidade
- **MQTT → rádio da mesma rede** — `questions.md#pergunta-3`
- **Conteúdo no log INFO** — `questions.md#pergunta-4`

### Verificação com hardware e distribuição
- **Placas e firmwares-alvo; nenhum teste com rádio real** — `questions.md#pergunta-8`
- **Imagem Docker nunca construída** (sem pergunta; tarefa TT-03 de `empacotamento/`).

---

## Recomendações

- [ ] **Corrigir A6** (tarefa MQTT morre em silêncio) — maior risco operacional; RF-16 de `adaptadores/`.
- [ ] Endurecer o prefixo anti-loop (A1–A3) e validar `origin` no MQTT — `nucleo/` T-02, `adaptadores/` T-04/T-06.
- [ ] Validar campos por tipo no `--check` (A5) — `linha-de-comando/` RF-11.
- [ ] Testar com um rádio de cada rede antes de usar em canal público (Q-08).
- [ ] Se o broker for compartilhado, adicionar autenticação de mensagem (Q-07, R-01).
- [ ] Fixar versões de PyInstaller, actions e imagem base (DT-06).
- [ ] Publicar a primeira release (tag `v0.3.0`) para validar CI, exe e autoatualização de ponta a ponta.

---

## Histórico de Reclassificações

Na revisão: as duas primeiras linhas. As linhas "suspeita → 🟢" são suspeitas do Arqueólogo confirmadas por execução antes de as specs serem escritas.

| De | Para | Afirmação | Evidência |
|----|------|-----------|-----------|
| 🟡 | 🟢 | Publicação MQTT usa QoS 0 | `aiomqtt/client.py` — `publish(..., qos: int = 0)` |
| 🟡 | 🟢 | MeshCore BLE sem `address` faz varredura | `meshcore/ble_cx.py` — "it will scan or connect based on the provided address" |
| suspeita | 🟢 | A1 autor com `]` quebra o prefixo | execução: `is_bridged("[MT:Ali]ce] oi") == False` |
| suspeita | 🟢 | A2 `origin` minúscula quebra o prefixo | execução: `is_bridged("[mt:Alice] oi") == False` |
| suspeita | 🟢 | A3 nome MeshCore com `": "` desloca autor | execução de `parse_channel_event` |
| suspeita | 🟢 | A4 corte com `max_bytes < 3` | execução: `format(2)` devolve o texto quase inteiro |
| suspeita | 🟢 | A5 `--check` aceita MeshCore sem `port` | execução de `build` |
| suspeita | 🟢 | A6 tarefa MQTT morre sem `failed` | execução: `KeyError('host')`, `failed.is_set() == False` |

---

## Avisos do modo autônomo

- Organização das specs: escolha **automática** → sugestão do Scout `module` (persistida em `.reversa/config.toml`).
- Agentes independentes pulados por não se aplicarem: Visor (sem interface), Data Master (sem banco), Design System (sem UI), Tracer (sem sistema acessível com rádios).
- OpenAPI não gerado: não há API HTTP.
- Verificação de regressão semântica: sem `_reversa_forward/`, nada a comparar (primeira extração).
- Nenhum arquivo fora de `.reversa/` e `_reversa_sdd/` foi alterado.
