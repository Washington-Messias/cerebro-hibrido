# Cérebro Híbrido

Governança e coordenação de agentes de IA com funções complementares.

## Ideia central

Muse e GPT trabalham juntos, mas com funções diferentes. O objetivo não é juntar todos os projetos em um único banco ou repositório: é criar uma camada comum de coordenação, decisão, auditoria e aprendizado, mantendo cada projeto separado, com seus próprios dados, permissões e responsabilidades.

## Papéis

- **Washington — dono:** decide direção, prioridades, gastos e regras.
- **Muse (Bob) — coordenação e execução:** mantém continuidade e contexto, organiza o trabalho, pede, revisa, corrige, aprova e acompanha resultados.
- **GPT — auditoria e segunda opinião:** critica desenhos, procura furos e riscos, compara alternativas e revisa mudanças relevantes. Não comanda agentes nem altera o sistema diretamente.
- **Agentes especializados — criação e execução:** cada agente atua somente no seu projeto e dentro das permissões registradas.

## O que fica na camada comum

- Registro de agentes, funções e permissões.
- Decisões, regras vigentes e motivos das escolhas.
- Propostas de novos agentes, páginas, anúncios, análises e automações.
- Auditorias, riscos, incidentes, erros e correções.
- Custos, limites e métricas resumidas.
- Aprendizados reutilizáveis, sem misturar dados dos projetos.

Dados operacionais, código e informações de cada projeto continuam nos repositórios e bancos próprios daquele projeto.

## Estrutura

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

- `core/` — governança, orquestração e configuração.
- `intelligence/` — papéis e protocolos de GPT, Muse e agentes especializados.
- `infrastructure/` — banco da camada comum, memória e auditoria.
- `tests/` — testes de governança, orquestração e contratos.
- `docs/` — arquitetura, decisões e guias de operação.

## MVP local

A versão corrigida da v2 traz um MVP local em Python, sem dependência externa, sem rede, sem API e sem pagamento:

- propostas com escopo, critérios de sucesso, projeto, versão e hash;
- pareceres append-only de Muse e GPT ligados à versão avaliada;
- revisão de proposta gerando nova versão após pedido de correção;
- decisão do fundador ligada à versão/hash aprovados;
- execução somente após aprovação, com estados terminais que não reabrem;
- governança financeira com autorização de provedor e de despesa separadas;
- provedor gratuito permanente com revisão periódica, conforme ajuste aprovado por Washington;
- ledger de reservas/consumos com teto acumulado, idempotência, expiração e valor real;
- bloqueio financeiro registrado, com aviso ao Bob;
- trilha de auditoria hash-chain com exportação e verificação de âncora externa.

```bash
python -m core.orchestrator init
python -m core.orchestrator status
python -m unittest discover -s tests -v
```

Ver `docs/OPERACAO-MVP.md` para o fluxo completo e `docs/ADR-001-arquitetura-inicial.md` para a decisão proposta. O banco local padrão fica em `data/cerebro_hibrido.sqlite3` e não deve ser versionado.

## Fluxo de uma mudança

1. Registrar a proposta: objetivo, benefício esperado, custo, risco e como medir.
2. Muse confere necessidade, regras, permissões e impacto nos projetos.
3. GPT audita quando a mudança for relevante, nova ou difícil de reverter.
4. Washington aprova o que for novo, tiver gasto ou for irreversível.
5. O agente responsável cria ou altera somente dentro do seu escopo.
6. Testar antes de considerar pronto.
7. Registrar resultado, métricas, erros e aprendizado.
8. Manter, corrigir ou desligar com base no resultado medido.

## Regras de segurança e governança

- Nenhum agente altera o núcleo sozinho.
- Quem cria não é o único a auditar o próprio trabalho.
- Segredos, senhas, chaves, tokens e dados pessoais nunca entram neste repositório.
- Este repositório é público: tudo que entra aqui deve ser seguro para qualquer pessoa ler.
- Gasto novo somente com autorização específica, prévia e expressa de Washington.
- Autorização de provedor não equivale a autorização de despesa.
- Acesso de leitura temporário deve ser encerrado depois da auditoria.
- Projeto novo não recebe acesso automático aos dados de outro projeto.

## Estado atual

Desenho v1 com MVP local corrigido a partir dos pareceres do Muse e publicado com autorização de Washington. O ADR-001 segue como proposta até auditoria final e aprovação expressa dele. Nada neste repositório autoriza produção, contratação, integração externa ou gasto.
