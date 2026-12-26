# Runbook PostgreSQL Gate

1. Criar `cerebro_test_gate` local e vazio.
2. Aplicar migrações 003/004 existentes com usuário migration apenas nesse DB.
3. Executar `psql "$MIGRATION_DSN" -v ON_ERROR_STOP=1 -f scripts/postgres_test_roles.sql`.
4. Definir senhas interativamente com `psql -c '\\password cerebro_founder'` e repetir para GPT, Muse e Finance.
5. Configurar `CEREBRO_TEST_FOUNDER_DATABASE_URL`, `CEREBRO_TEST_GPT_DATABASE_URL`, `CEREBRO_TEST_MUSE_DATABASE_URL`, `CEREBRO_TEST_FINANCE_DATABASE_URL` fora do Git.
6. Executar `python scripts/postgres_gate_preflight.py`.
7. Implementar os casos em `tests/CASOS-OBRIGATORIOS.md` usando schema e funções reais do projeto.
8. Executar testes originais e novos testes.
9. Criar `cerebro_restore_test_gate` vazio; executar backup criptografado age e restore; validar checksum e conteúdo restaurado.
10. Adicionar workflow CI à branch/PR; se GitHub retornar 403, registrar CI como não executado.
11. Preencher `POSTGRES-GATE-RESULTS.md`, fazer commit na branch e encaminhar evidências ao GPT.

Proibido: Neon central, dados reais, produção, credenciais reais, custos, APIs ou ativação de autonomia.
