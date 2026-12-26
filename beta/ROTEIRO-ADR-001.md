# Roteiro operacional — piloto ADR-001 (revisão GPT v2)

## Etapa 0 — Preflight e isolamento
Executar `python scripts/beta_preflight.py` e confirmar que o piloto usa SQLite local descartável, custo adicional R$ 0, sem APIs, Neon, dados reais ou automação. Registrar branch, commit, versão Python e resultado.

## Etapa 1 — Abrir proposta
Somente após ordem expressa de Washington para gravar no banco de trabalho:
```bash
python scripts/iniciar_piloto_adr001.py --founder Washington --confirm-create
```
Guardar ID, versão e hash. O comando cria apenas `draft`.

## Etapa 2 — Pareceres independentes
GPT e Muse registram pareceres distintos sobre a MESMA versão/hash. Não atribuir ao GPT parecer escrito por Muse nem vice-versa. Registrar evidências, limitações, condições e riscos.

## Etapa 3 — Debate obrigatório
Antes de qualquer consenso:
- GPT responde aos pontos do Muse e faz revisão crítica independente.
- Muse responde aos pontos do GPT e valida executabilidade.
- Registrar concordâncias, divergências, evidências adicionais e alterações propostas.
- Se houver correção material, criar nova versão da proposta e refazer os pareceres afetados.

## Etapa 4 — Consenso explícito ou impasse
Cada agente registra `consensus` ou `no_consensus` para a mesma versão/hash. Os dois registros devem ser posteriores aos pareceres mais recentes. Parecer novo invalida logicamente consenso anterior.
- Com dois consensos vigentes, seguir para submissão normal.
- Sem consenso, suspender execução: Bob e GPT devolvem cada um com sua visão e Washington determina o que fazer. Não simular consenso.

## Etapa 5 — Submissão e decisão do fundador
Somente com consenso válido:
```bash
python -m core.orchestrator submit ID
```
A decisão de Washington deve definir escopo, exclusões, condições e critério de conclusão. Sem decisão expressa, não executar.

## Etapa 6 — Execução por blocos planejados
Executar apenas o que Washington autorizou, em blocos com escopo, responsável, critério de aceite e evidência esperada. Terminado um bloco, ele entra em qualidade: revisão, testes e conferência; erro ou abaixo do ideal volta para correção e criação novamente, em ciclo, até o ponto ideal. Bloco reprovado não avança para o seguinte. Identificar executor real; não mencionar bot desenvolvedor enquanto não existir. Registrar comandos, ambiente, arquivos, testes, evidências e desvios. Custo continua R$ 0. Se surgir custo, API, credencial, migração ou mudança de escopo, parar e pedir autorização específica.

## Etapa 7 — Rescaldo
Muse emite parecer operacional final; GPT faz revisão técnica independente; registrar resultado esperado versus observado, testes, falhas, incidentes, custo, lições e decisão de Washington.

## Interrupção obrigatória
Interromper se houver divergência não resolvida, falha de auditoria, dúvida de identidade, pedido fora de permissão, necessidade de despesa/API, ou banco incompatível.
