# Fluxo de ordem — Washington → Análise Bob×GPT → Orquestrador → Bob → Responsáveis

Decisão de Washington em 26/12/2026, corrigida no mesmo dia.

1. **Washington emite o pedido.** Nenhum pedido vai direto ao orquestrador nem a um bot.
2. **Análise e debate Bob × GPT.** Bob (Diretor de Operações) avalia tarefas, responsáveis e viabilidade conforme as regras de governança; GPT (Diretor de Inteligência) atua como estrategista e planejador. Pareceres independentes, debate e resposta aos pontos do outro.
3. **Consenso explícito dos dois** sobre a mesma versão do plano. Sem consenso, o pedido **não** entra no orquestrador: o impasse sobe para Washington decidir.
4. **Orquestrador recebe o plano consensuado.** Registra, classifica, quebra em tarefas, aplica travas de escopo/permissão/custo e deixa tudo **em espera** (`aguardando_bob`). O orquestrador não executa nem designa por conta própria.
5. **Bob passa vistas e executa gerenciando.** Bob revisa a fila e designa cada tarefa ao responsável: bot desenvolvedor, bot do projeto, API GPT/Muse para análise, ou escalonamento a Washington se surgir gasto, regra nova, risco ou divergência nova.
6. **Responsável executa e devolve evidência.** Diff, testes, logs e resultado voltam ao orquestrador.
7. **Bob revisa, corrige e aprova.** Só então fecha; erro e medida registrados e rescaldo a Washington.

Regras:
- Consenso não substitui aprovação de Washington para gasto, provedor novo, regra nova ou ação irreversível.
- Rotina já autorizada e provada pode ser pré-designada por Bob com escopo e limite registrados; mudança material volta ao debate.
- Bob não executa código de desenvolvimento: designa, revisa, corrige e aprova.
- Toda transição fica registrada com responsável, data/hora e evidência.
