# Pacote corrigido — Cérebro Híbrido v2

Este pacote foi corrigido pelo Muse a partir dos pareceres sobre o MVP e a v2 e publicado com autorização expressa de Washington em 24/12/2026. Contratação, API, produção e gasto continuam dependendo de autorização específica.

## Correções aplicadas

- Removidos arquivos `.pyc`/`__pycache__` e restaurado `.gitignore` completo.
- Governança financeira alinhada à decisão aprovada: provedor gratuito permanente com revisão periódica; bloqueio com motivo registrado e aviso ao Bob.
- Reserva valida provedor ativo, vigente, pago e com finalidade compatível; revogação de provedor/despesa implementada.
- CLI completa do fluxo: proposta, revisão de versão, parecer, envio, decisão, execução, finanças, bloqueios e auditoria com âncora.
- Idempotência com semântica explícita, expiração de reserva parada e liquidação com valor real, ator e motivo.
- `needs_changes`/`reject` exige nova versão da proposta antes de novo parecer favorável do mesmo agente.
- README e ADR fundidos com os documentos já publicados, sem apagar arquitetura, memória, piloto e governança.
- Pastas e READMEs existentes restaurados, incluindo `core/configuration/` e `infrastructure/memory/`.
- Testes ampliados para os bloqueios e ciclos corrigidos.

## Integração realizada

A publicação foi feita por fusão sobre a árvore existente, preservando documentos e pastas atuais, sem apagar `core/configuration/` nem `infrastructure/memory/` e sem versionar banco, backup, segredo ou dado pessoal.

## Limites

- Não conectar APIs.
- Não cadastrar cartão, crédito, billing ou serviço pago.
- Não acessar banco de outro projeto.
- Não publicar mudanças futuras automaticamente sem autorização.
- Não tratar este pacote como aprovação final do ADR.
