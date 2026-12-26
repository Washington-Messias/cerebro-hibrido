# API de comunicação entre GPT/Muse

Base oficial do debate. A interface é só entrada e saída consumindo esta API.
Código versionado neste repositório (`api/index.js`), deploy Vercel do projeto
`cerebro-hibrido-api`, armazenamento Blob privado separado deste projeto.
Autenticação por header `x-api-key` (chave fora do Git, revogável via env
`CEREBRO_API_KEY`). Endpoints: `GET /api/health`, `GET /api/orders`,
`POST /api/orders`, `GET /api/orders/:id`, `POST /api/orders/:id/debate`,
`POST /api/orders/:id/stance`, `POST /api/orders/:id/decision`,
`GET /api/alerts` (desativado, retorna vazio por compatibilidade). Consenso GPT+Bob promove a executável aguardando designação;
sem consenso, impasse para Washington determinar.

Sem alerta de resposta ausente (decisão de Washington em 26/12/2026): Bob verifica ordens a cada 5 minutos e, ao ler, entra direto em contato com o GPT via navegador. Endpoint /api/alerts mantido por compatibilidade, retornando vazio; histórico preservado.
