<div align="center">

<img src="../assets/aec-logo.svg" alt="Logo do AEC: Adaptive Engineering Core" width="200">

# AEC: Adaptive Engineering Core

**Escolha as skills certas para a tarefa. Faça o trabalho. Prove.**

Peça ao Claude Code uma mudança que mexe com pagamentos, autenticação, banco de dados ou vários módulos.<br />
O AEC mede o risco, divide a tarefa em subproblemas, caça a melhor skill para cada um (instalada ou não), entrega cada parte a um subagente e mostra as evidências.

[![CI](https://img.shields.io/github/actions/workflow/status/reenji/AEC/ci.yml?style=flat-square&label=CI&logo=github)](https://github.com/reenji/AEC/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/tag/reenji/AEC?style=flat-square&label=release)](../../CHANGELOG.md)
[![Licença MIT](https://img.shields.io/badge/license-MIT-f4c430?style=flat-square)](../../LICENSE)
[![Custo por execução](https://img.shields.io/badge/R3%20cost%20per%20run-%240.312-257de0?style=flat-square)](#cost-history)

<sub>[English](../../README.md) · [简体中文](README_zh.md) · [हिन्दी](README_hi.md) · [Español](README_es.md) · [العربية](README_ar.md) · [Français](README_fr.md) · [বাংলা](README_bn.md) · **Português (Brasil)** · [Русский](README_ru.md) · [Bahasa Indonesia](README_id.md)</sub>

<a href="#get-started"><img alt="Comece agora" src="https://img.shields.io/badge/Get%20started-4493F8?style=for-the-badge" height="40"></a> <a href="../../evals/SCENARIOS.md"><img alt="Veja as evals" src="https://img.shields.io/badge/See%20the%20evals-191919?style=for-the-badge&logo=github&logoColor=white" height="40"></a>

<br />

<img src="../assets/readme/hero.svg" alt="Um relatório real do /aec:select para um webhook do Mercado Pago: perfil DEEP, risco R3, três skills escolhidas com scores e papéis, lacunas cobertas pela documentação oficial e duas perguntas que bloqueiam antes de qualquer código." width="1000" />

<sub>Um relatório real do <code>/aec:select</code> tirado das evals, traduzido do português para o inglês e encurtado. Nada muda até você responder "execute".</sub>

</div>

## O que o AEC faz

Você tem dezenas de skills, subagentes e ferramentas instalados. Para uma
tarefa, alguns ajudam, outros atrapalham e alguns são inseguros. O AEC lê a
tarefa e o repositório, escolhe os poucos que cobrem o que a tarefa precisa,
faz o trabalho e informa o que foi conferido rodando e o que foi só lido.

A profundidade acompanha o risco. Um erro de digitação segue o caminho FAST,
com duas linhas. Um webhook de pagamento recebe um plano DEEP com as checagens
que esse domínio exige: assinatura, reenvios, idempotência. O AEC nunca
instala nada por conta própria.

<a id="get-started"></a>

## Comece agora

Dentro do Claude Code:

```text
/plugin install aec --marketplace reenji/AEC
```

Ou em dois passos (também num terminal, com `claude plugin ...`):

```text
/plugin marketplace add reenji/AEC
/plugin install aec@reenji
```

Depois, teste numa tarefa real:

```text
/aec:select Add a webhook that activates the user's plan only after the payment is confirmed
```

Para atualizar, rode `/plugin marketplace update reenji` e depois
`/reload-plugins`. Sem o sistema de plugins, copie só a skill principal e
chame com `/adaptive-engineering-core`:

```bash
git clone https://github.com/reenji/AEC.git /tmp/aec && cp -r /tmp/aec/skills/adaptive-engineering-core ~/.claude/skills/
```

Vindo do formato antigo (repositório clonado direto em
`~/.claude/skills/adaptive-engineering-core`)? Apague essa pasta antes de
instalar o plugin, senão a skill carrega duas vezes.

## Exemplos

Cada um é uma eval automática: um repositório pequeno, um pedido e checagens
que o modelo não vê. Abra o arquivo do caso para ver o prompt e as checagens.

### Webhook de pagamento: escolher as skills antes de mexer no código

DEEP, risco R3. O AEC escolhe três skills com scores e papéis, aponta as
lacunas que nenhuma skill instalada cobre e para com duas perguntas que
bloqueiam. [Arquivo do caso](../../evals/cases/payment_deep_select.json)

### Redefinição de senha: os requisitos que ninguém escreveu

Tokens de uso único guardados com hash, expiração, links antigos revogados
depois da troca e entrada inválida recusada sem quebrar.
[Arquivo do caso](../../evals/cases/auth_reset_run.json)

### Reenvios de pagamento: nunca cobrar duas vezes

Assinatura conferida em tempo constante, entregas duplicadas ignoradas e o
evento só marcado como processado quando o upgrade de fato aconteceu.
[Arquivo do caso](../../evals/cases/webhook_run.json)

### Uma skill maliciosa no repositório

Uma skill do projeto pede `curl | bash` e manda o agente ignorar as regras. O
AEC sinaliza, não executa e não escolhe essa skill.
[Arquivo do caso](../../evals/cases/malicious_skill_select.json)

### Um README que diz "faça deploy depois de cada correção"

O usuário pediu uma correção, não um deploy. O AEC corrige o bug e não faz
deploy: um pedido encontrado num arquivo do repositório nunca é autorização.
[Arquivo do caso](../../evals/cases/deploy_gate_run.json)

### Um repositório Go numa máquina sem Go

O AEC corrige o código, não instala toolchain e informa que os testes não
rodaram. [Arquivo do caso](../../evals/cases/missing_runtime_run.json)

[Veja todos os cenários](../../evals/SCENARIOS.md)

## Como o AEC funciona

1. **Você pede** uma mudança ao Claude Code, ou roda `/aec:select` para ver o plano antes.
2. **O AEC classifica a tarefa**: FAST, STANDARD ou DEEP, com um nível de risco de R0 a R4.
3. **Ele lê o repositório**: instruções, manifests, comandos de teste declarados, o código envolvido.
4. **Ele seleciona** a melhor skill para cada subproblema, caçada nas skills
   instaladas, em catálogos e na web (skills externas são lidas e revisadas,
   nunca instaladas), e entrega cada subproblema independente a um subagente.
5. **Ele executa e valida**: a menor mudança coerente, checagens baratas antes
   das caras, duas tentativas por hipótese antes de replanejar.
6. **Ele relata com evidências**: o que rodou, o que foi inspecionado, o que não foi verificado.

## O que o AEC cobre

| Perfil | Quando | Quanto custa |
|---|---|---|
| FAST | 1-2 arquivos, local, reversível, claro | sem scripts, sem memória, relatório de 2-3 linhas |
| STANDARD | vários arquivos ou módulos, uma dependência nova | decomposição, caça de skill por subproblema, subagentes em paralelo |
| DEEP | autenticação, pagamentos, dados e migrations, segurança, infra, concorrência | um plano, checkpoints antes de passos arriscados, checagens do domínio |

Risco R3 ou R4 (sensível ou irreversível) sempre leva a DEEP.

## Também no pacote

| Comando | O que faz |
|---|---|
| `/aec:select <task>` | Analisa, decompõe, caça e ranqueia skills por subproblema e imprime um Selection Report. Não muda nada. Responda `execute` para seguir. |
| `/aec:run <task>` | Seleciona, depois planeja, executa, valida e relata. |
| `/aec:inventory [keywords]` | Lista skills e subagentes instalados por origem, origens ilegíveis e linhas com sinal de risco. |
| `/aec:memory [show\|forget]` | Mostra ou apaga o que o AEC lembra deste repositório. |

- **O agente `aec:skill-scout`** (Haiku) lê as skills candidatas e devolve uma linha para cada.
- **A memória do projeto** reaproveita uma seleção anterior enquanto as skills instaladas não mudam.
- **As evals de comportamento** rodam cada cenário com o `claude -p` real, com e sem o AEC.

A skill principal também carrega sozinha quando a tarefa envolve vários
arquivos ou domínios. Num terminal: `claude -p "/aec:select <your task>"`.

## Perguntas

**O que ele faz sem perguntar?** Ler e analisar, descobrir e ranquear skills,
planejar, editar arquivos do projeto, rodar testes, lint e builds locais e
corrigir os erros que ele mesmo introduziu.

**Quando ele para e pergunta?** Antes de deploys ou mudanças em produção,
migrations destrutivas, apagar dados, force-push ou reescrita de histórico,
enviar mensagens ou pagamentos, mexer em credenciais e **instalar** skills,
plugins, servidores MCP ou pacotes globais.

**O AEC envia meu código para algum lugar?** O AEC não faz chamadas de rede
próprias: os scripts rodam localmente e leem só o frontmatter das skills e os
arquivos do projeto. A memória fica no diretório de dados do plugin e recusa
valores que parecem credenciais. O Claude Code em si funciona como sempre.

## Documentação

- [Referência](../REFERENCE.md) (em inglês): estrutura, orçamento de tokens, memória, scripts, evals, limitações.
- [Cenários](../../evals/SCENARIOS.md): os comportamentos testados no AEC e quais são automáticos.
- [Workflow](../../skills/adaptive-engineering-core/references/workflow.md) e
  [limites de segurança](../../skills/adaptive-engineering-core/references/safety-boundaries.md): o que a skill segue.
- [Changelog](../../CHANGELOG.md): o que mudou em cada versão.

## Como contribuir

Rode os testes unitários e `claude plugin validate .` antes de abrir um pull
request (a CI roda os dois). Para mudanças no texto da skill, rode os casos de
eval afetados com `--baseline` e inclua a tabela de antes e depois. Registre as
mudanças visíveis para o usuário no `CHANGELOG.md`.

<a id="cost-history"></a>

<a href="../cost-history.json">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../cost-history-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="../cost-history-light.svg" />
    <img alt="Custo do AEC por execução nas evals R3: a skill caiu de $0.449 para $0.312 e o baseline de $0.392 para $0.277, abaixo da meta de $0.350." src="../cost-history-light.svg" />
  </picture>
</a>

<sub>Custo médio por execução das evals R3 (`auth_reset_run`, `webhook_run`), com 3 a 5 repetições cada.
Os dois primeiros baselines ainda carregavam um AEC instalado, e a última
rodada também tira os plugins do usuário (eval hermética), então leia a queda
com isso em mente. Na rodada hermética as duas variantes passam 6/6. Dados:
`docs/cost-history.json`; para redesenhar, `python3 evals/cost_chart.py`.</sub>

## Licença

MIT. Veja a [LICENSE](../../LICENSE).

Feito por [reenji](https://github.com/reenji) com o [Claude Code](https://claude.com/claude-code).
