---
name: pr-padrao
description: Padroniza a criação de Pull Requests neste repositório, gerando título no formato Conventional Commits e descrição com seções "Resumo" e "Plano de testes". Use quando o usuário pedir para criar/abrir um PR, ou disser "/pr-padrao".
---

# PR Padrão

Cria um Pull Request seguindo o padrão deste projeto: título em Conventional Commits e descrição estruturada em português.

## Instruções

### 1. Levantar o estado atual

Rode em paralelo:
- `git status` (sem `-uall`)
- `git diff` (mudanças staged e unstaged)
- Verificar se a branch atual rastreia uma remota e está atualizada
- `git log` e `git diff <branch-base>...HEAD` para ver **todos os commits** desde que a branch divergiu da `main` (não apenas o último commit)

Se houver mudanças não commitadas relevantes, avise o usuário e pergunte se deseja commitá-las antes de prosseguir (não commite automaticamente sem confirmação).

### 2. Definir o tipo do Conventional Commit

Analise a natureza das mudanças e escolha o tipo mais adequado:

| Tipo | Quando usar |
|------|-------------|
| `feat` | Nova funcionalidade ou comportamento visível para o usuário |
| `fix` | Correção de bug |
| `refactor` | Mudança de estrutura/código sem alterar comportamento externo |
| `perf` | Melhoria de performance |
| `docs` | Mudanças apenas em documentação |
| `test` | Adição ou ajuste de testes |
| `build` | Mudanças em build, dependências, empacotamento |
| `ci` | Mudanças em pipelines/configuração de CI |
| `style` | Formatação, espaços, ponto e vírgula — sem mudança de lógica |
| `chore` | Tarefas de manutenção que não se encaixam nos demais |
| `revert` | Reversão de um commit anterior |

Se as mudanças tocarem uma área específica e bem definida do código (ex: módulo, serviço, componente), adicione um escopo entre parênteses, ex: `feat(auth): ...`. Se as mudanças forem amplas/transversais, omita o escopo.

Se houver múltiplos tipos de mudança misturados (ex: feature + refactor), escolha o tipo que representa a mudança **principal/mais impactante** do PR — não tente combinar tipos no título.

### 3. Montar o título

Formato: `<tipo>(<escopo opcional>): <descrição curta>`

- Em português, no infinitivo ou imperativo (ex: "adicionar", "corrigir", "remover")
- Foco no "porquê"/efeito da mudança, não em detalhes de implementação
- Máximo de ~70 caracteres
- Sem ponto final

### 4. Montar a descrição

Use exatamente esta estrutura:

```markdown
## Resumo
- Bullet 1 explicando o que mudou e por quê
- Bullet 2 (se necessário)
- Bullet 3 (se necessário, máximo de 3)

## Plano de testes
- [ ] Passo 1 para validar a mudança
- [ ] Passo 2
- [ ] ...
```

- "Resumo": 1 a 3 bullets, priorizando a motivação/contexto da mudança, não uma lista mecânica de arquivos alterados.
- "Plano de testes": checklist concreto e executável (comandos, fluxos a testar manualmente, casos de borda relevantes).

### 5. Confirmar com o usuário antes de agir

Antes de criar branch, fazer push ou abrir o PR, **mostre ao usuário o título e a descrição gerados e peça confirmação**. Push e criação de PR são ações visíveis a outras pessoas — sempre confirme antes.

### 6. Criar branch e push (se necessário)

Se necessário, crie uma nova branch e faça push com `-u`. Não force push.

### 7. Criar o PR

Use `gh pr create` com HEREDOC para o body:

```bash
gh pr create --title "<titulo>" --body "$(cat <<'EOF'
## Resumo
- ...

## Plano de testes
- [ ] ...

🤖 Generated with [Claude Code](https://claude.com/claude-code)
EOF
)"
```

### 8. Retornar a URL do PR

Ao final, informe ao usuário a URL do PR criado.
