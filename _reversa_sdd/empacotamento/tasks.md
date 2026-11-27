# Empacotamento, implantação e CI, Tarefas de Implementação

## Pré-requisitos
- [ ] Repositório no GitHub com Actions habilitado e permissão `contents: write` no job de release

## Tarefas

- [ ] T-01, Script de build Windows com teste de fumaça, zip e `SHA256SUMS`
  - Origem no legado: `packaging/windows/build.ps1`, `packaging/windows/entry.py`
  - Critério de pronto: RF-01, RF-02
  - Confiança: 🟢

- [ ] T-02, `iniciar.bat` (CRLF) e `LEIA-ME.txt`
  - Origem no legado: `packaging/windows/iniciar.bat`, `packaging/windows/LEIA-ME.txt`
  - Critério de pronto: RF-03; reinício só com código 3
  - Confiança: 🟢

- [ ] T-03, Unidade systemd
  - Origem no legado: `deploy/mesh-gateway.service`
  - Critério de pronto: RF-04
  - Confiança: 🟢

- [ ] T-04, Dockerfile, compose e `.dockerignore`
  - Origem no legado: `Dockerfile`, `docker-compose.yml`, `.dockerignore`
  - Critério de pronto: RF-05; construir e rodar `--check` (ainda não feito)
  - Confiança: 🟢 (conteúdo) / 🔴 (funcionamento)

- [ ] T-05, Workflow de CI/CD
  - Origem no legado: `.github/workflows/ci.yml`
  - Critério de pronto: RF-06, RF-07
  - Confiança: 🟢

## Tarefas de Teste

- [ ] TT-01, Executar o workflow em `main` e conferir o artefato
- [ ] TT-02, Criar tag de teste e conferir a release
- [ ] TT-03, Construir a imagem Docker e rodar `--check`
- [ ] TT-04, Testar `iniciar.bat` com saída 3 e saída 1

## Ordem Sugerida
T-05 → T-01 → T-02; T-03 e T-04 independentes

## Lacunas Pendentes (🔴)
- Funcionamento da imagem Docker
