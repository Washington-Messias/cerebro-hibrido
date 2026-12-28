# Setor de Desenvolvimento

Consenso Bob × GPT em 26/12/2026; Washington mandou iniciar sem perguntar.

- Orquestrador determinístico em `intelligence/setor_desenvolvimento/orquestrador.py`:
  bots não conversam livremente, estados formais por bloco.
- Pipeline: criador (Groq/Gemini gratuito) gera código/testes → revisor de
  modelo diferente aponta defeitos/segurança → executor isolado corrige o
  restante e reapresenta com evidência → qualidade contra o critério de aceite.
- Até 3 ciclos automáticos por bloco; após a 3ª reprovação, escala a Bob.
  Critério de aceite não muda no meio do ciclo.
- Cota gratuita esgotada = `AGUARDANDO_COTA` com estado/histórico preservados;
  fallback nunca quebra a independência da revisão nem migra para pago.
- Custo R$ 0; análise técnica por bot antes de API gratuita; API paga só com
  autorização específica de Washington. Chaves só em secret, nunca em chat/repo.
- Repo privado por projeto com branch/permissões por bot, sem escrita direta
  na main; código próprio de cada bot em repositório privado separado;
  bancos separados por projeto, credenciais por agente.
- Bob designa, revisa e aprova — não executa código. GPT avalia tecnicamente.
- Testes em `tests/test_setor_desenvolvimento.py`.

## Operação real ligada — 27/12/2026

Washington autorizou implementar em 27/12/2026 às 09:29.

- Adaptadores reais em `intelligence/setor_desenvolvimento/adaptadores.py`:
  chamadas Groq/Gemini pelos conectores registrados via surrogate —
  nenhuma chave em código, repo ou log. Criador e revisor de provedores
  diferentes; 429 vira `CotaEsgotada` → `AGUARDANDO_COTA`, sem pago;
  erros transitórios 5xx/rede repetem até 3 vezes.
- Gemini: chave própria do Cérebro Híbrido, cota separada, modelo
  `gemini-flash-lite-latest` (`gemini-flash-latest` instável em
  27/12/2026: 503/timeout — erro registrado e contornado).
- Groq: chave já existente, cota compartilhada com outros projetos,
  por decisão expressa de Washington em 27/12/2026; modelo
  `openai/gpt-oss-120b`.
- Primeiro bloco real (27/12/2026): `util_texto.slug` gerado pelo
  criador Groq, revisado pelo Gemini (`SEM_DEFEITOS`), qualidade com
  testes executados — aprovado no 1º ciclo. Código em
  `intelligence/setor_desenvolvimento/util_texto.py`, testes em
  `tests/test_util_texto.py`. Tentativas anteriores reprovaram por
  infraestrutura local (pytest ausente no ambiente) e instabilidade
  do Gemini, não pelo artefato; medidas aplicadas e registradas aqui.
- Testes do setor: pipeline aprova, criador não revisa, cota preserva
  estado, 3 reprovações escalam a Bob, adaptadores/extração — todos
  passando em 27/12/2026.

## Integração orquestrador <-> adaptadores (27/12/2026, branch correcao-gpt-2026-12-27)

- `adaptadores.Provedor` (nome+modelo+função) é a dependência injetável;
  `adaptadores.montar_callbacks` monta gerador/revisor/executor e recusa
  criador e revisor com mesmo provedor **ou** mesmo modelo.
- `SetorDesenvolvimento.executar_com_provedores` / `executar_pipeline`
  ligam criação -> revisão -> correção -> re-revisão -> qualidade, com
  identidade dos provedores registrada nas evidências do bloco.
- 429/`CotaEsgotada` em qualquer etapa vira `AGUARDANDO_COTA`, estado
  preservado, sem fallback pago e sem troca de provedor.
- Qualidade pode rodar pelo `executor_isolado`: subprocesso Python
  `-I -E -s`, ambiente mínimo sem herdar segredos, cwd temporário,
  limites por rlimit e, quando a sonda `unshare -rn` passa, namespace
  de rede vazio (`rede_isolada=True` provado neste ambiente). Limite
  honesto: isolamento de processo/namespace neste host, não container.
- Teste integrado reproduzível sem credenciais reais:
  `tests/test_setor_integracao.py` (provedores simulados pela mesma
  interface dos reais). Detalhes em `docs/CORRECAO-GPT-2026-12-27.md`.
