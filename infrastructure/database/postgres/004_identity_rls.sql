-- Runtime identity, project isolation and founder-only decisions.
SET search_path TO cerebro_mvp, public;

CREATE TABLE IF NOT EXISTS app_principals (
    db_role NAME PRIMARY KEY,
    principal_id TEXT NOT NULL UNIQUE,
    principal_role TEXT NOT NULL CHECK
      (principal_role IN ('gpt','muse','founder','service','finance')),
    active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS app_project_access (
    db_role NAME NOT NULL REFERENCES app_principals(db_role),
    project_id TEXT NOT NULL,
    can_read BOOLEAN NOT NULL DEFAULT TRUE,
    can_write BOOLEAN NOT NULL DEFAULT FALSE,
    PRIMARY KEY(db_role, project_id)
);

REVOKE ALL ON app_principals, app_project_access FROM PUBLIC;

CREATE OR REPLACE FUNCTION app_principal_id()
RETURNS TEXT LANGUAGE sql STABLE SECURITY DEFINER
SET search_path = cerebro_mvp, pg_temp
AS $$
  SELECT principal_id FROM app_principals
  WHERE db_role = session_user AND active = TRUE
$$;

CREATE OR REPLACE FUNCTION app_principal_role()
RETURNS TEXT LANGUAGE sql STABLE SECURITY DEFINER
SET search_path = cerebro_mvp, pg_temp
AS $$
  SELECT principal_role FROM app_principals
  WHERE db_role = session_user AND active = TRUE
$$;

CREATE OR REPLACE FUNCTION can_access_project(p_project_id TEXT)
RETURNS BOOLEAN LANGUAGE sql STABLE SECURITY DEFINER
SET search_path = cerebro_mvp, pg_temp
AS $$
  SELECT EXISTS (
    SELECT 1 FROM app_project_access a
    WHERE a.db_role = session_user
      AND a.project_id = p_project_id
      AND a.can_read = TRUE
  )
$$;

CREATE OR REPLACE FUNCTION can_write_project(p_project_id TEXT)
RETURNS BOOLEAN LANGUAGE sql STABLE SECURITY DEFINER
SET search_path = cerebro_mvp, pg_temp
AS $$
  SELECT EXISTS (
    SELECT 1 FROM app_project_access a
    WHERE a.db_role = session_user
      AND a.project_id = p_project_id
      AND a.can_write = TRUE
  )
$$;

CREATE OR REPLACE FUNCTION is_founder()
RETURNS BOOLEAN LANGUAGE sql STABLE SECURITY DEFINER
SET search_path = cerebro_mvp, pg_temp
AS $$
  SELECT COALESCE(app_principal_role() = 'founder', FALSE)
$$;

CREATE OR REPLACE FUNCTION is_finance_operator()
RETURNS BOOLEAN LANGUAGE sql STABLE SECURITY DEFINER
SET search_path = cerebro_mvp, pg_temp
AS $$
  SELECT COALESCE(app_principal_role() IN ('founder','finance'), FALSE)
$$;

CREATE OR REPLACE FUNCTION enforce_mvp_actor()
RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE expected_agent TEXT;
BEGIN
  IF app_principal_id() IS NULL THEN
    RAISE EXCEPTION 'Principal não autenticado';
  END IF;
  IF TG_TABLE_NAME IN ('reviews','consensus_records') THEN
    expected_agent := app_principal_id();
    IF NEW.agent <> expected_agent OR app_principal_role() NOT IN ('gpt','muse') THEN
      RAISE EXCEPTION 'Agente informado não corresponde à identidade autenticada';
    END IF;
  ELSIF TG_TABLE_NAME = 'audit_events' THEN
    IF NEW.actor <> app_principal_id() THEN
      RAISE EXCEPTION 'Ator da auditoria não corresponde à identidade autenticada';
    END IF;
  END IF;
  RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS reviews_actor_identity ON reviews;
CREATE TRIGGER reviews_actor_identity BEFORE INSERT ON reviews
FOR EACH ROW EXECUTE FUNCTION enforce_mvp_actor();
DROP TRIGGER IF EXISTS consensus_actor_identity ON consensus_records;
CREATE TRIGGER consensus_actor_identity BEFORE INSERT ON consensus_records
FOR EACH ROW EXECUTE FUNCTION enforce_mvp_actor();
DROP TRIGGER IF EXISTS audit_actor_identity ON audit_events;
CREATE TRIGGER audit_actor_identity BEFORE INSERT ON audit_events
FOR EACH ROW EXECUTE FUNCTION enforce_mvp_actor();

CREATE OR REPLACE FUNCTION enforce_founder_decision()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF OLD.status = 'awaiting_founder'
     AND NEW.status IN ('approved','rejected') THEN
    IF NOT is_founder() OR NEW.decision_by <> app_principal_id() THEN
      RAISE EXCEPTION 'Decisão exige principal autenticado com papel founder';
    END IF;
  END IF;
  RETURN NEW;
END;
$$;
DROP TRIGGER IF EXISTS proposals_founder_decision ON proposals;
CREATE TRIGGER proposals_founder_decision BEFORE UPDATE ON proposals
FOR EACH ROW EXECUTE FUNCTION enforce_founder_decision();

-- RLS is forced so table owners do not silently bypass project policies.
ALTER TABLE proposals ENABLE ROW LEVEL SECURITY;
ALTER TABLE proposals FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS proposals_project_policy ON proposals;
CREATE POLICY proposals_project_policy ON proposals
USING (is_founder() OR can_access_project(project_id))
WITH CHECK (is_founder() OR can_write_project(project_id));

ALTER TABLE proposal_versions ENABLE ROW LEVEL SECURITY;
ALTER TABLE proposal_versions FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS proposal_versions_project_policy ON proposal_versions;
CREATE POLICY proposal_versions_project_policy ON proposal_versions
USING (is_founder() OR EXISTS (
  SELECT 1 FROM proposals p WHERE p.id=proposal_id AND can_access_project(p.project_id)
))
WITH CHECK (is_founder() OR EXISTS (
  SELECT 1 FROM proposals p WHERE p.id=proposal_id AND can_write_project(p.project_id)
));

ALTER TABLE reviews ENABLE ROW LEVEL SECURITY;
ALTER TABLE reviews FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS reviews_project_policy ON reviews;
CREATE POLICY reviews_project_policy ON reviews
USING (is_founder() OR EXISTS (
  SELECT 1 FROM proposals p WHERE p.id=proposal_id AND can_access_project(p.project_id)
))
WITH CHECK (is_founder() OR EXISTS (
  SELECT 1 FROM proposals p WHERE p.id=proposal_id AND can_write_project(p.project_id)
));

ALTER TABLE consensus_records ENABLE ROW LEVEL SECURITY;
ALTER TABLE consensus_records FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS consensus_project_policy ON consensus_records;
CREATE POLICY consensus_project_policy ON consensus_records
USING (is_founder() OR EXISTS (
  SELECT 1 FROM proposals p WHERE p.id=proposal_id AND can_access_project(p.project_id)
))
WITH CHECK (is_founder() OR EXISTS (
  SELECT 1 FROM proposals p WHERE p.id=proposal_id AND can_write_project(p.project_id)
));

ALTER TABLE audit_events ADD COLUMN IF NOT EXISTS project_id TEXT;
CREATE OR REPLACE FUNCTION set_audit_project()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF NEW.entity_type='proposal' THEN
    SELECT project_id INTO NEW.project_id FROM proposals WHERE id=NEW.entity_id::BIGINT;
  END IF;
  RETURN NEW;
END;
$$;
DROP TRIGGER IF EXISTS audit_project_scope ON audit_events;
CREATE TRIGGER audit_project_scope BEFORE INSERT ON audit_events
FOR EACH ROW EXECUTE FUNCTION set_audit_project();

ALTER TABLE audit_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_events FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS audit_project_policy ON audit_events;
CREATE POLICY audit_project_policy ON audit_events
USING (is_founder() OR is_finance_operator()
       OR (project_id IS NOT NULL AND can_access_project(project_id)))
WITH CHECK (is_founder() OR is_finance_operator()
       OR (project_id IS NOT NULL AND can_write_project(project_id)));

ALTER TABLE provider_authorizations ENABLE ROW LEVEL SECURITY;
ALTER TABLE provider_authorizations FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS provider_auth_finance_policy ON provider_authorizations;
CREATE POLICY provider_auth_finance_policy ON provider_authorizations
USING (is_finance_operator()) WITH CHECK (is_finance_operator());

ALTER TABLE expense_authorizations ENABLE ROW LEVEL SECURITY;
ALTER TABLE expense_authorizations FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS expense_auth_finance_policy ON expense_authorizations;
CREATE POLICY expense_auth_finance_policy ON expense_authorizations
USING (is_finance_operator()) WITH CHECK (is_finance_operator());

ALTER TABLE expense_ledger ENABLE ROW LEVEL SECURITY;
ALTER TABLE expense_ledger FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS expense_ledger_finance_policy ON expense_ledger;
CREATE POLICY expense_ledger_finance_policy ON expense_ledger
USING (is_finance_operator()) WITH CHECK (is_finance_operator());

ALTER TABLE financial_blocks ENABLE ROW LEVEL SECURITY;
ALTER TABLE financial_blocks FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS financial_blocks_finance_policy ON financial_blocks;
CREATE POLICY financial_blocks_finance_policy ON financial_blocks
USING (is_finance_operator()) WITH CHECK (is_finance_operator());

INSERT INTO schema_migrations(version,name)
VALUES (4,'004_identity_rls.sql') ON CONFLICT(version) DO NOTHING;
