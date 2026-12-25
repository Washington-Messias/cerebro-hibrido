# Beta 0.1 — Governança e colaboração

- **Estado:** complemento do MVP, integrado com autorização de Washington em 24/12/2026.
- **Primeiro caso:** revisão e decisão do ADR-001.
- **Modo:** local, fechado, mediado manualmente por Washington.
- **Custo adicional autorizado:** R$ 0,00.
- **Autonomia:** não habilitada. Sem API do Muse, sem API do GPT, sem agente autônomo.

## Objetivo

Provar um ciclo real, documentado e reproduzível entre Washington, GPT, Muse e o
orquestrador:

1. Washington abre a tarefa e delimita o escopo.
2. GPT, como Diretor de Inteligência, desenha estratégia/plano e registra parecer.
3. Muse (Bob), como Diretor de Operações, confere viabilidade, regras, custo e
   impacto, registra parecer próprio e pode discordar.
4. Divergências ficam registradas; nenhum parecer apaga o anterior.
5. Washington recebe os dois pareceres e decide sobre a versão/hash avaliados.
6. Só após decisão expressa, Muse designa o executor autorizado, revisa testes/evidências e devolve
   evidências e rescaldo.

Nesta fase Washington ainda é a ponte entre GPT e Muse. O beta mede o processo;
não finge conversa automática entre os dois.

## Papéis vigentes

- **Washington:** fundador e autoridade máxima; comando direto, estratégia final,
  aprovações, gastos, regras e governança.
- **GPT — Diretor de Inteligência:** estratégia, arquitetura, planejamento,
  inteligência crítica, revisão de código, correções críticas, segurança e
  validação técnica.
- **Muse (Bob) — Diretor de Operações:** participa do planejamento e fica com
  buscas, tarefas e o operacional: integra propostas, coordena a execução
  autorizada, designa o bot desenvolvedor, revisa, solicita correções, aprova e publica dentro do escopo.
- **Orquestrador Python:** programa determinístico, sem IA própria decidindo.
  Registra propostas, versões, pareceres, decisão, estados, custos e auditoria;
  distribui e bloqueia conforme as regras registradas.
- **Agente de desenvolvimento:** etapa futura, seguindo a regra dos bots, com
  Groq/Gemini gratuitos e GPT via API paga só no complexo, sob revisão e
  autorização financeira específica. Não faz parte deste beta.

## Escopo do primeiro caso: ADR-001

Incluído:

- avaliar coerência do ADR com a visão de Washington e com o estado real do MVP;
- identificar divergências entre documentação, código e decisões expressas;
- registrar pareceres separados de GPT e Muse, ligados à versão/hash;
- registrar a decisão de Washington;
- executar correções somente depois de autorização específica;
- medir o ciclo e registrar o rescaldo em `beta/REGISTRO-PILOTO.md`.

Fora do escopo:

- conectar Groq, Gemini, OpenAI, Muse ou qualquer API;
- comunicação automática GPT ⇄ Muse;
- agendador, memória central PostgreSQL ou execução recorrente;
- autenticação multiusuário;
- deploy, contratação, pagamento, recarga ou renovação;
- acesso a banco ou dados de outro projeto;
- publicação de alteração sem autorização.

## Limites de segurança e financeiros

- Meta de despesa adicional: R$ 0,00. Nenhuma autorização de provedor ou despesa
  é criada por este beta.
- Governança financeira vigente, aprovada por Washington em 24/12/2026: cada
  provedor e cada gasto exigem autorização específica, prévia e expressa; teto
  não é autorização; provedor gratuito aprovado pode ser permanente com revisão
  periódica, e vencida a data de revisão o uso fica suspenso até nova revisão;
  bloqueio é registrado com motivo e o aviso ao Bob fica pendente na fila local
  (`notification_status='pending_local'`) até existir transporte real.
- Segredos, chaves, tokens, dados pessoais e dados de projeto não entram neste
  repositório público.
- Nome informado na CLI é metadado, não prova de identidade.
- Banco antigo só é migrado com backup automático e versão registrada; formato
  incompatível continua recusado, sem alteração.

## Critérios de sucesso

- parecer GPT e parecer Muse registrados separadamente, na mesma versão;
- consenso explícito dos dois registrado, ou impasse encaminhado a Washington;
- concordâncias, divergências e riscos explicitados;
- decisão expressa de Washington registrada para a versão/hash avaliados;
- nenhuma ação fora do escopo aprovado;
- evidência verificável de cada alteração e dos testes;
- custo adicional igual a R$ 0,00 e nenhum dado sensível exposto;
- no máximo duas rodadas de ajuste, ou justificativa registrada para escalar.

## Métricas

Tempo total do ciclo; rodadas; intervenções de Washington além de comandar,
revisar e decidir; divergências relevantes; defeitos/riscos encontrados antes da
execução; correções aceitas e rejeitadas com motivo; comandos e testes
executados; custo adicional efetivo.

## Fluxo de pareceres, consenso e escalonamento

1. Washington abre a tarefa e define objetivo, limites e escopo inicial; a proposta pode nascer dele, do GPT ou do Muse.
2. GPT registra estratégia, proposta técnica, etapas, riscos, dependências e critérios de aceitação.
3. Muse analisa independentemente e registra parecer sobre executabilidade, condições, limitações e riscos.
4. Os dois respondem aos pontos um do outro, registram concordâncias e divergências e buscam consenso.
5. Cada agente registra explicitamente `consensus` ou `no_consensus` na versão vigente.
6. Sem consenso, não há envio normal nem execução: o impasse vai a Washington.
7. Com consenso, a proposta segue para as aprovações de Washington; só então Muse designa o executor autorizado, revisa testes e entrega evidências.
8. GPT e Muse avaliam o resultado e registram falhas, desvios e aprendizados.

Rotina já autorizada e correção de erro dentro do escopo não param para novo consenso. O fluxo Beta continua manual, sem APIs, gasto ou autonomia. Regra completa em `docs/GOVERNANCA-CONSENSO-GPT-MUSE.md`.
