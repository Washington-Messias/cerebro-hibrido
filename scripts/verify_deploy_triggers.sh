#!/usr/bin/env bash
set -euo pipefail
echo "GitHub workflows:"; if [ -d .github/workflows ]; then find .github/workflows -maxdepth 1 -type f -print; else echo "none"; fi
echo "Vercel config:"; [ ! -f vercel.json ] || cat vercel.json
echo "wrangler:"; [ ! -f cloudflare-ponte/wrangler.toml ] || cat cloudflare-ponte/wrangler.toml
cat <<'TXT'
Painéis ainda precisam de inspeção humana:
Vercel: Git repo, Production Branch, auto-deploy, ignored build, deploy hooks.
Cloudflare: Workers Builds/Git integration, branches, build/deploy commands.
vercel.json com rewrites não prova auto-deploy. Este script não acessa painéis.
TXT
