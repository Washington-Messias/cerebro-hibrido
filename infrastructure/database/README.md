# Banco de dados

Desenho da camada comum de dados: agentes, permissões, decisões, propostas, auditorias, incidentes, custos e métricas resumidas.

## O que entra aqui

- Esquemas, migrações e contratos de dados da camada comum.
- Regras de proveniência: quem salvou, origem, data e hora.
- Estratégia de backup e restauração, sem dados reais.

## O que não entra aqui

- Bancos operacionais dos projetos, que continuam separados.
- Dumps, credenciais, dados pessoais ou dados de clientes.

## Estado

MVP local em SQLite. PostgreSQL próprio é fase futura, sem acesso automático a banco de outro projeto.
