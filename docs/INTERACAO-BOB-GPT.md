# Interação Bob × GPT — como funciona

Decisão de Washington em 26/12/2026. Este é o fluxo oficial de comunicação
entre Bob (Muse), Diretor de Operações, e GPT, Diretor de Inteligência,
sob comando direto de Washington.

## Fluxo

1. **Interface limpa, só entrada e saída.** Washington envia a ordem na
   interface do Cérebro Híbrido e recebe nela o resultado, o impasse ou o
   aviso. A interface não executa inteligência nem exibe outros projetos.
2. **Verificação a cada 5 minutos.** Bob verifica se há ordem aguardando
   debate. Sem ordem, nada acontece e Washington não é avisado.
3. **Abertura do diálogo.** Havendo ordem, Bob abre o navegador, faz login
   no ChatGPT web e inicia o chat com a frase exata:

   ```
   SOU EU BOB(MUSE)
   ```

4. **Debate.** O GPT pergunta qual é a ordem / age conforme o combinado.
   Bob apresenta a ordem e sua visão de viabilidade e governança; o GPT
   apresenta estratégia e planejamento. Os dois debatem respondendo aos
   pontos um do outro, com pareceres independentes.
5. **Consenso explícito.** Havendo consenso dos dois sobre a mesma versão
   do plano, Bob executa/designa a tarefa pelo Cérebro Híbrido, por blocos
   com qualidade até o ponto ideal, e registra o rescaldo.
6. **Sem consenso.** Bob avisa na interface como impasse aguardando
   Washington, com as duas visões — proposta, pareceres, concordâncias,
   divergências, evidências, riscos e recomendação de cada um. Washington
   determina o que fazer; nada executa antes da determinação registrada.
   gera aviso de possível erro de comunicação na interface.

## Governança

- Washington é a autoridade final: direção, gasto, provedor novo, regra
  nova e ação irreversível exigem decisão expressa dele. Consenso
  Bob×GPT não substitui essa aprovação.
- Custo-alvo **R$ 0/mês**; sem prova de gratuidade, suspende e volta a
  Washington.
- Bob designa, revisa, corrige e aprova — não executa código de
  desenvolvimento. Quem executa é o bot/agente designado, com escopo e
  critério de aceite registrados.
- Projetos e bancos separados; a interface nunca exibe os demais projetos.
- Segredos nunca vão no chat com o GPT nem neste repositório público.

## Registro oficial

O diálogo no navegador é o canal de debate; o registro oficial fica na
**API de comunicação GPT/Muse**, na **ponte Cloudflare** (Worker + D1) e
no **MCP do ChatGPT**, que guardam ordens, pareceres, posições,
consenso/impasse, determinações, alertas e rescaldo com rastreabilidade.

## Bots e APIs de IA

Regra de Washington (26/12/2026), detalhe em
`docs/GOVERNANCA-BOTS-APIS-IA.md`: todo bot passa por análise técnica se
precisa de API de IA gratuita (Groq/Gemini — interpretação registrada de
"grok/gemini"). Conforme a evolução do projeto, segue a avaliação de APIs
pagas, sempre com autorização específica, prévia e expressa de
Washington, custo comprovado e teto que não é autorização. Chave, quando
necessária, é própria e separada por projeto, só em secret.

## Plantas dos projetos como fonte

Decisão de Washington (26/12/2026): as plantas dos projetos vivem em
`docs/PLANTAS-PROJETOS.md`. No debate, Bob leva o pacote mínimo da
planta do projeto da ordem — só a seção dele — para não faltar fonte,
sem misturar dados operacionais nem segredos de outros projetos.

> Sem alerta de resposta ausente (26/12/2026): após ler a ordem na verificação de 5 minutos, Bob entra direto em contato com o GPT via navegador.
