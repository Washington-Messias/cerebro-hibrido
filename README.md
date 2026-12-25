# Cérebro Híbrido

Governança e coordenação de agentes de IA com funções complementares.

## Ideia central

Muse e GPT trabalham juntos, mas com funções diferentes. Quando estiver completo, o Cérebro Híbrido ficará sob comando direto de Washington, com autonomia para receber a ordem, promover a análise e a conversa entre GPT e Muse, apresentar o parecer de cada um, executar o que estiver autorizado e devolver o rescaldo. O objetivo não é juntar todos os projetos em um único banco ou repositório: é criar uma camada comum de coordenação, decisão, auditoria e aprendizado, mantendo cada projeto separado, com seus próprios dados, permissões e responsabilidades.

## Papéis

- **Washington — fundador e autoridade máxima:** comando direto, visão, estratégia final, aprovações, gastos, regras e governança.
- **GPT — Diretor de Inteligência:** estratégia, arquitetura, planejamento, inteligência crítica, revisão de código, correções críticas, segurança e validação técnica.
- **Muse (Bob) — Diretor de Operações:** também participa do planejamento; coordena, designa o bot desenvolvedor para executar código/testes, revisa, solicita correções e aprova operacionalmente. Integração e publicação no GitHub são responsabilidade operacional dele dentro do escopo autorizado. **Não executa diretamente código de desenvolvimento.**
- **Orquestrador Python:** recebe a ordem, distribui tarefas, escolhe modelos, controla cotas e custos, registra consumo, histórico, estados e resultados.
- **Agente de desenvolvimento de código:** gera código, implementa funções, faz testes iniciais, documentação e correções simples, seguindo a regra dos bots. Desenho futuro: Groq/Gemini gratuitos como modelos intercambiáveis e GPT via API paga só no complexo sob revisão — nada disso está integrado nem aprovado para gasto.
- **Ollama — executor local opcional:** classifica, resume e analisa dados em tarefas auxiliares, sem comandar, aprovar ou alterar regras.
- **Agentes especializados:** cada agente atua somente no seu projeto e dentro das permissões registradas.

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

## Arquitetura completa

```text
Washington (comando direto)
        ↓
Orquestrador Python ── Memória central de governança
        ↓
GPT (estratégia e planejamento) ⇄ Muse (operação e execução)
        ↓                              ↓
Agente de desenvolvimento       Projetos isolados
(Groq/Gemini gratuitos;          (memória própria)
 GPT pago só no complexo)
```

A memória central guarda conhecimento de governança, decisões, regras, histórico, auditoria e aprendizado compartilhado. Projetos como Promoção, Livros, Programação, Marketing e Finanças continuam isolados, com memória individual, compartilhando apenas o necessário por pacote ou relatório autorizado. Governança e segurança atravessam todo o sistema: permissões por agente, autorizações ligadas à tarefa e à versão, segredos fora do repositório, backup testado, controle de custos e registro de todas as ações.

## MVP local

A versão corrigida da v2 traz um MVP local em Python, sem dependência externa, sem rede, sem API e sem pagamento:

- propostas com escopo, critérios de sucesso, projeto, versão e hash;
- pareceres append-only de Muse e GPT ligados à versão avaliada;
- consenso explícito dos dois agentes como trava do envio normal, com impasse encaminhado a Washington;
- revisão de proposta gerando nova versão após pedido de correção;
- decisão do fundador ligada à versão/hash aprovados;
- execução somente após aprovação, com estados terminais que não reabrem;
- governança financeira com autorização de provedor e de despesa separadas;
- provedor gratuito permanente com revisão periódica, conforme ajuste aprovado por Washington;
- ledger de reservas/consumos com teto acumulado, idempotência, expiração e valor real;
- bloqueio financeiro registrado, com aviso ao Bob pendente na fila local;
- trilha de auditoria hash-chain com exportação e verificação de âncora externa.

```bash
python -m core.orchestrator init
python -m core.orchestrator status
python -m unittest discover -s tests -v
```

Ver `docs/OPERACAO-MVP.md` para o fluxo completo e `docs/ADR-001-arquitetura-inicial.md` para a decisão proposta. O banco local padrão fica em `data/cerebro_hibrido.sqlite3` e não deve ser versionado.

## Fluxo de uma mudança

1. Washington dá a ordem direta ao Cérebro Híbrido.
2. O orquestrador registra a tarefa e distribui o trabalho.
3. O GPT desenha a estratégia e o plano, com riscos, alternativas e ordem das etapas.
4. O Muse confere viabilidade, regras, permissões, custo e impacto, e pode contestar o plano.
5. Se houver divergência, GPT e Muse conversam dentro do sistema até corrigir, conceder ou registrar a divergência.
6. Washington decide o que for novo, tiver gasto, regra nova, risco relevante ou for irreversível. O que já estiver autorizado segue sem parar.
7. O bot desenvolvedor executa código e testes somente dentro do escopo autorizado; Muse designa, revisa, solicita correções e aprova operacionalmente.
8. Muse confere testes e evidências, publica quando autorizado e devolve a Washington o parecer de cada um, a recomendação consolidada, o resultado, o custo e o rescaldo.
9. Resultado, métricas, erros e aprendizado ficam registrados para manter, corrigir ou desligar com base no que foi medido.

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

MVP local corrigido e publicado com autorização de Washington; arquitetura e papéis atualizados conforme a visão final definida por ele; Beta 0.1 de governança integrado como complemento, ainda manual e sem APIs; governança de consenso e governança canônica integradas; defeito de consenso desatualizado corrigido com regressão. Piloto do ADR-001 ainda não executado. O ADR-001 segue como proposta até auditoria final e aprovação expressa dele. Nada neste repositório autoriza produção, contratação, integração externa ou gasto.

## Beta 0.1 — governança e colaboração

Complemento do MVP integrado com autorização de Washington em 24/12/2026:
piloto manual e fechado usando o ADR-001 como primeiro caso, sem API do Muse,
sem API do GPT, sem gasto e sem autonomia. Washington ainda medeia os pareceres;
o orquestrador registra versões, pareceres, decisão, estados e auditoria.

```bash
python scripts/beta_preflight.py
```

Ver `beta/PLANO-BETA-0.1.md`, `beta/ROTEIRO-ADR-001.md`,
`beta/REGISTRO-PILOTO.md` e `beta/PENDENCIAS-ANTES-DE-AUTONOMIA.md`.

## Processo de definição técnica e consenso

- **GPT — direção técnica:** define a direção dentro dos objetivos aprovados, avalia viabilidade, planeja, elabora estratégia e propõe a solução.
- **Muse — validação independente e operação:** também planeja; verifica executabilidade, limitações, dependências, riscos e condições, registra parecer próprio e, após consenso e autorizações, designa o bot desenvolvedor, revisa a entrega e apresenta evidências.
- **Washington — autoridade final:** decide impasses e aprova estratégia, escopo e ações sensíveis.

Mudança material exige pareceres independentes, debate e consenso explícito de GPT e Muse antes da execução. Sem consenso, o impasse vai a Washington. Consenso não substitui aprovação dele. Rotina já autorizada e correção de erro dentro do escopo não param para novo consenso, mas ficam registradas. Procedimento completo em `docs/GOVERNANCA-CONSENSO-GPT-MUSE.md`.

Documentos canônicos e próximas etapas: `docs/GOVERNANCA-CANONICA.md`, `docs/MATRIZ-DE-RESPONSABILIDADES.md`, `docs/PLANO-PILOTO-ADR-001.md` e especificações futuras em `docs/`. Bot desenvolvedor, interface, memória central, agendador e autenticação continuam propostas não implementadas nem autorizadas para ativação.
