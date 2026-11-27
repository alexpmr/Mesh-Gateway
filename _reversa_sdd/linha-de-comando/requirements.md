# Linha de comando e ciclo de vida

> Unit `linha-de-comando` · módulo legado `cli` (`mesh_gateway/__main__.py`, `__init__.py`) · Redator (Reversa), 2026-11-27

## Visão Geral
Ponto de entrada do programa. Lê a configuração, monta adaptadores e roteador, mantém o gateway em operação reconectando os rádios quando caem, e despacha os subcomandos `update` e `firmware`. Define os códigos de saída que os supervisores (systemd, NSSM, `iniciar.bat`) usam.

## Responsabilidades
- Interpretar argumentos e subcomandos.
- Localizar e carregar `config.yaml`; validar a estrutura raiz.
- Executar o ciclo conectar → operar → reconectar.
- Integrar a autoatualização (pedido de reinício).
- Ajustar o laço de eventos no Windows.

## Regras de Negócio
- RN-16: queda ou falha de conexão de um rádio → para tudo, espera `reconnect_seconds` (15) e recomeça; `0` → sai com 1 🟢
- RN-18: `ValueError`/`KeyError` durante o ciclo = configuração inválida → sai com mensagem 🟢
- RN-19: sem `-c`: `./config.yaml`, depois `config.yaml` ao lado do executável (ou do script) 🟢
- RN-24: pedido de reinício da autoatualização → sai com 3, inclusive durante a espera de reconexão 🟢
- `gateway_id` padrão = hostname da máquina 🟢
- `--check` só valida a estrutura e importa as bibliotecas; não valida campos por tipo (A5) 🟢

## Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | `mesh-gateway [-c ARQ] [-v] [--check] [--version]` | Must | `--version` imprime `mesh-gateway 0.3.0` |
| RF-02 | `mesh-gateway update ...` e `mesh-gateway firmware ...` despachados antes do parser principal | Must | Ver `contracts.md` |
| RF-03 | Config ausente → mensagem pedindo copiar `config.example.yaml`; YAML inválido → mensagem com erro; arquivo vazio = `{}` | Must | Saída ≠ 0 com texto |
| RF-04 | `build`: exige `adapters` (mapa não vazio) e `routes` válidas; cria adaptadores e roteador | Must | `ValueError` com descrição |
| RF-05 | `--check`: `build` + `preload` de cada adaptador; imprime `"<arq>: OK (N adaptador(es), M ponto(s) de entrada)"` | Must | Código 0 com o exemplo |
| RF-06 | Ciclo de vida com início sequencial, espera do primeiro `failed`/`restart`, parada de tudo e reconexão | Must | Testes `test_reconnects_after_radio_failure`, `test_no_reconnect_exits_1` |
| RF-07 | Autoatualização em tarefa paralela; `restart` → código 3 | Must | `test_gateway_exits_with_restart_code` |
| RF-08 | Windows: `SelectorEventLoop` (3.12+: `loop_factory`; antes: policy) | Must | MQTT funcional no Windows |
| RF-09 | `Ctrl+C` encerra sem traceback | Should | — |
| RF-10 | Remover `mesh-gateway.exe.old` na partida | Should | Ver unit `atualizacao` |
| RF-11 | `--check` deveria validar campos obrigatórios por tipo de adaptador | Should | **Não implementado** (A5, DT-01) |

## Requisitos Não Funcionais

| Tipo | Requisito inferido | Evidência no código | Confiança |
|------|--------------------|---------------------|-----------|
| Disponibilidade | Reconexão automática sem supervisor | `__main__.py:44-82` | 🟢 |
| Portabilidade | Linux, Windows, macOS, frozen exe | `__main__.py:90,97-103` | 🟢 / macOS 🟡 |
| Operabilidade | Códigos de saída estáveis para supervisores | `update.py:40`, `__main__.py:75` | 🟢 |
| Observabilidade | Formato de log `data nível módulo: mensagem`; `-v` = DEBUG | `__main__.py:158-161` | 🟢 |

## Critérios de Aceitação

```gherkin
Dado um config.yaml válido com um rádio que não conecta e reconnect_seconds = 15
Quando o gateway roda
Então ele loga "falha ao conectar", espera 15 s e tenta de novo, indefinidamente

Dado reconnect_seconds = 0
Quando um rádio cai
Então o processo termina com código 1

Dado update.auto = true e uma release mais nova
Quando a atualização é instalada
Então o processo termina com código 3

Dado um config.yaml sem a seção adapters
Quando roda mesh-gateway --check
Então termina com código ≠ 0 e a mensagem "a configuração precisa de uma seção 'adapters'..."

Dado nenhum -c e o config.yaml só ao lado do .exe
Quando o .exe é aberto com dois cliques
Então essa configuração é usada
```

## Prioridade (MoSCoW)

| Requisito | MoSCoW | Justificativa |
|-----------|--------|---------------|
| RF-01 a RF-07 | Must | Caminho de execução |
| RF-08 | Must | Sem ele o MQTT falha no Windows |
| RF-09, RF-10, RF-11 | Should | Qualidade de operação |

## Rastreabilidade de Código

| Arquivo | Função / Classe | Cobertura |
|---------|-----------------|-----------|
| `mesh_gateway/__main__.py` | `build`, `run`, `_run_loop`, `find_config`, `asyncio_run`, `_load`, `main_update`, `main_firmware`, `main` | 🟢 |
| `mesh_gateway/__init__.py` | `__version__` | 🟢 |
| `packaging/windows/entry.py` | entrada do exe | 🟢 |
