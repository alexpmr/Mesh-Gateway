# Histórias de usuário — Repassar mensagens entre redes

> Redator (Reversa), 2026-11-27 · derivadas de RN-01 a RN-17

## US-01 — Conversar entre redes no mesmo local 🟢
**Como** usuário de uma rede MeshCore,
**quero** ver as mensagens do canal público do Meshtastic local (e vice-versa),
**para** conversar com quem usa a outra rede.

Critérios:
- Mensagem de canal enviada por Alice no Meshtastic aparece no MeshCore como `Gateway: [MT:Alice] texto`.
- Mensagens diretas (DM) não são repassadas.
- O texto é cortado com `…` se não couber.

## US-02 — Ligar comunidades distantes pela internet 🟢
**Como** operador de um gateway numa cidade,
**quero** ligar meu gateway a outros por MQTT,
**para** que redes separadas por distância troquem mensagens.

Critérios:
- Gateways no mesmo broker e `topic` trocam mensagens de canais roteados para o mesmo nome MQTT.
- Nenhum gateway recebe de volta o que publicou.
- Se o broker cair, as mensagens esperam e saem quando ele voltar.

## US-03 — Não congestionar a rede de destino 🟢
**Como** usuário de uma rede pública,
**quero** que o gateway não inunde o canal,
**para** que a rede continue utilizável.

Critérios:
- No máximo 10 mensagens por minuto por rádio (rajada de 3), ajustável.
- Excesso é descartado com aviso no log quando a fila (20) enche.

## US-04 — Repasse num só sentido 🟢
**Como** operador,
**quero** repassar um canal só de uma rede para a outra,
**para** divulgar avisos sem trazer as respostas.

Critério: `{from: mc:1, to: mt:1}` repassa de MeshCore para Meshtastic e nunca o contrário.

## US-05 — Sem mensagens em dobro nem loops 🟢
**Como** usuário,
**quero** ver cada mensagem uma vez,
**para** não ter o canal poluído quando dois gateways cobrem a mesma área.

Critérios:
- Texto já marcado `[MT:…]`/`[MC:…]` recebido por rádio não é repassado.
- A mesma mensagem recebida duas vezes em 60 s é repassada uma vez.
- 🔴 Q-02/Q-06: efeito em canais diferentes e em repetições legítimas a confirmar.
