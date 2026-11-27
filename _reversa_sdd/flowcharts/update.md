# Fluxograma — módulo `update`

```mermaid
flowchart TD
  A([update / auto_update_loop]) --> B[GET releases/latest]
  B -- 404 --> X1([nenhuma release publicada])
  B -- erro de rede --> X2([UpdateError; no modo auto: loga e espera])
  B --> C{versão > instalada?}
  C -- não --> X3([já atualizado])
  C -- sim --> D{--check ou só notify?}
  D -- sim --> X4([avisa])
  D -- não --> E{tipo de instalação}
  E -- docker --> X5([recusa: gerar imagem de novo])
  E -- pip --> P[pip install --upgrade zip da tag] --> OK
  E -- exe --> F[baixa zip e SHA256SUMS]
  F --> G{SHA-256 confere?}
  G -- não --> X6([aborta sem alterar nada])
  G -- sim --> H[extrai .exe; atual → .old; novo → atual]
  H -- erro --> H1[restaura .old] --> X7([erro])
  H --> OK([atualizado; auto → restart → código 3])
```
