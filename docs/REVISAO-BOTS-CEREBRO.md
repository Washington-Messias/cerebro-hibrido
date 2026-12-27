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

## Correções dos 7 bloqueantes da revisão GPT (27/12/2026)

GPT não aprovou na rodada anterior e fechou 7 bloqueantes, com
compromisso de aprovar os 4 bots se corrigidos com testes de aceite
reproduzíveis e sem regressões. Correções feitas pelo setor de
desenvolvimento (criador Groq, revisor Gemini, executor corrige,
qualidade testa), na ordem Documentador → Auditor → Monitor →
Pesquisador. Aceite em `tests/test_bloqueantes_revisao.py` (22 testes);
suíte dos 4 bots + aceite: **68/68**, sem regressões.

Correção pontual A-01 (revisão de qualidade GPT, 27/12/2026):
`_is_secret_file()` verificava padrões só no nome do arquivo;
arquivos dentro de `secrets/` ou `credentials/` passavam. Agora
verifica também os componentes do caminho resolvido. Testes novos
em `TestA01SegredoEmDiretorio`: positivo arquivo comum autorizado;
negativos `secrets/producao/config.toml`, `credentials/app.json`,
`.env.production` e `.ssh/config` rejeitados. Suíte dos 4 bots +
aceite: **73/73**, sem regressões. Erro no caminho: artefato do
criador veio com indentação quebrada na assinatura do método;
executor corrigiu e qualidade reapresentou aprovado.

- **D-01 Documentador:** registros encapsulados (`_registros`);
  propriedade pública `registros` e `exportar()` devolvem cópia
  profunda independente; cópia profunda do conteúdo de entrada em
  `registrar`/`corrigir`; sem remoção/reordenação pública; cadeia
  preservada e adulteração interna detectada por `verificar_cadeia()`.
- **D-02 Documentador:** `authorize()` integrado em `registrar`,
  `corrigir`, `verificar_cadeia` e `exportar`; editar, apagar,
  alterar memória central e ampliar escopo recusados por código.
- **A-01 Auditor:** `audit_file` só dentro de `authorized_dirs`,
  com caminho resolvido (absoluto e symlink); fora da lista, `../`
  e symlink externo rejeitados; arquivos de credenciais/segredos
  (`.env*`, `credentials*`, `*secret*`, `*.pem`, `*.key`, `id_rsa*`,
  `.ssh`) rejeitados mesmo dentro do autorizado; sem diretório
  autorizado configurado, rejeita.
- **A-02 Auditor:** `sandbox_proven=True` isolado não libera
  `executar_teste`; execução bloqueada até isolamento verificável;
  análise estática sem sandbox continua funcionando.
- **M-01 Monitor:** heartbeat expirado/ausente marca a fonte FALHA
  e recalcula o estado global; heartbeat novo não recupera
  automático; recuperação só por evidências positivas
  (FALHA → RECUPERADO → OK, RECUPERADO ≠ OK).
- **M-02 Monitor:** `ConfigMonitor` valida na inicialização
  (`limiar_falhas`/`evidencias_recuperacao` int positivo,
  `janela_s` positivo, `cooldown_s` não negativo); zero e
  negativos rejeitados.
- **P-01 Pesquisador:** `research()` não declara `cost_brl` 0
  automático; custo zero só com `free_proof` em todas as fontes;
  sem prova, `cost_brl=None` e `cost_status=NAO_VERIFICADO`
  (desconhecido ≠ gratuito); fonte com possível despesa sem prova
  suspende com `CostNotProvenZero`.

Erros/medidas no caminho: cota Groq esgotada no bloco Monitor
(AGUARDANDO_COTA, estado preservado, sem migrar para pago; retomado
após a janela); arquivo do criador truncado no Monitor reprovado
pelo revisor Gemini, executor corrigiu o restante sobre o original;
pytest ausente no ambiente, qualidade executou com runner
equivalente (shim de raises/fixture/parametrize). Recomendações não
bloqueantes (P-02, A-03, M-03, D-03) não exigidas nesta rodada e
não implementadas.
