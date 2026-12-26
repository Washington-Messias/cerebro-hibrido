# Porta de leitura — Promoção do Seu Jeitinho

Ligada em 26/12/2026 com autorização de Washington. Primeira porta de projeto do Cérebro Híbrido.

- Endpoint somente leitura: `https://promocao-seu-jeitinho-bot.vercel.app/api/consulta`
- Autenticação: header `x-consulta-chave` (chave só em env do provedor: `CONSULTA_CHAVE` no projeto da Promoção e `PROMOCAO_CONSULTA_CHAVE` no projeto da API do cérebro; nunca versionada)
- Escopo: schema `cerebro` do banco próprio da Promoção, ações de leitura (ajuda/resumo/tabelas/tabela paginada), campos sensíveis removidos pela API, nenhuma escrita
- Acesso mediado pelo cérebro, registrado, pacote mínimo por tarefa; projetos/bancos separados, sem SQL livre para IA
- Interface do cérebro não exibe a Promoção nem outros projetos; tese/melhorias nascem aqui e entram no debate Bob×GPT
- Desligar: trocar/remover `CONSULTA_CHAVE` e redeploy (regra liga/desliga de Washington)
