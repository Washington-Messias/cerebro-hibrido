-- Roles de teste. Executar como administrador SOMENTE em cerebro_test_*.
-- O script NÃO define senhas; use \password interativamente.
DO $$
BEGIN
  IF current_database() NOT LIKE 'cerebro_test%' THEN
    RAISE EXCEPTION 'Recusado: banco % não é cerebro_test_*', current_database();
  END IF;
END $$;

DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='cerebro_founder') THEN
    CREATE ROLE cerebro_founder LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS;
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='cerebro_gpt') THEN
    CREATE ROLE cerebro_gpt LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS;
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='cerebro_muse') THEN
    CREATE ROLE cerebro_muse LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS;
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='cerebro_finance') THEN
    CREATE ROLE cerebro_finance LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS;
  END IF;
END $$;

ALTER ROLE cerebro_founder NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS;
ALTER ROLE cerebro_gpt NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS;
ALTER ROLE cerebro_muse NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS;
ALTER ROLE cerebro_finance NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS;

SET search_path TO cerebro_mvp, public;

INSERT INTO app_principals(db_role, principal_id, principal_role) VALUES
 ('cerebro_founder','Washington','founder'),
 ('cerebro_gpt','gpt','gpt'),
 ('cerebro_muse','muse','muse'),
 ('cerebro_finance','finance','finance')
ON CONFLICT(db_role) DO UPDATE
SET principal_id=EXCLUDED.principal_id, principal_role=EXCLUDED.principal_role, active=TRUE;

INSERT INTO app_project_access(db_role, project_id, can_read, can_write) VALUES
 ('cerebro_gpt','project-gpt',TRUE,TRUE),
 ('cerebro_muse','project-muse',TRUE,TRUE),
 ('cerebro_gpt','cerebro-hibrido',TRUE,TRUE),
 ('cerebro_muse','cerebro-hibrido',TRUE,TRUE)
ON CONFLICT(db_role,project_id) DO UPDATE
SET can_read=EXCLUDED.can_read, can_write=EXCLUDED.can_write;

REVOKE ALL ON ALL TABLES IN SCHEMA cerebro_mvp FROM PUBLIC;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA cerebro_mvp FROM PUBLIC;

-- GRANT CONNECT deve ser executado fora deste arquivo com o nome literal do DB:
-- GRANT CONNECT ON DATABASE cerebro_test_gate TO cerebro_founder,cerebro_gpt,cerebro_muse,cerebro_finance;
-- O runbook abaixo fornece o comando parametrizado para o administrador.

GRANT USAGE ON SCHEMA cerebro_mvp TO cerebro_founder,cerebro_gpt,cerebro_muse,cerebro_finance;

GRANT SELECT, INSERT, UPDATE ON proposals TO cerebro_founder,cerebro_gpt,cerebro_muse;
GRANT SELECT, INSERT ON proposal_versions,reviews,consensus_records,audit_events TO cerebro_founder,cerebro_gpt,cerebro_muse;
GRANT SELECT ON schema_migrations TO cerebro_founder,cerebro_gpt,cerebro_muse,cerebro_finance;

-- SELECT FOR UPDATE requer privilégio UPDATE em ao menos uma coluna.
-- Conceder apenas na chave imutável usada para serializar writers.
GRANT SELECT, UPDATE(id) ON transaction_guard TO cerebro_founder,cerebro_gpt,cerebro_muse,cerebro_finance;

GRANT SELECT, INSERT, UPDATE ON provider_authorizations,expense_authorizations,expense_ledger,financial_blocks
TO cerebro_founder,cerebro_finance;
GRANT SELECT, INSERT ON audit_events TO cerebro_finance;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA cerebro_mvp
TO cerebro_founder,cerebro_gpt,cerebro_muse,cerebro_finance;

-- app_principals/app_project_access ficam sem SELECT direto.
-- SECURITY DEFINER functions são o único caminho de leitura de identidade.
