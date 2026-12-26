# Fluxo de ordem — Washington → Orquestrador → Bob → Responsáveis

Decisão de Washington em 26/12/2026.

1. **Washington emite a ordem.** A ordem entra no orquestrador, não direto num bot.
2. **Orquestrador define e enfileira.** Ele registra a ordem, classifica, aplica governança (escopo, permissões, custo, risco), quebra em tarefas e deixa tudo **em espera** (`aguardando_bob`). O orquestrador não executa e não designa por conta própria.
3. **Bob olha e executa gerenciando.** Bob (Diretor de Operações) revisa a fila, valida escopo/autorização e **designa cada tarefa ao responsável**: bot desenvolvedor, bot do projeto, API GPT/Muse para análise, ou escala para Washington quando houver gasto, regra nova, risco ou impasse.
4. **Responsável executa e devolve evidência.** Diff, testes, logs e resultado voltam ao orquestrador.
5. **Bob revisa, corrige e aprova.** Só depois a tarefa fecha; erro e medida ficam registrados e o rescaldo vai a Washington.

Regras:
- Nenhuma tarefa sai da espera sem Bob olhar, salvo rotina já autorizada e provada, que Bob pode pré-designar com escopo e limite registrados.
- Bob não executa código de desenvolvimento: designa, revisa, corrige e aprova.
- Gasto, provedor novo, regra nova ou ação irreversível param na fila e sobem para Washington.
- Toda transição de estado fica registrada com responsável, data/hora e evidência.
