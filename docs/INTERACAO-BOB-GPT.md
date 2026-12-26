# Interação Bob × GPT — como funciona

Decisão de Washington em 26/12/2026. Este é o fluxo oficial de comunicação
entre Bob (Muse), Diretor de Operações, e GPT, Diretor de Inteligência,
sob comando direto de Washington.

## Fluxo (atualizado por Washington em 26/12/2026 às 19:10)

Sem verificação automática de rodadas e sem entrada web automática.
A rotina de verificação a cada 5 minutos foi desligada.

1. **Washington pede o debate.** Sempre que precisar do debate, Washington
   pede a Bob. Nada roda sozinho.
2. **Bob entra manualmente e debate com o GPT**, abrindo o diálogo com a
   frase exata:

   ```
   SOU EU BOB(MUSE)
   ```

   Bob apresenta a ordem e sua visão de viabilidade e governança; o GPT
   apresenta estratégia e planejamento. Os dois debatem respondendo aos
   pontos um do outro, com pareceres independentes, até consenso explícito
   ou impasse.
3. **Resultado na interface.** Bob joga o resultado do debate na interface
   do Cérebro Híbrido (entrada e saída; a interface não executa
   inteligência nem exibe outros projetos).
4. **Consenso.** Havendo consenso dos dois sobre a mesma versão do plano,
   sem mexer em valores financeiros etc., Bob registra na interface como
   **consenso** e já começa a organizar o que precisa, executando/designando
   por blocos com qualidade até o ponto ideal.
5. **Sem consenso.** Bob manda na interface como **aprovação**, com as duas
   visões — proposta, pareceres, concordâncias, divergências, evidências,
   riscos e recomendação de cada um. Washington determina o que fazer;
   nada executa antes da determinação registrada.
6. **Entrega e revisão do GPT.** Depois de fazer o que foi proposto, Bob
   manda na interface. Washington entra, pega o link da melhoria e manda
   para o GPT aprovar ou corrigir.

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
