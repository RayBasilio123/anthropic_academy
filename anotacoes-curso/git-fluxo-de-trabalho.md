# Git e GitHub — fluxo de trabalho usado em empresas

Guia prático com os comandos básicos e o fluxo (workflow) que a maioria das empresas
usa: **feature branch + Pull Request (PR) + merge**.

---

## 1. Conceitos básicos

| Termo | O que é |
|---|---|
| **Repositório (repo)** | Pasta do projeto controlada pelo Git |
| **Commit** | Um "save" das alterações, com uma mensagem explicando o que mudou |
| **Branch** | Uma "linha do tempo" separada de commits. Serve para trabalhar em algo sem afetar o código principal |
| **`main` (ou `master`)** | A branch principal, com o código "oficial"/estável |
| **Origin / remote** | A cópia do repositório que fica no GitHub (na nuvem) |
| **Pull Request (PR)** | Pedido para juntar (merge) as mudanças de uma branch na `main`, com revisão antes |
| **Merge** | Ação de juntar as mudanças de uma branch em outra |

---

## 2. Fluxo padrão (feature branch + PR)

Esse é o fluxo que a maioria das empresas usa para evitar quebrar o código principal:

```
main ──●──────────────●───────────────●──────►  (sempre estável)
        \             ▲                ▲
         \            │ merge do PR    │ merge do próximo PR
          ●──●──●──●──┘                │
          feature/minha-mudanca        │
                                  ●──●──┘
                                  fix/outra-coisa
```

1. Parte-se sempre da `main` atualizada
2. Cria-se uma branch nova para cada tarefa/funcionalidade
3. Faz-se commits pequenos e com mensagens claras nessa branch
4. Sobe (push) a branch para o GitHub
5. Abre-se um PR pedindo para juntar essa branch na `main`
6. Alguém revisa (ou você mesmo revisa), aprova e faz o merge
7. Depois do merge, atualiza a `main` local e apaga a branch usada

---

## 3. Comandos do dia a dia

### Ver o estado atual

```bash
git status          # o que mudou, o que está pronto pra commit
git diff             # mostra as diferenças linha a linha
git log --oneline    # histórico de commits, resumido
```

### Começar uma nova tarefa

```bash
git checkout main          # ir para a branch principal
git pull origin main        # trazer as últimas mudanças do GitHub
git checkout -b minha-branch  # criar e já entrar numa branch nova
```

> Convenção de nomes de branch (Conventional Commits/GitFlow):
> - `feat/...` → nova funcionalidade
> - `fix/...` → correção de bug
> - `docs/...` → documentação
> - `chore/...` → manutenção/configuração

### Salvar as alterações (commit)

```bash
git add arquivo.py        # adiciona um arquivo específico
git add -A                 # adiciona TODAS as alterações (cuidado com arquivos sensíveis)
git commit -m "fix: corrige cálculo de total"
```

Mensagens de commit no padrão **Conventional Commits**:

| Prefixo | Quando usar |
|---|---|
| `feat:` | nova funcionalidade |
| `fix:` | correção de bug |
| `docs:` | documentação |
| `refactor:` | reorganizar código sem mudar comportamento |
| `chore:` | tarefas de manutenção/configuração |

### Subir a branch para o GitHub

```bash
git push -u origin minha-branch
```

`-u` (upstream) só é necessário na primeira vez — depois disso, basta `git push`.

### Abrir o Pull Request

Pelo site do GitHub (link aparece após o push), ou pelo terminal com o `gh` CLI:

```bash
gh pr create --title "fix: corrige cálculo de total" --body "Descrição do que mudou e como testar"
```

### Depois que o PR é aprovado e mergeado

```bash
git checkout main                          # voltar pra main
git pull origin main                        # trazer o merge feito no GitHub
git branch -d minha-branch                  # apagar a branch local (já cumpriu o papel)
git push origin --delete minha-branch       # apagar a branch remota (opcional)
```

---

## 4. Comandos úteis para emergências

```bash
git checkout -- arquivo.py     # descarta alterações não commitadas de um arquivo
git restore --staged arquivo.py # tira um arquivo da área de "staged" (antes do commit)
git stash                       # guarda as alterações de lado temporariamente
git stash pop                   # traz de volta o que foi guardado com stash
```

> ⚠️ Comandos como `git reset --hard` e `git push --force` apagam histórico/alterações
> de forma permanente. Evitar usar sem ter certeza absoluta do que está fazendo.

---

## 5. Resumo do fluxo completo (passo a passo)

```bash
# 1. Atualizar a main
git checkout main
git pull origin main

# 2. Criar branch para a tarefa
git checkout -b feat/nome-da-tarefa

# 3. Fazer as alterações no código...

# 4. Commitar
git add -A
git commit -m "feat: descreve o que foi feito"

# 5. Subir pro GitHub
git push -u origin feat/nome-da-tarefa

# 6. Abrir o PR
gh pr create --title "feat: descreve o que foi feito" --body "Resumo + plano de testes"

# 7. (revisão e aprovação no GitHub)

# 8. Depois do merge, limpar
git checkout main
git pull origin main
git branch -d feat/nome-da-tarefa
git push origin --delete feat/nome-da-tarefa
```
