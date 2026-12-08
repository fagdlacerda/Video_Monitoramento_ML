# Video_Monitoramento_ML

Visão computacional para reconhecer caminhões e classificar o tipo deles (toco, truck, bitruck, carreta) a partir das imagens de uma câmera de segurança.

> **Status:** definição do problema. Ainda não há código de modelo nem resultados. Acompanhe pelo [roadmap](#roadmap).

## De onde vem

O projeto nasceu numa draga de extração de areia. Os donos são pagos por carga vendida, com um preço diferente para cada tipo de caminhão. Para conferir, eles passam horas revendo as gravações de duas câmeras na estrada de saída, e a maior parte do tempo vai para animais, motos e pessoas. Cada caminhão que passa sem ser visto é uma carga que não é cobrada.

O Video_Monitoramento_ML é a parte de IA dessa história: ele filtra as imagens e sugere o tipo de cada caminhão, para que os donos só confirmem. O sistema de gestão da draga, que vai receber essas sugestões, está em [Sistema da Draga](https://github.com/fagdlacerda/Sistema_Financeiro_Automatizado).

## O problema, em uma imagem

Dada uma imagem da câmera de saída:

1. **Tem caminhão?** Sim ou não.
2. **Qual o tipo?** Toco, truck, bitruck ou carreta. É o tipo que define o preço da carga.
3. **Está enlonado?** *(depois)* Lona quase sempre significa caminhão carregado.

Três princípios guiam o projeto:

- **Perder um caminhão é pior que um alarme falso.** O modelo é um filtro para uma pessoa, não um juiz. Na pergunta 1, o recall vem antes da precisão.
- **Poucos dados.** São cerca de 40 caminhões por mês, então o caminho é usar modelos pré-treinados (transfer learning), não treinar do zero.
- **Medir antes de afirmar.** Todo resultado é comparado com um baseline bobo (chutar a classe mais comum) e medido num teste separado por data.

Os detalhes estão na [definição do problema](docs/01-definicao-do-problema.md).

## Roadmap

- [x] Definição do problema, métricas e regras de dados
- [ ] **Passo 0:** ADR do ciclo de aprendizado com aprovação humana
- [ ] **Passo 1:** extrair quadros dos vídeos do gravador (`.dav`), com testes e CI
- [ ] **Passo 2:** achar veículos com um detector pré-treinado, sem treino
- [ ] **Passo 3:** agrupar os quadros em passagens
- [ ] **Passo 4:** rotular pelo teclado e validar o `rotulos.csv`
- [ ] **Passo 5:** separar treino, validação e teste por data, e medir o vazamento
- [ ] **Passo 6:** baseline e transfer learning para o tipo, comparado com a contagem de eixos
- [ ] **Passo 7:** avaliação final: matriz de confusão, precisão e recall por tipo

Os prompts de cada passo estão no [roteiro](docs/roteiro.md).

## Documentação

| Documento | Conteúdo |
| --- | --- |
| [Definição do problema](docs/01-definicao-do-problema.md) | Perguntas, métricas, custo de cada erro, formato e regras dos dados |
| [Roteiro](docs/roteiro.md) | Os passos de código, cada um com o prompt usado |
| [Caderno de aprendizado](docs/aprendizado.md) | Os conceitos de cada passo e as decisões tomadas, em linguagem simples |
| [Decisões (ADRs)](docs/adr/) | Por que cada decisão importante foi tomada, e as alternativas |

## Privacidade

As imagens mostram placas e pessoas. Por isso **nenhuma imagem é versionada**: a pasta `dados/` é ignorada pelo Git, e só o código e a documentação são públicos.

## Como é desenvolvido

O código é escrito com apoio do [Claude Code](https://claude.com/claude-code), com uma regra: nada entra sem que o autor entenda e saiba explicar. Cada passo começa pelo conceito, termina com perguntas de checagem e fica registrado no [caderno de aprendizado](docs/aprendizado.md). As regras de trabalho estão em [`CLAUDE.md`](CLAUDE.md).

## Licença

[MIT](LICENSE)
