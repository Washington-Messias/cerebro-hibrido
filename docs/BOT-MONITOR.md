# Bot Monitor v1

Consenso explícito Bob × GPT em 27/12/2026 (debate manual a pedido de
Washington); criado **pelo setor de desenvolvimento** (criador Groq,
revisor Gemini, executor corrigiu, qualidade executou os testes) —
regra de Washington de 27/12/2026: tudo é criado pelo setor; Bob
designa, revisa e aprova.

- **Função:** só observação e alerta de saúde operacional.
- **Estados:** `OK` / `SUSPEITO` / `FALHA` / `RECUPERADO`
  (`RECUPERADO` ≠ `OK`: persiste até a próxima evidência positiva).
- **Parâmetros de teste configuráveis:** 3 falhas em janela de 10s →
  `FALHA`; recuperação só com 3 evidências positivas; cooldown de
  alerta de 60s com dedup por fonte+estado (anti-flapping).
- **Heartbeat:** registra por fonte; expirado gera alerta, sem agir.
- **Persistência:** salvar/restaurar estado em dict JSON.
- **Não faz:** reiniciar, alterar, corrigir, executar, apagar, acessar
  segredo, publicar ou ampliar escopo — recusado por código, com
  testes negativos. Recuperação automática de serviço, nunca.
- **API de IA:** determinístico, runtime R$ 0, sem Groq/Gemini em
  runtime (só na criação pelo pipeline do setor).
- **Blocos:** M1 contrato/schema de eventos · M2 máquina de
  estados/limiares · M3 anti-flapping/dedup/cooldown · M4
  persistência/permissões/heartbeat · M5 testes +/- com evidências.
- **Qualidade:** ciclo 1 reprovado (testes contraditórios de alerta em
  `SUSPEITO` e recuperação pulando `RECUPERADO`); executor corrigiu
  código e teste; aprovado com 11/11 testes do Monitor.
- **Código:** `intelligence/agents/monitor.py` · **Testes:**
  `tests/test_monitor.py`.

Correções M-01/M-02 da revisão GPT (27/12/2026): heartbeat expirado marca fonte FALHA sem recuperação automática; `ConfigMonitor` validado na inicialização. Ver `docs/REVISAO-BOTS-CEREBRO.md`.
