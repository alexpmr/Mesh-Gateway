# Atualização do gateway, Design Técnico

## Interface

| Símbolo | Assinatura | Retorno | Observação |
|---------|-----------|---------|------------|
| `DEFAULT_REPO`, `API` | `"alexpmr/Mesh-Gateway"`, `"https://api.github.com"` | — | `update.py:35-36` |
| `WINDOWS_ASSET`, `SUMS_ASSET`, `EXE_NAME` | `mesh-gateway-windows.zip`, `SHA256SUMS`, `mesh-gateway.exe` | — | contrato com o CI |
| `RESTART_EXIT_CODE`, `TIMEOUT` | `3`, `30` | — | — |
| `Release` | `(tag, version, assets: dict[nome, url], url)` | — | dataclass |
| `latest_release` | `(repo=DEFAULT_REPO, api=API)` | `Release` | `UpdateError` |
| `check` | `(repo, api)` | `Release | None` | — |
| `apply_exe` | `(rel, exe_path=None)` | `None` | `exe_path` padrão `sys.executable` |
| `apply_pip` | `(rel, repo)` | `None` | subprocesso |
| `apply` | `(rel, repo)` | `None` | escolhe pelo `install_kind` |
| `auto_update_loop` | `async (cfg: dict, restart: Event)` | `None` | tarefa longa |
| `cli` | `(args)` | `int` | subcomando |

## Fluxo Principal (exe)
1. `latest_release` → `Release` com mapa de assets.
2. Versão maior? senão encerra.
3. Baixa o zip e o `SHA256SUMS` (`_get`, timeout 30 s).
4. `_expected_sha256`: linha `"<hash>  <nome>"` (aceita `*nome`); compara com `sha256(zip)`.
5. Em `TemporaryDirectory(dir=pasta_do_exe)`: grava o zip, extrai só `mesh-gateway.exe`.
6. Remove `.old` antigo; `os.replace(atual, atual.old)`; `os.replace(novo, atual)`; em erro, `os.replace(.old, atual)` e relança.
7. Próxima partida: `cleanup_old_exe` apaga o `.old`.

## Fluxos Alternativos
- **404:** "nenhuma release publicada".
- **Outro HTTP/rede:** "não foi possível consultar ...".
- **Asset faltando:** "a release vX não tem o arquivo ...".
- **Zip sem o exe:** erro, nada alterado.
- **pip:** comando único; stderr no erro.
- **Docker:** recusa.
- **Modo automático:** `check` e `apply` em `to_thread`; sucesso → `restart.set()` e fim da tarefa; falha → INFO e dorme `check_hours`.

## Dependências
- Biblioteca padrão: `urllib.request`, `hashlib`, `zipfile`, `tempfile`, `subprocess`, `json`, `re`.
- Contrato com `packaging` (nomes dos assets, formato do `SHA256SUMS`).
- Ciclo de vida (`restart`) na unit `linha-de-comando`.

## Decisões de Design Identificadas

| Decisão | Evidência no código | Confiança |
|---------|---------------------|-----------|
| Renomear o exe em uso (o Windows permite renomear, não sobrescrever) | `update.py:133-137` | 🟢 |
| Temporário na mesma pasta para `os.replace` ser no mesmo volume | `update.py:127` | 🟢 |
| pip a partir do zip da tag (não exige git) | `update.py:146` | 🟢 |
| Reinício delegado ao supervisor (código 3) em vez de re-exec | `update.py:40` | 🟢 |
| Só a API `latest` (ignora pré-releases) | `update.py:84` | 🟢 |

## Estado Interno
Nenhum persistente além do arquivo `.old` temporário. 🟢

## Observabilidade
- WARNING "nova versão disponível: vX (atual Y). Rode: mesh-gateway update  URL".
- INFO ao encontrar, ao atualizar e quando a verificação falha.

## Riscos e Lacunas
- 🟡 Sem assinatura criptográfica (R-03); integridade depende da conta GitHub.
- 🟡 `apply_pip` sem hash (R-02).
- 🟡 Sob systemd com `DynamicUser` o venv não é gravável; autoatualização falha (documentado no README).
