# Pendências antes de ampliar o beta

Registro conferido contra o código em 24/12/2026, na integração do Beta 0.1.
Item marcado como corrigido tem teste próprio na suíte; o restante continua
valendo como limite, não como promessa.

## Corrigido nesta integração

1. **Revisão de provedor gratuito vencida bloqueia o uso.** `review_due` é o
   último dia válido; depois dele, `check_provider_authorization` não retorna a
   autorização, despesa não pode ultrapassar a data de revisão e reserva é
   bloqueada com registro.
2. **Aviso ao Bob é fila local, não entrega.** Bloqueio financeiro grava
   `notified_to='bob'` com `notification_status='pending_local'`. Nada declara
   mensagem entregue enquanto não houver transporte real.
3. **Migração versionada com backup.** Banco existente em versão anterior ganha
   cópia `*.backup-<data>` antes da migração aditiva e passa a registrar
   `PRAGMA user_version`. Banco mais novo que o suportado, ou em formato antigo
   incompatível, é recusado sem alteração.
4. **Moeda validada contra lista suportada.** Três letras não bastam: só entram
   os códigos de `SUPPORTED_CURRENCIES`; moeda nova exige inclusão expressa e
   teste.
5. **Reserva expirada não liquida como consumo.** `settle_expense` confere a
   expiração na data da liquidação (`--on-date` na CLI); expirada, libera o
   teto, registra o evento e recusa o consumo.

## Continua pendente antes de autonomia

- Identidade na CLI é metadado, não autenticação. Autenticação real é requisito
  antes de múltiplos agentes/usuários ou produção.
- Âncora de auditoria precisa ficar fora do banco e da máquina; restauração de
  backup precisa ser testada periodicamente.
- Transporte real do aviso de bloqueio (fila local → entrega e confirmação).
- Interface de comando direto de Washington e conversa automática GPT ⇄ Muse.
- Agente de desenvolvimento com Groq/Gemini gratuitos, na regra dos bots.
- Memória central e agendador para rotinas com horário e rescaldo automático.
- Testes passando não provam, sozinhos, segurança operacional nem prontidão
  para produção.

## Regra do Beta 0.1

Piloto manual, sem APIs, sem gasto, sem credencial nova e sem execução
autônoma. Os controles financeiros registram e bloqueiam; não autorizam gasto
por si sós.
