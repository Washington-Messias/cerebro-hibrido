#!/usr/bin/env bash
# Procedimento vigente para atualizar CEREBRO_ALLOWED_ORIGINS no Worker
# cerebro-hibrido-ponte — checklist, NÃO faz chamadas.
#
# Estado confirmado em 28/12/2026 (docs Cloudflare + leitura da conta):
# - O endpoint legado PATCH /accounts/{id}/workers/scripts/{script}/settings
#   continua existindo e suportado, MAS ele cria implicitamente uma nova
#   versão do Worker E a publica (deploy implícito) — ver changelog
#   Cloudflare de 2025-09-03 ("New Workers API"): na API antiga, "simple
#   updates like adding a secret" criavam versão e deploy imediatos.
#   Portanto a frase "PATCH settings, sem redeploy" está ERRADA e foi
#   removida da documentação (docs/STORAGE-D1-2026-12-28.md).
# - A API nova (beta, recurso-orientada) separa Worker / Version /
#   Deployment: bindings são configurações de VERSÃO. Mudar um binding =
#   criar nova versão com os bindings atualizados e depois criar um
#   Deployment explícito para ela.
# - Em qualquer caminho, aplicar a origem em produção É um deploy e exige
#   autorização expressa de Washington.
set -euo pipefail
cat <<'TXT'
PROCEDIMENTO — CEREBRO_ALLOWED_ORIGINS (uma origem exata, sem wildcard):

1. Washington lê a origem real do Space no navegador/app dele e a fornece.
   Nunca preencher com placeholder, "*" ou múltiplas origens.
2. Antes de qualquer escrita, ler os settings atuais e preservar os cinco
   bindings por nome/tipo, sem ler valores de secrets:
   DB (d1), BOB_KEY, FOUNDER_KEY, GPT_KEY, MCP_KEY (secret_text).
   Conferido em 28/12/2026: são exatamente esses cinco; NÃO existe ainda
   binding CEREBRO_ALLOWED_ORIGINS em produção.
3. Caminho preferido (API nova): criar nova versão do Worker com os cinco
   bindings preservados + CEREBRO_ALLOWED_ORIGINS (plain_text, origem
   exata); revisar a versão; só então criar o Deployment (100%).
   Caminho legado (PATCH settings): equivalente em efeito — cria versão e
   publica na hora; não tratar como "sem deploy".
4. Parar e pedir autorização expressa de Washington antes do passo de
   deploy, qualquer que seja o caminho.
5. Depois: testar OPTIONS com a origem exata (204 + allow-origin igual),
   OPTIONS com origem hostil (403), a interface real e uma chamada
   server-side sem Origin (continua permitida).
TXT
