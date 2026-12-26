# Parecer técnico GPT — implementação v2 do PostgreSQL Gate

**Base analisada:** branch `postgres-gate`, commit `6cdd5dd5637d4434e11860501ec2610782b42334`.
**Main observado:** `ccc3cff96265720e8bd4a65f96d8487383d547a2`.
**Natureza:** revisão estática de código e preparação de overlay. Não houve conexão com PostgreSQL, execução das migrations, CI ou restore real.

## Conclusão executiva
**Parecer: NEEDS CHANGES / NÃO LIBERAR O GATE.** O código existente já possui schema compatível, RLS, principals, backend e testes opt-in, mas ainda não demonstrava em evidência as quatro identidades independentes nem imutabilidade dos metadados da decisão do fundador. O pacote acrescenta endurecimento e instrumentos de verificação, mas não transforma testes não executados em aprovação.

## Achados confirmados na revisão estática
1. `004_identity_rls.sql` protege a transição `awaiting_founder` para `approved/rejected`, mas não impedia a alteração posterior de `decision_by`, `decision_at` e `decision_notes`.
2. `postgres_test_roles.sql` tinha `GRANT CONNECT` preso ao nome literal `cerebro_test_gate`, dificultando uso de outro DB e gerando risco de instrução copiada sem conferir alvo.
3. O script de roles concedia `UPDATE` amplo em `transaction_guard`, embora o backend use `SELECT ... FOR UPDATE` na linha de chave fixa.
4. O preflight anterior verificava quatro DSNs e flags de role, mas não comprovava que cada DSN autenticava como a identidade esperada nem que o principal cadastrado correspondia ao papel.
5. O gate anterior não possuía regressão dedicada para imutabilidade dos metadados de decisão.
6. O roteiro `beta/ROTEIRO-ADR-001.md` pulava o debate/resposta entre GPT e Muse antes da submissão, em desacordo com a governança canônica.

## Alterações entregues neste pacote
- Migration 005 para bloquear reescrita/remoção de metadados da decisão após estado terminal.
- Roles script com privilégios de coluna mínimos para `transaction_guard`, sem senha hardcoded.
- Migration runner atualizado para 003–005 e limitado a bancos descartáveis.
- Preflight que compara quatro identidades, principal/role e database.
- Inventário read-only de RLS, FORCE RLS, policies, ACL, roles e SECURITY DEFINER.
- Regressões para decisão imutável, escrita cruzada, acesso financeiro e mapeamento de identidade.
- Roteiro ADR-001 alinhado à etapa obrigatória de debate e consenso.
- Template de evidências e runbook.

## Limitações que permanecem
- A política de auditoria append-only e a hash chain não protegem contra superuser, owner com capacidade de desabilitar triggers ou adulteração coordenada; a âncora externa continua necessária.
- `verify_chain` deve ser executado por projeto e comparado a âncora externa guardada fora do banco. A integridade de uma cadeia isolada não prova ausência de truncamento sem âncora.
- O gate atual de concorrência é estreito; precisa testar operações concorrentes GPT/Muse em mais de um projeto, rollback, idempotência e ledger.
- O inventário de grants é evidência, não prova comportamental; precisa ser combinado com testes reais por identidade.
- A integração do backend ainda não substitui SQLite como default, e isso deve permanecer assim até decisão expressa.
- A branch `postgres-gate` estava divergente de `main` no momento da inspeção; Muse deve reconciliar deliberadamente, não fazer merge cego.
- A migration 005 pressupõe schema 003/004 e deve ser ensaiada em DB descartável novo e em DB de teste já migrado.
- Os testes novos usam quatro DSNs independentes; se não estiverem definidos, serão ignorados e o gate permanece inconclusivo.

## Critérios mínimos para alterar o parecer
1. Preflight aprovado com quatro logins distintos e principal mapping correto.
2. Inventário completo sem role runtime superuser/BYPASSRLS e com RLS/FORCE RLS/policies coerentes em todas as tabelas protegidas.
3. Testes comportamentais de leitura e escrita cruzada aprovados.
4. Spoofing bloqueado para GPT e Muse.
5. Somente founder consegue decidir; decisão e metadados terminais são imutáveis.
6. Finance acessa somente tabelas financeiras autorizadas.
7. Concorrência, rollback e integridade de auditoria testados.
8. Backup e restore em DB vazio validados, com âncora externa.
9. Suite original e nova executadas sem skips relevantes.
10. CI reproduzível ou justificativa documentada para não execução.

## Decisão recomendada
Muse pode integrar este overlay em branch de trabalho e executar a validação local descartável. Não deve publicar como gate aprovado antes dos critérios acima. Não tocar Neon central, dados reais, credenciais de produção, API externa, despesas ou autonomia. Depois de integrar e corrigir, Muse encaminha commit, logs e evidências para revisão técnica independente GPT e, então, para decisão de Washington.
