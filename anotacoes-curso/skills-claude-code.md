# Skills no Claude Code

> Anotações resumidas a partir das aulas do curso (4 partes).

## Parte 1 — Criando uma skill do zero

### O que é uma skill
- Um **diretório** contendo um arquivo `SKILL.md`
- O `SKILL.md` tem duas partes:
  1. **Frontmatter** (entre `---`): metadados `name` e `description`
  2. **Corpo**: instruções que o Claude segue quando a skill é ativada

### Estrutura básica

```
~/.claude/skills/pr-description/
└── SKILL.md
```

```markdown
---
name: pr-description
description: Writes pull request descriptions. Use when creating a PR, writing a PR, or when the user asks to summarize changes for a pull request.
---

When writing a PR description:

1. Run `git diff main...HEAD` to see all changes on this branch
2. Write a description following this format:

## What
One sentence explaining what this PR does.

## Why
Brief context on why this change is needed

## Changes
- Bullet points of specific changes made
- Group related changes together
- Mention any files deleted or renamed
```

- O **nome** identifica a skill
- A **descrição** é o critério usado pelo Claude para decidir quando usá-la
- Tudo abaixo do segundo `---` são as instruções executadas quando a skill é ativada

### Como testar
1. Criar a skill e **reiniciar a sessão** do Claude Code (skills são carregadas na inicialização)
2. Conferir se ela aparece na lista de skills disponíveis
3. Testar pedindo algo como "escreva uma descrição de PR para minhas alterações"
4. Claude deve indicar que está usando a skill, seguir o passo a passo (ex.: rodar `git diff`) e responder no formato definido

### Como o pareamento (matching) funciona
- Na inicialização, o Claude Code escaneia **4 locais** em busca de skills, mas carrega só **nome + descrição** (não o conteúdo completo) — isso economiza contexto
- Quando o usuário envia uma mensagem, o Claude compara a intenção da mensagem com as **descrições** de todas as skills disponíveis (correspondência semântica, não só palavras-chave)
  - Ex.: "explicar o que esta função faz" pode casar com uma skill descrita como "explicar código com diagramas visuais"
- Ao encontrar uma correspondência, o Claude **pede confirmação** antes de carregar o conteúdo completo do `SKILL.md` — isso deixa claro qual contexto está sendo usado
- Após confirmar, o Claude lê o `SKILL.md` inteiro e segue as instruções

### Hierarquia de prioridade (conflito de nomes)

Quando duas skills têm o **mesmo nome**, vence a de maior prioridade, nesta ordem:

1. **Empresarial** (Enterprise) — configurações gerenciadas, prioridade máxima
2. **Pessoal** — `~/.claude/skills/` (seu diretório pessoal, funciona em todos os projetos)
3. **Projeto** — `.claude/skills/` dentro do repositório
4. **Plugins** — plugins instalados, prioridade mais baixa

> Permite que a empresa imponha padrões (ex.: skill corporativa de "code review")
> mesmo que o usuário tenha uma skill pessoal com o mesmo nome.

**Boa prática:** usar nomes descritivos e específicos para evitar conflitos —
ex.: `revisao-frontend` / `revisao-backend` em vez de só `revisao`.

### Atualizar e remover skills
- **Atualizar:** editar o `SKILL.md` correspondente
- **Remover:** apagar o diretório da skill
- Em ambos os casos, **reiniciar o Claude Code** para as mudanças terem efeito

### Perguntas para reflexão
- Que tarefa do dia a dia poderia virar uma skill? Como seria a `description`?
- Como a hierarquia de prioridades afeta a estratégia de skills de uma equipe
  (pessoais vs. específicas de projeto)?

---

## Parte 2 — Skills vs. CLAUDE.md vs. Subagentes vs. Hooks vs. MCP

Cada recurso de personalização do Claude Code resolve um problema diferente.
Forçar tudo em "skills" gera complexidade desnecessária — o segredo é combinar.

### CLAUDE.md vs. Skills

| | CLAUDE.md | Skills |
|---|---|---|
| Quando carrega | **Sempre**, em toda conversa | **Sob demanda**, quando a descrição casa com o pedido |
| Para quê | Padrões do projeto que valem sempre | Conhecimento específico de uma tarefa |

- **Use CLAUDE.md para:**
  - Padrões aplicáveis ao projeto inteiro, sempre válidos
  - Restrições fixas (ex.: "nunca alterar o schema do banco")
  - Preferências de framework/estilo de código
- **Use Skills para:**
  - Conhecimento específico de tarefa
  - Conhecimento só relevante às vezes
  - Procedimentos detalhados que poluiriam todas as conversas se ficassem sempre carregados

> Ex.: checklist de revisão de PR não precisa estar no contexto enquanto você
> escreve código — só quando você pedir uma revisão (vira skill).

### Skills vs. Subagentes

| | Skills | Subagentes |
|---|---|---|
| Contexto | Adicionam conhecimento à **conversa atual** | Rodam em **contexto isolado/separado** |
| Resultado | Instruções entram no fluxo principal | Recebem uma tarefa, trabalham sozinhos e **retornam o resultado** |

- **Use Subagentes quando:**
  - Quiser delegar uma tarefa para um contexto de execução separado
  - Precisar de ferramentas diferentes das usadas na conversa principal
  - Quiser isolar o trabalho delegado do contexto principal
- **Use Skills quando:**
  - Quiser melhorar o conhecimento do Claude para a tarefa atual
  - A expertise se aplica à conversa inteira

### Skills vs. Hooks

| | Hooks | Skills |
|---|---|---|
| Gatilho | **Eventos** (salvar arquivo, chamar uma ferramenta, etc.) | **Pedidos** (o que o usuário solicita) |

- **Use Hooks para:**
  - Operações que devem rodar a cada salvamento de arquivo
  - Validação antes de chamadas de ferramentas específicas
  - Efeitos colaterais automatizados das ações do Claude
- **Use Skills para:**
  - Conhecimento que muda como o Claude trata os pedidos
  - Diretrizes que afetam o raciocínio do Claude

### MCP (Model Context Protocol)

- Categoria totalmente diferente: fornece **ferramentas e integrações externas**
  (ex.: acesso a APIs, bancos de dados, serviços de terceiros)

### Visão geral — uma configuração típica combina tudo

- **CLAUDE.md** — padrões do projeto sempre ativos
- **Skills** — conhecimento especializado, carregado sob demanda
- **Hooks** — automações disparadas por eventos
- **Subagentes** — contextos isolados para trabalho delegado
- **MCP** — ferramentas/integrações externas

> Regra geral: skill = conhecimento que o Claude deve aplicar automaticamente
> quando o tópico for relevante. Combine com os outros recursos conforme a necessidade.

### Perguntas para reflexão
- Olhando o `CLAUDE.md` atual: tem algo que funcionaria melhor como skill
  (carregado só quando relevante)?
- Que combinação de skills/hooks/subagents/MCP resolveria os principais
  problemas do fluxo de trabalho da equipe?

---

## Parte 3 — Compartilhando skills (equipe/empresa) e subagentes com skills

Skills ficam muito mais valiosas quando compartilhadas: uma skill de revisão de
PR usada só por você é útil, mas usada pela equipe inteira **padroniza** a
revisão de código.

### 1. Skills no repositório (`.claude/skills`)

- Forma mais simples de compartilhar
- Quem clona o repositório recebe as skills automaticamente — **sem instalação extra**
- Atualizações chegam a todos no próximo `git pull`
- Bom para:
  - Padrões de codificação da equipe
  - Fluxos de trabalho específicos do projeto
  - Skills que referenciam a estrutura do próprio código
- O diretório `.claude/` (agentes, hooks, skills, configs) é versionado e
  compartilhado pelo fluxo normal do Git

### 2. Skills via Plugins

- Plugins estendem o Claude Code com funcionalidades reutilizáveis entre projetos
- No projeto do plugin, criar um diretório `skills/` com a mesma estrutura do
  `.claude/skills` (uma pasta por skill, cada uma com `SKILL.md`)
- Distribuído via **marketplace** — outras pessoas descobrem e instalam por conta própria
- Ideal quando a skill **não é específica de um projeto** e pode ser útil para
  a comunidade além da equipe imediata

### 3. Implantação corporativa (configurações gerenciadas)

- Administradores implantam skills para **toda a organização**
- **Maior prioridade** — sobrescreve skills pessoais, de projeto e de plugins
  com o mesmo nome (ver hierarquia da Parte 1)
- Suporta `strictKnownMarketplaces` para controlar de onde plugins podem ser instalados:

```json
"strictKnownMarketplaces": [
  {
    "source": "github",
    "repo": "acme-corp/approved-plugins"
  },
  {
    "source": "npm",
    "package": "@acme-corp/compliance-plugins"
  }
]
```

- Indicado para padrões obrigatórios, requisitos de segurança, conformidade —
  coisas que **devem** ser iguais em toda a empresa

### 4. Skills + Subagentes — pegadinha importante

> **Subagentes NÃO herdam skills automaticamente.** Cada subagente começa com
> contexto limpo/novo.

Pontos-chave:

- **Agentes embutidos** (Explorer, Plan, Verify) **não** têm acesso a skills
- **Subagentes personalizados** (definidos em `.claude/agents`) podem usar
  skills, mas **só se listadas explicitamente** no campo `skills`
- Para subagentes, as skills são carregadas **no início** (não sob demanda
  como na conversa principal)

#### Como configurar

1. Garantir que as skills existam em `.claude/skills`
2. Criar/editar o subagente em `.claude/agents` (pode usar `/agents` para criar interativamente)
3. Adicionar o campo `skills` no frontmatter do agente:

```yaml
---
name: frontend-security-accessibility-reviewer
description: "Use this agent when you need to review frontend code for accessibility..."
tools: Bash, Glob, Grep, Read, WebFetch, WebSearch, Skill...
model: sonnet
color: blue
skills: accessibility-audit, performance-check
---
```

Ao delegar uma tarefa para esse subagente, ambas as skills já vêm carregadas e
são aplicadas automaticamente em todas as revisões.

#### Quando esse padrão funciona bem
- Delegar tarefas isoladas a "especialistas" com conhecimento específico
- Subagentes diferentes precisando de skills diferentes (ex.: revisor
  front-end vs. back-end)
- Impor padrões no trabalho delegado **sem depender de instruções repetidas**

### Perguntas para reflexão
- Qual método de compartilhamento (repo, plugin, corporativo) faz mais sentido
  para as skills que pretendo criar?
- Existem fluxos onde subagentes personalizados com skills específicas
  melhorariam a consistência do trabalho delegado?

---

## Parte 4 — Solucionando problemas com skills

Quando uma skill não funciona como esperado, o problema geralmente cai em uma
destas categorias: **não é ativada**, **não carrega**, **conflita/erra** ou
**falha em tempo de execução**.

### 0. Comece pelo validador de skills

- Antes de qualquer outra investigação, rode o validador de skills (via `uv`)
- Ele detecta problemas estruturais antes de você perder tempo depurando outra coisa

### 1. A skill não é ativada

- Causa quase sempre é a **`description`**
- O Claude usa **correspondência semântica** — se o pedido não tem sobreposição
  de significado com a descrição, não dá match
- O que fazer:
  - Comparar a descrição com a forma como você realmente pede as coisas
  - Adicionar **frases-gatilho** que o usuário diria de verdade
  - Testar variações (ex.: "ajuda a analisar a performance disso", "por que
    isso está lento?", "deixa isso mais rápido")
  - Se alguma variação não ativar a skill, adicionar essas palavras-chave à `description`

### 2. A skill não carrega

Se ela nem aparece quando você pergunta "quais skills estão disponíveis":

- O `SKILL.md` precisa estar **dentro de um diretório nomeado** (não na raiz da pasta `skills`)
- O nome do arquivo deve ser **exatamente** `SKILL.md` (maiúsculo "SKILL", minúsculo "md")
- Rodar `claude --debug` e procurar mensagens com o nome da skill — geralmente
  já indica a causa

### 3. A skill errada é usada / Claude se confunde

- Causa: descrições **muito parecidas** entre skills
- Solução: tornar as `description`s **mais específicas e distintas** —
  isso ajuda tanto na ativação correta quanto evita conflito com skills de
  nomes parecidos

### 4. Conflito de prioridade

- Se uma skill pessoal está sendo ignorada, provavelmente existe uma skill de
  **maior prioridade** (empresarial, por exemplo) com o **mesmo nome**
  (ver hierarquia da Parte 1: Empresarial → Pessoal → Projeto → Plugins)
- Opções:
  - Renomear a skill pessoal para algo mais distinto (caminho mais simples)
  - Conversar com o administrador sobre a skill empresarial

### 5. Skills de plugin não aparecem

- Limpar o cache, **reiniciar o Claude Code** e reinstalar o plugin
- Se ainda assim não aparecer, a estrutura do plugin provavelmente está
  incorreta → usar o validador de skills

### 6. Erros de tempo de execução (a skill carrega, mas falha ao rodar)

Causas comuns:

- **Dependências ausentes**: se a skill usa pacotes externos, eles precisam
  estar instalados — documentar isso na `description` para o Claude saber o
  que é necessário
- **Permissões**: scripts referenciados pela skill precisam de permissão de
  execução (`chmod +x`)
- **Separadores de caminho**: manter consistência entre plataformas — preferir
  **barras normais (`/`)** mesmo no Windows (evita quebra em ambientes
  cross-platform)

### Checklist rápido

| Sintoma | O que verificar |
|---|---|
| Não ativa | Melhorar `description`, adicionar frases-gatilho reais |
| Não carrega | Caminho, nome exato `SKILL.md`, sintaxe do YAML (frontmatter) |
| Skill errada é usada | Tornar descrições mais distintas entre si |
| Sendo sobrescrita | Checar hierarquia de prioridade, renomear se preciso |
| Skill de plugin sumiu | Limpar cache + reinstalar plugin |
| Falha ao rodar | Dependências, permissões (`chmod +x`), separadores de caminho |

### Perguntas para reflexão
- Já passei por algum desses cenários? Qual solução teria economizado mais tempo?
- Como montar um processo de validação de skills antes de compartilhar com a equipe?

---

## Resumo geral do módulo "Skills"

1. **Estrutura**: diretório com `SKILL.md` (frontmatter `name`/`description` + instruções)
2. **Quando usar skills** vs. CLAUDE.md (sempre ativo) / subagentes (contexto
   isolado) / hooks (orientado a eventos) / MCP (ferramentas externas)
3. **Compartilhamento**: repositório (`.claude/skills`, automático via Git),
   plugins (marketplace), configurações corporativas (prioridade máxima)
4. **Subagentes não herdam skills automaticamente** — precisam do campo `skills`
   explícito no frontmatter do agente
5. **Troubleshooting**: validador → description (ativação) → estrutura
   (carregamento) → especificidade (conflitos) → hierarquia (prioridade) →
   dependências/permissões/paths (runtime)
