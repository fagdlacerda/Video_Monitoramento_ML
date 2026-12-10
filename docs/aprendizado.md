# Video_Monitoramento_ML — Caderno de aprendizado

Conceitos de cada passo, em linguagem simples, com as decisões tomadas e as perguntas que podem aparecer numa entrevista. As respostas ficam escondidas: tente responder antes de abrir.

---

## Passo 1 — Definir o problema

### Aprendizado supervisionado

O modelo aprende a partir de **exemplos com resposta**: uma imagem e o rótulo dela ("truck"). Depois de ver muitos pares, ele passa a dar a resposta para imagens novas. Os rótulos são o gabarito, e é por isso que a qualidade deles importa tanto quanto o modelo: um rótulo errado ensina errado.

### Classificação × detecção

- **Classificação:** olha a imagem inteira e dá **uma** resposta ("tem caminhão: sim").
- **Detecção de objetos:** encontra **onde** está cada objeto, com uma caixa em volta e uma classe ("caminhão, nesta caixa, com 93% de confiança").

Detecção é mais rica (dá para recortar o caminhão e olhar só ele depois), mas exige rótulos mais caros (desenhar caixas). Por isso o plano usa um **detector pré-treinado**, que já sabe achar caminhões, e só rotula a imagem inteira.

### Falso positivo, falso negativo, precisão e recall

Pense na pergunta "tem caminhão?":

| | O modelo diz **sim** | O modelo diz **não** |
| --- | --- | --- |
| **Tem** caminhão | Verdadeiro positivo (VP) | **Falso negativo (FN)**: carga perdida |
| **Não tem** | **Falso positivo (FP)**: alarme falso | Verdadeiro negativo (VN) |

- **Recall** = VP / (VP + FN): dos caminhões que passaram, quantos o modelo pegou.
- **Precisão** = VP / (VP + FP): das vezes que o modelo disse "caminhão", quantas eram mesmo.

Existe uma troca entre as duas: baixar o limiar de confiança pega mais caminhões (recall sobe), mas também mais alarmes falsos (precisão cai). Aqui escolhemos privilegiar o recall, porque perder uma carga custa dinheiro e um alarme falso custa segundos.

### Por que a acurácia engana

Se 90% das imagens não têm caminhão, um "modelo" que sempre responde "não" acerta 90% e não serve para nada. Por isso toda métrica é comparada com esse **baseline bobo**, e reportamos o recall por classe.

### Vazamento de dados (*data leakage*)

Se fotos do mesmo caminhão, tiradas no mesmo minuto, caem uma no treino e outra no teste, o modelo "reconhece" a foto quase igual que já viu. O número fica ótimo no teste e péssimo no mundo real. A solução é separar **por grupo** (por dia, por passagem), não foto a foto.

### Mudança de domínio (*domain shift*)

Um modelo aprende as características dos dados de treino, inclusive as que não deveria: o ângulo, a luz, a resolução, a compressão. Se ele treina com fotos de celular e é usado nas imagens da câmera de segurança, o desempenho cai. Por isso registramos a origem de cada imagem e, no fim, medimos o resultado **só nas imagens da câmera**.

### Transfer learning (prévia do passo 5)

Treinar uma rede do zero exige milhares ou milhões de imagens. Com cerca de 40 caminhões por mês, isso é impossível. A saída é pegar uma rede **já treinada** em milhões de imagens genéricas, que já sabe enxergar bordas, rodas e formas, e treinar só a parte final para as nossas 4 classes.

### Decisões deste passo

| Decisão | Alternativa descartada | Por quê |
| --- | --- | --- |
| Começar por imagens | Começar por vídeo | Ataca o problema central sem depender do gravador nem de rastreamento |
| Tipos = os da tabela de preços | Marca e modelo do caminhão | É o tipo que define o preço; marca daria muitas classes e pouco valor |
| Privilegiar recall | Privilegiar precisão | Carga perdida custa dinheiro; alarme falso custa segundos |
| Separar treino e teste por data | Separação aleatória | Evita vazamento entre fotos quase iguais |
| Comparar com baseline bobo | Reportar só a acurácia | Mostra se o modelo aprendeu algo de verdade |

### Perguntas de checagem

<details>
<summary>1. Por que o projeto aceita mais alarmes falsos do que caminhões perdidos?</summary>

Porque o custo dos erros é diferente. Um caminhão perdido é uma carga não cobrada, e evitar isso é o motivo do projeto existir. Um alarme falso só faz o dono olhar uma imagem a mais. Como a decisão final é humana (no Sistema da Draga, toda carga nasce pendente e é confirmada pelo dono), o sistema funciona como um filtro: é melhor errar para o lado de mostrar demais.
</details>

<details>
<summary>2. Um colega diz: "meu modelo teve 95% de acurácia no teste". Que perguntas você faria antes de acreditar?</summary>

- Qual a acurácia do baseline bobo (chutar a classe mais comum)? Se for 93%, o modelo quase não ajuda.
- Qual o recall de cada classe? Pode estar errando justamente a classe rara.
- Como o teste foi separado? Se foi foto a foto, pode haver vazamento.
- Quantas imagens tem o teste? 95% de 20 é muito diferente de 95% de 2.000.
- As imagens de teste vêm da mesma origem que o uso real?
</details>

<details>
<summary>3. Por que não treinar uma rede neural do zero?</summary>

Porque há poucos dados: cerca de 40 caminhões por mês. Uma rede do zero precisa de muito mais exemplos para aprender até o básico (bordas, formas). Com transfer learning, essa parte já vem pronta e só a decisão final é treinada com os nossos exemplos.
</details>

<details>
<summary>4. Por que separar treino e teste por data, e não sortear as imagens?</summary>

Imagens do mesmo caminhão na mesma passagem são quase idênticas. Se uma vai para o treino e outra para o teste, o modelo acerta por memória, e o número do teste fica otimista. Separando por data, o teste só tem caminhões e condições (luz, clima) que o modelo nunca viu, como vai acontecer de verdade.
</details>

<details>
<summary>5. Por que a diferença entre os tipos estar nos eixos importa para o desenho da solução?</summary>

Porque abre uma alternativa: em vez de deixar a rede descobrir sozinha o que distingue os tipos, dá para detectar as rodas e contar os eixos, aplicando uma regra simples e explicável. A comparação entre as duas abordagens é uma decisão a medir no passo de modelagem. Também mostra um risco: se a câmera vê o caminhão de frente, os eixos não aparecem, e as duas abordagens sofrem.
</details>

---

## Passo 2 — Detector pré-treinado nas fotos da câmera (08/12/2026)

### O que é um detector de objetos

Uma função `detectar(imagem) -> lista de (caixa, classe, confiança)`. Por dentro, é uma rede neural com milhões de pesos, ajustados por backprop (o mesmo mecanismo do autograd do Mini-IA) por quem treinou o modelo. Nós só fazemos o **forward**, a **inferência**: nenhum treino aqui. Usamos o **Faster R-CNN** do torchvision (licença BSD), treinado no **COCO**, um conjunto público com cerca de 118 mil fotos e 80 classes (`car`, `truck`, `bus`, `person`, `bird`...).

O COCO tem só uma classe `truck`. Ele não sabe o que é toco, truck, bitruck ou carreta. Essa parte vai ser um modelo nosso (transfer learning).

### Arquitetura × pesos

- **Arquitetura:** o formato da rede, ou seja, quantas camadas e como se ligam. Sem pesos, é só um molde vazio.
- **Pesos:** os números aprendidos no treino. Arquitetura + pesos = um modelo que já sabe ver.

### Tensor, GPU e `no_grad`

- Uma imagem 1280x720 vira um **tensor** `[3, 720, 1280]`: 3 canais de cor, valores de 0 a 1.
- A conta da rede é multiplicação de matrizes gigante, e a **GPU** faz milhares dessas contas em paralelo. Os dados e os pesos precisam estar na memória da GPU (`.to("cuda")`).
- `@torch.no_grad()`: não guarda o grafo de operações para o backprop, porque só fazemos forward. Economiza memória.

### Limiar de confiança

O modelo devolve muitas caixas, inclusive palpites de 5%. O **limiar** decide o corte. Limiar baixo: acha mais caminhões e deixa passar mais lixo. Limiar alto: o contrário. Não existe limiar "certo" em geral; ele depende de qual erro dói mais.

### Matriz de confusão

Cruza "é caminhão?" (gabarito) com "o detector disse caminhão?":

| | Disse "caminhão" | Disse "não" |
| --- | --- | --- |
| **É caminhão** | achou (VP) | **perdeu (FN)**, o pior erro |
| **Não é** | alarme falso (FP) | descartou (VN) |

### Gabarito antes do modelo

Os rótulos foram feitos **antes** de ver o palpite do detector, por dois motivos:
1. Se o humano só julga o que o modelo mostrou, os caminhões que o modelo **não viu** nunca aparecem. Dá para medir a precisão, mas não o recall.
2. Com a caixa desenhada na tela, a tendência é concordar (**viés de ancoragem**).

### Viés de seleção

As 122 fotos foram escolhidas à mão, e 78% têm caminhão. Na gravação real é o contrário: a maior parte dos disparos é alarme falso. Os números daqui servem de primeiro teste, não valem para o dia a dia.

### Resultados medidos

122 fotos da câmera da estrada, de 26/09 a 04/10/2024, rotuladas à mão (95 com caminhão, 27 sem: 8 picapes, 8 carros, 7 motos, 3 pessoas/bichos, 1 vazia).

Comando: `uv run python scripts/detectar.py data/jpg cuda` e depois `uv run python scripts/avaliar.py data/jpg`.

| Regra (por imagem) | Caminhões achados | Não-caminhões descartados |
| --- | --- | --- |
| baseline: sempre "caminhão" | 95/95 (100%) | 0/27 (0%) |
| `truck` com confiança ≥ 0,3 | 85/95 (89%) | 24/27 (89%) |
| `truck` com confiança ≥ 0,5 | 81/95 (85%) | 26/27 (96%) |
| `truck` com confiança ≥ 0,7 | 70/95 (74%) | 27/27 (100%) |
| `truck` com confiança ≥ 0,9 | 59/95 (62%) | 27/27 (100%) |

- Os 3 alarmes falsos com limiar 0,3 são todos **picapes**.
- Dos 10 caminhões perdidos, 5 viraram `airplane`/`car` com caixas enormes: o caminhão estava perto e havia **muita poeira** na imagem. Nos outros 5 o detector não viu nada. Algumas dessas fotos foram escolhidas ruins de propósito, para testar.
- **Velocidade** (as mesmas 122 imagens): GPU RTX 3060 Ti em 16,8 s (0,138 s por imagem), CPU Ryzen 5 2600X em 728,4 s (5,971 s por imagem), ou seja, a GPU foi **43 vezes** mais rápida. As detecções foram idênticas.

### Mudança de domínio, na prática

O COCO tem fotos da internet, em ângulos comuns. A câmera é alta, pega o caminhão de perto, às vezes cortado e no meio da poeira. O modelo é bom no mundo em que treinou e piora num mundo diferente. Os "aviões" são exatamente isso.

### Agregar por passagem

Juntando as fotos separadas por menos de 20 s numa **passagem**, com a regra "a passagem tem caminhão se **pelo menos um** quadro tiver `truck` ≥ 0,3":

| | Por imagem | Por passagem |
| --- | --- | --- |
| Caminhões achados | 85/95 (89%) | **29/30 (97%)** |
| Não-caminhões descartados | 24/27 (89%) | 24/27 (89%) |

(Análise feita à mão nesta conversa; ainda não é um arquivo do projeto.)

- **Por que funciona:** se cada quadro fosse um sorteio independente com 11% de erro, perder 10 quadros seguidos teria chance 0,11¹⁰, quase zero.
- **Por que não é tão bom quanto a conta:** os quadros **não são independentes**. A poeira dura vários segundos e engana os quadros vizinhos juntos (na passagem das 09:58, 5 erros seguidos).
- **O custo:** "pelo menos um" também aumenta os alarmes falsos. Uma picape em 20 quadros tem 20 chances de ser chamada de `truck`. No vídeo, a regra pode precisar virar "pelo menos 2 quadros".

### Treinar igual ao uso

O modelo precisa ser treinado com o mesmo tipo de imagem que vai ver rodando. Se o treino usa só fotos perfeitas escolhidas a olho, e no uso o programa escolhe um quadro qualquer, o modelo enfrenta algo que nunca viu. A regra: **o programa escolhe o melhor quadro**, com o mesmo critério no treino e no uso. As fotos ruins não vão para o treino, mas ficam na **avaliação**, como casos de teste difíceis.

### Decisões deste passo

| Decisão | Alternativa descartada | Por quê |
| --- | --- | --- |
| Faster R-CNN do torchvision | YOLO da Ultralytics | Licença BSD; a AGPL obrigaria a abrir o Sistema da Draga |
| PyTorch com CUDA (GPU) | Só CPU | 43 vezes mais rápido, medido; e o treino do tipo vai precisar |
| Não treinar o detector agora | Fine-tuning com caixas desenhadas à mão | Por passagem ele já acha 97%; o classificador do tipo decide o resto |
| Limiar baixo (0,3) | Limiar alto | Perder caminhão dói mais que um alarme falso |
| Rotular antes de ver o modelo | Julgar o que o modelo mostrou | Só assim dá para medir os caminhões perdidos |

### Perguntas de checagem

<details>
<summary>1. Por que "sempre responder caminhão" tem recall de 100% e mesmo assim é inútil?</summary>

Porque nunca perde um caminhão, mas também nunca descarta nada: 0 de 27 não-caminhões descartados. Não filtra coisa nenhuma. Por isso o recall precisa vir junto de uma medida do que é descartado (ou da precisão), sempre comparado com esse baseline.
</details>

<details>
<summary>2. Se o limiar sobe de 0,3 para 0,7, o que acontece com os caminhões achados e com as picapes descartadas? Por quê?</summary>

Os caminhões achados caem de 85 para 70, e os não-caminhões descartados sobem de 24 para 27 (todas as picapes passam a ser descartadas). Com o limiar alto, o detector só aceita palpites muito confiantes: corta os palpites fracos de picape, mas também os caminhões difíceis (poeira, de perto), que tinham confiança baixa.
</details>

<details>
<summary>3. Por que o detector chamou alguns caminhões de "avião"?</summary>

Mudança de domínio. Ele foi treinado com fotos da internet, em ângulos comuns. Um caminhão enorme, cortado e no meio da poeira, visto de uma câmera alta, quase não aparece no COCO. O modelo achou "algo grande" e escolheu a classe mais parecida que conhecia.
</details>

<details>
<summary>4. Por que a passagem das 09:58 mostra que os quadros de um vídeo não são sorteios independentes, e por que isso importa?</summary>

Porque os 5 erros vieram seguidos, durante a poeira, que dura vários segundos e engana os quadros vizinhos juntos. A conta 0,11¹⁰ supõe independência e promete um erro quase zero; na prática, a chance de perder a passagem inteira é bem maior. A agregação ajuda, mas menos do que a conta promete.
</details>

<details>
<summary>5. Por que não treinar o classificador só com as fotos perfeitas escolhidas a olho?</summary>

Porque no uso real quem escolhe o quadro é o programa, e às vezes ele escolhe um quadro meio ruim. Se o modelo só viu fotos perfeitas, ele nunca aprendeu esses casos, e o teste promete um número que não se repete. Treino e uso precisam usar o mesmo critério de escolha.
</details>

## Passo 3 — Do vídeo à contagem: rastreamento

### A ideia

O detector olha um quadro por vez e não sabe que a caixa do quadro 10 e a do quadro 11 são o mesmo caminhão. O rastreamento liga as caixas de quadros seguidos em **trilhas**: uma trilha = um caminhão. Contar caminhões vira contar trilhas.

### Como funciona (`rastreamento.py`)

1. **NMS:** no mesmo quadro, uma caixa com 70% ou mais da área dentro de outra (a cabine dentro do caminhão inteiro) é descartada.
2. **Associação (algoritmo húngaro):** é um emparelhamento num grafo bipartido. De um lado ficam as trilhas e do outro as caixas novas; o custo de cada par é `1 − IoU`. `scipy.optimize.linear_sum_assignment` acha o emparelhamento de custo mínimo. Pares com IoU abaixo de 0,1 não valem.
3. **Nascer e morrer:** uma caixa sem par nasce como trilha nova. Uma trilha sem par fica até 3 s "sem ver", por causa do detector piscando, e depois morre.
4. **Vida mínima:** uma trilha com menos de 1 s não conta. É fantasma. (Começou em 3 s, passou para 2 s e depois para 1 s: veja a validação abaixo.)
5. **Melhor quadro:** o quadro com a maior caixa, que é o caminhão mais perto.

Isso é, na essência, o **SORT** (Simple Online and Realtime Tracking).

### Regra 1: previsão de movimento (filtro α-β)

Um caminhão rápido, ou que some 1 quadro, cai longe da última caixa vista, e o IoU dá 0. Por isso a trilha compara a caixa nova com a **posição prevista**: `última + velocidade × quadros passados`. A velocidade é uma média móvel exponencial:

`v ← α · medida + (1 − α) · v`, com α = 0,5.

É uma versão simplificada do filtro de Kalman, com um ganho fixo em vez de calculado. Lembra a atualização do Q-learning: `Q ← Q + α(alvo − Q)` é a mesma conta, escrita de outro jeito.

### Regra 3: caminhão não nasce dentro de outro

No vídeo das 17:06, o caminhão A, ao ser cortado pela borda da imagem, ganhou uma caixa nova com 58% da área dentro da caixa dele, e isso foi contado como um 3º caminhão.

- **A 1ª tentativa foi "matar" a caixa.** Não funciona: ela aparece de novo no quadro seguinte e nasce quando fica menos de 50% dentro.
- **A solução foi a trilha "filha".** A caixa que nasce com 50% ou mais dentro de uma trilha viva vira uma trilha **filha**. Ela é rastreada (as caixas seguintes se ligam a ela) mas nunca conta.
- **O risco:** um caminhão que aparece pela 1ª vez escondido atrás de outro também vira filha e não é contado, mesmo que depois apareça sozinho.

### O que foi tentado e descartado

**A Regra 2** dizia: "juntar trilhas coladas que andam no mesmo sentido". Os números mostraram que, no 17:06, as duas trilhas não estavam coladas (vão de 137 px) e só uma andava (−238 px contra +3 px). A hipótese estava errada, então a regra saiu do código.

**Lição:** medir antes de acreditar no diagnóstico.

### Resultados medidos

Comando: `uv run python scripts/pipeline.py`, na GPU, a 3 quadros/s, limiar 0,5.

| Vídeo | Caminhões de verdade | Antes das regras | Com as Regras 1 e 3 |
| --- | --- | --- | --- |
| 17:06 | 2 | 3 | 2 |
| 17:25 | 2 | 1 | 2 |

O tempo total foi de 67,6 s: extrair 18,6 s, detectar 48,3 s e rastrear 0,6 s.

**Atenção:** os parâmetros (50% e 2 s) foram ajustados olhando esses 2 vídeos. O "2 e 2" não prova que funciona. A prova são vídeos novos, que ninguém usou para ajustar nada.

### Validação em 60 vídeos novos

Foram 60 vídeos `.dav` de 12 dias (set/2024 a jan/2025), das câmeras 1, 3 e 4. O gabarito foi feito pelo usuário, olhando cada vídeo. O comando foi `uv run python scripts/pipeline.py <pasta do dia>`, na GPU.

**Dois caminhões rápidos perdidos.** No 20/09, dois caminhões que passaram rápido foram perdidos. O detector só os viu por 3 ou 4 quadros (~1,2 s), menos que a vida mínima de 2 s.
- **Subir os quadros por segundo não resolveu.** A vida mínima é medida em segundos, então ela sobe junto com os quadros.
- **A solução** foi a vida mínima de **1 s**, com **4 quadros/s**. Esses 2 vídeos foram usados para ajustar, então não servem de prova.

**Resultado com 4 quadros/s, vida mínima de 1 s e tolerância de 3 s:**

| | |
| --- | --- |
| Vídeos com a contagem certa | 52 de 60 (87%) |
| Caminhões contados / reais | 67 / 59 |
| Caminhões perdidos | **0** |
| Caminhões a mais | 8 |

**O gabarito é por câmera:** o mesmo caminhão visto pela CAM 1 e pela CAM 4 conta 1 em cada.

Os 8 erros têm só 2 causas:
- **6 casos, todos na CAM 4: o detector perde o caminhão por alguns segundos.** No lugar dele, vê bird, bench e boat. Quando o caminhão volta a ser detectado, a trilha já morreu, e ele "renasce" como outro. Um dos casos é de noite, com o ruído da câmera noturna.
- **2 casos: a porteira.** O motorista para, desce, abre a porteira e volta. O DVR grava 2 vídeos da mesma passagem.

**Tolerância de 3 s → 8 s.** Rodei de novo os 62 vídeos: os 60 novos e os 2 de referência. Comando: `pipeline.py` com todos os vídeos numa pasta, na GPU, em 1131,9 s.

| | Tolerância 3 s | Tolerância 8 s |
| --- | --- | --- |
| Vídeos certos | 52 de 60 (+2 de 2 referência) | **57 de 62** |
| Caminhões a mais | 8 | **5** |
| Caminhões perdidos | 0 | **0** |

**O que melhorou:** os 2 caminhões juntos de 16/01 às 12:05 continuaram dando 2. Três "renascimentos" sumiram: 09/11, 04/12 e o da noite, 27/01 às 19:54.

**O que continua errado (5):**
- **Duas pausas de ~14 s no detector:** 02/01 às 11:28 e 03/01 às 12:58.
- **Uma trilha que quebra sem pausa:** 27/01 às 17:45. Tolerância nenhuma resolve esse caso.
- **Os 2 casos da porteira.**

**Errar contando a mais é o lado bom de errar.** Um humano aprova cada caminhão: ele recusa uma duplicata, mas não tem como aprovar um caminhão que o programa nem viu.

**Decisão:** **não** aceitar train, boat e bus como caminhão, mesmo o detector às vezes chamando o caminhão assim. A região é rural (soja, milho, sorgo), e máquinas agrícolas poderiam virar "caminhão".

**Fica para depois:**
- o fine-tuning do detector, com os quadros da CAM 4;
- o mesmo caminhão em 2 câmeras;
- a câmera virada para o sol.

### Perguntas de checagem

<details>
<summary>1. Por que usar o algoritmo húngaro e não ligar cada trilha à caixa de maior IoU?</summary>

O guloso pode dar a mesma caixa a duas trilhas, ou fazer uma escolha boa agora que estraga o par de outra. O húngaro resolve o emparelhamento inteiro de uma vez, com a menor soma de custos, e cada caixa vai para no máximo uma trilha.
</details>

<details>
<summary>2. Para que serve a posição prevista?</summary>

Para quando o caminhão anda muito entre dois quadros, ou some por um quadro. A caixa nova não encosta na última caixa vista, mas encosta onde ele deveria estar. Sem a previsão, a trilha quebra em duas e conta um caminhão a mais.
</details>

<details>
<summary>3. O que o α controla no filtro α-β?</summary>

O quanto a velocidade confia na medida nova. Com α perto de 1, ela reage rápido mas treme junto com o ruído do detector. Com α perto de 0, ela fica estável mas demora a perceber uma mudança. Com α = 0, a velocidade fica em 0 e não existe previsão, e o teste do caminhão rápido falha.
</details>

<details>
<summary>4. Por que só ignorar a caixa que nasce dentro de outra não funcionou?</summary>

Porque o detector dá essa caixa de novo em todo quadro. Ignorada num quadro, ela nasce no seguinte, assim que fica menos de 50% dentro. A trilha filha guarda a memória: as caixas seguintes se ligam a ela, e ela nunca conta.
</details>

<details>
<summary>5. Qual caso a Regra 3 erra?</summary>

Um caminhão que aparece pela primeira vez escondido atrás de outro, com mais de 50% da caixa dentro da caixa do da frente. Ele vira filha e não é contado, mesmo que depois apareça sozinho. Isso diminui o recall.
</details>

<details>
<summary>6. Por que subir de 3 para 5 quadros/s não salvou o caminhão rápido?</summary>

Porque a vida mínima é medida em segundos. Com mais quadros por segundo, a trilha ganha mais quadros, mas a exigência em quadros sobe na mesma proporção. O caminhão continuava sendo reconhecido só por ~1,2 s, e o que resolveu foi baixar a vida mínima.
</details>

## Passo 4 — Aprender com a aprovação humana (ADR 0002)

### A ideia: *human-in-the-loop*

O modelo **sugere** e o humano **decide**. Cada decisão vira um rótulo novo. É parecido com o Q-learning: o agente age, recebe a recompensa e se ajusta. As diferenças:
- quem dá a recompensa é uma pessoa;
- o ajuste é feito em lote, uma vez por semana, e não a cada jogada.

### O dado mais valioso é o erro

Quando o humano diz "as trilhas #1 e #2 são o mesmo caminhão", fica provado que, nos quadros **entre** as duas trilhas, o caminhão estava lá e o detector não viu. Esses quadros são exatamente o que falta no treino. Uma foto de caminhão que o modelo já acerta ensina pouco.

### Caixa interpolada

Para não desenhar a caixa do zero em cada quadro do buraco, a caixa provisória é uma **interpolação linear** entre a última caixa da #1 (no tempo t₀) e a primeira da #2 (no tempo t₁). Para cada coordenada:

`x(t) = x₀ + (x₁ − x₀) · (t − t₀) / (t₁ − t₀)`

São os pontos de uma reta entre dois pontos. Ela é só um rascunho: a pessoa ajusta numa ferramenta de anotação, e corrigir é bem mais rápido que desenhar.

### Retreino semanal e champion/challenger

As correções se acumulam durante a semana. Num dia fixo, o dono revisa os cliques e só então dispara um único retreino. O modelo novo (**challenger**) só substitui o atual (**champion**) se acertar mais num **conjunto de teste fixo**, separado por data e nunca usado no treino. É um teste de regressão, como nos testes automáticos: se piorou, não entra.

### Viés de automação

Quando o sistema acerta quase sempre, quem aprova passa a clicar "ok" sem olhar, e aí os erros passam. As defesas são duas:
- mostrar o melhor quadro de cada caminhão, e não só o número;
- conferir uma amostra das aprovações de vez em quando.

### Perguntas de checagem

<details>
<summary>1. Por que os quadros do "buraco" de uma duplicata valem mais para o treino do que quadros em que o detector acertou?</summary>

Porque eles são exemplos em que o modelo errou: o caminhão estava lá e ele não viu. O treino corrige o modelo onde ele erra. Os acertos ensinam pouco.
</details>

<details>
<summary>2. Por que copiar os quadros no momento da correção?</summary>

Porque o pipeline apaga `data/quadros` a cada execução. Se não forem copiados para `data/correcoes/` na hora, os quadros do erro somem antes do retreino.
</details>

<details>
<summary>3. Por que retreinar uma vez por semana e não a cada correção?</summary>

Por três motivos:
- dá tempo de revisar os cliques errados antes que entrem no modelo;
- na nuvem, a GPU só fica ligada no dia do treino;
- cada versão do modelo pode ser comparada com a anterior num teste fixo.
</details>

<details>
<summary>4. O que é champion/challenger e o que acontece se o modelo novo for pior?</summary>

O champion é o modelo em uso, e o challenger é o recém-treinado. Os dois são avaliados no mesmo conjunto de teste fixo. Se o challenger não for melhor, ele é descartado e o champion continua. Um retreino ruim nunca chega a quem aprova.
</details>

<details>
<summary>5. Por que a caixa interpolada é só um rascunho?</summary>

Porque o caminhão não anda em linha reta com velocidade constante: ele freia, para na porteira e muda de tamanho na imagem. A interpolação dá um ponto de partida perto do certo, mas uma caixa frouxa ensinaria o modelo a errar. Por isso uma pessoa ajusta cada caixa antes do treino.
</details>
