# Perguntas pendentes — mesh-gateway

> Geradas pelo Reversa (modo autônomo, `answer_mode = file`) em 2026-11-27.
> Preencha o campo **Resposta** de cada pergunta e digite `reversa` quando terminar.

## Pergunta 1 (Q-01)

**Contexto:** `mesh_gateway/adapters/meshcore.py:61` (`max_bytes` padrão 130)  
**Spec afetada:** `adaptadores/requirements.md`, `data-dictionary.md`  
**Pergunta:** Qual o tamanho máximo real de uma mensagem de canal no MeshCore, já descontado o `"Nome do nó: "` que o firmware Companion acrescenta? 130 bytes é seguro?  
**Impacto:** Define o padrão de `max_bytes` do MeshCore; valor alto demais faz o firmware cortar ou recusar mensagens.

**Resposta:** <!-- preencha aqui -->

## Pergunta 2 (Q-02)

**Contexto:** `mesh_gateway/router.py:150-158` (deduplicação)  
**Spec afetada:** `nucleo/requirements.md` RN-10  
**Pergunta:** A deduplicação deve valer entre canais diferentes? Hoje a mesma frase do mesmo autor em dois canais em menos de 60 s só é repassada uma vez.  
**Impacto:** Se não, a chave da deduplicação passa a incluir o ponto de origem.

**Resposta:** <!-- preencha aqui -->

## Pergunta 3 (Q-03)

**Contexto:** `mesh_gateway/router.py:160-167`  
**Spec afetada:** `domain.md` RN-11  
**Pergunta:** Mensagem que chega pelo MQTT deve ir também para o rádio da mesma rede de origem (ex.: MeshCore remoto → MeshCore local)?  
**Impacto:** Se não, o roteador precisa filtrar destinos pela `origin`; se sim, documentar o risco de duplicação em malhas sobrepostas.

**Resposta:** <!-- preencha aqui -->

## Pergunta 4 (Q-04)

**Contexto:** `mesh_gateway/router.py:164` (log INFO com texto)  
**Spec afetada:** `nucleo/design.md`, `permissions.md` R-05  
**Pergunta:** É aceitável registrar no log, em nível INFO, o autor e o texto de toda mensagem repassada?  
**Impacto:** Se não, o conteúdo passa a DEBUG e o INFO fica só com origem/destino.

**Resposta:** <!-- preencha aqui -->

## Pergunta 5 (Q-05)

**Contexto:** `mesh_gateway/router.py:113`  
**Spec afetada:** `nucleo/requirements.md` RN-15  
**Pergunta:** Falha de transmissão deve ter nova tentativa, ou perder a mensagem é aceitável?  
**Impacto:** Retentativa exige política (quantas vezes, intervalo) e interage com o limite de envio.

**Resposta:** <!-- preencha aqui -->

## Pergunta 6 (Q-06)

**Contexto:** `mesh_gateway/router.py:150`  
**Spec afetada:** `nucleo/requirements.md` RN-10  
**Pergunta:** Repetições legítimas (ex.: "ok" do mesmo autor duas vezes em 1 min) podem ser descartadas?  
**Impacto:** Pode exigir janela menor por padrão ou deduplicação por id de pacote quando disponível.

**Resposta:** <!-- preencha aqui -->

## Pergunta 7 (Q-07)

**Contexto:** `mesh_gateway/adapters/mqtt.py:52-63`  
**Spec afetada:** `permissions.md` R-01, `adaptadores/contracts.md`  
**Pergunta:** O broker MQTT previsto é privado (só gateways confiáveis) ou público?  
**Impacto:** Em broker público, falta autenticação das mensagens (ex.: HMAC com chave compartilhada) para evitar autor falso.

**Resposta:** <!-- preencha aqui -->

## Pergunta 8 (Q-08)

**Contexto:** Projeto inteiro (sem testes com hardware)  
**Spec afetada:** `adaptadores/tasks.md`, `firmware/tasks.md`  
**Pergunta:** Quais placas e versões de firmware (Meshtastic e MeshCore) são o alvo oficial?  
**Impacto:** Define a matriz de testes com hardware e os limites (bytes, OTA) a documentar.

**Resposta:** <!-- preencha aqui -->
