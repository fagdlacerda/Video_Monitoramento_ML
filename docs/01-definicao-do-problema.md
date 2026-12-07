# Video_Monitoramento_ML — Definição do problema

> Passo 1 · Rascunho de 07/12/2026
> Base: a [pesquisa com os donos](https://github.com/fagdlacerda/Sistema_Financeiro_Automatizado/blob/main/docs/02-discovery.md) e as [histórias de cargas e preços](https://github.com/fagdlacerda/Sistema_Financeiro_Automatizado/blob/main/docs/03-prd.md#e3-cargas-e-preços) do Sistema da Draga, e a [ADR 0001](adr/0001-repositorio-proprio-e-imagens.md).

## Da pergunta do negócio à pergunta de ML

| | Pergunta |
| --- | --- |
| **Negócio** | Quais caminhões saíram carregados hoje, e de que tipo, para que nenhuma carga deixe de ser cobrada? |
| **ML (este passo)** | Dada **uma imagem** da câmera de saída: tem caminhão? Se tem, de que tipo? |

A pergunta de ML é menor de propósito. Ela deixa de fora o tempo (vídeo), a ligação entre entrada e saída e o material da carga. Cada uma dessas partes entra depois, quando a anterior estiver medida.

## Entradas e saídas

**Entrada:** uma imagem colorida de uma das câmeras da estrada de saída, de dia (os donos relatam que saídas noturnas são raras).

**Saídas**, em três perguntas, na ordem em que serão atacadas:

| # | Pergunta | Respostas possíveis | Tipo de problema |
| --- | --- | --- | --- |
| 1 | Tem caminhão na imagem? | sim / não | Classificação binária (ou detecção de objetos) |
| 2 | Qual o tipo do caminhão? | toco, truck, bitruck, carreta | Classificação em 4 classes |
| 3 | Está enlonado? *(depois)* | sim / não | Classificação binária |

Os tipos são os mesmos da tabela de preços da draga. É o tipo que define o valor da carga.

### O que distingue os tipos

| Tipo | Como reconhecer (a confirmar com os donos) |
| --- | --- |
| Toco | Um eixo na frente e **um** eixo atrás |
| Truck | Um eixo na frente e **dois** eixos atrás |
| Bitruck | **Dois** eixos na frente e dois atrás |
| Carreta | Cavalo mecânico puxando um semirreboque separado |

A diferença entre os tipos está quase toda **nos eixos**. Isso abre duas formas de resolver a pergunta 2, que serão comparadas no passo de modelagem:

- **Classificar a imagem do caminhão direto** no tipo (a rede aprende sozinha o que olhar).
- **Contar os eixos** com um detector de rodas e aplicar a tabela acima (regra explícita, fácil de explicar, mas depende de as rodas aparecerem bem).

## Como saber se está bom

### O custo de cada erro

| Erro | O que acontece | Gravidade |
| --- | --- | --- |
| Caminhão real **não detectado** (falso negativo) | A carga some, e a empresa não recebe | **Alta:** é exatamente a dor do projeto |
| Imagem sem caminhão marcada como caminhão (falso positivo) | O dono olha uma imagem a mais e descarta | Baixa: segundos |
| Tipo errado | Preço errado sugerido | Média: no Sistema da Draga, toda carga nasce pendente e o dono confirma antes de cobrar |

Por isso, na pergunta 1, **recall** (não deixar passar caminhão) vale mais que **precisão** (não dar alarme falso). O sistema é um filtro para o dono, não um juiz: a decisão final continua humana.

### Métricas

| Pergunta | Métrica principal | Também reportar |
| --- | --- | --- |
| 1. Tem caminhão? | Recall da classe "caminhão" | Precisão, matriz de confusão |
| 2. Tipo | Acurácia e recall por tipo | Matriz de confusão (quais tipos se confundem) |

Toda métrica é comparada com um **baseline bobo**: chutar sempre a resposta mais comum. Um modelo que não ganha disso não aprendeu nada.

### Metas iniciais (provisórias)

As metas abaixo são hipóteses para guiar o trabalho. Elas serão revistas depois do primeiro baseline, com dados reais.

| Pergunta | Meta |
| --- | --- |
| 1. Tem caminhão? | Recall ≥ 98%, com precisão ≥ 80% |
| 2. Tipo | Acurácia ≥ 90% e nenhum tipo com recall abaixo de 80% |

Como o conjunto de teste será pequeno, os resultados vão mostrar **as contagens** junto com a porcentagem ("49 de 50"), não só "98%".

## Dados

### Escala

São cerca de **40 caminhões por mês** (estimativa dos donos, a confirmar no histórico). Isso tem três consequências:

1. **Poucos exemplos.** Não dá para treinar uma rede do zero. O caminho é usar modelos pré-treinados (transfer learning).
2. **Classes desbalanceadas.** Provavelmente algum tipo aparece muito mais que os outros. A acurácia sozinha engana; o recall por tipo mostra o problema.
3. **Imagens do mesmo caminhão se parecem demais.** Várias imagens de uma mesma passagem contam quase como um exemplo só.

### Formato dos rótulos

Um arquivo `rotulos.csv`, uma linha por imagem:

| Coluna | Exemplo | Observação |
| --- | --- | --- |
| `arquivo` | `2026-11-03_cam1_0815.jpg` | Caminho relativo à pasta de imagens |
| `data` | `2026-11-03` | Usada para separar treino e teste |
| `camera` | `cam1` | Há duas câmeras na saída |
| `passagem` | `2026-11-03_01` | Agrupa imagens do mesmo caminhão na mesma passagem |
| `tem_caminhao` | `sim` | `sim` ou `nao` |
| `tipo` | `truck` | Vazio quando `tem_caminhao = nao` |
| `enlonado` | `sim` | Opcional por enquanto |
| `origem` | `camera` | `camera` ou `celular` |
| `obs` | `sombra forte` | Livre |

### Regras

- **As imagens nunca vão para o Git.** Elas mostram placas e pessoas (LGPD). Só o código e a documentação são versionados.
- **Treino, validação e teste são separados por data**, nunca imagem a imagem. Imagens do mesmo dia (e da mesma passagem) ficam sempre no mesmo grupo. Sem isso, o teste mede memória, não aprendizado.
- **O conjunto de teste não é olhado durante o desenvolvimento.** Ele é usado uma vez, no fim, para o número que vai para o README.
- **Toda imagem registra a origem** (câmera ou celular), para medir se o modelo funciona nas imagens que vai ver de verdade.

## Fora de escopo neste passo

- Vídeo, rastreamento e ligação entre entrada e saída.
- Material da carga (areia ou cascalho): não há câmera na draga, então a imagem não mostra isso.
- Leitura de placa.
- Integração com o backend (criar cargas pendentes pela API).

## Perguntas em aberto

- [ ] De onde vêm as imagens: snapshots da câmera ou fotos de celular?
- [ ] A tabela de eixos por tipo bate com o que os donos usam na prática?
- [ ] Qual é a proporção de cada tipo no histórico do Excel?
- [ ] As duas câmeras veem o caminhão de lado (eixos visíveis) ou de frente?
