# Ponte Cloudflare — Cérebro Híbrido

Worker + D1 isolados do PostgreSQL/Neon. Secrets: GPT_KEY, BOB_KEY, FOUNDER_KEY, CEREBRO_API_KEY (nunca no código). Migrations em `migrations/`. Cron 30min sincroniza ordens da API Vercel e registra alerta em falha. Painel raiz é entrada/saída; dados pela API autenticada. Backup: `wrangler d1 export cerebro-hibrido-ponte-db --remote --output backup.sql`; restore em D1 de teste com `wrangler d1 execute <db-teste> --remote --file backup.sql`.

Status: código pronto; deploy/migrations aguardam conexão Cloudflare do conector ou token do fundador.

## Status 26/12/2026 — APROVADO COM CONDIÇÕES
Worker publicado em https://cerebro-hibrido-ponte.washingtonmessias67.workers.dev, D1 com 9 tabelas (8+sync), binding DB, secrets por ator, cron */30. Testes ao vivo: raiz/health 200, sem chave 401, sync 5 ordens, spoofing 403, decisão GPT 403, alertas 200, restore em D1 de teste provado e apagado. Condições: GPT ainda depende de ferramenta HTTP/automação do lado dele; painel é entrada/saída mínima; backup completo via export agendado a automatizar.

Sem alerta de resposta ausente (decisão de Washington em 26/12/2026): verificação a cada 5 minutos e contato direto via navegador; cron de sincronização da ponte segue 30min.
