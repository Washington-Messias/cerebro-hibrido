# Operação do MVP

Requisitos: Python 3.11 ou superior; nenhuma dependência externa, rede, API ou pagamento.

```bash
python -m core.orchestrator init
python -m core.orchestrator status
python -m unittest discover -s tests -v
```

O banco padrão fica em `data/cerebro_hibrido.sqlite3`; defina `CEREBRO_DB` para outro caminho. Não versione banco, backup, segredo ou dado pessoal.

## Fluxo de proposta

```bash
python -m core.orchestrator proposal create   --title "Título" --objective "Objetivo" --benefit "Benefício"   --risk "Risco" --cost "R$ 0" --scope "Escopo exato"   --success-criteria "Como medir" --project-id "core"

python -m core.orchestrator review 1 --agent muse --verdict recommend --notes "Parecer do Muse."
python -m core.orchestrator review 1 --agent gpt --verdict approve_with_conditions --notes "Auditoria do GPT."
python -m core.orchestrator consensus 1 --agent gpt --position consensus --notes "Concordo com a versão vigente."
python -m core.orchestrator consensus 1 --agent muse --position consensus --notes "Viável no escopo aprovado."
python -m core.orchestrator submit 1
python -m core.orchestrator decide 1 --decision approve --founder "Washington" --notes "Aprovação limitada ao escopo."
python -m core.orchestrator start 1
python -m core.orchestrator complete 1 --summary "Resultado e evidências."
```

Estados: `draft` → `under_review` → `awaiting_founder` → `approved` → `in_progress` → `completed`, com saídas `rejected` e `failed`. Estados terminais não reabrem.

Se um parecer for `reject` ou `needs_changes`, revise a proposta para uma nova versão antes de novo parecer favorável daquele agente:

```bash
python -m core.orchestrator proposal revise 1   --title "Título corrigido" --objective "Objetivo" --benefit "Benefício"   --risk "Risco" --cost "R$ 0" --scope "Escopo corrigido"   --success-criteria "Como medir" --project-id "core"
```

Pareceres antigos continuam registrados, ligados à versão anterior, e não liberam o envio da nova versão.

## Finanças

Autorização de provedor e autorização de despesa são separadas. Provedor gratuito pode ser permanente com `--review-due`; provedor pago exige `--valid-until`.

```bash
python -m core.orchestrator finance authorize-provider   --provider "Google" --service "Gemini API" --product "modelo gratuito"   --purpose "testes" --mode free --valid-from 2026-12-24   --review-due 2027-06-24 --founder "Washington" --approval-reference "APR-001"

python -m core.orchestrator finance check-provider   --provider "Google" --service "Gemini API" --product "modelo gratuito"   --purpose "testes" --mode free
```

Despesa exige provedor pago ativo, mesma finalidade, teto, moeda, período e validade. A reserva soma reservas e consumos do ciclo, respeita idempotência, expira se ficar parada e pode ser liquidada pelo valor real:

```bash
python -m core.orchestrator finance reserve   --authorization-id 1 --amount 3.00 --currency BRL   --purpose "finalidade autorizada" --idempotency-key "tentativa-1"

python -m core.orchestrator finance settle 1 --actual-amount 2.50 --actor bob --reason "consumo real"
python -m core.orchestrator finance blocks
```

Bloqueio financeiro registra motivo e enfileira o aviso ao Bob na tabela `financial_blocks` (`notification_status='pending_local'`) e na trilha de auditoria; isso não declara mensagem entregue. O MVP não faz pagamento, não cadastra cartão e não chama API.

## Auditoria e âncora

```bash
python -m core.orchestrator audit verify
python -m core.orchestrator audit anchor
python -m core.orchestrator audit verify --anchor HASH_GUARDADO_FORA_DO_BANCO
python -m core.orchestrator audit list
```

Guarde a âncora fora do banco e fora da mesma máquina. Sem âncora externa previamente guardada, exclusão da cauda não pode ser detectada. Faça backup com operações encerradas e teste a restauração periodicamente.

## Limitações

- CLI não autentica criptograficamente o ator; nome informado é metadado.
- SQLite local não é adequado para múltiplos hosts concorrentes nem produção sem revisão adicional.
- Migração aditiva de banco em versão anterior cria backup automático e registra a versão; formato antigo incompatível ou banco mais novo que o suportado é recusado sem alteração.
- Nenhum conector externo está implementado ou autorizado por este MVP.


## Beta 0.1

```bash
python scripts/beta_preflight.py
```

O preflight roda a suíte e smoke tests em banco temporário. O piloto do ADR-001 segue `beta/ROTEIRO-ADR-001.md`; criar a proposta draft exige ordem expressa de Washington e `--confirm-create`. Moedas aceitas são apenas as de `SUPPORTED_CURRENCIES`; reserva expirada não liquida como consumo; revisão de provedor gratuito vencida suspende o uso até nova revisão.

Sem consenso, o envio normal é bloqueado. Para encaminhar o impasse a Washington:

```bash
python -m core.orchestrator consensus 1 --agent muse --position no_consensus --notes "Divergência registrada."
python -m core.orchestrator submit 1 --founder-impasse --impasse-reason "Divergência técnica não resolvida."
```

Consenso é append-only e ligado à versão/hash; nova versão exige novos pareceres e novo consenso.
