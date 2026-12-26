# Evidências do Gate PostgreSQL — executado em 26/12/2026

- Ambiente: PostgreSQL descartável local (pgserver), banco `cerebro_test_gate`, psycopg 3.3.11.
- Migrations 003/004/005 aplicadas somente no banco descartável.
- Preflight: 4 identidades aprovadas (founder/Washington, gpt, muse, finance), sem superuser/BYPASSRLS.
- Testes comportamentais: 8/8 aprovados — RLS leitura, spoofing GPT↔Muse, decisão só do fundador, concorrência/hash-chain, adulteração bloqueada, escrita cruzada, finance sem propostas, decisão imutável, identidade por login.
- Suíte completa: 39 testes, 38 aprovados, 1 pulado (integração opt-in sem DSN própria).
- Backup/restore: pg_dump custom + SHA-256 `ba9fd0b2f6c498b43f8daf93eaebde43e0b372e252a8c5d561e838fb00ca54c3`; restore em `cerebro_restore_test_gate` vazio com 13 tabelas, 6 propostas e 16 eventos de auditoria. Criptografia age ainda não provada neste ambiente.
- CI GitHub: não executado, workflow recusado 403 pela integração.
- Neon central: não tocado. APIs Claude/GPT em segundo plano por decisão de Washington em 26/12/2026; executores atuais são bots Gemini/Groq.
