# Integração do orquestrador central com a ponte/API — pacote v0.1

## Objetivo

Adicionar ao orquestrador central existente um cliente de transporte sob demanda para a API já publicada. Não cria outro orquestrador, não altera tabelas do banco, não migra dados e não publica nada na infraestrutura.

API configurada por padrão:

`https://cerebro-hibrido-api-washingtonmessias-projects.vercel.app`

Contrato utilizado (OpenAPI 3.1.0 fornecido pelo fundador):

- `GET /api/health`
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
CEREBRO_BRIDGE_BASE_URL=https://cerebro-hibrido-api-washingtonmessias-projects.vercel.app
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
