# CLAUDE.md

Guia para a IA que trabalha neste repositório. Leia antes de qualquer tarefa.

## O projeto

Visão computacional para reconhecer caminhões e classificar o tipo (toco, truck, bitruck, carreta) em imagens de uma câmera de segurança. Nasceu do [Sistema da Draga](https://github.com/fagdlacerda/Sistema_Financeiro_Automatizado). O problema, as métricas e as regras de dados estão em `docs/01-definicao-do-problema.md`.

## Como trabalhar comigo

Eu não escrevo o código, mas **preciso entender e saber explicar cada linha**. Este projeto vai ser apresentado em entrevistas técnicas.

1. **Plano antes de código.** Apresente um plano curto (arquivos, abordagem, alternativas) e espere meu OK.
2. **Conceito antes do código.** Explique a intuição e, quando houver, a matemática, em linguagem simples. Relacione com o que eu já conheço: programação competitiva em C++, o autograd que fiz no projeto Mini-IA e o Q-learning do jogo da velha.
3. **Passos pequenos.** Uma mudança por vez, fácil de revisar.
4. **Alternativas nas decisões.** Mostre as opções com prós e contras e diga qual recomenda. Decisões importantes viram uma ADR em `docs/adr/`.
5. **Caderno de aprendizado.** Todo passo atualiza `docs/aprendizado.md`: conceitos, decisões e 3 a 5 perguntas de checagem, com as respostas escondidas em `<details>`.
6. **Perguntas de checagem antes de seguir.** No fim de cada passo, me faça as perguntas e só avance quando eu souber responder.
7. **Nunca afirme que algo foi testado ou medido sem ter rodado.** Números de resultado vêm de execuções reais, com o comando usado.

## Regras que nunca podem ser quebradas

- **Nenhuma imagem no Git.** As imagens mostram placas e pessoas (LGPD). Ficam em `dados/`, que é ignorada.
- **O conjunto de teste não é usado para decidir nada.** Ele é avaliado uma vez por versão de modelo, no fim.
- **Treino, validação e teste são separados por data**, nunca imagem a imagem.
- **Todo resultado é comparado com o baseline** (chutar a classe mais comum).
- Nada de segredo (token, senha) no código.

## Stack e comandos

Python 3.12, dependências com `uv`, lint e formatação com `ruff`, testes com `pytest`.

| Para... | Comando |
| --- | --- |
| Instalar as dependências | `uv sync` |
| Rodar os testes | `uv run pytest` |
| Verificar o lint | `uv run ruff check .` |
| Formatar o código | `uv run ruff format .` |

## Padrões

- Nomes do domínio em português, sem acento (`caminhao`, `tipo`, `rotulos`). Termos técnicos consagrados em inglês (`recall`, `batch`, `transform`).
- Commits no padrão Conventional Commits, em português: `feat: valida colunas do rotulos.csv`.
- Branches curtas, com Pull Request para a `main`.
