# Spec Impact Matrix — mesh-gateway

> Gerado pelo Arquiteto (Reversa) em 2026-11-27. Lê-se: mudar a **linha** pode exigir revisar a **coluna**.
> Nomes de módulo → units: cli = `linha-de-comando`, core = `nucleo`, adapters = `adaptadores`, update = `atualizacao`, firmware = `firmware`, packaging = `empacotamento`. [Revisor]
> ● impacto direto (contrato/chamada) · ○ impacto indireto (comportamento, formato ou teste) · — nenhum

| Mudança em ↓ / impacta → | cli | core | adapters | update | firmware | packaging |
|---|---|---|---|---|---|---|
| **cli** (`build`, ciclo, códigos de saída) | — | ○ | ○ | ● (`restart`) | ● (subcomando) | ● (código 3 no `iniciar.bat`/systemd) |
| **core** (`Message`, rotas, dedup, Outbox) | ● (`Router`, `build`) | — | ● (`on_message`, `format`) | — | — | — |
| **adapters** (contrato `Adapter`, formatos) | ● (`failed`, `start/stop`) | ● (`_emit`, canal `str`) | — | — | ○ (mesmos campos de config) | ○ (dependências no build PyInstaller) |
| **update** (release, troca de exe) | ● (`auto_update_loop`, `RESTART_EXIT_CODE`) | — | — | — | — | ● (`SHA256SUMS`, nome do zip, CI) |
| **firmware** | ○ (subcomando) | — | ○ (config dos adaptadores) | — | — | ○ (`--collect-all meshtastic`) |
| **packaging** (CI, build, deploy) | ○ (entrada `entry.py`) | — | — | ● (nomes de assets) | — | — |
| **config.yaml (schema)** | ● | ● (`routes`, limites) | ● (campos por tipo) | ● (`update`) | ● | ○ (`config.example.yaml` no zip) |
| **Formato MQTT JSON** | — | — | ● (todos os gateways da malha) | — | — | — |
| **Prefixo de ponte** | — | ● | ● (filtros de recepção) | — | — | — |

Pontos de maior acoplamento: **schema de configuração** (afeta todos os módulos) e **formato MQTT** (quebra a compatibilidade entre gateways de versões diferentes). 🟢
