# Governança de decisão técnica, consenso e escalonamento

**Projeto:** Cérebro Híbrido — GPT + Muse
**Status:** regra de governança integrada com autorização de Washington em 24/12/2026
**Escopo:** elaboração, avaliação independente, debate, consenso, impasse e autorização de mudanças materiais.

## 1. Princípios

1. GPT e Muse são complementares, com avaliações próprias e independentes.
2. Não há subordinação hierárquica entre GPT e Muse; a divisão de papéis não elimina o direito de questionar, apontar risco ou propor alternativa.
3. Mudança material exige consenso técnico/operacional registrado antes da execução. Consenso não substitui a autoridade nem a autorização de Washington.
4. Nenhum agente amplia sozinho o escopo aprovado, assume compromisso financeiro, contrata serviço ou executa ação sensível sem a autorização exigida.
5. Pareceres, respostas, posições de consenso, divergências, decisões e resultados ficam em histórico auditável e append-only. Registro anterior não é apagado nem sobrescrito para esconder divergência.
6. Washington pode decidir um impasse e autorizar expressamente um caminho mesmo sem consenso entre os agentes. A decisão dele prevalece e fica registrada.

## 2. Responsabilidades

### GPT — Diretor de Inteligência

Define a direção técnica dentro dos objetivos e limites aprovados, avalia viabilidade conceitual, planeja etapas, dependências e critérios, elabora estratégia e propõe a solução com premissas, riscos, custos e alternativas. Analisa e responde ao parecer do Muse e avalia o resultado depois da execução. Não autoriza gasto nem substitui a decisão de Washington.

### Muse (Bob) — Diretor de Operações

Também participa do planejamento. Examina a proposta de forma independente, avalia executabilidade nas condições reais, identifica limitações, dependências, riscos e pré-requisitos, apresenta parecer fundamentado e pode propor ajustes ou alternativas. Contesta a resposta do GPT quando houver evidência. Após consenso e autorizações, designa o bot desenvolvedor para executar somente o escopo aprovado, revisa testes e evidências, solicita correções e aprova operacionalmente. Não executa diretamente código de desenvolvimento.

### Washington — fundador e autoridade final

Define objetivos, prioridades e limites; decide impasses; aprova estratégia, mudança de escopo e ação sensível; autoriza expressamente provedor, serviço e despesa. Aprovação não se presume por silêncio, orçamento disponível ou consenso dos agentes.

## 3. Quando o fluxo completo é exigido

O fluxo proposta → pareceres → debate → consenso → decisão/autorização → execução vale para mudança material: arquitetura, regra, escopo, custo, provedor, permissão, risco relevante, ação irreversível ou desvio do que já foi decidido.

Não exige novo ciclo de consenso:

- rotina já decidida e autorizada por Washington, executada dentro da regra vigente;
- correção de erro ou resposta anormal dentro do escopo já autorizado, conforme a regra de correção automática dele;
- ajuste operacional reversível e de baixo risco que não muda escopo, custo, permissão nem resultado esperado.

Se a exceção revelar mudança material, o trabalho para na parte afetada e entra no fluxo completo. Erro encontrado e medida corretiva ficam registrados no banco do projeto.

A proposta pode nascer de Washington, do GPT ou do Muse. Quem propõe não é o único a avaliar: os dois agentes registram parecer independente sobre a mesma versão.

## 4. Fluxo obrigatório

### Etapa 1 — proposta

Registra objetivo, problema, escopo e exclusões, abordagem, etapas, dependências, riscos, alternativas, impacto em segurança, dados, memória, auditoria e custos, critérios verificáveis de aceitação e pontos que exigem autorização de Washington.

### Etapa 2 — pareceres independentes

GPT e Muse registram parecer sobre a mesma versão/hash. O parecer do Muse classifica a executabilidade como viável, viável sob condições ou inviável, com evidências, dependências, riscos e ajustes. O parecer do GPT registra estratégia, coerência técnica e riscos.

### Etapa 3 — resposta e debate

Cada agente responde aos pontos do outro, confronta premissas e evidências e registra concordâncias e divergências. O objetivo é solução comum fundamentada, não aprovação automática da proposta inicial.

### Etapa 4 — consenso explícito

Antes de enviar para decisão pelo fluxo normal, GPT e Muse registram explicitamente `consensus` ou `no_consensus` sobre solução, escopo exato, condições, riscos residuais, testes, critérios de aceitação e reversão/contenção quando aplicável.

Não existe consenso registrável com rejeição ou pedido de alteração vigente. Correção gera nova versão; parecer e consenso da versão anterior não liberam a nova.

### Etapa 5A — com consenso

Pareceres e conclusão conjunta vão a Washington para as aprovações necessárias. Só depois Muse designa o bot desenvolvedor para executar o escopo autorizado; testes, evidências, desvios e resultado são registrados, Muse revisa/aprova e os dois agentes avaliam o desfecho. Mudança material durante a execução exige nova avaliação e, quando aplicável, nova autorização.

### Etapa 5B — sem consenso

A execução fica suspensa e o impasse vai a Washington com proposta, pareceres, respostas, concordâncias, divergências, evidências, lacunas, riscos de cada alternativa, opções e recomendação de cada agente. Washington decide reformular, testar de forma limitada, adiar, rejeitar ou autorizar expressamente um caminho. A decisão fica registrada.

## 5. Implementação no orquestrador

Implementado no Beta 0.1:

- pareceres append-only ligados à versão/hash;
- tabela `consensus_records`, append-only, com agente, posição, notas, versão e hash;
- comando `consensus` para registrar a posição explícita de cada agente;
- envio normal ao fundador bloqueado sem `consensus` vigente dos dois;
- envio de impasse com `submit --founder-impasse --impasse-reason "..."`;
- decisão de Washington registrada e ligada à versão/hash, inclusive em impasse;
- eventos de consenso, envio e impasse na trilha de auditoria hash-chain.

Estados atuais do código: `draft`, `under_review`, `awaiting_founder`, `approved`, `rejected`, `in_progress`, `completed` e `failed`. Debate e consenso acontecem dentro de `under_review`, com registros próprios; nomes de estado futuros só entram com implementação e teste próprios.

A CLI ainda não autentica criptograficamente o ator. Nome de agente é metadado, não prova de identidade.

## 6. Limites de autorização

Esta governança não autoriza contratar, renovar, recarregar ou habilitar faturamento; usar API paga ou ampliar consumo; cadastrar meio de pagamento; acessar dado fora da permissão; executar ação irreversível ou sensível; nem ativar autonomia. Cada provedor e cada despesa continuam exigindo autorização prévia, expressa e específica de Washington, com recarga e renovação automáticas desligadas por padrão.

## 7. Regra resumida

**Mudança material só executa depois de pareceres independentes, debate e consenso explícito de GPT e Muse, além das autorizações de Washington. Sem consenso, o impasse vai a Washington. Rotina já autorizada e correção de erro dentro do escopo não param para novo consenso, mas ficam registradas.**
