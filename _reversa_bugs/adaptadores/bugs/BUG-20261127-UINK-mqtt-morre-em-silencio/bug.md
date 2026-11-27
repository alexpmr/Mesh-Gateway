---
schema_version: 1
id: BUG-20261127-UINK
display_number: 1
title: Enlace MQTT morre em silêncio em falha que não é de rede
status: active
phase: awaiting-human
severity: high
priority: P1
created: 2026-11-27
updated: 2026-11-27
express: true

origin:
  type: inspection
  external_ref: {provider: reversa, id: "_reversa_sdd/code-analysis.md#8-achados-técnicos A6"}

area: integracao-internet
module: adaptadores
feature: enlace-mqtt
labels: []

visibility: normal
security_suspected: false

reproduction:
  classification: deterministic
  rate: "3/3"
  suspected_triggers: []

blocking:
  - kind: external
    reason: "Aguardando o usuário liberar mesh_gateway/** e tests/** em .reversa/reversa-config.json (allowLegacyEdits: false)"
    since: 2026-11-27

relationships: []

traceability:
  specs:
    - "_reversa_sdd/adaptadores/requirements.md#requisitos-funcionais RF-16"
    - "_reversa_sdd/adaptadores/requirements.md#requisitos-funcionais RF-12"
    - "_reversa_sdd/data-dictionary.md#type-mqtt (host obrigatório)"
    - "_reversa_sdd/state-machines.md#3-conexão-mqtt (estado Morta)"
  affected_code:
    - mesh_gateway/adapters/mqtt.py
    - mesh_gateway/__main__.py
  root_cause:
    state: confirmed
    hypothesis: "MqttAdapter._run só trata aiomqtt.MqttError; qualquer outra exceção termina a tarefa criada em start(), que ninguém aguarda, e failed nunca é sinalizado. O host obrigatório só é lido dentro dessa tarefa, então a falta dele também escapa da validação de build()/--check."
    causal_path:
      - "build() cria MqttAdapter sem validar host (mqtt.py:20-24)"
      - "start() dispara _run() em tarefa solta (mqtt.py:29-30)"
      - "_run() lê cfg['host'] → KeyError, ou outro erro inesperado (mqtt.py:38-47)"
      - "except captura só MqttError (mqtt.py:48) → tarefa morre"
      - "_run_loop espera apenas adapter.failed (__main__.py:54-57) → gateway segue sem MQTT"
    evidence:
      - {ref: evidence/reproduction.md, observation: "failed não sinalizado; KeyError('host') na tarefa"}
    code_refs:
      - {file: mesh_gateway/adapters/mqtt.py, symbol: "MqttAdapter._run", commit: 604e73c}
      - {file: mesh_gateway/adapters/mqtt.py, symbol: "MqttAdapter.__init__", commit: 604e73c}
  reproduction_tests:
    - tests/test_gateway.py::test_mqtt_without_host_is_config_error
    - tests/test_gateway.py::test_mqtt_unexpected_error_sets_failed
  regression_tests:
    - tests/test_gateway.py::test_mqtt_network_error_keeps_retrying
    - tests/test_gateway.py::test_check_example_config

spec_verdict: null   # recomendado: spec-correta (aguarda decisão do usuário)

change_set:
  - id: CHG-001
    kind: test
    artifact: tests/test_gateway.py
    purpose: dois testes de reprodução e um de regressão
    diff: fix/CHG-001.diff
  - id: CHG-002
    kind: code
    artifact: mesh_gateway/adapters/mqtt.py
    purpose: validar host na criação e sinalizar failed em exceção inesperada
    diff: fix/CHG-002.diff

change_risk:
  classification: baixa
  reasons:
    - "uma classe, 11 linhas; sem mudança no contrato MQTT nem em dados"
    - "comportamento de rede (MqttError) preservado e protegido por teste de regressão"
    - "reversível com um revert"

closure:
  policy: local-software
  satisfied: false
resolution_kind: null
---

# Enlace MQTT morre em silêncio em falha que não é de rede

## Summary
Se a tarefa do adaptador MQTT falhar com qualquer exceção que não seja `aiomqtt.MqttError` (por exemplo, `host` ausente na configuração), ela termina sem avisar o gateway. O processo continua rodando sem enlace de internet, e o único sinal é um "Task exception was never retrieved" do asyncio.

## Expected Behavior
- `host` é obrigatório para `type: mqtt` (`_reversa_sdd/data-dictionary.md`), então a falta dele deveria ser erro de configuração, acusado no `--check` e na partida.
- RF-16 de `_reversa_sdd/adaptadores/requirements.md`: "falha que não seja `MqttError` deve sinalizar `failed`", para o ciclo de vida registrar o erro e reconectar.

## Actual Behavior
A tarefa MQTT termina com a exceção; `failed` não é sinalizado; o gateway segue operando só com os rádios. `--check` aprova a configuração sem `host`.

## Steps to Reproduce
1. `config.yaml` com um adaptador `{type: mqtt}` sem `host` e uma rota que o use.
2. `mesh-gateway --check` → OK (deveria falhar).
3. `mesh-gateway` → "gateway ativo"; a tarefa MQTT morre com `KeyError: 'host'`; nada reconecta.

## Evidence
- `evidence/reproduction.md`

## Suspected Area
`mesh_gateway/adapters/mqtt.py` (`__init__`, `_run`).

## Acceptance Criteria
- `build()`/`--check` rejeitam MQTT sem `host` com mensagem clara.
- Exceção inesperada na tarefa MQTT sinaliza `failed` e é registrada no log com traceback.
- Queda de rede (`MqttError`) continua reconectando sem sinalizar `failed`.

## Traceability
- Specs: `adaptadores/requirements.md` RF-12 e RF-16; `data-dictionary.md` (host obrigatório); `state-machines.md` §3.
- Código afetado: `mesh_gateway/adapters/mqtt.py`, consequência em `mesh_gateway/__main__.py`.
- Testes: ver front matter.

## Resolution
_Pendente: change set pronto em `fix/`, aguardando a liberação da política de edição e a aprovação do usuário._

## Agent Notes
- Severidade `high` e prioridade `P1` assumidas na rota expressa (perda total do enlace sem aviso).
- Correção cirúrgica: não mexer no prefixo anti-loop nem em outros achados (A1–A5, A7) nesta passada.
- Debate multiagente disponível em `/reversa-debugger-debate`, dispensado pelo risco baixo.
