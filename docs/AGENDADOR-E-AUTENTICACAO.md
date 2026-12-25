# Proposta — agendador, autenticação e operação recorrente

**Status:** proposta futura; não implementada nem autorizada para ativação.

## Autenticação

- Identidade individual para fundador, GPT, Muse, bot e serviços.
- Não confiar apenas em `--agent gpt` ou `--agent muse` como prova de identidade.
- Credenciais armazenadas fora do repositório e rotacionáveis.
- Privilégio mínimo, sessões/escopos curtos e revogação.
- Aprovações do fundador devem ser autenticadas, vinculadas à tarefa e ao hash.
- Proteção contra replay e duplicidade de comandos.
- Logs de autenticação e tentativas negadas.

## Agendador

- Começar com tarefas locais, não sensíveis e explicitamente autorizadas.
- Cada rotina deve ter proprietário, frequência, janela, escopo, timeout, limite de tentativas e condição de parada.
- Rotinas não podem criar novas autorizações, gastos ou escopos.
- Falhas repetidas suspendem a rotina e geram alerta.
- Registrar execução, resultado, custo e evidências.
- Não habilitar execução autônoma antes de autenticação, backup restaurável, auditoria e testes de bloqueio.

## Critério de ativação

Exigir demonstração em ambiente de teste de autenticação, autorização vinculada a hash, revogação, idempotência, recuperação de backup e bloqueio de execução indevida; aprovação expressa do fundador antes de ativar.
