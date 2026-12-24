# 4. Governança financeira e controle de custos

> Registrado em 24/12/2026, a partir da proposta trazida por Washington da conversa com o GPT, com parecer e dois ajustes do Bob aprovados por Washington:
> 1. Autorização de provedor gratuito pode ser permanente, com revisão periódica; validade curta aplica-se a gasto pago.
> 2. Bloqueio por dúvida ou limite registra o motivo e avisa o Bob, que traz a decisão a Washington — nunca parar em silêncio.

A política financeira do Cérebro Híbrido segue o princípio de custo mínimo, independência tecnológica e controle exclusivo do fundador sobre despesas.

Regra fundamental: cada provedor e cada gasto exigem autorização específica, prévia e expressa de Washington.

Essa exigência se aplica a:

- APIs de inteligência artificial, incluindo OpenAI, Meta, Google Gemini e Groq;
- serviços de hospedagem, armazenamento, banco de dados e infraestrutura;
- assinaturas, licenças, créditos e pacotes de utilização;
- recargas, renovações, upgrades e contratação de funcionalidades pagas;
- qualquer outro serviço que gere obrigação financeira.

## 4.1. Autorização por provedor

Nenhum agente ou componente poderá habilitar, contratar ou utilizar um novo provedor sem autorização específica do fundador.

A autorização deverá identificar, no mínimo:

- provedor e serviço;
- finalidade dentro do projeto;
- modelo ou produto autorizado, quando aplicável;
- modalidade gratuita ou paga;
- condições relevantes de utilização e cobrança;
- período de validade da autorização.

A autorização para um provedor não representa autorização automática para contratar outros produtos do mesmo fornecedor.

**Ajuste aprovado (24/12/2026):** a autorização de provedor **gratuito** pode ser permanente, com revisão periódica, para não travar rotinas já em operação por expiração automática. Validade curta aplica-se a autorização de gasto **pago**.

## 4.2. Autorização por despesa

Cada despesa deverá receber aprovação específica antes de sua realização.

A solicitação deverá informar:

- valor estimado e moeda;
- valor máximo autorizado;
- periodicidade ou natureza da cobrança;
- forma de pagamento;
- existência de renovação ou recarga automática;
- finalidade e benefício esperado;
- agente ou responsável pela solicitação.

Uma autorização não poderá ser interpretada como permissão para gastos adicionais, renovações, aumentos de limite ou novas contratações.

## 4.3. Proibições e limites

- Nenhum agente poderá cadastrar cartão, contratar serviço ou realizar pagamento por iniciativa própria.
- Recargas automáticas e renovações automáticas ficam desabilitadas por padrão.
- Nenhum agente poderá ampliar seu próprio orçamento ou solicitar acesso financeiro adicional sem aprovação.
- Atingido o limite autorizado, novas operações pagas serão bloqueadas até nova autorização.
- Alterações de preços, planos ou condições que aumentem a exposição financeira exigem nova aprovação.
- A disponibilidade de uma cota gratuita não significa autorização irrestrita para utilizar um provedor.

## 4.4. Registro e rastreabilidade

Toda autorização financeira deverá gerar registro auditável contendo:

- `approval_id`;
- `approved_by`;
- `provider_id`;
- `service_id`;
- `purpose`;
- `authorized_amount`;
- `currency`;
- `billing_period`;
- `valid_from`;
- `valid_until`;
- `approval_reference`;
- `status`.

Toda despesa realizada deverá ser associada à autorização correspondente, com registro de valor efetivamente consumido.

## 4.5. Controle operacional

O orquestrador deverá verificar a existência de autorização válida antes de permitir qualquer operação com potencial de gerar cobrança.

O controle interno deverá acompanhar consumo, limites e validade das autorizações.

Quando não houver autorização válida, quando o limite for atingido ou quando houver dúvida sobre as condições de cobrança, a operação deverá ser bloqueada.

**Ajuste aprovado (24/12/2026):** todo bloqueio por dúvida, ausência de autorização ou limite atingido deverá **registrar o motivo** e **avisar o Bob**, que traz a decisão a Washington. Nenhuma operação bloqueada fica parada em silêncio.

## 4.6. Princípio de economia

A meta inicial permanece em R$ 0/mês de novas despesas recorrentes.

Ferramentas gratuitas, open source e execução local terão prioridade, desde que atendam aos requisitos de qualidade, segurança e disponibilidade.

Nenhuma meta de orçamento ou teto financeiro constitui autorização de gasto por si só.

A autoridade final para habilitar provedores e autorizar despesas pertence exclusivamente a Washington.
