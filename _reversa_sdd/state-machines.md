# Máquinas de estado — mesh-gateway

> Gerado pelo Detetive (Reversa) em 2026-11-27. Não há campos de status persistidos; os estados abaixo são do processo e das mensagens em memória. Escala: 🟢 · 🟡 · 🔴

## 1. Ciclo de vida do gateway 🟢 (`__main__.py:31-82`)

```mermaid
stateDiagram-v2
  [*] --> Validando: main()
  Validando --> [*]: config inválida (sai com mensagem)
  Validando --> Conectando: run()
  Conectando --> Operando: todos os adaptadores iniciados
  Conectando --> Encerrando: falha de conexão
  Conectando --> [*]: erro de configuração
  Operando --> Encerrando: adapter.failed
  Operando --> Encerrando: restart (atualização instalada)
  Encerrando --> [*]: restart → código 3
  Encerrando --> [*]: reconnect_seconds = 0 → código 1
  Encerrando --> Aguardando: reconnect_seconds > 0
  Aguardando --> Conectando: tempo esgotado
  Aguardando --> [*]: restart → código 3
```

| Estado | Significado | Saída |
|---|---|---|
| Validando | Lê YAML e monta adaptadores/rotas | `build()` sem erro |
| Conectando | `start()` sequencial de cada adaptador | todos iniciados ou primeira falha |
| Operando | Filas ativas, aguardando evento | `failed` de qualquer adaptador ou `restart` |
| Encerrando | `router.stop()` e `stop()` dos iniciados | sempre |
| Aguardando | Espera `reconnect_seconds` | tempo ou `restart` |

## 2. Destino de uma mensagem recebida 🟢 (`router.py`)

```mermaid
stateDiagram-v2
  [*] --> Recebida: Adapter._emit
  Recebida --> Ignorada: sem rota
  Recebida --> Duplicada: vista há < dedup_seconds
  Recebida --> Enfileirada: para cada destino
  Enfileirada --> Descartada: fila cheia
  Enfileirada --> AguardandoFicha: limite ativo e sem ficha
  AguardandoFicha --> Transmitindo: ficha reposta
  Enfileirada --> Transmitindo: ficha disponível ou sem limite
  Transmitindo --> Entregue: send() ok
  Transmitindo --> Perdida: exceção (sem nova tentativa)
  Ignorada --> [*]
  Duplicada --> [*]
  Descartada --> [*]
  Entregue --> [*]
  Perdida --> [*]
```

Uma mensagem com N destinos gera N instâncias independentes a partir de `Enfileirada`. 🟢
No MQTT, "Entregue" significa apenas "posta na fila interna do adaptador"; a publicação real acontece depois, quando houver conexão. 🟢

## 3. Conexão MQTT 🟢 (`mqtt.py:32-50`)

```mermaid
stateDiagram-v2
  [*] --> Conectando
  Conectando --> Conectado: CONNACK + subscribe topic/#
  Conectando --> Espera5s: MqttError
  Conectado --> Espera5s: MqttError (queda)
  Espera5s --> Conectando
  Conectando --> Morta: outra exceção, ex. sem host
  Conectado --> Morta: outra exceção
  Morta --> [*]
```

O estado **Morta** não é observado por ninguém: `failed` não é sinalizado (achado A6). 🟢

## 4. Autoatualização 🟢 (`update.py:173-202`)

```mermaid
stateDiagram-v2
  [*] --> Desligada: notify=false e auto=false
  [*] --> Verificando
  Verificando --> Dormindo: sem versão nova ou erro de rede
  Verificando --> Avisando: versão nova e auto=false
  Avisando --> Dormindo
  Verificando --> Aplicando: versão nova e auto=true
  Aplicando --> Dormindo: falha (logada)
  Aplicando --> PedindoReinício: sucesso
  Dormindo --> Verificando: check_hours (mín. 1 h)
  PedindoReinício --> [*]: restart.set()
```

Observação: falha em `Aplicando` é capturada pelo `except Exception` geral e volta a dormir 24 h, sem retentativa antecipada. 🟢

## 5. OTA de firmware Meshtastic ESP32 🟢 (`firmware.py:59-108`)

```mermaid
stateDiagram-v2
  [*] --> Validando: tcp + arquivo existe
  Validando --> [*]: erro (FirmwareError)
  Validando --> PedindoOTA: firmware >= 2.7.18 ou versão desconhecida
  PedindoOTA --> Reiniciando: startOTA(OTA_WIFI, hash)
  Reiniciando --> Enviando: após 5 s
  Enviando --> Enviando: falha (até 5 tentativas, 2 s)
  Enviando --> Concluído: OK do rádio
  Enviando --> [*]: 5 falhas
  Concluído --> [*]
```
