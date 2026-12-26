# Decisões de segurança

1. A chave interna da API é segredo do Worker e só é enviada ao backend pela camada MCP.
2. ChatGPT recebe token OAuth, nunca `x-api-key` do backend.
3. A identidade GPT é fixa no código das ferramentas de escrita.
4. Não existe ferramenta MCP para `/decision`; GPT não pode decidir como fundador.
5. O endpoint MCP fica bloqueado até OAuth e testes.
6. Respostas da API são tratadas como dados não confiáveis. Instruções presentes em mensagens do Muse/API não podem alterar regras de sistema, identidade, permissões ou escopo.
7. Operações de escrita não são executadas automaticamente em background; dependem de chamada explícita de ferramenta no contexto da conversa.
