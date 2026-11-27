# Sumário executivo

> Análise de engenharia reversa do **Mesh Gateway** v0.3.0 (commit `88bbe01`), feita com o Reversa 1.3.6 em modo autônomo, nível de documentação **completo**, em 2026-11-27.

## O que é o sistema

O Mesh Gateway é um programa em Python que **repassa mensagens de texto entre as redes LoRa Meshtastic e MeshCore**. Ele usa um rádio de cada rede como modem: lê o texto de um canal numa rede e o reescreve na outra, marcado com a origem e o autor, por exemplo `[MT:Alice] bom dia`. Vários gateways podem se ligar por um broker **MQTT**, o que permite unir comunidades distantes ou gateways que têm um rádio só.

Além da ponte, ele traz:
- limite de envio por rádio, para não congestionar a rede de destino;
- reconexão automática quando um rádio cai;
- atualização automática a partir das releases do GitHub;
- atualização de firmware de rádios Meshtastic pela rede;
- versões para Windows (executável), Linux (systemd) e Docker.

## Números da análise

| Item | Valor |
|---|---|
| Código de produção | 1.035 linhas Python em 11 arquivos |
| Testes | 35 casos automatizados (362 linhas) |
| Módulos / units especificadas | 6 (`nucleo`, `adaptadores`, `linha-de-comando`, `atualizacao`, `firmware`, `empacotamento`) |
| Regras de negócio extraídas | 26 (RN-01 a RN-26) |
| Decisões de arquitetura (ADRs retroativos) | 8 |
| Diagramas | C4 em 3 níveis, ERD lógico, 5 máquinas de estado, 6 fluxogramas |
| Cobertura código ↔ spec | 100% do código de produção; 89% de todos os arquivos |
| **Confiança geral** | **92%** (481 🟢 · 37 🟡 · 26 🔴) |

## Principais achados

Seis comportamentos suspeitos foram **confirmados executando o código**:

1. **🔴 Alta — o enlace MQTT pode morrer em silêncio** (A6). Se a tarefa do MQTT falhar com um erro que não seja de rede (por exemplo, `host` ausente na configuração), ela termina sem avisar o gateway. O processo continua rodando sem ligação com a internet e sem nenhum erro visível além do log do asyncio.
2. **🟡 Média — a proteção contra loops tem brechas** (A1 a A3). O prefixo `[MT:…]` deixa de ser reconhecido quando:
   - o nome do autor contém `]`;
   - outro gateway publica a origem em minúsculas no MQTT;
   - o nome de um nó MeshCore contém `": "`.

   Nesses casos dois gateways podem repassar a mesma mensagem de volta um ao outro. A deduplicação de 60 s atenua o problema, mas não o elimina.
3. **🟡 Média — `--check` aprova configurações incompletas** (A5). Falta de `port` ou `host` só aparece ao iniciar.
4. **Baixa:**
   - a conexão MeshCore não é fechada quando a inicialização falha no meio (A7);
   - um `max_bytes` menor que 3 gera um corte errado da mensagem (A4);
   - há um comentário desatualizado no código (A8).

**Segurança.** As mensagens que chegam pelo MQTT não são autenticadas. Num broker compartilhado, qualquer pessoa pode injetar texto nas redes de rádio com um autor falso, dentro do limite de 10 mensagens por minuto. A autoatualização confia no repositório do GitHub e não tem assinatura própria; na instalação por pip, também não há conferência de hash.

**O que não foi verificado:**
- funcionamento com rádios reais;
- o executável Windows gerado de fato;
- a imagem Docker;
- a autoatualização contra uma release real.

## Recomendações, em ordem

1. Corrigir A6: a tarefa MQTT deve avisar o gateway quando falhar.
2. Endurecer o prefixo anti-loop e validar a origem recebida pelo MQTT.
3. Validar no `--check` os campos obrigatórios de cada tipo de adaptador.
4. Testar com um rádio de cada rede antes de usar em canal público.
5. Se o broker for compartilhado, autenticar as mensagens entre gateways.
6. Publicar a primeira release (`v0.3.0`) para validar de ponta a ponta o CI, o executável e a autoatualização.

## Perguntas para o responsável

Oito decisões dependem de você e estão no fim deste relatório (`questions.md`). As mais importantes são:
- o tamanho máximo real das mensagens no MeshCore;
- se o broker MQTT será público ou privado;
- se a deduplicação deve valer entre canais diferentes;
- quais placas e firmwares são o alvo oficial.

## Como ler este relatório

| Parte | Conteúdo |
|---|---|
| 1. Visão geral | Inventário e dependências |
| 2. Arquitetura | C4, ERD, integrações, dívidas técnicas |
| 3. Domínio | Glossário, regras de negócio, máquinas de estado, permissões, ADRs |
| 4. Código | Análise por módulo, achados, fluxogramas, dicionário de dados |
| 5. Especificações | Requisitos, design e tarefas de cada unit; contratos; histórias de usuário |
| 6. Rastreabilidade e revisão | Matrizes, lacunas, relatório de confiança, perguntas |

Escala usada em todo o documento: 🟢 **CONFIRMADO** (extraído do código), 🟡 **INFERIDO** (dedução que pode estar errada), 🔴 **LACUNA** (precisa de validação humana).
