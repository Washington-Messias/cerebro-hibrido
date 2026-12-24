# ADR-001 — Arquitetura inicial do Cérebro Híbrido

- **Status:** Proposta revisada e corrigida — aprovação do fundador pendente
- **Data:** 23/12/2026; correções locais em 24/12/2026
- **Autor da proposta:** Muse (Bob)
- **Auditoria de entrada:** GPT, em conversas trazidas por Washington
- **Decisor:** Washington — aprovação pendente
- **Escopo:** governança, coordenação, memória comum e MVP local

> Este documento é uma proposta. Ele só vira decisão vigente depois da auditoria final e da aprovação expressa de Washington. Nenhuma implementação em produção, contratação, integração externa ou gasto está autorizado apenas pela existência deste ADR ou do MVP local.

## Contexto

Washington quer Muse e GPT trabalhando juntos, com funções diferentes, para coordenar criação de agentes, controles, páginas, anúncios e análises. Já existem projetos separados, cada um com seus dados e responsabilidades, e um repositório público inicial com a estrutura de pastas definida por Washington.

Restrições:

- nenhum componente pode depender obrigatoriamente de API paga;
- projetos não devem misturar dados, código ou permissões;
- o repositório é público, então segredos e dados pessoais nunca entram nele;
- a coordenação não pode depender exclusivamente do Muse;
- complexidade nova só entra depois de um piloto provar necessidade.

## Decisão proposta

### 1. Papéis

| Papel | Responsabilidade | Limite |
| --- | --- | --- |
| Washington | Decide direção, prioridades, gastos, regras e ações sensíveis | Autoridade final |
| Orquestrador | Controla fluxo técnico, estados, permissões e registros | Não decide estratégia nem aprova gasto |
| Muse (Bob) | Gestão, contexto, proposta, revisão, execução autorizada e relatório | Não é o único ponto de coordenação |
| GPT | Auditoria independente, crítica, riscos, alternativas e segunda opinião | Não comanda agentes nem altera o sistema |
| Agentes especializados | Criam e executam dentro do próprio projeto | Sem acesso automático a outro projeto |
| Ollama (futuro, opcional) | Executa tarefas locais delimitadas com modelo aberto | Não coordena, não aprova e não altera regras ou memória |

Agente econômico de programação, modelos específicos e provedores específicos são hipóteses futuras, não aprovadas por este ADR.

### 2. Orquestrador em Python, sem fingir automação completa

O núcleo e o orquestrador são desenhados em Python. Na fase inicial, sem API paga, o orquestrador é registro, máquina de estados, modelos de proposta/auditoria, controle de permissões e trilha de auditoria. Ele não conversa sozinho com Muse nem com GPT; Washington e Muse carregam o pacote entre os dois. A independência inicial é de avaliação, não automação operacional completa.

O MVP local usa SQLite, sem dependência externa, rede, API ou pagamento. SQLite é etapa de prototipagem e não substitui a decisão futura sobre PostgreSQL próprio do Cérebro Híbrido, sem acesso automático ao banco do Muse ou de qualquer projeto.

### 3. Propostas, pareceres e versões

- Proposta registra objetivo, benefício, risco, custo estimado, escopo, critérios de sucesso e projeto.
- Cada versão tem hash do conteúdo.
- Pareceres de Muse e GPT são append-only e ligados à versão/hash avaliados.
- Parecer `reject` ou `needs_changes` exige nova versão da proposta antes de novo parecer favorável daquele agente.
- Envio ao fundador exige pareceres vigentes dos dois, sem rejeição nem pedido de alteração pendente.
- Decisão do fundador fica ligada à versão/hash aprovados.
- Execução só começa após aprovação; estados terminais não reabrem.

### 4. Memória em duas camadas

**Camada comum de governança:** identidades e permissões de agentes, propostas, pareceres, decisões, regras gerais, auditorias, incidentes, custos, métricas resumidas, aprendizados e relatórios autorizados.

**Camada de cada projeto:** dados operacionais, código e informações continuam nos repositórios e bancos próprios. Informação só atravessa por pacote ou relatório autorizado; não há acesso direto cruzado por padrão.

Registros da camada comum devem separar tipo e estado e guardar origem, agente, projeto, datas, evidência e referência de substituição. Opinião de agente não vira decisão ou regra sem aprovação e mudança explícita de estado.

### 5. Governança financeira

Vale a política registrada em `core/governance/governanca-financeira.md`, incluindo os ajustes aprovados por Washington em 24/12/2026:

- cada provedor e cada despesa exigem autorização específica, prévia e expressa;
- autorização de provedor e autorização de despesa são objetos separados;
- provedor gratuito pode ser permanente, com revisão periódica registrada;
- provedor pago e despesa exigem validade, teto, moeda, período e finalidade exatos;
- renovação e recarga automáticas são proibidas;
- nenhum agente cadastra cartão, contrata serviço ou efetua pagamento;
- bloqueio por ausência de autorização, limite ou dúvida registra o motivo e gera aviso ao Bob, que traz a decisão a Washington;
- meta inicial de R$ 0/mês de novas despesas recorrentes; teto ou orçamento não é autorização de gasto.

O MVP implementa autorizações separadas, revogação, ledger de reservas/consumos com teto acumulado por ciclo, idempotência, expiração de reserva, liquidação com valor real e registro de bloqueios. Ele não chama APIs nem realiza pagamentos; nenhum conector futuro pode consumir autorização sem passar por esse controle.

### 6. Segurança, permissões e auditoria

- Identidade e permissões próprias por agente, com privilégio mínimo.
- Leitura e escrita separadas; auditoria não implica escrita.
- Segredos e dados pessoais fora do repositório público e dos pacotes de auditoria.
- Acesso temporário encerrado após o uso.
- Correções deixam histórico; auditoria não é reescrita silenciosamente.
- Hash-chain com âncora externa guardada fora do banco para detectar truncamento da cauda.
- Backup só conta como proteção após restauração testada.
- Conteúdo externo é dado não confiável; instruções nele contidas não alteram governança.

Limitação explícita: o MVP local não autentica criptograficamente quem informa o ator na CLI. Nome de ator é metadado, não prova de identidade. Autenticação real é requisito antes de múltiplos usuários/agentes ou produção.

### 7. Estrutura

Mantém-se a estrutura definida por Washington:

```text
cerebro-hibrido/
├── core/
│   ├── governance/
│   ├── orchestrator/
│   └── configuration/
├── intelligence/
│   ├── gpt/
│   ├── muse/
│   └── agents/
├── infrastructure/
│   ├── database/
│   ├── memory/
│   └── audit/
├── tests/
├── docs/
└── README.md
```

Não serão criadas agora pastas para Ollama ou gerenciador de modelos. Elas só entram se um piloto demonstrar gargalo real que modelo local resolva melhor, com hardware, qualidade e custo avaliados.

### 8. Alternativas consideradas

- **Três repositórios desde o início:** rejeitado por enquanto; estrutura antes de volume.
- **Um banco único com todos os projetos:** rejeitado; quebra isolamento.
- **Ollama como coordenador ou inteligência principal:** rejeitado; modelo local não comanda governança.
- **APIs pagas obrigatórias:** rejeitado; custo variável e dependência de créditos.
- **Coordenação só no Muse:** rejeitado; ponto único de falha.
- **GPT comandando agentes:** rejeitado; quem audita não comanda o que audita.

## Consequências e riscos

Positivas: papéis complementares, decisões rastreáveis, projetos isolados e evolução por evidência sem custo novo obrigatório.

Riscos: Washington virar mensageiro na fase manual; auditoria em tudo virar burocracia; pacote de auditoria enviesado; memória comum mal curada virar falsa verdade; manutenção do orquestrador/banco mesmo sem API paga; identidade da CLI ainda não autenticada.

## Piloto e critérios de aceite

O primeiro piloto é o próprio fluxo de revisão e aprovação deste ADR: Muse propõe, GPT audita, Washington decide, Muse registra e executa só o autorizado, com resultado medido.

Critérios mínimos:

- no máximo duas rodadas de ajuste;
- custo adicional de R$ 0;
- nenhum dado sensível exposto;
- pareceres Muse e GPT registrados separadamente;
- decisão expressa de Washington;
- evidência verificável do resultado;
- testes automatizados passando;
- intervenções de Washington além de aprovar e repassar o pacote contadas e avaliadas.

## Aprovação

- **Parecer Muse:** correções locais aplicadas e testadas; aguardando decisão do fundador.
- **Auditoria GPT:** pendente sobre esta versão corrigida.
- **Decisão de Washington:** pendente.
- **Publicação:** autorizada por Washington em 24/12/2026; aprovação final do ADR continua pendente.
