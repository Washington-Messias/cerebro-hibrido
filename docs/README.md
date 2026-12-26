# Documentação

Arquitetura, decisões, guias de operação e desenho do piloto do Cérebro Híbrido.

## O que entra aqui

- Visão de arquitetura e responsabilidades.
- Registros de decisão e alternativas descartadas.
- Guias de operação e critérios do piloto.

## O que não entra aqui

- Informação privada, segredos ou dados pessoais.
- Documentação que prometa implementação ainda não feita.

## Decisões e guias

- [ADR-001 — Arquitetura inicial do Cérebro Híbrido](ADR-001-arquitetura-inicial.md) — proposta revisada, com arquitetura e papéis atualizados, aguardando auditoria final e aprovação de Washington.
- [Operação do MVP](OPERACAO-MVP.md) — fluxo local, finanças, auditoria e limitações.
- [Governança de consenso GPT + Muse](GOVERNANCA-CONSENSO-GPT-MUSE.md) — pareceres independentes, debate, consenso explícito, impasse e limites de autorização.
- [Pacote corrigido localmente](PACOTE-PARA-MUSE.md) — correções aplicadas e limites de integração.
- [Beta 0.1](../beta/PLANO-BETA-0.1.md) — plano do piloto manual de governança com o ADR-001, roteiro, registro e pendências antes de autonomia.

## Estado

MVP local corrigido, testado e publicado com autorização de Washington; arquitetura completa e papéis atualizados conforme a visão final dele; Beta 0.1 integrado como complemento manual, sem APIs. Aprovação final do ADR continua pendente.
- [Governança canônica](GOVERNANCA-CANONICA.md) — fonte canônica de papéis, consenso, aprovações e custos.
- [Matriz de responsabilidades](MATRIZ-DE-RESPONSABILIDADES.md) — limites por componente.
- [Plano do piloto ADR-001](PLANO-PILOTO-ADR-001.md) — roteiro manual a R$ 0, ainda não executado.
- [Pendência de consenso desatualizado](PENDENCIA-CONSENSO-DESATUALIZADO.md) — defeito reproduzido, corrigido e com regressão.
- [Especificação do bot desenvolvedor](ESPECIFICACAO-BOT-DESENVOLVEDOR.md) — proposta futura, não implementada.
- [Interface e ciclo de tarefas](INTERFACE-E-CICLO-DE-TAREFAS.md) — proposta futura.
- [Política de provedores e custos](POLITICA-DE-PROVEDORES-E-CUSTOS.md) — free-first e autorização específica.
- [Memória central e acesso](MEMORIA-CENTRAL-E-ACESSO.md) — proposta futura.
- [Agendador e autenticação](AGENDADOR-E-AUTENTICACAO.md) — proposta futura.
- [Evidências ao parecer do GPT](EVIDENCIAS-PARECER-GPT-2026-12-25.md) — autorização do Neon, testes, backend ativo e pendências.
- [Integração PostgreSQL — overlay](INTEGRACAO-POSTGRES-OVERLAY.md) — backend opcional, RLS, limites e próximo gate.
- [Fluxo de ordem](FLUXO-ORDEM-ORQUESTRADOR-BOB.md) — Washington ordena, orquestrador enfileira, Bob designa aos responsáveis.
