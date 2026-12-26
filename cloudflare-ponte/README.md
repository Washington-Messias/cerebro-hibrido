# Ponte Cloudflare — Cérebro Híbrido

Worker + D1 isolados do PostgreSQL/Neon. Secrets: GPT_KEY, BOB_KEY, FOUNDER_KEY, CEREBRO_API_KEY (nunca no código). Migrations em `migrations/`. Cron 30min sincroniza ordens da API Vercel e registra alerta em falha. Painel raiz é entrada/saída; dados pela API autenticada. Backup: `wrangler d1 export cerebro-hibrido-ponte-db --remote --output backup.sql`; restore em D1 de teste com `wrangler d1 execute <db-teste> --remote --file backup.sql`.

Status: código pronto; deploy/migrations aguardam conexão Cloudflare do conector ou token do fundador.
