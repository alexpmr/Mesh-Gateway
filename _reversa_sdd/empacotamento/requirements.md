# Empacotamento, implantação e CI

> Unit `empacotamento` · módulo legado `packaging` (`packaging/`, `deploy/`, `Dockerfile`, `docker-compose.yml`, `.github/workflows/ci.yml`) · Redator (Reversa), 2026-11-27

## Visão Geral
Leva o gateway até a máquina do operador: executável Windows sem Python, serviço systemd no Linux, imagem Docker e pipeline de CI que testa em Linux e Windows e publica releases consumidas pela autoatualização.

## Responsabilidades
- Gerar `mesh-gateway.exe` com todas as dependências e o pacote zip + `SHA256SUMS`.
- Reiniciar o processo após atualização (código 3) em cada forma de execução.
- Rodar como usuário sem privilégios com acesso às portas seriais.
- Testar em Linux e Windows a cada push/PR e publicar releases em tags `v*`.

## Regras de Negócio
- O zip contém `mesh-gateway.exe`, `config.example.yaml`, `iniciar.bat`, `LEIA-ME.txt` 🟢
- `SHA256SUMS` no formato `"<hash>  mesh-gateway-windows.zip"` 🟢
- O build roda `mesh-gateway.exe --check -c config.example.yaml` como teste de fumaça 🟢
- `iniciar.bat` reinicia o exe somente com código 3; outros códigos param e mantêm a janela 🟢
- systemd: `Restart=on-failure`, `RestartSec=10`, `DynamicUser=yes`, grupo `dialout` 🟢
- Docker: `python:3.12-slim`, usuário `gateway` no grupo `dialout`, config só-leitura em `/config` 🟢
- Release só em tags `v*`; artefato do Actions em todo push para `main` e PR 🟢

## Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | `build.ps1` gera `dist\mesh-gateway-windows.zip` e `dist\SHA256SUMS` | Must | Arquivos presentes; hash confere |
| RF-02 | O exe inclui os adaptadores carregados por import tardio | Must | `--check` com os 3 tipos passa no exe |
| RF-03 | `iniciar.bat` usa a pasta do próprio bat e o `config.yaml` dela; avisa se faltar | Must | — |
| RF-04 | Unidade systemd pronta para `/opt/mesh-gateway` | Must | `systemctl enable --now` |
| RF-05 | `docker compose up` com `config.yaml` montado e dispositivos repassados | Should | Imagem constrói e roda `--check` 🔴 não verificado |
| RF-06 | CI: matriz ubuntu/windows × Python 3.10/3.13 com `pytest -q` | Must | Verde |
| RF-07 | CI: job `windows-exe` após os testes, artefato e release em tag | Must | Zip anexado à release |

## Requisitos Não Funcionais

| Tipo | Requisito inferido | Evidência no código | Confiança |
|------|--------------------|---------------------|-----------|
| Segurança | Processo sem root (systemd, Docker) | `deploy/mesh-gateway.service`, `Dockerfile` | 🟢 |
| Reprodutibilidade | Versões de PyInstaller, actions e imagem não fixadas | `build.ps1`, `ci.yml`, `Dockerfile` | 🟢 (DT-06) |
| Portabilidade | Fim de linha CRLF nos arquivos `.bat`/`.txt` do Windows | `packaging/windows/` | 🟢 |

## Critérios de Aceitação

```gherkin
Dado uma tag v0.3.0 enviada ao GitHub
Quando o CI termina
Então a release v0.3.0 contém mesh-gateway-windows.zip e SHA256SUMS

Dado o gateway iniciado por iniciar.bat
Quando ele se atualiza e sai com código 3
Então iniciar.bat o inicia de novo

Dado o gateway iniciado por iniciar.bat
Quando ele sai com código 1
Então a janela fica aberta com "pressione uma tecla"
```

## Prioridade (MoSCoW)

| Requisito | MoSCoW | Justificativa |
|-----------|--------|---------------|
| RF-01, RF-02, RF-06, RF-07 | Must | Versão Windows pedida pelo usuário e fonte das atualizações |
| RF-03, RF-04 | Must | Operação contínua |
| RF-05 | Should | Alternativa de implantação |

## Rastreabilidade de Código

| Arquivo | Função / Classe | Cobertura |
|---------|-----------------|-----------|
| `packaging/windows/build.ps1` | build do exe | 🟢 |
| `packaging/windows/entry.py` | entrada | 🟢 |
| `packaging/windows/iniciar.bat` | laço de reinício | 🟢 |
| `packaging/windows/LEIA-ME.txt` | instruções | 🟢 |
| `deploy/mesh-gateway.service` | systemd | 🟢 |
| `Dockerfile`, `docker-compose.yml`, `.dockerignore` | Docker | 🟢 |
| `.github/workflows/ci.yml` | CI/CD | 🟢 |
