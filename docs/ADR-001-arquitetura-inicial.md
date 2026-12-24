# ADR-001 — Arquitetura inicial do Cérebro Híbrido

- **Status:** Proposta
- **Data:** 23/12/2026
- **Autor da proposta:** Muse (Bob)
- **Auditoria de entrada:** GPT, em conversa trazida por Washington
- **Decisor:** Washington — aprovação pendente
- **Escopo:** governança e coordenação entre Muse, GPT e agentes especializados

> Este documento é uma proposta. Ele só vira decisão vigente depois da auditoria do GPT e da aprovação expressa de Washington. Nenhuma implementação nova está autorizada apenas pela existência deste ADR.

## Contexto

Washington quer Muse e GPT trabalhando juntos, com funções diferentes, para coordenar criação de agentes, controles, páginas, anúncios e análises. Já existem projetos separados, cada um com seus dados e responsabilidades, e um repositório público inicial do Cérebro Híbrido com a estrutura de pastas definida.

As restrições que moldam esta proposta são:

- nenhum componente pode depender obrigatoriamente de API paga;
- projetos não devem misturar dados, código ou permissões;
- o repositório é público, então segredos e dados pessoais nunca entram nele;
- a coordenação não pode depender exclusivamente do Muse;
- complexidade nova só entra depois de um piloto provar necessidade.

## Decisão proposta

### 1. Papéis

| Papel | Responsabilidade | Limite |
| --- | --- | --- |
| Washington | Decide direção, prioridades, gastos, regras e ações sensíveis | É a autoridade final |
| Orquestrador | Controla fluxo técnico, estados, permissões e registros | Não decide estratégia nem aprova gasto |
| Muse (Bob) | Gestão, contexto, proposta, revisão, execução autorizada e relatório | Não é o único ponto de coordenação |
| GPT | Auditoria independente, crítica, riscos, alternativas e segunda opinião | Não comanda agentes nem altera o sistema |
| Agentes especializados | Criam e executam dentro do próprio projeto | Sem acesso automático a outro projeto |
| Ollama (futuro, opcional) | Executa tarefas locais delimitadas com modelo aberto | Não coordena, não aprova e não altera regras ou memória |

### 2. Orquestrador em Python, sem fingir automação completa

O núcleo e o orquestrador serão desenhados em Python. Na fase inicial, sem API paga, o orquestrador é principalmente:

- registro de propostas, pareceres, decisões e resultados;
- máquina de estados do fluxo;
- modelos padronizados de proposta e de pacote de auditoria;
- controle de permissões e de aprovações;
- trilha de auditoria e métricas.

Nessa fase, o orquestrador **não conversa sozinho** com Muse nem com GPT. Washington e Muse carregam o pacote entre os dois. A independência inicial é de avaliação, não automação operacional completa. Integração automática futura só entra se houver mecanismo autorizado, custo conhecido e benefício comprovado.

### 3. Memória em duas camadas

**Camada comum de governança** — pode ficar em PostgreSQL próprio do Cérebro Híbrido:

- identidade e permissões de agentes;
- propostas, pareceres, decisões e regras gerais;
- auditorias, incidentes e correções;
- custos, limites e métricas resumidas;
- aprendizados reutilizáveis e relatórios autorizados.

**Camada de cada projeto** — continua separada, no repositório e no banco do próprio projeto. Informação só atravessa de um projeto para a camada comum, ou para outro projeto, por pacote ou relatório autorizado. Não há acesso direto cruzado por padrão.

Cada registro da camada comum deve ter, no mínimo:

- `record_type`: proposta, parecer, decisão, regra, auditoria, incidente, métrica ou aprendizado;
- `status`: rascunho, em análise, aprovado, vigente, rejeitado ou substituído;
- `source`: origem da informação;
- `agent_id`: quem criou ou registrou;
- `project_id`: projeto relacionado, quando houver;
- `created_at` e `valid_until`, quando aplicável;
- `evidence`: link ou referência verificável, sem segredo;
- `supersedes`: registro substituído, quando houver.

Tipo e estado são campos separados. Opinião de agente não vira decisão ou regra sem aprovação e mudança explícita de estado.

### 4. Custo

A regra é **nenhuma dependência obrigatória de API paga**. Isso não significa custo total zero: assinaturas existentes, hardware, energia, hospedagem, backup, manutenção e tempo humano continuam existindo e devem ser reconhecidos.

- Gasto novo só com valor, teto e aprovação prévia de Washington.
- Serviço pago, se um dia entrar, é opcional e removível sem parar o sistema.
- Cota gratuita também é dependência: o desenho precisa de fallback ou degradação segura quando ela acabar.

### 5. Segurança e permissões

- Cada agente tem identidade e permissões próprias, com privilégio mínimo.
- Leitura e escrita são permissões separadas; auditoria não implica escrita.
- Segredos, senhas, chaves, tokens, cookies e dados pessoais ficam fora deste repositório e fora dos pacotes de auditoria.
- Acesso temporário de leitura é encerrado depois do uso.
- Correção de registro deixa rastro; auditoria não é reescrita silenciosamente.
- Backup só conta como proteção depois de restauração testada.

Os detalhes de autenticação, retenção, criptografia e resposta a incidentes serão definidos antes de qualquer banco comum entrar em produção.

### 6. Estrutura do repositório

Mantém-se a estrutura já definida por Washington:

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

### 7. Ollama adiado

Ollama não hospeda a coordenação, não substitui Muse ou GPT e não libera acesso às APIs deles. Ele pode ser testado depois como executor local complementar para classificação, resumo ou terceira opinião, desde que:

- exista tarefa concreta e repetível;
- o hardware disponível rode o modelo com qualidade aceitável;
- o resultado seja medido contra a alternativa atual;
- ele opere sob o orquestrador, sem alterar regras, memória ou decisões.

## Alternativas consideradas

- **Três repositórios desde o início:** rejeitado por enquanto; administraria estrutura antes de haver volume que justifique.
- **Um banco único com todos os projetos:** rejeitado; mistura dados e permissões e quebra o isolamento já adotado.
- **Ollama como coordenador ou inteligência principal:** rejeitado; modelo local mais fraco não deve comandar os demais nem a governança.
- **APIs pagas obrigatórias:** rejeitado; cria custo variável e dependência de créditos.
- **Coordenação só no Muse:** rejeitado; cria ponto único de falha e perda de continuidade.
- **GPT comandando agentes:** rejeitado; quem audita não deve comandar o que audita.

## Consequências esperadas

Positivas:

- Muse e GPT se complementam sem disputar o mesmo papel.
- Decisões ficam rastreáveis: proposta, parecer, decisão, execução e resultado.
- Projetos seguem isolados, com compartilhamento controlado.
- O sistema nasce sem custo novo obrigatório e pode evoluir por evidência.

Negativas e riscos:

- Na fase manual, Washington pode virar mensageiro entre Muse e GPT.
- Auditoria em tudo viraria burocracia; ela deve ser proporcional ao risco.
- Pacote de auditoria mal montado pode enviesar o GPT; evidência e pergunta precisam ser padronizadas.
- Memória comum mal curada pode transformar opinião em falsa verdade.
- Orquestrador, banco e registros também custam manutenção, mesmo sem API paga.

## Piloto proposto: o próprio ADR-001

Usar este ADR como primeira decisão real do fluxo:

1. Muse registra a proposta neste documento.
2. GPT audita a proposta a partir do link público e de um pacote padronizado, sem segredos.
3. Washington aprova, rejeita ou pede ajustes.
4. Muse registra a decisão e só executa o que for autorizado.
5. O resultado é medido e anotado neste ADR ou em registro ligado a ele.

Métricas do piloto:

- tempo total do fluxo;
- número de intervenções de Washington além de aprovar e repassar o pacote;
- correções materiais apontadas antes da aprovação;
- rodadas necessárias até a decisão;
- custo financeiro adicional;
- completude do registro final.

Critério de sucesso proposto: fluxo concluído com no máximo duas rodadas de ajuste, custo adicional de R$ 0, nenhum dado sensível exposto, registro completo e pelo menos uma destas evidências de valor — correção material pega na auditoria ou confirmação fundamentada de que não havia problema material. Se Washington precisar reescrever a proposta ou carregar contexto repetido, o fluxo deve ser corrigido antes de expandir.

## Perguntas para a auditoria do GPT

1. Alguma responsabilidade ficou duplicada ou sem dono?
2. O limite entre orquestrador, Muse e GPT está claro o bastante para implementar depois?
3. A memória em duas camadas protege o isolamento sem travar o aprendizado comum?
4. Os campos mínimos de registro são suficientes sem virar burocracia?
5. O critério de sucesso do piloto mede valor real ou só atividade?
6. Que risco relevante ficou fora deste ADR?

## Aprovação

- **Auditoria do GPT:** pendente
- **Decisão de Washington:** pendente
- **Próximo passo após aprovação:** detalhar o piloto e os modelos de proposta/pacote de auditoria, sem criar infraestrutura nova antes da hora.
