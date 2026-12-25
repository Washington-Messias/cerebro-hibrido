# Plano de piloto manual — ADR-001

**Objetivo:** provar que o ciclo de proposta, pareceres independentes, consenso, decisão do fundador, execução delimitada e rescaldo funciona no MVP.

**Custo autorizado por este plano:** R$ 0. Este plano não autoriza APIs, novos provedores, credenciais, gastos, automação nem autonomia.

## Pré-condições obrigatórias

1. Muse confirma o commit/branch que será usado e faz backup conforme o procedimento do projeto.
2. Defeito de consenso corrigido e testado em 25/12/2026; reconferir antes de abrir o piloto.
3. Executar a suíte de testes e registrar comandos, versões, saída e resultado real.
4. Confirmar que a CLI e o schema do banco estão coerentes; não executar migração sem backup e autorização operacional prevista.
5. Confirmar que o piloto será manual e isolado, com dados de teste ou ambiente explicitamente escolhido.
6. Registrar quem executa cada comando. O bot desenvolvedor não deve ser mencionado como executor enquanto não existir.

## Ciclo sugerido

### A. Abrir a proposta
- Usar o roteiro existente `beta/ROTEIRO-ADR-001.md` e o script `scripts/iniciar_piloto_adr001.py`, após revisão do Muse.
- Registrar ID da proposta, versão/hash, objetivo, escopo, exclusões, riscos, critérios de aceitação e custo estimado zero.
- Não sobrescrever registros anteriores.

### B. Pareceres independentes
- Muse registra seu parecer operacional independente, limitações, dependências e recomendação.
- GPT registra seu parecer técnico independente, incluindo revisão crítica do parecer do Muse.
- Os pareceres devem tratar da mesma versão/hash.
- Se um parecer novo for registrado, consensos anteriores ficam invalidados logicamente.

### C. Debate e consenso
- Registrar as divergências e respostas, sem apagar pareceres.
- GPT e Muse registram consenso somente depois da discussão e sempre vinculados à versão/hash atual.
- Validar que ambos os consensos são posteriores aos pareceres mais recentes.
- Se não houver consenso, interromper o fluxo normal e encaminhar impasse ao fundador. Não simular consenso.

### D. Decisão do fundador
- Apresentar pareceres, consensos ou impasse, riscos, alternativas, limites e recomendação.
- Washington registra decisão expressa e escopo exato.
- Sem decisão/autorização exigida, não iniciar execução.

### E. Execução controlada
- Executar apenas o escopo autorizado.
- Registrar executor real, comandos, ambiente, arquivos alterados, testes, logs e eventuais falhas.
- Sem bot disponível, a execução manual deve ser explicitamente identificada; não atribuir ao bot.
- Sem necessidade de gasto, manter R$ 0. Se surgir qualquer custo, parar e pedir autorização específica.

### F. Rescaldo
- Registrar resultado esperado versus observado, testes, incidentes, desvios, tempo, custo, evidências e lições.
- Muse emite parecer operacional final; GPT faz avaliação técnica independente.
- Washington decide se encerra, corrige ou autoriza próxima etapa.

## Métricas mínimas

- Proposta criada e identificável por ID/hash.
- Dois pareceres independentes presentes.
- Divergências e respostas preservadas.
- Consenso válido ou impasse corretamente encaminhado.
- Decisão expressa do fundador registrada.
- Bloqueio de execução sem autorização demonstrado.
- Execução limitada ao escopo autorizado.
- Evidências e rescaldo completos.
- Custo efetivo: R$ 0, salvo nova autorização específica.

## Critério de conclusão

O piloto só é considerado concluído quando os registros reais e evidências forem anexados ao registro do piloto. Preparar o roteiro, criar documentos ou executar testes unitários isolados não equivale a concluir o piloto.
