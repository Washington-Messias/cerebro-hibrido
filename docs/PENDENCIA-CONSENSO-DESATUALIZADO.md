# Pendência técnica — consenso desatualizado após novo parecer

**Referência observada:** commit `c399756d201e1bdfd7a2aa69e59c31fe818a1994` (24/12/2026).  
**Arquivo:** `core/governance/governance.py`.  
**Função:** `submit_for_decision()`.  
**Status:** defeito reproduzido, corrigido e coberto por teste de regressão em 25/12/2026. Novo parecer de qualquer agente invalida logicamente os consensos anteriores; os dois agentes precisam registrar novo consenso depois dos pareceres mais recentes. Histórico permanece append-only.

## Problema

O fluxo consulta os pareceres mais recentes e as posições de consenso mais recentes, mas não garante que os registros de consenso sejam posteriores aos pareceres mais recentes.

Sequência problemática:
1. GPT e Muse registram pareceres para a versão V.
2. GPT e Muse registram consenso para V.
3. Um dos agentes registra novo parecer para V.
4. O consenso anterior pode continuar sendo aceito no envio ao fundador, apesar de não refletir o parecer mais recente.

## Correção recomendada

- Para cada agente, o consenso válido deve ser posterior ao parecer mais recente daquele agente para a mesma versão/hash.
- Qualquer novo parecer invalida logicamente consensos anteriores daquela versão.
- Não apagar nem editar o histórico: manter append-only.
- Exigir novos consensos de ambos os agentes antes do envio normal ao fundador.
- Verificar também se pareceres e consensos pertencem à mesma versão/hash.
- Encaminhamento de impasse deve continuar disponível sem transformar ausência de consenso em consenso.

## Testes de regressão mínimos

1. Dois pareceres + dois consensos posteriores: submissão normal permitida.
2. Novo parecer de GPT após ambos os consensos: submissão normal bloqueada.
3. Novo parecer de Muse após ambos os consensos: submissão normal bloqueada.
4. Apenas GPT renova consenso após novo parecer: submissão bloqueada.
5. Ambos renovam consenso após os pareceres mais recentes: submissão permitida.
6. Registros antigos permanecem no histórico append-only.
7. Novo parecer em outra versão não deve invalidar indevidamente consenso de versão diferente; a versão ativa, contudo, exige seu próprio ciclo.
8. Parecer desfavorável ou pendência não pode ser contornada por consenso antigo.

## Critério de aceite

O teste deve reproduzir a sequência exata do defeito em banco temporário/schema equivalente ao real. Executar toda a suíte e registrar resultados. Não afirmar que foi corrigido sem commit, teste de regressão e evidência de execução.
