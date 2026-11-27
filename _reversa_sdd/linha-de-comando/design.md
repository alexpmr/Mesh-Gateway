# Linha de comando e ciclo de vida, Design Técnico

## Interface

| Símbolo | Assinatura | Retorno | Observação |
|---------|-----------|---------|------------|
| `build` | `(cfg: dict)` | `(dict[str, Adapter], Router)` | `__main__.py:21-28` |
| `run` | `async (cfg: dict)` | `int` (código de saída) | cria `restart` e o `auto_update_loop` |
| `_run_loop` | `async (cfg, reconnect: float, restart: Event)` | `int` | `:44-82` |
| `find_config` | `(path: str | None)` | `str` | `:85-94` |
| `asyncio_run` | `(coro)` | resultado | `:97-103` |
| `_load` | `(path: str)` | `dict` | `sys.exit` em erro |
| `main_update`, `main_firmware` | `(argv: list[str])` | `None` (`sys.exit`) | parsers próprios |
| `main` | `()` | `None` | console script `mesh-gateway` |

## Fluxo Principal
1. `main`: se `argv[1] ∈ {update, firmware}`, configura log simples (`%(message)s`) e delega (`:144-147`).
2. Parser principal; log com data e nível; `update.cleanup_old_exe()` (`:149-162`).
3. `find_config` → `_load` → `build`; `--check` imprime OK e retorna (`:163-173`).
4. `asyncio_run(run(cfg))`; o retorno vira código de saída (`:176`).
5. `run`: `restart = Event()`; tarefa `auto_update_loop(cfg.update, restart)`; `_run_loop`; cancela o updater no fim (`:31-41`).
6. `_run_loop` (repete):
   1. `build(cfg)` de novo (objetos novos a cada tentativa);
   2. `start()` de cada adaptador em ordem, guardando os iniciados;
   3. `router.start()`; INFO "gateway ativo";
   4. `asyncio.wait([failed...] + [restart], FIRST_COMPLETED)`; cancela as esperas;
   5. `finally`: `router.stop()` e `stop()` dos iniciados (erros em DEBUG);
   6. `restart` → 3; `reconnect <= 0` → 1; senão `wait_for(restart.wait(), reconnect)` → 3 se disparar.

## Fluxos Alternativos
- **`ValueError`/`KeyError` no ciclo:** relançado como `ValueError("configuração inválida: ...")`, capturado em `main` → `sys.exit(mensagem)`.
- **Outras exceções no `start`:** ERROR "falha ao conectar: ..." e reconexão.
- **`KeyboardInterrupt`:** sai sem traceback.

## Dependências
- `adapters.create_adapter`, `router.Router`, `update` (`auto_update_loop`, `RESTART_EXIT_CODE`, `cleanup_old_exe`, `cli`), `firmware.cli` (import tardio), `yaml`, `argparse`, `socket`.

## Decisões de Design Identificadas

| Decisão | Evidência no código | Confiança |
|---------|---------------------|-----------|
| Reconstrução total a cada reconexão (sem reaproveitar conexões) | `__main__.py:46` | 🟢 |
| Um rádio caído reinicia todos (ADR-005) | `:54-57,65-71` | 🟢 |
| Subcomandos por despacho manual em `argv[1]` (mantém a CLI antiga compatível) | `:144-147` | 🟢 |
| Código 3 reservado para "reinicie após atualizar" | `update.py:40` | 🟢 |

## Estado Interno
Só local ao ciclo: `adapters`, `router`, `started`, `waits`, `restart`. Nada persistido.

## Observabilidade
- INFO: versão e caminho da configuração; "gateway ativo com N adaptador(es) e M rota(s)"; "reconectando em X s"; "reiniciando para usar a nova versão".
- ERROR: "falha ao conectar: ...".

## Riscos e Lacunas
- 🟡 `--check` aprova configurações que vão falhar ao iniciar (A5).
- 🟡 A configuração é lida uma vez; mudanças exigem reiniciar o processo (não há recarga).
