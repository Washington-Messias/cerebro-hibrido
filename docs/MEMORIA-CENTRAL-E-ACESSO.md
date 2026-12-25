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
