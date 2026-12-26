# Runbook — integração e validação do pacote GPT v2

## 1. Preparar branch e DB
- Confirmar o commit-base `6cdd5dd5637d4434e11860501ec2610782b42334`.
- Criar branch de trabalho a partir da branch escolhida após reconciliação com `main`.
- Criar `cerebro_test_gate` local e vazio. Não usar Neon.
- Instalar `psycopg[binary]>=3.2,<4`.

## 2. Aplicar migrations
Definir `CEREBRO_MIGRATION_DATABASE_URL` fora do shell history quando possível.
```bash
CEREBRO_ALLOW_SCHEMA_MIGRATION=YES python scripts/postgres_migrate.py \
  --expected-database cerebro_test_gate --confirm-apply
```
A migration runner valida o nome real do banco e aceita apenas prefixos descartáveis.

## 3. Criar roles e ACL
Executar como administrador no DB de teste:
```bash
psql "$MIGRATION_DSN" -v ON_ERROR_STOP=1 -f scripts/postgres_test_roles.sql
```
Conceder CONNECT com o nome literal do DB:
```sql
GRANT CONNECT ON DATABASE cerebro_test_gate
TO cerebro_founder, cerebro_gpt, cerebro_muse, cerebro_finance;
```
Definir senhas com `\\password cerebro_founder` e repetir para as demais. Nunca armazenar senhas no repositório.

## 4. Configurar quatro DSNs
Definir fora do Git:
- `CEREBRO_TEST_FOUNDER_DATABASE_URL`
- `CEREBRO_TEST_GPT_DATABASE_URL`
- `CEREBRO_TEST_MUSE_DATABASE_URL`
- `CEREBRO_TEST_FINANCE_DATABASE_URL`

Cada DSN deve autenticar como seu login correspondente. Todas apontam ao mesmo DB descartável.

## 5. Validar identidade e configuração
```bash
python scripts/postgres_gate_preflight.py
python scripts/postgres_security_inventory.py
```
Revisar manualmente RLS/FORCE RLS, policies, grants de tabelas/sequências/funções e `SECURITY DEFINER`.

## 6. Executar testes
```bash
python -m unittest tests.test_postgres_gate tests.test_postgres_security_regression
python -m unittest discover -s tests
```
Se o repositório não for pacote Python `tests`, executar os arquivos diretamente ou ajustar o comando. Registrar skips e falhas; não declarar aprovação se testes foram ignorados.

## 7. Backup/restore
Usar `scripts/postgres_backup.py` e `scripts/postgres_restore_test.py` somente com age e PGSERVICE configurados e um DB de restore vazio com prefixo `cerebro_restore_test_`. Conferir hash, schema, contagens, constraints, testes e âncora externa. Nunca restaurar sobre Neon ou banco de trabalho.

## 8. Evidências e revisão
Preencher `docs/POSTGRES-GATE-RESULTS.md` com saídas reais, commit e versões. Muse faz revisão operacional e correções; GPT revisa independentemente o diff e evidências. Só depois Washington decide eventual avanço.
