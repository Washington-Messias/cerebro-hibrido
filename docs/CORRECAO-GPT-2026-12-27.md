# Correção GPT 27/12/2026 — integração do pacote `cerebro-hibrido-correcao-muse-v1_0`

Branch de trabalho: `correcao-gpt-2026-12-27` (sem merge na `main`).
Pacote: SHA-256 `73ce547c48560fb1e604e3fcfb5bbf3a49b736703c9671e6489f5324283dd39b`.
Base: `main` em `06e11fd` (suíte 73/73 dos bots). Nada aplicado em
Neon/produção; nenhum gasto, provedor novo ou autonomia nova.

## Análise do pacote

**Certo**
- Migration 006 como arquivo novo, sem editar a 005 — correto e aplicado
  como veio.
- Pesquisador: lista vazia não prova custo zero (`CostNotProvenZero`) —
  correto; a `main` já tinha a metade P-01 no `research()`
  (`NAO_VERIFICADO`), faltava só o `compare_free_alternatives([])`.
- Auditor: `authorized_report_dirs` explícito, `write_report` restrito e
  sem sobrescrita — correto; preserva a correção A-01 de hoje
  (`_is_secret_file` por componentes do caminho, commit `06e11fd`),
  porque o arquivo do pacote também a contém (bases conferidas:
  todos os SHAs de `BASE-SHAs.txt` batem com a `main` atual).
- Bloqueante do setor declarado com honestidade: o pacote não finge
  integração nem isolamento — a exigência estava correta.

**Desatualizado / reconciliado**
- As instruções mandam *substituir* `pesquisador.py` e `auditor.py`
  pelos arquivos do pacote. Não substituímos: os arquivos do pacote são
  versões compactadas (sem docstrings/comentários da `main`). Aplicamos
  só o delta funcional sobre os arquivos da `main`, preservando estilo,
  docstrings e todo o comportamento já aprovado (73/73).
- `tests/test_auditor.py` do pacote não foi importado: ele troca o
  estilo de import da suíte. Mantivemos o da `main`, ajustando apenas a
  chamada `write_report` para declarar `authorized_report_dirs`.
- O roteiro `tests/postgres_006_regression.sql` precisou de duas
  adaptações aos helpers reais deste ambiente (registradas no cabeçalho
  do próprio arquivo): (1) identidade é por `session_user` em
  `app_principals` — nada de `set_config('app.principal_id')`; o roteiro
  roda conectado como `cerebro_founder`; (2) `proposals.id` é `BIGINT`,
  não `uuid`.

## O que foi implementado

### P0 — Migration 006 (imutabilidade terminal da decisão do fundador)
- `infrastructure/database/postgres/006_founder_decision_immutability.sql`
  adicionada como veio no pacote; 005 intocada.
- `scripts/postgres_migrate.py` agora aplica 003–006 (só em
  `cerebro_test*`/`cerebro_restore_test*`, com as travas existentes).
- Evidência em banco descartável `cerebro_test_gate006` (pgserver local,
  PostgreSQL do pacote pgserver; Python 3.12.3, psycopg 3.3.11):
  migrações 003–006 aplicadas; papéis do gate criados; preflight das 4
  identidades aprovado; regressão 006 adaptada passou (reabrir
  `approved`, trocar `approved -> rejected` e alterar metadados foram
  bloqueados; decisão inicial do fundador passou); tentativa do login
  GPT de alterar decisão terminal bloqueada com a exceção da 006;
  reaplicação da 006 idempotente (`schema_migrations` = 3,4,5,6, uma
  linha para a v6).

### P1 — Pesquisador
- `compare_free_alternatives([])` levanta `CostNotProvenZero`
  ("nenhuma alternativa fornecida; custo zero não pode ser presumido").
- Novo `tests/test_pesquisador_regression.py` (o do pacote, sem edição).

### P1 — Auditor
- Campo `authorized_report_dirs` (resolvido em `__post_init__`),
  separado de `authorized_dirs`.
- `write_report`: bloqueia sem raiz configurada e fora das raízes
  autorizadas, revalida após `mkdir`, grava com modo exclusivo `"x"` e
  levanta `FileExistsError` se o relatório já existir.
- Novo `tests/test_auditor_report_scope.py` (o do pacote, sem edição).
- `conftest.py` novo na raiz: põe a raiz do repo em `sys.path` para os
  imports `intelligence.*` desses testes.

### Bloqueante — Setor de Desenvolvimento: integração real
- `adaptadores.py`: `Provedor` (nome+modelo+`gerar`), `provedores_reais()`,
  `interpretar_revisao()` e `montar_callbacks(criador, revisor)`, que
  recusa criador/revisor com mesmo provedor **ou** mesmo modelo.
- `orquestrador.py`: `executar_pipeline` (criação -> revisão -> correção
  -> re-revisão -> qualidade, até `MAX_CICLOS`, escalando a Bob) e
  `executar_com_provedores`, que injeta os adaptadores e registra a
  identidade de cada provedor nas evidências do bloco.
  429/`CotaEsgotada` em qualquer etapa -> `AGUARDANDO_COTA`, estado
  preservado, evidência com `fallback_pago: False`, sem troca de
  provedor.
- `executor_isolado.py`: qualidade em subprocesso Python `-I -E -s`,
  ambiente mínimo construído do zero (não herda segredos do pai), cwd
  temporário, rlimits (CPU/memória/tamanho de arquivo/arquivos abertos)
  e timeout. Rede: sonda `unshare -rn`; neste ambiente a sonda passou e
  o teste provou `REDE_BLOQUEADA` para conexão externa, com
  `rede_isolada=True` registrado na evidência. Limite honesto: é
  isolamento de processo/namespace neste host — não é container com
  imagem própria nem sandbox de kernel dedicado.
- `tests/test_setor_integracao.py`: fluxo completo com provedores
  simulados pela mesma interface (artefato com defeito -> revisão aponta
  -> executor corrige -> re-revisão limpa -> qualidade isolada aprova);
  recusa de criador=revisor; 429 -> `AGUARDANDO_COTA` sem fallback;
  isolamento (segredo do pai invisível, timeout respeitado, rede).

## Erros encontrados e medidas (registro)

1. Executor isolado: `python -I` remove o diretório do script de
   `sys.path` e o teste do artefato não importava `artefato`
   (`ModuleNotFoundError`), reprovando a qualidade 3x e escalando.
   Medida: runner explícito que injeta só o cwd temporário em
   `sys.path` e executa via `runpy`. Suíte verde após a correção.
2. Regressão 006 (pacote): `set_config('app.principal_id')` não é o
   mecanismo de identidade deste ambiente e a variável `uuid` não
   combina com `proposals.id BIGINT` — primeira execução falhou com
   `invalid input syntax for type uuid: "1"`. Medida: adaptações
   documentadas no cabeçalho do roteiro; regressão passou.
3. Sessão da regressão sem `search_path`: `is_founder()` não resolvida
   na primeira tentativa do driver de prova. Medida: driver executa
   `SET search_path TO cerebro_mvp, public`, como os testes do gate.

## Testes (pytest real, venv local sem custo — pytest 9.2.0)

- Baseline `main`: 114 passed, 9 skipped (PostgreSQL sem DSN).
- Branch, suíte completa: **126 passed, 9 skipped**.
- Com DSNs do banco descartável: testes PostgreSQL do repo
  (gate + regressão de segurança + integração + backend unit):
  **14 passed** — ou seja, os 9 skipped também passam com a 006 aplicada.

## Pendente (decisão de Washington/GPT)

- Merge desta branch na `main` — não feito.
- Aplicar a migration 006 no Neon central — não feito; exige aprovação
  expressa de Washington e backup/restore comprovado, como manda o
  pacote.
- Documentador como registro oficial de auditoria (pergunta aberta do
  GPT na revisão dos bots) segue sem decisão de Washington.
