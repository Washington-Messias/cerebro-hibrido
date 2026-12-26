# Política de provedores, modelos e custos

**Status:** regras de governança acordadas; integrações e provedores futuros dependem de avaliação e autorização específica.

## Princípios

- Free-first, local-first e arquitetura independente de fornecedor.
- Meta inicial R$ 0/mês.
- Cota gratuita não significa capacidade ilimitada ou disponibilidade garantida.
- Registrar provedor, modelo, tarefa, tokens/uso quando disponíveis, limites, falhas, latência e custo.

## Autorização

Cada provedor e cada despesa exigem autorização prévia, específica e expressa do fundador. Não há autorização implícita por fornecedor, orçamento, saldo, teto ou aprovação anterior.

Sem autorização específica, ficam proibidos:
- cadastro de cartão ou método de pagamento;
- contratação ou assinatura;
- ativação de faturamento;
- renovação ou recarga automática;
- ampliação de limite;
- uso pago, mesmo que abaixo do teto sugerido.

## Seleção técnica

1. Cotas gratuitas de provedores, após verificar termos, limites e disponibilidade vigentes.
2. Modelos locais/open source se hardware, qualidade e custo total justificarem.
3. APIs pagas apenas com justificativa técnica documentada, comparação de alternativas e aprovação específica.

## Fallback

- Limite atingido: bloquear ou usar alternativa gratuita previamente aprovada.
- Sem alternativa autorizada: pausar e solicitar decisão.
- Nunca trocar automaticamente para modelo pago.
- Nunca ocultar indisponibilidade, erro ou custo.
- Toda execução deve ter limite por tarefa e mecanismo de parada.

## Separação de produtos

Assinatura de interface de chat não equivale a créditos de API. Produto de chat e API são produtos distintos e devem ser avaliados/autorizados separadamente.

## Bots e APIs de IA (regra de 26/12/2026)

Todo bot do Cérebro Híbrido passa por análise técnica se precisa de API
de IA gratuita (Groq/Gemini) antes de qualquer ligação; detalhe e análise
por bot em `docs/GOVERNANCA-BOTS-APIS-IA.md`. Conforme a evolução do
projeto, APIs pagas são avaliadas com justificativa e custo por operação,
sempre exigindo autorização específica, prévia e expressa do fundador —
teto não é autorização.
