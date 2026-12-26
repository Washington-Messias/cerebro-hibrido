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
