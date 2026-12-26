-- Executar como administrador SOMENTE em banco cerebro_test_*.
DO $$ BEGIN
 IF current_database() NOT LIKE 'cerebro_test%' THEN
  RAISE EXCEPTION 'Recusado: banco % não é cerebro_test_*', current_database();
 END IF;
END $$;
DO $$ BEGIN
 IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='cerebro_founder') THEN CREATE ROLE cerebro_founder LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS; END IF;
 IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='cerebro_gpt') THEN CREATE ROLE cerebro_gpt LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS; END IF;
 IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='cerebro_muse') THEN CREATE ROLE cerebro_muse LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS; END IF;
 IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='cerebro_finance') THEN CREATE ROLE cerebro_finance LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS; END IF;
END $$;
ALTER ROLE cerebro_founder NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS;
ALTER ROLE cerebro_gpt NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS;
ALTER ROLE cerebro_muse NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS;
ALTER ROLE cerebro_finance NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS;
SET search_path TO cerebro_mvp, public;
INSERT INTO app_principals(db_role,principal_id,principal_role) VALUES
 ('cerebro_founder','Washington','founder'),('cerebro_gpt','gpt','gpt'),
 ('cerebro_muse','muse','muse'),('cerebro_finance','finance','finance')
ON CONFLICT(db_role) DO UPDATE SET principal_id=EXCLUDED.principal_id,principal_role=EXCLUDED.principal_role,active=TRUE;
INSERT INTO app_project_access(db_role,project_id,can_read,can_write) VALUES
 ('cerebro_gpt','project-gpt',TRUE,TRUE),('cerebro_muse','project-muse',TRUE,TRUE),
 ('cerebro_gpt','cerebro-hibrido',TRUE,TRUE),('cerebro_muse','cerebro-hibrido',TRUE,TRUE)
ON CONFLICT(db_role,project_id) DO UPDATE SET can_read=TRUE,can_write=TRUE;
REVOKE ALL ON ALL TABLES IN SCHEMA cerebro_mvp FROM PUBLIC;
GRANT CONNECT ON DATABASE cerebro_test_gate TO cerebro_founder,cerebro_gpt,cerebro_muse,cerebro_finance;
GRANT USAGE ON SCHEMA cerebro_mvp TO cerebro_founder,cerebro_gpt,cerebro_muse,cerebro_finance;
GRANT SELECT,INSERT,UPDATE ON proposals TO cerebro_founder,cerebro_gpt,cerebro_muse;
GRANT SELECT,INSERT ON proposal_versions,reviews,consensus_records,audit_events TO cerebro_founder,cerebro_gpt,cerebro_muse;
GRANT SELECT ON schema_migrations TO cerebro_founder,cerebro_gpt,cerebro_muse,cerebro_finance;
GRANT SELECT,UPDATE ON transaction_guard TO cerebro_founder,cerebro_gpt,cerebro_muse,cerebro_finance;
GRANT SELECT,INSERT,UPDATE ON provider_authorizations,expense_authorizations,expense_ledger,financial_blocks TO cerebro_founder,cerebro_finance;
GRANT SELECT,INSERT ON audit_events TO cerebro_finance;
GRANT USAGE,SELECT ON ALL SEQUENCES IN SCHEMA cerebro_mvp TO cerebro_founder,cerebro_gpt,cerebro_muse,cerebro_finance;
-- Sem SELECT direto em app_principals/app_project_access: identidade via funções SECURITY DEFINER.
