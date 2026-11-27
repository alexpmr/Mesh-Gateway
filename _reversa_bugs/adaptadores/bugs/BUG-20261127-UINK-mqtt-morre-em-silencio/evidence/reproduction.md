# Cápsula de reprodução — BUG-20261127-UINK

| Item | Valor |
|---|---|
| Commit base | `604e73c` (branch `claude/mesh-gateway-inicial`) |
| Ambiente | Linux, Python 3.13.18, aiomqtt 2.5.1, pytest 9.2.0 |
| Onde | cópia de trabalho fora da árvore protegida (trava `allowLegacyEdits: false`) |
| Comando | `python -m pytest -q tests` com os testes de `fix/CHG-001.diff` aplicados |
| Exit code (vermelho) | 1 — 3 falharam, 35 passaram |
| Taxa | 3/3 execuções |
| Classificação | deterministic |

## Vermelho (testes novos, código original)

```
FAILED tests/test_gateway.py::test_mqtt_without_host_is_config_error - Failed: DID NOT RAISE ValueError
FAILED tests/test_gateway.py::test_mqtt_unexpected_error_sets_failed - TimeoutError (failed nunca sinalizado)
FAILED tests/test_gateway.py::test_mqtt_network_error_keeps_retrying - AttributeError: RECONNECT_SECONDS (constante introduzida pela correção)
Task exception was never retrieved ... MqttAdapter._run() ... RuntimeError: falha inesperada
3 failed, 35 passed in 4.76s
```

## Verde (testes + correção de `fix/CHG-002.diff`)

```
38 passed in 2.59s
config.example.yaml: OK (3 adaptador(es), 3 ponto(s) de entrada)
```

## Reprodução original (extração Reversa)

```
F) MQTT sem host: tarefa terminada? True | exceção: KeyError('host') | failed sinalizado? False
```
