# Revisão completa dos bots do Cérebro Híbrido — link único

Documento único para Washington mandar ao GPT aprovar ou corrigir,
substituindo links separados (pedido de Washington em 27/12/2026).
Cobre os 4 bots consensuais, um por vez, todos determinísticos em
runtime, custo R$ 0, sem Groq/Gemini em runtime. Monitor e
Documentador foram criados pelo setor de desenvolvimento (criador
Groq, revisor Gemini, executor corrige, qualidade executa testes);
Bob designa, revisa e aprova, não cria manualmente.

## 1. Pesquisador (26/12/2026)
- **Faz:** somente leitura — pesquisar, comparar alternativas
  gratuitas, registrar fontes/evidências.
- **Permissões:** leitura; proibido instalar, alterar, criar conta,
  contratar, escrever, apagar, publicar, pagar, ampliar escopo ou
  usar credencial administrativa (recusado por código).
- **Testes/evidências:** 6/6, incluindo negativos de desvio de
  função, privilégio, custo sem prova e interrupção sem efeitos.
  Custo R$ 0 com prova obrigatória; sem prova, suspende.
- **Limites:** núcleo de regras/testes; coleta web real entra em
  tarefas designadas por Bob, sempre somente leitura. Sem
  Groq/Gemini por análise técnica atual.
- **Código/testes:** `intelligence/agents/pesquisador.py`,
  `tests/test_pesquisador.py` · doc `docs/BOT-PESQUISADOR.md`.

## 2. Auditor técnico v1 (26/12/2026)
- **Faz:** leitura/análise estática de código e config autorizados;
  relatório separando fato comprovado, suspeita e não verificado.
- **Permissões:** somente leitura; proibido modificar código, aprovar
  estratégia, instalar, contratar, pagar, apagar, publicar, acessar
  rede, ler segredo ou ampliar escopo. Executar testes de terceiros
  só com sandbox comprovado (sem rede/segredos, projeto somente
  leitura, escrita só em relatórios, timeout/limites).
- **Testes/evidências:** negativos de desvio de função e de teste sem
  sandbox aprovados; checks locais aprovados na entrega.
- **Limites:** estático na v1; sem Groq/Gemini por análise técnica.
- **Código/testes:** `intelligence/agents/auditor.py`,
  `tests/test_auditor.py` · doc `docs/BOT-AUDITOR.md`.

## 3. Monitor v1 (27/12/2026, pelo setor)
- **Faz:** observação e alerta de saúde; estados OK/SUSPEITO/FALHA/
  RECUPERADO (RECUPERADO ≠ OK); 3 falhas/10s → FALHA; recuperação só
  com 3 evidências positivas; dedup/cooldown 60s anti-flapping;
  heartbeat por fonte com alerta de expiração; salvar/restaurar
  estado. Parâmetros configuráveis.
- **Permissões:** observar/alertar/registrar/heartbeat; proibido
  reiniciar, alterar, corrigir, executar, apagar, acessar segredo,
  publicar ou ampliar escopo (recusado por código).
- **Testes/evidências:** blocos M1–M5; ciclo 1 de qualidade
  reprovado (testes contraditórios de alerta em SUSPEITO; recuperação
  pulando RECUPERADO por falta de estado por fonte), executor
  corrigiu código e teste, aprovado 11/11.
- **Limites:** nunca age sobre o serviço; só alerta. Runtime R$ 0,
  sem Groq/Gemini.
- **Código/testes:** `intelligence/agents/monitor.py`,
  `tests/test_monitor.py` · doc `docs/BOT-MONITOR.md`.

## 4. Documentador v1 (27/12/2026, pelo setor)
- **Faz:** registro append-only com template fechado (nota,
  evidencia, correcao, rescaldo), origem obrigatória, sem inferir;
  SHA-256 de JSON canônico, cadeia previous_hash/record_hash com
  sequência; correção só por novo registro; verificar_cadeia
  detecta adulteração.
- **Permissões:** registrar/corrigir por novo registro/verificar/
  exportar; proibido editar, apagar, alterar memória central ou
  regra, executar, acessar segredo, publicar ou ampliar escopo
  (recusado por código).
- **Testes/evidências:** blocos D1–D5; aprovado no ciclo 1, 11/11,
  incluindo adulteração detectada e negativos de permissão.
- **Limites:** não altera memória central nem regras; registro
  básico continua do orquestrador. Runtime R$ 0, sem Groq/Gemini.
- **Código/testes:** `intelligence/agents/documentador.py`,
  `tests/test_documentador.py` · doc `docs/BOT-DOCUMENTADOR.md`.

## Governança comum
- Um bot por vez; permissões mínimas separadas; nenhum apaga,
  executa comandos ou acessa segredos.
- Criação pelo setor de desenvolvimento: criador e revisor de
  provedores diferentes, critério de aceite prévio por bloco,
  portão de qualidade (reprovado não avança), até 3 ciclos e
  escalonamento a Bob; cota gratuita esgotada = AGUARDANDO_COTA,
  sem migrar para pago.
- Groq com chave existente e cota compartilhada por decisão de
  Washington (27/12/2026); Gemini com chave própria do Cérebro.
  API paga só com evolução, justificativa e autorização específica
  de Washington. Gasto, provedor novo, regra nova ou ação
  irreversível param para Washington.
- GPT avalia tecnicamente e aprova/corrige esta revisão; Washington
  decide estratégia, escopo, custo e permissões sensíveis.
