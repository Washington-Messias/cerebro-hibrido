# Integração do orquestrador central com a ponte/API — pacote v0.1

## Objetivo

Adicionar ao orquestrador central existente um cliente de transporte sob demanda para a API já publicada. Não cria outro orquestrador, não altera tabelas do banco, não migra dados e não publica nada na infraestrutura.

Gateway configurado por padrão (desde a correção de segurança de 28/12/2026, branch `correcao-seguranca-ponte-2026-12-28`):

`https://cerebro-hibrido-ponte.washingtonmessias67.workers.dev`

Contrato utilizado (OpenAPI 3.1.0 fornecido pelo fundador):

- `GET /health` (saúde do Worker da Ponte; a API Vercel segue com `GET /api/health` atrás do gateway)
- `GET /api/orders`
- `GET /api/orders/{id}`
- `POST /api/orders/{id}/debate`
- `POST /api/orders/{id}/stance`
- `GET /api/alerts`

O pacote não usa nem implementa `POST /api/orders/{id}/decision`.

## Arquivos

- `core/orchestrator/bridge_client.py`: cliente HTTP sem dependências externas.
- `core/orchestrator/bridge_cli.py`: comandos explícitos, executados somente quando chamados.
- `tests/test_bridge_client.py`: testes com HTTP simulado, sem credenciais ou rede.
- `PATCH-cli.py.diff`: pequeno patch para encaminhar `cerebro bridge ...` pela CLI central existente.

## Configuração no host do Cérebro/Muse

Definir como variáveis de ambiente/secret do host — nunca em chat, arquivo versionado, argumento de terminal ou log:

```text
CEREBRO_BRIDGE_BASE_URL=https://cerebro-hibrido-ponte.washingtonmessias67.workers.dev
CEREBRO_BRIDGE_AUTH=api_key
CEREBRO_BRIDGE_API_KEY=<secret instalado no host>
CEREBRO_BRIDGE_AGENT=muse
```

Para o GPT, a instalação deve usar credencial própria e `CEREBRO_BRIDGE_AGENT=gpt`. Se a API estiver configurada para Bearer, usar `CEREBRO_BRIDGE_AUTH=bearer` e `CEREBRO_BRIDGE_BEARER_TOKEN`; não configurar os dois métodos simultaneamente.

O valor de `CEREBRO_BRIDGE_AGENT` é apenas o rótulo enviado no corpo. A API deve continuar derivando/validando a identidade a partir da credencial, rejeitando spoofing. A credencial Muse não pode ser reutilizada para GPT, e nenhuma credencial de agente pode autorizar decisões do fundador.

## Comandos sob demanda

```bash
python -m core.orchestrator bridge health
python -m core.orchestrator bridge orders
python -m core.orchestrator bridge show <order_id>
python -m core.orchestrator bridge alerts
python -m core.orchestrator bridge debate <order_id> --kind parecer --text "Parecer técnico..."
python -m core.orchestrator bridge stance <order_id> --position consenso
```

`stance` aceita `consenso`, `sem_consenso` ou `condicoes`. Não converter automaticamente `condicoes` em consenso local: o contrato da API e o modelo local não têm equivalência semântica exata.

## Limites deliberados

1. Sem polling em background, cron ou processo persistente. Os comandos só consultam quando invocados. A automação 20–30 minutos permanece uma decisão/implantação separada.
2. Sem invocação autônoma de GPT/Muse. O conector transporta mensagens; não chama API de modelo nem acorda o ChatGPT.
3. Sem escrita em `POST /decision`. Só Washington, por canal de autenticação próprio, pode decidir `liberar`, `cancelar` ou `debate`.
4. Sem criação automática de ordem remota a partir de proposta local. O contrato não documenta idempotência nem chave de deduplicação; repetir um POST de criação poderia duplicar ordens.
5. Sem importação automática de debate/posição para `reviews` ou `consensus_records` locais. A API e o banco local têm esquemas e semânticas diferentes; o Muse deve revisar e fazer o mapeamento explícito em uma etapa posterior.
6. O contrato OpenAPI não define schemas de resposta, identidade server-side, paginação, rate limit ou idempotência. O cliente trata respostas como JSON opaco e não presume campos não documentados.
7. Não armazenar nem imprimir tokens. Redirecionamentos são recusados para evitar encaminhar credenciais a outro host. POST não é repetido automaticamente.

## Integração com o fluxo central

A primeira integração segura é transporte/observabilidade: o operador consulta ordens/alertas, abre uma ordem e registra debate/posição usando identidade configurada no host. O orquestrador local continua sendo a autoridade de governança para propostas, pareceres formais, consenso válido, decisão do fundador e execução.

Antes de ativar qualquer sincronização bidirecional, o Muse deve apresentar ao GPT para revisão:

- amostras reais e sanitizadas das respostas da API;
- prova de que identidade é derivada da credencial e não do campo `author`;
- regra de vínculo explícito entre `order_id` remoto e `proposal_id` local;
- tratamento de duplicidade, paginação, concorrência e falhas parciais;
- testes de regressão garantindo que GPT/Muse não conseguem chamar a decisão do fundador.

## Instalação e testes

Copiar os arquivos preservando os caminhos na raiz do repositório. O Muse deve aplicar o `PATCH-cli.py.diff` à CLI central, revisar o diff e executar os testes. Executar:

```bash
python -m unittest tests.test_bridge_client -v
python -m compileall -q core/orchestrator/bridge_client.py core/orchestrator/bridge_cli.py
```

Testes não usam a API real, não exigem chaves e não geram custo. A integração deve ser feita em branch de trabalho, nunca diretamente em `main`.

## Integração realizada em 28/12/2026 (branch `integracao-ponte-2026-12-28`)

Integração feita por Bob a pedido de Washington, a partir da `main` (`06e11fd`), **sem merge, sem produção, sem cron, sem Neon, sem despesa e sem ampliar permissões**. GPT fará revisão técnica independente antes de qualquer merge.

### Correções aplicadas sobre o pacote v0.1 (erro → medida)

1. **Agente `bob` recusado pelo cliente.** `BridgeConfig.from_env()` aceitava só `gpt`/`muse`, mas o OpenAPI publicado aceita `author` `gpt|bob|muse` e a chave do Bob é vinculada ao ator `bob` pelo anti-spoofing da API — com `muse`, as escritas do Bob seriam recusadas (403). Medida: `from_env` aceita `gpt|bob|muse` e segue recusando `washington` (fundador não é identidade de agente). Testes de regressão novos cobrem os dois casos. A configuração do host do Bob deve usar `CEREBRO_BRIDGE_AGENT=bob`.
2. **`cerebro bridge --help` quebrava.** O hunk do `PATCH-cli.py.diff` foi aplicado manualmente (o contexto `@@ -170,1` não batia com a CLI atual), mas com `argparse.REMAINDER` o argparse central interceptava o `--help` do subcomando ("unrecognized arguments"). Medida: `cli.main()` despacha `bridge` para `bridge_cli.main()` antes do argparse central; o parser `bridge` foi mantido. Verificado: `bridge --help` mostra a ajuda da ponte (exit 0).
3. **Código de saída descartado.** `core/orchestrator/__main__.py` chamava `main()` sem `SystemExit`, então até erro da ponte saía com exit 0. Medida: `raise SystemExit(main())`. Verificado: `bridge health` sem credencial no ambiente sai com exit 2 e mensagem sanitizada; comandos centrais seguem exit 0.

O arquivo `PATCH-cli.py.diff` não foi versionado: é o artefato de encaminhamento do pacote, já consumido pela aplicação manual acima.

### Compatibilidade com a API publicada (28/12/2026)

Verificado **ao vivo, sem chave** (nenhuma escrita real foi feita nesta rodada):

- `GET /openapi.json` responde 200 e lista exatamente os paths que o cliente usa, mais `POST /api/orders` e `POST /api/orders/{id}/decision` (este, deliberadamente sem método no cliente).
- Schemas do OpenAPI: `debate` exige `author` em `gpt|bob|muse|washington` e `text`; `stance` exige `author` em `gpt|bob|muse` e `position` em `consenso|sem_consenso|condicoes` — idênticos ao que o cliente envia. `stance` com `condicoes` **não** é convertido em consenso local.
- Segurança do OpenAPI: `apiKey` no header `x-api-key` e `bearer` HTTP — os dois modos que o cliente implementa.
- `GET /api/health` e `GET /api/orders` sem chave respondem **401**, confirmando que a autenticação está ativa na API publicada.

Verificado **só por contrato/teste simulado** (a chave do Bob não foi usada nesta rodada):

- Aceite da chave, anti-spoofing na prática (403 ao assinar por outro ator) e formato das respostas — cobertos pelos testes com HTTP simulado e pelo histórico da API; escrita real em ordens fica para rodada própria, com a credencial instalada no host.

### Testes

- Novos: `tests/test_bridge_client.py` — 12 testes (10 do pacote + 2 da correção do agente), HTTP simulado, sem rede nem credencial real (a credencial de teste `secret-test` é fictícia).
- Suíte completa na branch: **126 passed, 9 skipped** (pytest 9.2.0, Python 3.12.3). Baseline da `main` no mesmo ambiente: **114 passed, 9 skipped** — os 9 skipped são os testes PostgreSQL que exigem DSN descartável, inalterados.
- `compileall` limpo em `bridge_client.py`, `bridge_cli.py` e `cli.py`.

### Limitações que permanecem

- Transporte sob demanda apenas: sem polling, sem sincronização API→banco local, sem mapeamento `order_id`↔`proposal_id` (etapas posteriores, conforme "Limites deliberados").
- Respostas da API tratadas como JSON opaco; o OpenAPI não define schemas de resposta, paginação nem rate limit.
- Isolamento/identidade dependem da API derivar o ator da credencial; o cliente só rotula `author` conforme o ambiente do host.

## Correção de segurança da Ponte/API — 28/12/2026 (branch `correcao-seguranca-ponte-2026-12-28`)

Pacote GPT v1 (`cerebro-hibrido-correcao-seguranca-ponte-v1`) revisado e aplicado sobre `integracao-ponte-2026-12-28` (91134e0). Cada alegação P0 foi verificada contra o código real **antes** de corrigir:

| Alegação | Veredito | Evidência (código da branch `integracao-ponte-2026-12-28`) |
|---|---|---|
| (a) API não exige fundador em `POST /decision` | **Confirmada** | `api/index.js` linhas 24–25: ator só podia ser `gpt`/`bob` (não existia ator fundador); linhas 41–42: o bloco `decision` gravava `by:'washington'` sem nenhuma checagem de ator — qualquer credencial de agente decidia como fundador. Agravante: no `debate` (linha 37), a credencial de Bob podia declarar `author:'washington'` (só `gpt` era bloqueado para Bob). |
| (b) Criação de ordens sem exigir fundador | **Confirmada** | `api/index.js` linha 33: `POST /orders` aceitava qualquer credencial autenticada (gpt/bob), sem gate de fundador. |
| (c) Worker encaminha decisão com `BOB_KEY` | **Confirmada** | `cloudflare-ponte/src/index.js` linha 28: `who==="washington"\|\|who==="bob"` usava `BOB_KEY` no upstream e forçava `author:who` até na decisão. O Worker bloqueava decisão de agente na própria camada (linha 25), mas o upstream ia com a chave errada — e o acesso direto à API Vercel contornava o Worker. O GET de ordem individual (linha 21) também caía para `BOB_KEY` quando o chamador era o fundador. |
| (d) Cliente Python contorna a Ponte e usa `/api/health` | **Confirmada** | `core/orchestrator/bridge_client.py` linha 16: default era a URL da API Vercel; linha 116: `health()` chamava `/api/health`, enquanto o Worker expõe `/health` (`cloudflare-ponte/src/index.js` linha 15). |

### O que foi aplicado

- `api/api-security.mjs` (novo): `resolveActor` deriva o ator só da credencial server-side, com comparação em tempo constante e **fail-closed** se a mesma chave estiver configurada para mais de um papel; `canClaimAuthor` valida o `author` declarado por ação; `isAllowedDecision` fixa o enum `liberar|cancelar|debate`.
- Patch 0001 (`api/index.js`): criação de ordens e `/decision` só com ator `washington` (403 `founder_only`); enum da decisão validado (400); debate/stance validados por `canClaimAuthor`; validação básica de título/texto da ordem.
- Patch 0002 (`cloudflare-ponte/src/index.js`): nova `upstreamKey(who, env)` — fundador encaminha com `FOUNDER_KEY`, Bob com `BOB_KEY`, GPT com `GPT_KEY` (também no GET de ordem individual); decisão não recebe mais `author` forçado no corpo; enum da decisão validado no Worker (400); regex de Bearer case-insensitive.
- Patch 0003 (`bridge_client.py`): default passa a ser a Ponte Cloudflare e `health()` usa `/health`. As demais rotas do cliente (`/api/orders`, `/api/orders/{id}`, `/api/alerts`, debate, stance) batem com as rotas expostas pelo Worker — compatibilidade conferida rota a rota.
- Patch 0004 (`tests/test_bridge_client.py`): health termina em `/health` e teste do gateway padrão.
- `tests/security.test.mjs` (novo): 7 testes unitários da política de identidade/autorização, só com credenciais fictícias.

**Erro no caminho e medida:** `git apply --check` recusou os 4 patches (contexto mínimo dos hunks não casava com os arquivos reais da branch). Medida: nada foi forçado (`--reject`/edição cega); cada diff foi revisado e aplicado manualmente, linha a linha, sobre o código real, com `node --check` de sintaxe após cada arquivo. Resultado funcional idêntico ao dos patches.

### Testes executados

- `node --test tests/security.test.mjs`: **7/7 aprovados**.
- Python: suíte completa **127 passed, 9 skipped** (baseline da branch de origem: 126/9 — +1 teste novo do patch 0004, sem regressões); `tests.test_bridge_client` **13/13**; `python -m compileall -q core/orchestrator` limpo.
- Integração descartável/local (API real da branch rodando localmente com `@vercel/blob` simulado em memória e credenciais fictícias; nenhuma chamada à produção):
  - criar ordem como GPT → **403**; como Bob → **403**; como fundador → **201**.
  - GPT `/decision` → **403**; Bob `/decision` → **403**.
  - Bob com `author:'washington'` no debate → **403**; GPT idem → **403**.
  - Bob debate próprio → **200**; GPT stance própria → **200**.
  - fundador com decisão fora do enum → **400**; fundador `liberar` → **200** (`executavel_aguardando_bob`).
  - chave errada → **401**; chave repetida entre papéis (fundador = Bob) → **401 fail-closed** em qualquer rota.
  - Worker local com `fetch` simulado: Bob `/decision` → **403 sem chamar o upstream**; fundador `/decision` → **200 com `FOUNDER_KEY` no upstream e sem `author` forçado**; Bob debate → upstream com `BOB_KEY` e `author:'bob'`.

### Estado dos secrets e o que falta para valer em produção

- **Não confirmado** se já existe `CEREBRO_API_KEY_FOUNDER` na Vercel correspondente ao `FOUNDER_KEY` do Worker — confirmar exigiria acessar os secrets, o que não foi feito nesta rodada (nenhum secret foi criado, lido, rotacionado ou revelado; nenhum valor aparece neste documento, no Git ou nos testes).
- **Enquanto esse secret não existir (distinto das chaves de GPT e Bob) e não houver deploy autorizado da Vercel e do Worker, a correção NÃO está em produção e o P0 permanece aberto na API publicada.** A configuração do secret + deploy dependem de autorização expressa de Washington.
- Sem merge: esta branch aguarda a revisão técnica independente do GPT antes de qualquer integração na `integracao-ponte-2026-12-28`/`main`.

**Nota de publicação da branch:** o primeiro push criou a branch a partir da `main` (comportamento da ferramenta de push), sem os arquivos que só existiam na `integracao-ponte-2026-12-28`. Erro detectado na leitura de volta e corrigido no ato: segundo push com `core/orchestrator/bridge_cli.py`, `core/orchestrator/cli.py` e `core/orchestrator/__main__.py` da base da integração. Conferência final: a branch contém os 6 arquivos da integração + os 7 arquivos desta correção, com blobs idênticos aos locais.

## Deploy em produção — 28/12/2026 (autorizado expressamente por Washington às 07:55 -03)

### Secrets configurados (valores nunca registrados)

- Segredo novo e forte gerado no host (aleatório, 64 caracteres), distinto das chaves de GPT e Bob.
- Vercel (projeto `cerebro-hibrido-api`): variável `CEREBRO_API_KEY_FOUNDER` criada, tipo **sensitive**, alvo **production** — confirmada na listagem de variáveis (só metadados).
- Cloudflare (Worker `cerebro-hibrido-ponte`): secret `FOUNDER_KEY` gravado com o **mesmo valor** (PUT confirmado; listagem posterior mostra os nomes BOB_KEY, FOUNDER_KEY, GPT_KEY, MCP_KEY). Os secrets de GPT/Bob/MCP não foram lidos, alterados ou rotacionados.

### Deploys (a partir da branch `correcao-seguranca-ponte-2026-12-28`, head `99692c5`, sem merge)

- **API Vercel:** deployment `dpl_142jCL7TR8b43dkxoeYG3ypqdzQQ`, criado 2026-12-28T11:00:36Z, estado **READY**, alvo production, URL única `cerebro-hibrido-l5dc128bv-washingtonmessias-projects.vercel.app`, alias de produção `cerebro-hibrido-api-washingtonmessias-projects.vercel.app`. Arquivos: `api/index.js`, `api/api-security.mjs`, `package.json`, `vercel.json` da branch.
- **Worker Cloudflare `cerebro-hibrido-ponte`:** upload confirmado, `modified_on` 2026-12-28T11:01:08Z, URL `https://cerebro-hibrido-ponte.washingtonmessias67.workers.dev`. Binding D1 `DB` preservado; o agendamento **já existente** (`*/30 * * * *`, criado em 26/12) foi verificado antes/depois e **permaneceu intacto** — nenhum cron novo foi criado.

### Testes ao vivo pós-deploy (evidência sanitizada, sem valores de chave)

| Teste | Resultado |
|---|---|
| API `GET /api/health` sem chave | **401** ✅ |
| API `GET /api/health` com credencial do fundador | **200** ✅ |
| API `GET /api/orders` com credencial do fundador | **200** (lista vazia — ver pendência do Blob abaixo) |
| Ponte `GET /health` público | **200** ✅ |
| Ponte `GET /api/orders` sem chave | **401** ✅ |
| Ponte `GET /api/orders` com credencial do fundador | **200** (cópia D1 com as ordens reais) ✅ |
| Ponte `POST /decision` sem chave | **401** ✅ |
| Ponte `POST /decision` do fundador em ordem inexistente | **404 `not_found`** — a identidade do fundador passou na Ponte e a chave `FOUNDER_KEY` foi aceita no upstream (não foi 401/403); a ordem é que não existe na leitura atual da API |
| Interface de Ordens: `createorder` com a chave antiga (agente/Bob) | **403 `founder_only`** ✅ — prova ao vivo de que agente não cria mais ordem |
| Interface de Ordens: chave atualizada para a do fundador (`setapikey`) | aceita e validada pela própria ação |
| Interface de Ordens: `createorder` com a chave do fundador | autenticação aprovada (saiu o 403); a gravação falhou com **500** pela pendência do Blob abaixo |

### Erro encontrado no caminho e medida — Vercel Blob suspenso (pré-existente)

- **Sintoma:** `POST /api/orders` com a credencial do fundador retorna **500**; o log de runtime mostra `BlobStoreSuspendedError: Vercel Blob: This store has been suspended` em `put()` (`saveOrder`). A leitura (`list`) responde 200 com lista vazia.
- **É pré-existente ao deploy:** a verificação de rotina das 02:33 (-03) de 28/12 — horas antes deste deploy (11:00Z) — já lia **0 ordens** na interface; o erro de suspensão só aparece quando há tentativa de escrita. O deploy não alterou variáveis nem a store.
- **Medida nesta rodada:** nenhuma alteração de storage (fora do escopo autorizado). As ordens não estão perdidas para leitura: a cópia sincronizada no D1 da Ponte responde normalmente com as ordens reais.
- **Pendência (decisão de Washington):** verificar no painel da Vercel → Storage → store de Blob da API (`cerebro-hibrido-debate2`) o motivo da suspensão e reativá-la, ou autorizar nova store + novo `BLOB_READ_WRITE_TOKEN`. Enquanto isso, **criar ordem, registrar debate/stance/decisão e qualquer escrita na API retornam erro**, embora toda a autenticação nova já esteja valendo.
- **Testes ao vivo que ficaram impossíveis por causa do Blob** (e não da correção): criar ordem TESTE 201 de ponta a ponta; decisão do fundador 200 gravada; debate/stance de Bob/GPT gravados (200). As chaves de GPT/Bob também não foram manuseadas por esta rodada (ficam nos canais próprios); o bloqueio de agente foi provado ao vivo pela interface (403 acima) e o restante pela suíte local/descartável da seção anterior.

### Consequência registrada — interface de Ordens com chave do fundador

- A interface passou a guardar a chave do **fundador** (canal do próprio Washington): criar ordem e decisão do fundador voltam a ser dela assim que o Blob for reativado.
- Efeito colateral conhecido: as ações da interface que registram **debate/stance como Bob** (`adddebateentry`/`registerstance`) usam a mesma chave guardada; com a chave do fundador, a API só aceita debate como `washington` e **não aceita stance do fundador** (por desenho). O fluxo do Bob por essas ações fica pendente de uma evolução da interface (duas chaves: fundador para criar/decidir, Bob para debate/stance) — decisão para Washington/revisão do GPT, fora do escopo deste deploy.

### Estado final

- Correção de segurança **em produção e valendo na autenticação** (401 sem chave, fundador reconhecido nos dois lados, agente bloqueado de criar/decidir).
- Escrita de dados **bloqueada por causa externa** (Blob suspenso, pré-existente), aguardando decisão de Washington sobre o storage.
- Sem merge em nenhuma branch; esta branch segue aguardando a revisão técnica independente do GPT.
