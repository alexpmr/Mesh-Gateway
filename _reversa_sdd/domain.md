# Domínio — mesh-gateway

> Gerado pelo Detetive (Reversa) em 2026-11-27. Escala: 🟢 CONFIRMADO · 🟡 INFERIDO · 🔴 LACUNA
> Fontes: código (commit `88bbe01`), mensagens de commit, `README.md`, `config.example.yaml`. Sem TODO/FIXME no código.

## 1. Propósito de negócio

Permitir que usuários de duas redes LoRa incompatíveis — **Meshtastic** e **MeshCore** — conversem nos mesmos canais de texto, seja por um gateway com um rádio de cada rede, seja por vários gateways ligados pela internet. 🟢 (README, commit `ef6b2e9`)

Público presumido: radioamadores e comunidades mesh que operam nós próprios, muitas vezes em canais públicos compartilhados. 🟡

## 2. Glossário

| Termo | Definição |
|---|---|
| **Gateway** | Uma instância do processo `mesh-gateway`, com seu `config.yaml` e seus rádios. Identificado por `gateway_id`. 🟢 |
| **Rede / malha (mesh)** | Conjunto de nós LoRa que trocam pacotes por rádio, com saltos. Aqui: Meshtastic ou MeshCore. 🟢 |
| **Nó** | Rádio LoRa com firmware de uma das redes. O gateway usa um nó local de cada rede como "modem". 🟢 |
| **Companion** | Firmware MeshCore que expõe o rádio a um aplicativo por USB, TCP ou BLE; único modo suportado. 🟢 |
| **Adaptador** | Conexão do gateway com uma rede: rádio Meshtastic, rádio MeshCore ou broker MQTT. 🟢 |
| **Canal** | No rádio, índice do canal configurado (0 = primário). No MQTT, um nome livre que vira sufixo do tópico. 🟢 |
| **Ponto** | Par `adaptador:canal`, unidade das rotas. 🟢 |
| **Rota** | Ligação entre pontos: grupo bidirecional (lista) ou mão única (`from`/`to`). 🟢 |
| **Mensagem repassada / ponte** | Mensagem que o gateway reescreveu numa rede de destino, com o prefixo `[MT:autor]` ou `[MC:autor]`. 🟢 |
| **Prefixo de ponte** | `[<origem>:<autor>] `; identifica a origem para quem lê e evita loops. 🟢 |
| **Origem** | `MT` (Meshtastic) ou `MC` (MeshCore). 🟢 |
| **Enlace MQTT** | Ligação entre gateways por um broker MQTT compartilhado, num `topic` comum. 🟢 |
| **Eco** | Mensagem MQTT que o próprio gateway publicou e recebe de volta pela assinatura `topic/#`. 🟢 |
| **Deduplicação** | Descarte de mensagem idêntica (origem, autor, texto) vista há menos de `dedup_seconds`. 🟢 |
| **Outbox / fila de saída** | Fila por adaptador com limite de mensagens por minuto (balde de fichas). 🟢 |
| **Tempo no ar (airtime)** | Tempo que um rádio ocupa o canal LoRa ao transmitir; recurso escasso e compartilhado, motivo do limite de envio. 🟡 (README) |
| **Release** | Versão publicada no GitHub com `mesh-gateway-windows.zip` e `SHA256SUMS`, usada pela autoatualização. 🟢 |
| **OTA** | Atualização sem cabo: do próprio gateway (via release) ou do firmware do rádio (Wi-Fi/DFU). 🟢 |
| **DFU** | Modo de atualização de placas nRF52; o rádio aparece como unidade USB para receber o `.uf2`. 🟢 |

## 3. Regras de negócio

### Repasse de mensagens

| ID | Regra | Fonte | Conf. |
|---|---|---|---|
| RN-01 | Só **mensagens de texto em canal** (broadcast) são repassadas; mensagens diretas, posição e telemetria nunca. | `meshtastic.py:21`, `meshcore.py:43`, README | 🟢 |
| RN-02 | Mensagens enviadas pelo **próprio nó** do gateway não são repassadas. | `meshtastic.py:21` | 🟢 |
| RN-03 | Texto recebido por rádio que já começa com o prefixo de ponte **não é repassado** (evita loop entre gateways que se ouvem). | `message.py:9`, `meshtastic.py:23`, `meshcore.py:19` | 🟢 |
| RN-04 | A mensagem repassada por rádio sempre leva `[origem:autor] `; no MQTT ela viaja sem prefixo, em campos separados. | `message.py:20`, `mqtt.py:71` | 🟢 |
| RN-05 | O autor no Meshtastic é o nome longo do nó, senão o curto, senão o id `!xxxxxxxx`. | `meshtastic.py:25-27` | 🟢 |
| RN-06 | O autor no MeshCore é o texto antes do primeiro `": "`; sem separador o autor é `?`. | `meshcore.py:16-18` | 🟢 |
| RN-07 | Textos longos são cortados no limite de bytes de cada rede (200 Meshtastic, 130 MeshCore) com `…`. | `message.py:18-24` | 🟢 · limite real do MeshCore 🔴 Q-01 |
| RN-08 | Uma rota em lista liga todos os pontos nos dois sentidos; `{from, to}` só num sentido; rotas sobrepostas se somam sem duplicar destinos. | `router.py:37-66` | 🟢 |
| RN-09 | Mensagem que chega a um ponto sem rota é ignorada silenciosamente. | `router.py:161-163` | 🟢 |
| RN-10 | A mesma mensagem (origem, autor e texto) recebida de novo em menos de `dedup_seconds` (60 s) é descartada, **qualquer que seja o canal ou adaptador de entrada**. | `router.py:150-158` | 🟢 · intenção quanto a canais diferentes 🔴 Q-02 |
| RN-11 | Mensagens recebidas pelo MQTT são repassadas a **todos** os destinos da rota, inclusive a um rádio da mesma rede de origem (ex.: MC remoto → MC local). | `router.py:160-167` | 🟢 · intencional? 🟡 Q-03 |
| RN-12 | Um gateway ignora no MQTT o que ele mesmo publicou (`gw == gateway_id`); por isso `gateway_id` deve ser único por gateway. | `mqtt.py:57`, `config.example.yaml` | 🟢 |

### Proteção do tempo no ar

| ID | Regra | Fonte | Conf. |
|---|---|---|---|
| RN-13 | Cada rádio transmite no máximo 10 mensagens por minuto, com rajada de 3; o MQTT não tem limite. Configurável por adaptador. | `router.py:17-21`, commit `1662abd` | 🟢 |
| RN-14 | O excesso espera em fila (20 nos rádios, 200 no MQTT); com a fila cheia, a **mensagem nova** é descartada e contada. | `router.py:86-93` | 🟢 |
| RN-15 | Falha ao transmitir não é repetida; a mensagem é perdida e o erro vai para o log. | `router.py:113-114` | 🟢 · aceitável? 🔴 Q-05 |

### Operação

| ID | Regra | Fonte | Conf. |
|---|---|---|---|
| RN-16 | Se um rádio cair ou não conectar, todos os adaptadores são reiniciados juntos após `reconnect_seconds` (15 s); `0` faz o processo encerrar com código 1. | `__main__.py:44-82` | 🟢 |
| RN-17 | A queda do broker MQTT não derruba o gateway; ele tenta de novo a cada 5 s e guarda até 200 mensagens. | `mqtt.py:36-50,24` | 🟢 |
| RN-18 | Erro de configuração (`ValueError`/`KeyError`) encerra o processo em vez de tentar de novo. | `__main__.py:61-62` | 🟢 |
| RN-19 | Sem `-c`, o `config.yaml` é procurado na pasta atual e depois ao lado do executável. | `__main__.py:85-94` | 🟢 |

### Atualizações

| ID | Regra | Fonte | Conf. |
|---|---|---|---|
| RN-20 | O gateway só se atualiza para uma versão **estritamente maior** que a instalada, vinda da última release publicada (sem rascunhos nem pré-releases). | `update.py:81-102` | 🟢 |
| RN-21 | No Windows, o executável só é trocado se o SHA-256 do download conferir com o `SHA256SUMS` da mesma release; o anterior fica como `.old` até a próxima partida. | `update.py:113-142,164` | 🟢 |
| RN-22 | Dentro do Docker o gateway nunca se atualiza sozinho. | `update.py:155` | 🟢 |
| RN-23 | Por padrão o gateway só **avisa** de versão nova (a cada 24 h); instalar sozinho exige `update.auto: true`. | `update.py:173-202` | 🟢 |
| RN-24 | Depois de se atualizar sozinho, o gateway encerra com código 3 para o supervisor reiniciá-lo. | `update.py:40`, `__main__.py:72-74` | 🟢 |
| RN-25 | OTA de firmware só para Meshtastic: ESP32 por Wi-Fi (firmware ≥ 2.7.18, conexão TCP) ou nRF52 por DFU. MeshCore só pelo flasher web. | `firmware.py` | 🟢 |
| RN-26 | O gateway precisa estar parado durante a atualização de firmware (o rádio aceita um cliente por vez). | `firmware.py:1-20,52-54` | 🟢 (aviso) · não é imposto pelo código 🟡 |

## 4. Restrições e premissas

- O gateway **não** decodifica LoRa: depende de um rádio de cada rede com firmware próprio. 🟢
- Rádios Meshtastic e MeshCore no mesmo gateway costumam operar na mesma faixa; recomenda-se afastar as antenas. 🟢 (README)
- Nenhum estado sobrevive a reinício (dedup, filas e contadores em memória). 🟢
- Não há autenticação das mensagens recebidas pelo MQTT; quem publica no tópico injeta texto nas redes de rádio (dentro do limite de envio). 🟢 → ver `permissions.md`
- Nunca testado com rádios reais até esta versão. 🟢 (relato do histórico de desenvolvimento) · versões de hardware e firmware-alvo 🔴 Q-08
