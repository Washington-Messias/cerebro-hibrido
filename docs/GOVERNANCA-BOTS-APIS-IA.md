# Governança de bots — APIs de IA gratuitas e pagas

Regra de Washington, 26/12/2026. Interpretação registrada: ele escreveu
"grok/gemini"; trata-se como **Groq/Gemini** (provedores gratuitos já usados
nos projetos dele), salvo evidência contrária.

## Regra

1. **Todo bot passa por análise técnica** antes de receber API de IA:
   precisa ou não de API gratuita (Groq/Gemini), justificativa, volume
   estimado, cota, fallback e custo.
2. Bot que funciona com lógica determinística/regras **não recebe API**
   só por existir: IA entra onde agrega decisão, síntese ou linguagem.
3. Se precisar: **chave própria e separada por projeto**, guardada só em
   secret do provedor, nunca em código, repositório, banco comum ou chat.
   Chave de outro projeto nunca é reutilizada.
4. Cota gratuita é dependência: registrar limite, comportamento ao
   atingir (pausar ou fallback gratuito aprovado) e nunca trocar
   automaticamente para modelo pago.
5. Custo-alvo **R$ 0/mês**, com prova de gratuidade antes da implantação;
   sem prova, suspende e volta a Washington.
6. **Conforme a evolução do projeto**, segue a avaliação de APIs pagas:
   justificativa técnica, comparação de alternativas, custo por operação
   no volume real, teto sugerido e riscos. Teto não é autorização: cada
   provedor e cada gasto exigem autorização específica, prévia e expressa
   de Washington. Sem ela, nada é contratado, nenhum cartão é cadastrado
   e nenhuma recarga automática é ativada.
7. Análise registrada por bot neste repositório, revisada a cada mudança
   material de função, volume ou provedor.
