# Proposta — entrada/saída, fila, notificações e rescaldo

**Status:** desenho futuro, não implementado.

## Capacidades

- Entrada de tarefa com descrição, objetivo, prioridade, escopo, exclusões, prazo opcional e anexos.
- Geração de ID único e registro append-only.
- Fila com estados explícitos: recebida, aguardando análise, aguardando parecer, aguardando consenso, aguardando fundador, autorizada, em execução, em revisão, concluída, bloqueada, rejeitada ou falha.
- Saída estruturada: decisão solicitada, plano, diff/artefatos, testes, logs, custo, riscos e resultado.
- Notificações com estado de entrega real (pendente, entregue, falhou); não confundir fila local com mensagem entregue.
- Rescaldo automático apenas após execução comprovada e revisão; incluir resultado esperado/observado, métricas, falhas e lições.

## Controles

- Nenhuma tarefa passa para execução sem autorização exigida.
- Bloqueios devem informar motivo e ação necessária.
- Notificação falha não pode ser apresentada como entregue.
- Reprocessamento deve ser idempotente.
- A interface não concede permissões; apenas solicita e apresenta estados.
- Logs devem permitir reconstruir quem solicitou, quem avaliou, quem autorizou e quem executou.

## Implementação em etapas

1. CLI manual atual, com logs e estados verificáveis.
2. Interface local simples, sem exposição pública.
3. Fila persistente e notificações locais.
4. Transporte de notificações somente após escolha e autorização de canal.
5. Rescaldo automático com revisão humana/agente conforme governança.
