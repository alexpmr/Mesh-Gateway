# Fluxograma — módulo `packaging` (pipeline de CI e release)

```mermaid
flowchart LR
  A([push main / PR / tag v*]) --> B[test: ubuntu e windows × py3.10 e 3.13]
  B --> C[windows-exe: build.ps1]
  C --> D[PyInstaller onefile]
  D --> E[mesh-gateway.exe --check config.example.yaml]
  E --> F[zip + SHA256SUMS]
  F --> G[artefato do Actions]
  F --> H{tag v*?}
  H -- sim --> I([anexa na GitHub Release])
  I -.-> J([consumido por mesh-gateway update])
```
