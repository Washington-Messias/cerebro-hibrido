-- 005: harden founder decision immutability.
-- Apply only after 003/004 in a disposable test database first.
SET search_path TO cerebro_mvp, public;

CREATE OR REPLACE FUNCTION enforce_founder_decision()
RETURNS trigger
LANGUAGE plpgsql
AS $$
DECLARE
    decision_fields_changed BOOLEAN;
BEGIN
    decision_fields_changed :=
        NEW.decision_by IS DISTINCT FROM OLD.decision_by
        OR NEW.decision_at IS DISTINCT FROM OLD.decision_at
        OR NEW.decision_notes IS DISTINCT FROM OLD.decision_notes;

    -- Once a founder decision exists, it cannot be rewritten or erased through
    -- the normal runtime role, including by another founder session.
    IF OLD.status IN ('approved', 'rejected')
       AND decision_fields_changed THEN
        RAISE EXCEPTION 'Decisão terminal do fundador é imutável';
    END IF;

    IF OLD.status = 'awaiting_founder'
       AND NEW.status IN ('approved', 'rejected') THEN
        IF NOT is_founder()
           OR NEW.decision_by IS DISTINCT FROM app_principal_id()
           OR NEW.decision_at IS NULL THEN
            RAISE EXCEPTION 'Transição exige principal founder autenticado e data da decisão';
        END IF;
    END IF;

    -- A transition to an unrelated state must not smuggle decision metadata.
    IF NEW.status NOT IN ('approved', 'rejected')
       AND decision_fields_changed
       AND NOT is_founder() THEN
        RAISE EXCEPTION 'Somente founder pode alterar metadados de decisão';
    END IF;

    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS proposals_founder_decision ON proposals;
CREATE TRIGGER proposals_founder_decision
BEFORE UPDATE ON proposals
FOR EACH ROW EXECUTE FUNCTION enforce_founder_decision();

INSERT INTO schema_migrations(version, name)
VALUES (5, '005_security_hardening.sql')
ON CONFLICT (version) DO NOTHING;
