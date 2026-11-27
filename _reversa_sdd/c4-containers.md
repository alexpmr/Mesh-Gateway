# C4 — Nível 2: Containers

> Gerado pelo Arquiteto (Reversa) em 2026-11-27.

O sistema é **um único processo** (sem banco, sem fila externa, sem serviço web). Os "containers" abaixo são as formas de implantação e os artefatos com ciclo de vida próprio. 🟢

```mermaid
flowchart TB
  subgraph host["Máquina do gateway (Linux, Windows, Raspberry Pi)"]
    proc["<b>Processo mesh-gateway</b><br/>Python 3.10+ · asyncio<br/>daemon + subcomandos update/firmware"]
    cfg[/"config.yaml<br/>YAML local"/]
    sup["Supervisor<br/>systemd · NSSM · iniciar.bat · Docker restart"]
    exe[/"mesh-gateway.exe (PyInstaller)<br/>ou venv pip ou imagem Docker"/]
  end
  ci["GitHub Actions<br/>ci.yml: testes + build exe"]
  rel[("GitHub Releases<br/>zip + SHA256SUMS")]
  broker[("Broker MQTT")]
  radios["Rádios LoRa"]
  sup -- "inicia / reinicia (código ≠ 0)" --> proc
  proc -- lê --> cfg
  exe -. empacota .-> proc
  proc <-- serial/TCP/BLE --> radios
  proc <-- "MQTT 1883/8883" --> broker
  proc -- "HTTPS releases/latest" --> rel
  ci -- "publica em tag v*" --> rel
```

| Container | Tecnologia | Responsabilidade | Conf. |
|---|---|---|---|
| Processo `mesh-gateway` | Python, asyncio, meshtastic, meshcore, aiomqtt | Toda a lógica | 🟢 |
| `config.yaml` | YAML | Adaptadores, rotas, limites, update | 🟢 |
| Supervisor | systemd / NSSM / `iniciar.bat` / Docker | Reiniciar o processo; código 3 após atualização | 🟢 |
| Pacote de distribuição | PyInstaller onefile, pip/venv, imagem `python:3.12-slim` | Instalação | 🟢 |
| GitHub Actions | `ci.yml` | Testes multiplataforma, build e release | 🟢 |
| GitHub Releases | — | Origem da autoatualização | 🟢 |
