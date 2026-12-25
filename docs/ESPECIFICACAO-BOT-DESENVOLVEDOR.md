# Especificação preliminar — bot desenvolvedor

**Status:** proposta futura; não implementada e não autorizada para ativação.

## Objetivo

Executar tarefas de desenvolvimento estritamente delimitadas, sob coordenação do Muse e governança do fundador.

## Fluxo pretendido

1. Orquestrador recebe tarefa autorizada com ID, escopo, versão de referência e critérios de aceitação.
2. Muse avalia prioridade e dependências e designa tarefa ao bot.
3. Bot recebe apenas o pacote mínimo de contexto e permissões temporárias.
4. Bot implementa código e executa testes dentro de sandbox/repositório autorizado.
5. Bot devolve diff, logs, testes, dependências adicionadas, riscos e resumo.
6. Muse revisa a entrega, solicita correções e aprova operacionalmente.
7. GPT realiza avaliação técnica independente quando previsto no fluxo.
8. Washington aprova mudanças estratégicas/sensíveis e a publicação quando exigido.
9. Muse integra/publica dentro da autorização e registra evidências.

## Requisitos mínimos

- Identidade de execução verificável e logs imutáveis.
- Sandbox, limites de CPU/memória/tempo e diretório permitido.
- Sem acesso amplo a segredos, cartões, dados pessoais ou bancos de produção.
- Sem push/publicação por iniciativa própria.
- Sem instalação de dependências ou acesso à rede fora de allowlist aprovada.
- Testes obrigatórios e critérios de aceite definidos antes da execução.
- Rollback documentado e artefatos reproduzíveis.
- O bot não altera governança, permissões, teto financeiro ou escopo.
- Falhas e testes não executados devem ser reportados honestamente.

## Provedores e modelos

A arquitetura deve ser intercambiável. Groq, Gemini ou modelos locais via Ollama são candidatos, não decisões de contratação. Disponibilidade de cotas gratuitas deve ser verificada no momento de implementação. Nenhuma API paga está autorizada por esta especificação.

GPT API paga não é requisito; qualquer proposta de uso deve apresentar justificativa, alternativa gratuita/local, estimativa, teto e pedido de autorização específica ao fundador.

## Critérios para considerar o bot implementado

- Repositório/artefato identificável.
- Execução isolada demonstrada.
- Testes positivos e negativos.
- Permissões mínimas verificadas.
- Auditoria de tarefas e resultados.
- Bloqueio de ações fora do escopo demonstrado.
- Aprovação expressa do fundador para ativação.
