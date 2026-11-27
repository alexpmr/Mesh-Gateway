# Atualização do gateway (OTA)

> Unit `atualizacao` · módulo legado `update` (`mesh_gateway/update.py`) · Redator (Reversa), 2026-11-27

## Visão Geral
Mantém o próprio Mesh Gateway atualizado a partir das Releases do GitHub: avisa de versões novas, e sob comando (ou automaticamente) baixa, confere e instala a versão nova, pedindo reinício ao supervisor.

## Responsabilidades
- Consultar a última release e comparar versões.
- Identificar o tipo de instalação (exe, pip, Docker).
- Aplicar a atualização com verificação de integridade (exe) e rollback.
- Rodar verificação periódica e sinalizar reinício.
- Oferecer o subcomando `update`.

## Regras de Negócio
- RN-20: só versão estritamente maior, da release `latest` (sem rascunho/pré-release) 🟢
- RN-21: exe trocado só se SHA-256 do zip = valor no `SHA256SUMS` da mesma release; o antigo fica `.old` até a próxima partida 🟢
- RN-22: Docker nunca se autoatualiza 🟢
- RN-23: padrão `notify: true`, `auto: false`, `check_hours: 24` (mínimo efetivo 1 h) 🟢
- RN-24: após autoatualizar, pedir reinício (código 3) 🟢
- Repositório 404 → "ainda não tem nenhuma release publicada" 🟢
- Tag precisa ser `vN(.N)*`; outra forma → erro 🟢

## Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | `parse_version("v1.2.10") == (1,2,10)`; comparação numérica | Must | `0.2 < 0.10` |
| RF-02 | `latest_release(repo)` via `GET /repos/{repo}/releases/latest` com `User-Agent` próprio e timeout 30 s | Must | Servidor falso nos testes |
| RF-03 | `check(repo)` → release mais nova ou `None` | Must | `test_check_newer_and_same` |
| RF-04 | `install_kind()`: `exe` se `sys.frozen`; `docker` se `/.dockerenv`; senão `pip` | Must | — |
| RF-05 | `apply_exe`: exige assets `mesh-gateway-windows.zip` e `SHA256SUMS`; confere hash; extrai `mesh-gateway.exe`; `atual → .old`, `novo → atual`; desfaz em erro | Must | `test_apply_exe_*` |
| RF-06 | `apply_pip`: `python -m pip install --upgrade --quiet https://github.com/{repo}/archive/refs/tags/{tag}.zip`; erro → `UpdateError` com stderr | Must | `test_apply_pip_command` |
| RF-07 | `auto_update_loop`: desliga se `notify` e `auto` falsos; Docker ignora `auto`; erros logados em INFO | Must | `test_auto_update_requests_restart`, `test_notify_only_does_not_apply` |
| RF-08 | `cleanup_old_exe` remove o `.old` (só exe) | Should | — |
| RF-09 | CLI `update [--check] [--repo]` com mensagens de versão instalada/última | Must | Ver unit `linha-de-comando` |

## Requisitos Não Funcionais

| Tipo | Requisito inferido | Evidência no código | Confiança |
|------|--------------------|---------------------|-----------|
| Integridade | SHA-256 no caminho exe | `update.py:121` | 🟢 |
| Segurança | Sem assinatura; pip sem hash | `update.py:113-150` | 🟢 (R-02, R-03) |
| Disponibilidade | Falha de rede não afeta o gateway | `update.py:199-202` | 🟢 |
| Carga na API | 1 consulta por `check_hours` (≥ 1 h); limite anônimo do GitHub é 60/h | `update.py:202` | 🟢 |
| Atomicidade | Troca por `os.replace` com rollback; diretório temporário na mesma pasta | `update.py:127-142` | 🟢 |

## Critérios de Aceitação

```gherkin
Dado a versão 0.2.0 instalada e a release v0.3.0 publicada
Quando roda mesh-gateway update --check
Então informa que há versão nova e não altera nada

Dado um exe e uma release cujo SHA256SUMS não confere com o zip
Quando roda mesh-gateway update
Então falha com "não confere" e o exe continua o mesmo

Dado update.auto = true numa instalação pip
Quando sai uma versão nova
Então o pip instala a tag e o gateway termina com código 3

Dado o gateway dentro do Docker
Quando roda mesh-gateway update
Então recusa e orienta a gerar a imagem de novo
```

## Prioridade (MoSCoW)

| Requisito | MoSCoW | Justificativa |
|-----------|--------|---------------|
| RF-01 a RF-05, RF-07, RF-09 | Must | Pedido explícito do usuário (OTA) |
| RF-06 | Must | Instalações Linux |
| RF-08 | Should | Limpeza |

## Rastreabilidade de Código

| Arquivo | Função / Classe | Cobertura |
|---------|-----------------|-----------|
| `mesh_gateway/update.py` | todas | 🟢 |
| `tests/test_update.py` | 10 testes de update | 🟢 |
