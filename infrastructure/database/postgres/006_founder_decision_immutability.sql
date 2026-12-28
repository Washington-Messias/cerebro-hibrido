-- 006: fecha reabertura e substituição de decisões terminais do fundador.
-- Aplicar somente após backup e teste em banco descartável cerebro_test_*.
-- Não editar a migration 005 já registrada; esta migration substitui a função.
SET search_path TO cerebro_mvp, public;

CREATE OR REPLACE FUNCTION enforce_founder_decision()
RETURNS trigger
LANGUAGE plpgsql
AS $$
DECLARE
    decision_fields_changed BOOLEAN;
    valid_decision_transition BOOLEAN;
BEGIN
    decision_fields_changed :=
        NEW.decision_by IS DISTINCT FROM OLD.decision_by
        OR NEW.decision_at IS DISTINCT FROM OLD.decision_at
        OR NEW.decision_notes IS DISTINCT FROM OLD.decision_notes;

    valid_decision_transition :=
        OLD.status = 'awaiting_founder'
        AND NEW.status IN ('approved', 'rejected');

    -- Estado terminal é irreversível: nem reabrir, nem trocar approved/rejected.
    IF OLD.status IN ('approved', 'rejected') THEN
        IF NEW.status IS DISTINCT FROM OLD.status THEN
            RAISE EXCEPTION 'Decisão terminal do fundador não pode ser reaberta ou substituída';
        END IF;
        IF decision_fields_changed THEN
            RAISE EXCEPTION 'Metadados da decisão terminal são imutáveis';
        END IF;
    END IF;

    -- Metadados de decisão só podem ser escritos atomicamente na transição
    -- awaiting_founder -> approved/rejected, por principal autenticado founder.
    IF decision_fields_changed AND NOT valid_decision_transition THEN
        RAISE EXCEPTION 'Metadados só podem ser definidos na decisão terminal inicial';
    END IF;

    IF valid_decision_transition THEN
        IF NOT is_founder()
           OR NEW.decision_by IS DISTINCT FROM app_principal_id()
           OR NEW.decision_at IS NULL
           OR NEW.decision_at IS NOT DISTINCT FROM OLD.decision_at THEN
            RAISE EXCEPTION 'Transição exige principal founder autenticado e timestamp novo';
        END IF;
        IF NEW.decision_by IS NULL OR NEW.decision_by = '' THEN
            RAISE EXCEPTION 'decision_by obrigatório';
        END IF;
    END IF;

    -- Não permitir estado terminal sem metadados de autoria e data.
    IF NEW.status IN ('approved', 'rejected') THEN
        IF NEW.decision_by IS NULL OR NEW.decision_by = '' OR NEW.decision_at IS NULL THEN
            RAISE EXCEPTION 'Decisão terminal exige decision_by e decision_at';
        END IF;
    END IF;

    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS proposals_founder_decision ON proposals;
CREATE TRIGGER proposals_founder_decision
BEFORE UPDATE ON proposals
FOR EACH ROW EXECUTE FUNCTION enforce_founder_decision();

INSERT INTO schema_migrations(version, name)
VALUES (6, '006_founder_decision_immutability.sql')
ON CONFLICT (version) DO NOTHING;
