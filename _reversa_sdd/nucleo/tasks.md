# Núcleo, Tarefas de Implementação

## Pré-requisitos
- [ ] Contrato `Adapter` disponível (unit `adaptadores`, T-01)
- [ ] Python ≥ 3.10 com `asyncio`

## Tarefas

- [ ] T-01, Implementar `Message` imutável e `format(max_bytes)` com corte seguro em UTF-8 e `…`
  - Origem no legado: `mesh_gateway/message.py:12-24`
  - Critério de pronto: RF-01, RF-02; validar `max_bytes >= 4` (corrige A4)
  - Confiança: 🟢

- [ ] T-02, Implementar `BRIDGE_PREFIX` e `is_bridged`
  - Origem no legado: `mesh_gateway/message.py:9,27-28`
  - Critério de pronto: RF-03; decidir tratamento de `]` no autor e normalização de `origin` (A1, A2)
  - Confiança: 🟢 (regra) / 🟡 (endurecimento)

- [ ] T-03, Implementar `parse_routes` com as duas formas, mescla e mensagens de erro numeradas
  - Origem no legado: `mesh_gateway/router.py:24-66`
  - Critério de pronto: RF-04, RF-05
  - Confiança: 🟢

- [ ] T-04, Implementar `Outbox` (balde de fichas, fila limitada, drop-newest, isolamento de exceção)
  - Origem no legado: `mesh_gateway/router.py:69-116`
  - Critério de pronto: RF-08 a RF-10
  - Confiança: 🟢

- [ ] T-05, Implementar `Router` (limites padrão por tipo, deduplicação temporal, `handle`, `start/stop/drain`)
  - Origem no legado: `mesh_gateway/router.py:17-21,119-167`
  - Critério de pronto: RF-06, RF-07, RF-11
  - Confiança: 🟢

## Tarefas de Teste

- [ ] TT-01, Formato e corte, incluindo texto multibyte (`"ç" * 100`, limite 20)
- [ ] TT-02, Prefixo: casos positivo, no meio do texto, colchete sem `XX:`
- [ ] TT-03, Rotas bidirecionais, mão única, mescla sem duplicata, formas inválidas
- [ ] TT-04, Encaminhamento + deduplicação + sem rota
- [ ] TT-05, Falha de envio isolada
- [ ] TT-06, Limite de envio (tempo total) e fila cheia (`dropped`)
- [ ] TT-07, Limites padrão por `type`
- [ ] TT-08 (novo), Autor com `]` e `origin` minúscula não devem gerar loop (após T-02)

## Ordem Sugerida
1. T-01, T-02 (sem dependências)
2. T-03 (precisa do contrato `Adapter` só para `name in adapters`)
3. T-04, depois T-05

## Lacunas Pendentes (🔴)
- Q-02 deduplicação entre canais · Q-05 retentativa · Q-06 repetições legítimas
