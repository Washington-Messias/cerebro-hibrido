# Bot Documentador v1

Consenso explícito Bob × GPT em 27/12/2026 (debate manual a pedido de
Washington); criado **pelo setor de desenvolvimento** (criador Groq,
revisor Gemini, qualidade executou os testes), após o Monitor testado
e o contrato de eventos congelado — regra de Washington de
27/12/2026: tudo é criado pelo setor; Bob designa, revisa e aprova.

- **Função:** registro append-only de evidências e rescaldos.
- **Template fechado:** tipos `nota`, `evidencia`, `correcao`,
  `rescaldo`; origem obrigatória; conteúdo sempre dict; sem inferir
  além do template.
- **Integridade:** SHA-256 de JSON canônico (`content_hash`) e cadeia
  `previous_hash`/`record_hash` com sequência; `verificar_cadeia`
  detecta adulteração.
- **Correção:** só por novo registro do tipo `correcao` referenciando
  o original, que nunca é editado.
- **Não faz:** editar, apagar, alterar memória central ou regra,
  executar, acessar segredo, publicar ou ampliar escopo — recusado
  por código, com testes negativos.
- **API de IA:** determinístico, runtime R$ 0, sem Groq/Gemini em
  runtime (só na criação pelo pipeline do setor).
- **Blocos:** D1 template/schema/origem · D2 SHA-256 canônico/cadeia/
  sequência · D3 append-only/permissões/correção por novo registro ·
  D4 integridade/adulteração · D5 testes +/-.
- **Qualidade:** aprovado no ciclo 1, 11/11 testes.
- **Código:** `intelligence/agents/documentador.py` · **Testes:**
  `tests/test_documentador.py`.

Correções D-01/D-02 da revisão GPT (27/12/2026): registros encapsulados com cópias profundas e `authorize()` em todas as operações públicas. Ver `docs/REVISAO-BOTS-CEREBRO.md`.
