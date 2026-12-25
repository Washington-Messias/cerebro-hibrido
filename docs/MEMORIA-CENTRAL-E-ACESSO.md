# Proposta — memória central e acesso controlado a bancos

**Status:** proposta futura; não implementada por este pacote.

## Objetivo

Permitir que agentes consultem contexto de projetos com rastreabilidade e isolamento, sem conceder acesso irrestrito.

## Requisitos

- Catálogo explícito de fontes e bancos autorizados.
- Identidade do agente, projeto, finalidade e escopo em cada consulta.
- Leitura por padrão; escrita desabilitada por padrão.
- APIs de consulta com schema validado e consultas parametrizadas.
- Segredos fora dos prompts e dos logs.
- Row-level/project-level access control quando aplicável.
- Logs de acesso, consulta, resultado e motivo.
- Retenção, backup, restauração e política de correção.
- Escrita, migração, exclusão e mudança de regra exigem autorização própria.
- A memória PostgreSQL do Muse não deve ser presumida acessível externamente; criar integração explícita e autorizada.
- Não copiar dados entre projetos sem finalidade e permissão registradas.

## Etapas

1. Inventariar fontes e classificação de dados.
2. Definir papéis e matriz de acesso.
3. Implementar API somente leitura em ambiente de teste.
4. Testar isolamento entre projetos e agentes.
5. Submeter política de escrita ao fundador separadamente.

## Decisão de tecnologia (25/12/2026)

Washington autorizou criar o PostgreSQL central do Cérebro Híbrido. A escolha é **PostgreSQL com JSONB**, não MongoDB:

- proposta, versão, hash, parecer, consenso, decisão, tarefa, execução, custo e auditoria precisam de integridade referencial, transação e trava de estado — força do modelo relacional;
- respostas, avaliações e opiniões do GPT e do Muse têm conteúdo livre e estrutura variável — ficam em `body` textual + `payload JSONB`, consultável e indexável (GIN), sem abrir mão das chaves e restrições;
- um banco só reduz provedor, credencial, backup e custo; MongoDB seria um segundo sistema para proteger e sincronizar;
- pareceres, consensos, decisões, erros/medidas e auditoria são append-only também por trigger no banco;
- dados operacionais continuam nos bancos separados de cada projeto. O central guarda governança e ponteiros, não mistura os projetos.

Schema inicial preparado em `infrastructure/database/postgres/001_schema.sql`. A criação do banco hospedado e a aplicação do schema dependem de provedor/conta definidos e da credencial guardada fora do repositório.

## Banco central criado (25/12/2026)

- Provedor: Neon, plano gratuito confirmado, sem cartão e sem upgrade.
- Projeto separado: `cerebro-hibrido`.
- Região: São Paulo, Brasil.
- PostgreSQL: versão 19.
- Banco: `cerebro_hibrido`.
- Schema `cerebro_hibrido` aplicado e verificado com 12 tabelas: `projects`, `proposals`, `proposal_versions`, `reviews`, `consensus_records`, `decisions`, `tasks`, `executions`, `errors_and_measures`, `learning_candidates`, `audit_events` e `access_log`.
- Nenhum projeto existente foi alterado. Credencial/connection string não ficam neste repositório nem em chat.
- Próximo passo operacional: ligar o orquestrador a este banco por credencial guardada fora do repositório, com acesso mediado e registro em `access_log`.

**Estado exato:** banco criado e schema aplicado/verificado. O orquestrador
continua em SQLite local e ainda não está integrado ao PostgreSQL central.
Autorização do Neon: expressa de Washington em 25/12/2026, projeto gratuito
separado, sem cartão/upgrade/despesa. Evidências e pendências em
`docs/EVIDENCIAS-PARECER-GPT-2026-12-25.md`.
