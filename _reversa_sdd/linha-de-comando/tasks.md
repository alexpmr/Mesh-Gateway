# Linha de comando e ciclo de vida, Tarefas de Implementação

## Pré-requisitos
- [ ] Units `nucleo` e `adaptadores` implementadas
- [ ] `update.auto_update_loop` e `RESTART_EXIT_CODE` (unit `atualizacao`)

## Tarefas

- [ ] T-01, `_load` e `find_config` com as mensagens de erro do contrato
  - Origem no legado: `mesh_gateway/__main__.py:85-114`
  - Critério de pronto: RF-03; ordem de busca de `contracts.md` §4
  - Confiança: 🟢

- [ ] T-02, `build` com validação da raiz e `gateway_id` padrão
  - Origem no legado: `mesh_gateway/__main__.py:21-28`
  - Critério de pronto: RF-04; acrescentar validação por tipo de adaptador (RF-11, A5)
  - Confiança: 🟢

- [ ] T-03, Ciclo de vida `run`/`_run_loop` com códigos 1 e 3
  - Origem no legado: `mesh_gateway/__main__.py:31-82`
  - Critério de pronto: RF-06, RF-07
  - Confiança: 🟢

- [ ] T-04, `asyncio_run` com SelectorEventLoop no Windows
  - Origem no legado: `mesh_gateway/__main__.py:97-103`
  - Critério de pronto: RF-08
  - Confiança: 🟢

- [ ] T-05, `main` com subcomandos, `--check`, `--version`, `-v`, limpeza do `.old`
  - Origem no legado: `mesh_gateway/__main__.py:117-180`
  - Critério de pronto: RF-01, RF-02, RF-05, RF-09, RF-10
  - Confiança: 🟢

## Tarefas de Teste

- [ ] TT-01, Reconexão após falha de início e após queda (`reconnect_seconds` pequeno)
- [ ] TT-02, `reconnect_seconds: 0` → código 1
- [ ] TT-03, `restart` durante operação → código 3
- [ ] TT-04, `--check` com `config.example.yaml` → OK
- [ ] TT-05 (novo), `--check` com MeshCore serial sem `port` deve falhar (após RF-11)

## Ordem Sugerida
1. T-01, T-02
2. T-03 (depende de `nucleo`, `adaptadores`, `atualizacao`)
3. T-04, T-05

## Lacunas Pendentes (🔴)
Nenhuma específica desta unit.
