# Bot Pesquisador — primeira fase aprovada

- **Aprovação:** Washington, 26/12/2026, após consenso explícito Bob×GPT sobre bots com funções específicas.
- **Função:** somente leitura — pesquisar, comparar alternativas gratuitas, registrar fontes/evidências.
- **Proibido:** instalar, alterar, criar contas, contratar, escrever/apagar/publicar/pagar, ampliar escopo, credencial administrativa.
- **Custo:** R$ 0 comprovado antes de qualquer implantação; sem prova de gratuidade, suspende e volta a Washington.
- **Governança:** Bob designa, revisa e aprova; GPT audita consultivamente; decisão/gasto só Washington. Um bot por vez; próximo bot só após aprovação.
- **Código:** `intelligence/agents/pesquisador.py` · **Testes:** `tests/test_pesquisador.py` (positivos + negativos: desvio de função, privilégio, custo sem prova, interrupção sem efeitos).

## Análise técnica de API de IA (regra de 26/12/2026)

- **Precisa de Groq/Gemini agora? Não.** O núcleo atual é determinístico:
  regras de somente leitura, proibições, prova de custo R$ 0 e testes
  negativos funcionam sem modelo de linguagem.
- **Quando passaria a precisar:** ao sintetizar fontes, comparar
  alternativas em linguagem natural ou resumir evidências em volume que
  regra fixa não cobre. Nesse ponto, nova análise técnica antes de ligar.
- **Se ligar:** chave própria do Cérebro Híbrido (não reutilizar chaves da
  Promoção nem dos Livros), só em secret, cota gratuita registrada,
  fallback = pausar e avisar Bob, nunca migrar para pago sozinho.
- **API paga:** só com evolução comprovada do projeto, justificativa,
  custo por operação e autorização específica, prévia e expressa de
  Washington. Teto não é autorização.

Correção P-01 da revisão GPT (27/12/2026): `research()` só declara custo zero com prova de gratuidade; sem prova, `NAO_VERIFICADO`. Ver `docs/REVISAO-BOTS-CEREBRO.md`.
