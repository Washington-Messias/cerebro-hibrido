# Orquestrador

Fluxo de coordenação do trabalho: receber o comando direto de Washington, distribuir tarefas, escolher modelos, controlar cotas e custos, acompanhar estados, escalar bloqueios, registrar consumo e histórico e devolver pareceres e rescaldo.

## O que entra aqui

- Estados e transições de uma tarefa ou proposta.
- Regras de distribuição, revisão, aprovação e escalonamento.
- Contratos de entrada e saída entre coordenação, auditoria e agentes.
- CLI local do MVP.

## O que não entra aqui

- Execução direta dentro dos projetos sem autorização.
- Credenciais ou acesso irrestrito a outros sistemas.
- Automação fingida com Muse ou GPT sem mecanismo autorizado.

## Estado

CLI local cobre proposta, revisão, parecer, decisão, execução, finanças e auditoria. A interface de comando direto e a conversa automática GPT ⇄ Muse são etapas futuras da arquitetura completa.
