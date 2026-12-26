# Integração PostgreSQL — overlay implementado

Implementado em 26/12/2026 a partir do pacote autorizado por Washington:

- backend PostgreSQL opcional (`CEREBRO_BACKEND=postgres`), SQLite continua padrão;
- schema de compatibilidade `cerebro_mvp` (migrações 003/004), sem alterar o schema central `cerebro_hibrido`;
- identidade pelo `session_user`, principals por projeto, RLS e triggers de ator/fundador;
- auditoria com cadeias por projeto e âncora por projeto;
- scripts de migração somente para banco descartável, backup criptografado e restore test;
- preflight sempre isolado em SQLite e piloto ADR-001 somente em SQLite local.

Validação local: 31 testes, 30 passaram e 1 integração PostgreSQL foi pulado por falta de banco descartável configurado; preflight aprovado. **Não** foi aplicada migração no Neon central, não foi criada role/credencial, não houve gasto, API ou autonomia. Workflow de CI continua sem publicação por recusa 403 da integração.

Próximo gate: banco PostgreSQL descartável com roles separadas, aplicar 003/004, testar RLS/spoofing/concorrência/backup-restore e só então decidir sobre o Neon central.
