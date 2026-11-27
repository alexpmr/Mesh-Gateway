# Fluxograma — módulo `adapters` (recepção)

```mermaid
flowchart TD
  subgraph Meshtastic
    M1([pacote texto, thread da lib]) --> M2{mesma interface?}
    M2 -- não --> MX([ignora])
    M2 -- sim --> M3{tem texto, é broadcast, não é do próprio nó?}
    M3 -- não --> MX
    M3 -- sim --> M4{prefixo de ponte?}
    M4 -- sim --> MX
    M4 -- não --> M5[autor: longName / shortName / !id]
    M5 --> M6([run_coroutine_threadsafe → _emit])
  end
  subgraph MeshCore
    C1([CHANNEL_MSG_RECV]) --> C2[separa Nome: texto no 1º ': ']
    C2 --> C3{texto vazio ou prefixo de ponte?}
    C3 -- sim --> CX([ignora])
    C3 -- não --> C4([_emit canal_idx])
  end
  subgraph MQTT
    Q1([mensagem em topic/#]) --> Q2[canal = sufixo do tópico]
    Q2 --> Q3{JSON válido com gw, origin, sender, text?}
    Q3 -- não --> QX([ignora, log debug])
    Q3 -- sim --> Q4{gw == meu gateway_id?}
    Q4 -- sim --> QX
    Q4 -- não --> Q5([_emit])
  end
```
