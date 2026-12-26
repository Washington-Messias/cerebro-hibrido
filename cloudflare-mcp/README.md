# Cérebro Híbrido — conector MCP para ChatGPT (v0.1.0)

Este pacote cria a camada MCP entre o ChatGPT e a API existente do Cérebro Híbrido. Ele **não cria outro modelo de IA** e não faz polling em segundo plano: o ChatGPT chama as ferramentas durante uma conversa, usando o contexto disponível naquela conversa.

## Ferramentas previstas

| Ferramenta | API chamada | Ação |
|---|---|---|
| `listar_ordens_pendentes` | `GET /api/orders` | leitura |
| `obter_ordem_e_debate` | `GET /api/orders/{id}` | leitura |
| `registrar_parecer_gpt` | `POST /api/orders/{id}/debate` | escrita como `author: gpt` fixo |
| `registrar_posicao_gpt` | `POST /api/orders/{id}/stance` | escrita como `author: gpt` fixo |
| `listar_alertas` | `GET /api/alerts` | leitura |

O servidor fixa `author: "gpt"` nas ferramentas de escrita. O modelo não pode escolher a identidade, registrar como Muse/Bob/Washington nem chamar o endpoint de decisão do fundador.

## Estado desta entrega

**Scaffold de código criado; ainda não está pronto para conectar ao ChatGPT.**

O `src/index.ts` contém as definições MCP e o adaptador REST para a API. O endpoint `/mcp` permanece deliberadamente bloqueado (503). Isso é intencional: expor as ferramentas sem autenticação permitiria que terceiros usassem a credencial interna da API.

O ChatGPT exige autenticação OAuth compatível para servidores MCP personalizados autenticados; não aceita simplesmente uma chave `x-api-key` arbitrária enviada pelo cliente. A implementação final precisa de:
1. Authorization Server OAuth 2.1 (Cloudflare Workers OAuth Provider).
2. Página `/authorize` com autenticação do fundador e consentimento explícito do cliente.
3. Resource Server MCP que valide tokens OAuth.
4. Escopos separados, no mínimo `cerebro:read` e `cerebro:write`.
5. Secret `CEREBRO_API_KEY` armazenado como secret do Worker, nunca no código, no repositório ou no ChatGPT.

A documentação oficial usada como referência:
- https://developers.cloudflare.com/agents/model-context-protocol/protocol/authorization/
- https://developers.cloudflare.com/agents/model-context-protocol/guides/securing-mcp-server/
- https://developers.openai.com/plugins/deploy/connect-chatgpt
- https://help.openai.com/pt-br/articles/12584461-connecting-custom-mcp-servers-in-chatgpt

## API de destino

Base URL: `https://cerebro-hibrido-api-washingtonmessias-projects.vercel.app`

A especificação OpenAPI fornecida documenta autenticação `x-api-key`/Bearer e os endpoints usados acima, mas não define os schemas completos de resposta. Por isso, as ferramentas retornam o JSON da API sem assumir nomes de campos ou estrutura de arrays.

## Configuração local/deploy

Requer Node.js e Wrangler. Como o usuário opera somente pelo celular, não é necessário executar esses comandos agora; o pacote serve como fonte para ser aplicado ao repositório e implantado por fluxo GitHub/Cloudflare quando a autenticação estiver concluída.

1. `npm install`
2. Configure `CEREBRO_API_KEY` com `wrangler secret put CEREBRO_API_KEY` (não use variável pública).
3. Integre OAuth 2.1 conforme o guia Cloudflare acima.
4. Implemente e teste `/mcp` protegido; não remova o bloqueio antes dos testes.
5. Teste com MCP Inspector: leitura, escrita GPT, token ausente/inválido, escopos insuficientes, tentativa de spoofing de identidade.
6. Só então conecte no ChatGPT: Plugins/Apps → adicionar MCP personalizado → URL HTTPS terminada em `/mcp` → autenticar → revisar ferramentas.

## Critérios de aceite

- [ ] Sem token OAuth válido, `/mcp` responde 401 com metadados OAuth; nunca executa chamadas à API.
- [ ] `cerebro:read` permite somente leitura.
- [ ] `cerebro:write` permite parecer e posição GPT.
- [ ] `author` é sempre definido pelo servidor como `gpt`.
- [ ] Nenhuma ferramenta expõe `decision` ou permite agir como Washington.
- [ ] Segredo da API nunca aparece em resposta, log, variável pública ou bundle.
- [ ] Leitura e escrita testadas contra API real com ordens de teste, sem alterar decisões reais.
- [ ] ChatGPT descobre as ferramentas e executa uma rodada de teste ponta a ponta.

## Limitações conhecidas que precisam ser resolvidas antes do uso real

- A OpenAPI não especifica o formato de retorno nem filtros de pendência em `GET /api/orders`. O conector devolve a resposta integral; a seleção de pendências precisa ser confirmada com exemplos reais da API.
- A API documenta `bob` e `muse` como autores possíveis. O conector não tenta mapear um para o outro.
- A API documenta polling de 20–30 minutos, mas este MCP é sob demanda: ele não cria alertas push nem acorda o GPT.
- O servidor MCP sozinho não injeta automaticamente todo o histórico da conversa. O GPT usa o contexto que estiver disponível na conversa atual e envia o parecer explicitamente ao registrar.

## Implementação v0.2.0 (26/12/2026)
OAuth 2.1 via `@cloudflare/workers-oauth-provider` (KV `OAUTH_KV`, DCR `/oauth/register`, token `/oauth/token`), consentimento em `/authorize` com senha do fundador (secret `FOUNDER_PASSWORD`), escopos `cerebro:read`/`cerebro:write` verificados por ferramenta. Ferramentas chamam a ponte Cloudflare existente com chave interna própria (secret `MCP_KEY` nos dois Workers); a ponte repassa como GPT à API. Sem ferramenta de decisão. Alerta de comunicação: 35 min. URL MCP: `https://cerebro-hibrido-chatgpt-mcp.washingtonmessias67.workers.dev/mcp`. `dist/worker.js` é o bundle publicado.
Testado ao vivo 26/12/2026: health 200; /mcp sem token 401; discovery OAuth; DCR 201; consentimento fundador; token com escopos; initialize/tools/list; listar ordens (6) e alertas via service binding; token só leitura recusado ao escrever. Escrita GPT não exercida em ordem real para não poluir debate — primeira escrita real é do GPT conectado.
