# Bot Auditor técnico v1

Consenso Bob × GPT em 26/12/2026 (debate manual a pedido de Washington),
aplicação aprovada por Washington no mesmo dia. Segundo bot da sequência
Auditor → Monitor → Documentador, um por vez, após o Pesquisador.

- **Função:** leitura/análise estática de código e config autorizados,
  parecer independente separando fato comprovado, suspeita e não verificado.
- **Não faz:** modificar código, aprovar estratégia, instalar, contratar,
  pagar, apagar, publicar, acessar rede, ler segredo ou ampliar escopo —
  tudo recusado por código, com testes negativos.
- **Testes de terceiros:** só com sandbox comprovado (sem rede/segredos,
  projeto somente leitura, escrita só no diretório de relatórios,
  timeout/limites, teste negativo malicioso). Sem sandbox, só estático.
- **API de IA:** análise técnica registrada — não precisa de Groq/Gemini
  na v1, é determinístico. Reavaliar só com necessidade comprovada, custo
  R$ 0 nos limites gratuitos; API paga só com evolução e autorização
  específica de Washington.
- **Custo:** R$ 0, sem dependência paga, sem API, sem cloud nova.
- **Governança:** Bob designa, revisa e aprova; o bot não se aprova.
  Código em `intelligence/agents/auditor.py`, testes em `tests/test_auditor.py`.

Correções A-01/A-02 da revisão GPT (27/12/2026): `audit_file` só em `authorized_dirs` resolvidos, segredos rejeitados, `sandbox_proven=True` não libera execução. Ver `docs/REVISAO-BOTS-CEREBRO.md`.
