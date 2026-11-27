# Núcleo (mensagem, rotas, deduplicação e limite de envio)

> Unit `nucleo` · módulo legado `core` (`mesh_gateway/message.py`, `mesh_gateway/router.py`) · Redator (Reversa), 2026-11-27

## Visão Geral
Decide para onde vai cada mensagem de texto recebida por qualquer adaptador, evita loops e repetições e protege o tempo no ar das redes de destino com um limite de envio por adaptador. Não conhece rádios nem MQTT: trabalha só com `Message` e com o contrato `Adapter`.

## Responsabilidades
- Representar a mensagem (`origin`, `sender`, `text`) e formatá-la para rádio com prefixo e corte em bytes.
- Reconhecer texto que já passou por um gateway (prefixo de ponte).
- Converter as rotas da configuração numa tabela origem → destinos.
- Descartar mensagens repetidas dentro de uma janela de tempo.
- Enfileirar uma cópia por destino e liberar as filas respeitando o limite de envio.

## Regras de Negócio
- RN-03: texto que começa com `^\[[A-Z]{2,4}:[^\]]*\] ` é considerado já repassado 🟢
- RN-04: formato de rádio `"[<origin>:<sender>] <text>"` 🟢
- RN-07: corte em `max_bytes` bytes UTF-8, terminando em `…`, sem partir caractere multibyte 🟢
- RN-08: rota em lista = grupo bidirecional; `{from, to}` = mão única; destinos repetidos e auto-laço eliminados; rotas sobrepostas somadas 🟢
- RN-09: sem rota para `(adaptador, canal)` → ignora (antes da deduplicação) 🟢
- RN-10: mesma `(origin, sender, text)` vista há menos de `dedup_seconds` (padrão 60) → descarta, independente de canal/adaptador 🟢 · intenção entre canais 🔴 Q-02
- RN-13: limites padrão por tipo — rádios 10/min, rajada 3, fila 20; MQTT sem limite, fila 200; chaves do adaptador sobrescrevem 🟢
- RN-14: fila cheia → descarta a mensagem **nova**, conta e avisa no log 🟢
- RN-15: falha de envio não é repetida 🟢 · aceitável? 🔴 Q-05

## Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | `Message` imutável e hashable com `origin`, `sender`, `text` | Must | Pode ser chave de dicionário; atribuição levanta erro |
| RF-02 | `Message.format(max_bytes)` produz `[o:s] t`; se exceder, corta em `max_bytes-3` bytes e acrescenta `…` | Must | `len(format(n).encode()) <= n` para `n >= 3`; texto curto inalterado |
| RF-03 | `is_bridged(text)` reconhece o prefixo de ponte só no início | Must | `"[MC:Bob] oi"` → verdadeiro; `"oi [MC:Bob]"` e `"[nota] oi"` → falso |
| RF-04 | `parse_routes` aceita lista de pontos e mapa `{from, to}` (valores escalar ou lista) | Must | Tabelas esperadas nos exemplos da seção Critérios |
| RF-05 | `parse_routes` rejeita: `routes` ausente/vazia/não lista; ponto sem `:` ou canal vazio; adaptador inexistente; outra forma | Must | `ValueError` citando "rota N" |
| RF-06 | `Router.handle` ignora sem rota, ignora duplicada, senão enfileira uma cópia em cada destino | Must | Testes de encaminhamento e deduplicação |
| RF-07 | Deduplicação com expiração por tempo monotônico, removendo do mais antigo | Must | Mensagem igual após `dedup_seconds` volta a passar |
| RF-08 | `Outbox` com balde de fichas: capacidade `max(1, burst)`, taxa `max_per_minute/60`, começa cheio; `max_per_minute = 0` desliga | Must | 4 mensagens com 600/min e burst 2 levam ~0,2 s |
| RF-09 | Fila limitada a `max(1, queue_size)`; cheia → descarta nova, incrementa `dropped`, log WARNING | Must | queue 2, 5 mensagens sem consumir → 2 na fila, 3 descartadas |
| RF-10 | Exceção em `send` é logada e a fila continua | Must | Destino que falha não impede os outros nem as próximas |
| RF-11 | `start()` cria uma tarefa por outbox; `stop()` cancela e aguarda; `drain()` espera esvaziar | Must | Sem tarefas pendentes após `stop()` |

## Requisitos Não Funcionais

| Tipo | Requisito inferido | Evidência no código | Confiança |
|------|--------------------|---------------------|-----------|
| Disponibilidade da rede de rádio | Teto de transmissões por rádio mesmo sob abuso | `router.py:17-21,95-105` | 🟢 |
| Memória | Filas e cache limitados (cache expira por tempo) | `router.py:82,153` | 🟢 / cache sem teto de tamanho 🟡 |
| Concorrência | Acesso só pelo laço asyncio, sem locks | `router.py` inteiro | 🟢 |
| Observabilidade | Log INFO por mensagem roteada com autor e texto | `router.py:164` | 🟢 · privacidade 🔴 Q-04 |

## Critérios de Aceitação

```gherkin
Dado as rotas [[mt:0, mc:0, net:pub]]
Quando chega "oi" de Alice em mt:0
Então uma cópia vai para mc:0 e outra para net:pub, e nada volta para mt:0

Dado a rota {from: mc:0, to: [mt:1, net:x]}
Quando chega uma mensagem em mt:1
Então ela é ignorada

Dado dedup_seconds = 60
Quando a mesma Message chega duas vezes em 10 s
Então só a primeira é enfileirada

Dado um adaptador com max_per_minute 1, burst 1, queue_size 2 e filas paradas
Quando chegam 5 mensagens
Então 2 ficam na fila e dropped = 3

Dado um destino cujo send levanta exceção
Quando duas mensagens são roteadas para ele e para outro destino
Então o outro destino recebe as duas
```

## Prioridade (MoSCoW)

| Requisito | MoSCoW | Justificativa |
|-----------|--------|---------------|
| RF-02, RF-03 (formato e anti-loop) | Must | Sem eles há loop entre gateways |
| RF-04 a RF-07 (rotas, dedup) | Must | Caminho de toda mensagem |
| RF-08, RF-09 (limite e fila) | Must | Protege redes públicas |
| RF-10, RF-11 | Must | Resiliência e ciclo de vida |

## Rastreabilidade de Código

| Arquivo | Função / Classe | Cobertura |
|---------|-----------------|-----------|
| `mesh_gateway/message.py` | `BRIDGE_PREFIX`, `Message`, `is_bridged` | 🟢 |
| `mesh_gateway/router.py` | `DEFAULT_LIMITS`, `parse_routes`, `Outbox`, `Router` | 🟢 |
| `tests/test_gateway.py` | testes de formato, rotas, dedup, limite, fila | 🟢 |
