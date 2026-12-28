-- Executar apenas no banco descartável cerebro_test_* após migrations 003-006.
-- Pré-condição: projeto e logins de teste já preparados pelo gate PostgreSQL.
-- ADAPTAÇÃO (integração 27/12/2026): neste ambiente a identidade NÃO vem de
-- set_config('app.principal_id'); app_principal_id()/is_founder() leem
-- app_principals por session_user. Portanto este roteiro deve ser executado
-- conectado como o login cerebro_founder (principal 'Washington'), e a
-- decisão usa decision_by='Washington'. Segunda adaptação: proposals.id é
-- BIGINT neste schema (não uuid), então a variável do roteiro é BIGINT.
-- O restante é idêntico ao pacote GPT.
-- Os testes são transacionais e fazem ROLLBACK ao final.
BEGIN;
DO $$
DECLARE
  proposal_id BIGINT;
BEGIN
  INSERT INTO cerebro_mvp.proposals
    (title, objective, benefit, risk, cost_estimate, scope, success_criteria,
     project_id, version, content_hash, status, created_by, created_at, updated_at)
  VALUES
    ('regression-006', 'obj', 'benefit', 'risk', '0', 'scope', 'criteria',
     'cerebro-hibrido', 1, repeat('a',64), 'awaiting_founder', 'Washington', now(), now())
  RETURNING id INTO proposal_id;

  -- Decisão autenticada: a sessão já é cerebro_founder (ver cabeçalho).
  UPDATE cerebro_mvp.proposals
     SET status='approved', decision_by='Washington', decision_at=now(),
         decision_notes='decisão de teste' WHERE id=proposal_id;

  BEGIN
    UPDATE cerebro_mvp.proposals SET status='awaiting_founder' WHERE id=proposal_id;
    RAISE EXCEPTION 'FALHA: reabertura de approved foi aceita';
  EXCEPTION WHEN raise_exception THEN
    IF SQLERRM = 'FALHA: reabertura de approved foi aceita' THEN RAISE; END IF;
  END;

  BEGIN
    UPDATE cerebro_mvp.proposals SET status='rejected' WHERE id=proposal_id;
    RAISE EXCEPTION 'FALHA: troca approved -> rejected foi aceita';
  EXCEPTION WHEN raise_exception THEN
    IF SQLERRM = 'FALHA: troca approved -> rejected foi aceita' THEN RAISE; END IF;
  END;

  BEGIN
    UPDATE cerebro_mvp.proposals SET decision_notes='reescrita' WHERE id=proposal_id;
    RAISE EXCEPTION 'FALHA: alteração de metadados foi aceita';
  EXCEPTION WHEN raise_exception THEN
    IF SQLERRM = 'FALHA: alteração de metadados foi aceita' THEN RAISE; END IF;
  END;
END $$;
ROLLBACK;
