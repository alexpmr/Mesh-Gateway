# Atualização do gateway, Tarefas de Implementação

## Pré-requisitos
- [ ] CI publica `mesh-gateway-windows.zip` e `SHA256SUMS` nas releases (unit `empacotamento`)
- [ ] `__version__` no pacote

## Tarefas

- [ ] T-01, Versões, `Release`, `latest_release` e `check` com tratamento de 404
  - Origem no legado: `mesh_gateway/update.py:48-102`
  - Critério de pronto: RF-01 a RF-03
  - Confiança: 🟢

- [ ] T-02, `install_kind`
  - Origem no legado: `mesh_gateway/update.py:67-72`
  - Critério de pronto: RF-04
  - Confiança: 🟢

- [ ] T-03, `apply_exe` com conferência SHA-256, troca e rollback; `cleanup_old_exe`
  - Origem no legado: `mesh_gateway/update.py:105-142,164-170`
  - Critério de pronto: RF-05, RF-08
  - Confiança: 🟢

- [ ] T-04, `apply_pip` e `apply`
  - Origem no legado: `mesh_gateway/update.py:145-161`
  - Critério de pronto: RF-06; considerar verificação de hash (R-02)
  - Confiança: 🟢

- [ ] T-05, `auto_update_loop`
  - Origem no legado: `mesh_gateway/update.py:173-202`
  - Critério de pronto: RF-07
  - Confiança: 🟢

- [ ] T-06, `cli`
  - Origem no legado: `mesh_gateway/update.py:205-225`
  - Critério de pronto: RF-09
  - Confiança: 🟢

## Tarefas de Teste

- [ ] TT-01, Servidor HTTP local imitando a API e os downloads
- [ ] TT-02, Versão maior / igual; repositório sem release
- [ ] TT-03, Troca do exe e preservação do `.old`; hash errado não altera nada
- [ ] TT-04, Comando pip montado corretamente; Docker recusado
- [ ] TT-05, Modo automático pede reinício; modo aviso não aplica
- [ ] TT-06 (novo), Teste real no Windows com release publicada

## Ordem Sugerida
T-01 → T-02 → T-03/T-04 → T-05 → T-06

## Lacunas Pendentes (🔴)
Nenhuma; riscos de segurança registrados em `permissions.md`.
