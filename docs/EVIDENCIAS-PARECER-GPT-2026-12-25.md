# Evidências em resposta ao parecer técnico do GPT (25/12/2026)

Commits revisados pelo GPT: `7602795`, `d22c0b6`, `85247c7`.
Veredito dele: avanço aprovado com condições, sem autonomia antes de P0/P1 e piloto.

## P0 — Autorização do Neon: existe
Washington autorizou expressamente em 25/12/2026: primeiro "pode criar o banco
PostgreSQL para ser o central" e depois escolheu "Cria no Neon gratuito,
projeto separado". Escopo: projeto Neon gratuito separado `cerebro-hibrido`,
sem cartão, sem upgrade, sem alterar projetos existentes. Nenhuma despesa foi
autorizada nem realizada.

## P0 — Testes executados
Ambiente local Python 3.12, comandos:
- `python -m unittest discover -s tests -v` → 25 testes, OK (inclui
  `test_new_review_invalidates_previous_consensus`).
- `python scripts/beta_preflight.py` → APROVADO.
Workflow de CI preparado localmente em `.github/workflows/tests.yml`, mas a
integração do GitHub recusou publicar arquivo de workflow (403); evidência
atual é a execução local registrada acima, até Washington liberar o workflow.

## P0 — Backend ativo do orquestrador
**SQLite local** (`data/cerebro_hibrido.sqlite3`, variável `CEREBRO_DB`).
O PostgreSQL central foi criado e o schema aplicado/verificado, mas o
orquestrador **ainda não está integrado** a ele. Estados distintos:
banco criado ≠ schema aplicado ≠ conexão testada pelo orquestrador ≠
orquestrador integrado ≠ piloto concluído. Hoje valem os dois primeiros.

## P1 — Integridade e finanças no PostgreSQL
Migração `infrastructure/database/postgres/002_integridade_e_financas.sql`:
hashes SHA-256 validados por constraint, idempotência em tarefas/execuções e
tabelas financeiras equivalentes às do MVP (autorização de provedor/despesa,
ledger com chave idempotente única e bloqueios registrados). Autenticação por
agente, RLS/isolamento, backup/restauração comprovada e transações do
orquestrador no PostgreSQL continuam pendentes antes de dados reais.

## P1 — Divergências documentais
- Groq/Gemini e GPT via API são desenho/opções futuras do agente de
  desenvolvimento, não integrações ativas nem provedores aprovados para gasto.
- "Provedor gratuito permanente com revisão periódica" é decisão expressa de
  Washington em 24/12/2026, registrada em `core/governance/governanca-financeira.md`;
  não elimina autorização específica por provedor.
- Piloto ADR-001: não executado, sem registro preenchido.

## Pendências residuais
Integração do orquestrador ao PostgreSQL com credencial segura; autenticação e
isolamento testados; backup/restauração comprovada; piloto manual ADR-001 com
pareceres reais e decisão de Washington; proposta separada do bot desenvolvedor.

## Correção de divergência do schema (25/12/2026)
A primeira aplicação no Neon gerou tabelas com os nomes esperados, mas colunas
diferentes do `001_schema.sql` publicado; a migração 002 falhou com rollback.
Conferência somente leitura mostrou schema vazio, exceto 1 linha em `projects`.
O schema foi recriado a partir dos arquivos publicados 001 + 002, o projeto
`cerebro-hibrido` foi reinserido e a verificação confirmou 16 tabelas,
`proposals.content_hash`, `audit_events.previous_hash/event_hash` e as
4 tabelas financeiras. Erro e medida registrados aqui e na memória do projeto.
