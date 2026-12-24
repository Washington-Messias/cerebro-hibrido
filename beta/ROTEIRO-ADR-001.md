# Roteiro operacional — piloto ADR-001

## Etapa 0 — Preflight

Na raiz do repositório:

```bash
python scripts/beta_preflight.py
```

Executa a suíte de testes e smoke tests em banco temporário, sem tocar o banco
de trabalho. Se falhar, não iniciar o piloto: corrigir antes e registrar.

## Etapa 1 — Abrir a proposta

Somente com ordem expressa de Washington para registrar o piloto no banco de
trabalho, conferindo antes o caminho em `CEREBRO_DB` (ou o padrão
`data/cerebro_hibrido.sqlite3`):

```bash
python scripts/iniciar_piloto_adr001.py --founder Washington --confirm-create
```

Cria apenas uma proposta `draft`. Não cria parecer, não envia, não aprova e não
inicia execução. Guarde o ID retornado.

## Etapa 2 — Pareceres separados

GPT e Muse avaliam a mesma versão do ADR e do estado real do repositório.
Cada parecer é registrado com o agente correto, ligado à versão/hash vigentes:

```bash
python -m core.orchestrator review ID --agent gpt --verdict approve_with_conditions --notes "PARECER INTEGRAL OU REFERÊNCIA IMUTÁVEL"
python -m core.orchestrator review ID --agent muse --verdict recommend --notes "PARECER INTEGRAL OU REFERÊNCIA IMUTÁVEL"
```

Use `reject` ou `needs_changes` quando for o caso. Parecer favorável não deve
esconder discordância. Pedido de correção exige nova versão da proposta antes
de novo parecer favorável do mesmo agente.

## Etapa 3 — Submeter a Washington

Somente com os dois pareceres vigentes e sem rejeição/pedido de alteração
pendente:

```bash
python -m core.orchestrator submit ID
```

## Etapa 4 — Decisão de Washington

```bash
python -m core.orchestrator decide ID --decision approve --founder Washington --notes "Escopo exato aprovado e limites."
```

Ou `--decision reject`. Aprovação vale só para o escopo da proposta e das notas.

## Etapa 5 — Execução autorizada e encerramento

```bash
python -m core.orchestrator start ID --actor muse
python -m core.orchestrator complete ID --summary "Resultado, evidências, métricas e limitações."
```

Falha usa `--failed` com o motivo. Estado terminal não reabre; correção nova é
nova proposta ou nova versão, conforme as regras.

## Etapa 6 — Auditoria e registro

```bash
python -m core.orchestrator proposal show ID
python -m core.orchestrator audit verify
python -m core.orchestrator audit anchor
```

A âncora fica guardada fora do banco e fora da máquina. Preencher
`beta/REGISTRO-PILOTO.md` com métricas, evidências e rescaldo.

## Interromper e escalar a Washington se houver

- divergência de governança não resolvida;
- necessidade de despesa, API ou credencial;
- falha de auditoria ou inconsistência de estado;
- dúvida sobre identidade ou autorização;
- pedido de acesso a dados de outro projeto;
- banco antigo em formato incompatível com a migração segura.
