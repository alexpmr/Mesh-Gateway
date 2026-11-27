# Permissões e fronteiras de confiança — mesh-gateway

> Gerado pelo Detetive (Reversa) em 2026-11-27. O sistema **não tem usuários, papéis nem login** 🟢. Esta matriz descreve, em vez disso, quais atores conseguem provocar cada efeito — o equivalente a um RBAC para um daemon de rede. Escala: 🟢 · 🟡 · 🔴

## Atores

| Ator | Como interage |
|---|---|
| **Usuário de rádio** | Qualquer nó que conheça a chave do canal ligado numa rota |
| **Publicador MQTT** | Qualquer cliente com permissão de publicar em `<topic>/#` no broker |
| **Operador local** | Quem edita `config.yaml` e roda o processo (usuário do SO) |
| **Mantenedor da release** | Quem publica releases em `alexpmr/Mesh-Gateway` (ou no `update.repo` configurado) |
| **Rede local** | Qualquer host que alcance a porta TCP do rádio (4403 Meshtastic, 5000 MeshCore) |

## Matriz ator × capacidade

| Capacidade | Usuário de rádio | Publicador MQTT | Operador local | Mantenedor da release | Rede local |
|---|---|---|---|---|---|
| Enviar texto para as redes de rádio ligadas | ✅ (só via rota) 🟢 | ✅ **sem autenticação de mensagem**, com qualquer `origin`/`sender` 🟢 | ✅ | — | ✅ se conectar ao rádio TCP antes do gateway 🟡 |
| Fazer-se passar por outro autor | ❌ autor vem do nó 🟢 | ✅ campo `sender` livre 🟢 | ✅ | — | — |
| Burlar o limite de envio | ❌ 🟢 | ❌ 🟢 | ✅ (configura) | — | — |
| Encher a fila e causar descarte de mensagens legítimas | ✅ (rajadas no canal) 🟡 | ✅ 🟢 | ✅ | — | — |
| Ler o tráfego repassado | ✅ (é broadcast) | ✅ assinando o tópico 🟢 | ✅ logs em INFO trazem autor e texto 🟢 | — | — |
| Executar código na máquina do gateway | ❌ | ❌ 🟡 | ✅ | ✅ via release (exe ou pip) quando `update.auto: true` ou `mesh-gateway update` 🟢 | ❌ |
| Trocar o firmware do rádio | ❌ | ❌ | ✅ (`mesh-gateway firmware`) 🟢 | — | ✅ OTA Wi-Fi exige só acesso TCP ao nó 🟡 |
| Ler credenciais do broker | ❌ | — | ✅ texto puro no YAML 🟢 | — | — |

## Controles existentes

| Controle | Efeito | Fonte |
|---|---|---|
| Rotas explícitas | Só canais listados são repassados | `router.py:161` 🟢 |
| Limite de envio | Teto de 10 msg/min por rádio, mesmo sob abuso | `router.py:17` 🟢 |
| Deduplicação | Atenua repetição idêntica | `router.py:150` 🟢 |
| TLS + usuário/senha MQTT | Opcional; protege o transporte e o acesso ao broker | `mqtt.py:40-43` 🟢 |
| SHA-256 da release (exe) | Detecta download corrompido ou alterado no caminho; **não** protege contra release maliciosa publicada no próprio repositório | `update.py:121` 🟢 |
| Usuário sem privilégios | systemd `DynamicUser`, Docker `USER gateway` | `deploy/`, `Dockerfile` 🟢 |

## Riscos não tratados

| ID | Risco | Conf. |
|---|---|---|
| R-01 | Broker MQTT público ou compartilhado permite que terceiros injetem mensagens nas redes de rádio com autor falso. | 🟢 |
| R-02 | A instalação via pip (`apply_pip`) não confere hash nem assinatura; confia só no HTTPS do GitHub. | 🟢 |
| R-03 | A autoatualização executa código de quem controla o repositório configurado em `update.repo`. | 🟢 |
| R-04 | Senha do broker em texto puro no `config.yaml`. | 🟢 |
| R-05 | Logs em INFO registram o conteúdo de todas as mensagens repassadas. | 🟢 · política de privacidade desejada 🔴 Q-04 |
