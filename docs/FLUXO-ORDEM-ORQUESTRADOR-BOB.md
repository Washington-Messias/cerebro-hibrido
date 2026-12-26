# Fluxo de ordem — Washington → Análise Bob×GPT → Orquestrador → Bob → Responsáveis

Decisão de Washington em 26/12/2026, corrigida no mesmo dia.

1. **Washington emite o pedido.** Nenhum pedido vai direto ao orquestrador nem a um bot.
2. **Análise e debate Bob × GPT.** Bob (Diretor de Operações) avalia tarefas, responsáveis e viabilidade conforme as regras de governança; GPT (Diretor de Inteligência) atua como estrategista e planejador. Pareceres independentes, debate e resposta aos pontos do outro.
3. **Consenso explícito dos dois** sobre a mesma versão do plano. Não havendo consenso, o pedido **não** entra no orquestrador: Bob e GPT devolvem **cada um com sua visão** — proposta, parecer, concordâncias, divergências, evidências, riscos e recomendação — e **Washington determina o que fazer**. A determinação dele é registrada e só então o plano segue.
4. **Orquestrador recebe o plano consensuado.** Registra, classifica, quebra em tarefas, aplica travas de escopo/permissão/custo e deixa tudo **em espera** (`aguardando_bob`). O orquestrador não executa nem designa por conta própria.
5. **Bob passa vistas e executa gerenciando.** Bob revisa a fila e designa cada tarefa ao responsável: bot desenvolvedor, bot do projeto, API GPT/Muse para análise, ou escalonamento a Washington se surgir gasto, regra nova, risco ou divergência nova.
6. **Execução por blocos planejados.** O plano consensuado (ou determinado por Washington) é dividido em blocos com escopo, responsável, critério de aceite e evidência esperada. Nenhum bloco seguinte começa com o anterior reprovado, salvo dependência registrada e aprovada por Bob.
7. **Qualidade por bloco, em ciclo.** Terminado um bloco, ele entra em processo de qualidade: revisão de Bob, testes e conferência contra o critério de aceite. Achou erro ou ficou abaixo do ideal, volta para correção e criação novamente — quantos ciclos forem necessários — até atingir o ponto ideal definido no plano. Cada ciclo registra erro, medida, evidência e resultado, conforme a governança.
8. **Fechamento.** Com todos os blocos aprovados no ponto ideal, Bob aprova o conjunto, registra o rescaldo e devolve a Washington.

Regras:
- Consenso não substitui aprovação de Washington para gasto, provedor novo, regra nova ou ação irreversível.
- Rotina já autorizada e provada pode ser pré-designada por Bob com escopo e limite registrados; mudança material volta ao debate.
- Bob não executa código de desenvolvimento: designa, revisa, corrige e aprova.
- Toda transição fica registrada com responsável, data/hora e evidência.
- Bloco reprovado não é dado como concluído nem empurrado para o próximo: corrige e recria até o ponto ideal, ou escala a Washington se o ideal exigir gasto, regra nova ou mudança de escopo.
