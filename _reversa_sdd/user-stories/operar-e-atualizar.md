# Histórias de usuário — Operar e atualizar o gateway

> Redator (Reversa), 2026-11-27

## US-06 — Rodar no Windows sem instalar Python 🟢
**Como** operador com Windows,
**quero** baixar um zip, editar o `config.yaml` e abrir `iniciar.bat`,
**para** pôr o gateway no ar sem conhecimentos de Python.

Critérios: zip da release com exe, exemplo de configuração, `iniciar.bat` e `LEIA-ME.txt`; portas `COM3`, `COM4`.

## US-07 — Voltar sozinho quando o rádio cai 🟢
**Como** operador,
**quero** que o gateway tente reconectar sozinho,
**para** não precisar intervir quando um cabo solta ou o rádio reinicia.

Critério: nova tentativa a cada `reconnect_seconds` (15 s) até o rádio voltar.

## US-08 — Saber e instalar versões novas 🟢
**Como** operador,
**quero** ser avisado de versões novas e instalar com um comando (ou automaticamente),
**para** manter o gateway corrigido.

Critérios:
- Aviso no log a cada 24 h quando houver release nova.
- `mesh-gateway update` instala; no Windows confere o SHA-256 antes de trocar o exe.
- Com `update.auto: true`, o gateway reinicia sozinho após atualizar.

## US-09 — Atualizar o firmware do rádio pelo gateway 🟢
**Como** operador,
**quero** atualizar o firmware do rádio Meshtastic sem tirá-lo do lugar,
**para** manter o nó atualizado em locais de difícil acesso.

Critérios:
- ESP32 com firmware ≥ 2.7.18 em Wi-Fi: `mesh-gateway firmware mt arquivo.bin`.
- nRF52: `mesh-gateway firmware mt --dfu` e copiar o `.uf2`.
- MeshCore: orientação para o flasher web.

## US-10 — Validar a configuração antes de ligar 🟡
**Como** operador,
**quero** `mesh-gateway --check`,
**para** descobrir erros sem conectar aos rádios.

Critério: estrutura, rotas e tipos validados. 🟡 Campos obrigatórios por tipo ainda não são verificados (A5).
