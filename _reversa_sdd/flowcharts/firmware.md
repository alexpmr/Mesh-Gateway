# Fluxograma — módulo `firmware`

```mermaid
flowchart TD
  A([mesh-gateway firmware ADAPTADOR]) --> B{adaptador existe?}
  B -- não --> X1([erro])
  B -- sim --> C{type}
  C -- meshcore --> X2([use flasher.meshcore.co.uk pelo USB])
  C -- mqtt/outro --> X3([não é rádio])
  C -- meshtastic --> D{--dfu?}
  D -- sim --> D1[conecta; enterDFUMode] --> X4([copie o .uf2])
  D -- não --> E{arquivo informado?}
  E -- não --> X5([erro])
  E -- sim --> F{connection: tcp?}
  F -- não --> X6([OTA só por Wi-Fi])
  F -- sim --> G[conecta; lê versão]
  G --> H{versão < 2.7.18?}
  H -- sim --> X7([use o flasher web pelo USB])
  H -- não --> I[startOTA OTA_WIFI + hash; espera 5 s]
  I --> J[envia firmware, até 5 tentativas]
  J -- falhou 5x --> X8([OTA falhou])
  J --> X9([verificado; rádio reinicia])
```
