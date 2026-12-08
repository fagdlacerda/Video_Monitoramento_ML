# Roteiro de código, passo a passo

Cada passo abaixo tem um **prompt pronto** para colar no Claude Code (no VS Code ou no terminal). Faça **um passo por conversa**, na ordem, e só avance depois de responder as perguntas de checagem do passo.

## Antes de começar

1. Abra o VS Code **dentro do WSL**: no terminal do Ubuntu, `cd ~/Video_Monitoramento_ML && code .`. Isso garante que o Claude enxerga o repositório e o `uv`.
2. O Claude lê o `CLAUDE.md` sozinho. Ele já sabe as regras, o que já foi descoberto sobre o gravador e o formato dos vídeos.
3. Cada passo começa numa branch nova a partir da `main` atualizada, e termina com um Pull Request que **você** revisa e faz o merge.

## O que já está pronto

- O problema, as métricas e as regras de dados: `docs/01-definicao-do-problema.md`.
- O caderno de aprendizado do passo 1: `docs/aprendizado.md`.
- A ADR 0001: repositório próprio, começando por imagens.
- O esqueleto do projeto: `pyproject.toml` (uv, ruff, pytest), `src/video_monitoramento_ml/`, `.gitignore` que bloqueia imagens, vídeos e modelos.
- **Testado à mão, fora do repositório:** o PyAV abre o `.dav` da CAM 4 e extrai quadros com o horário real. Um vídeo de teste está em `C:\ProgramData\Intelbras\SIMNext\Recording\2025\01\01\`.

## O fluxo que vamos construir

```
.dav exportado ──► extrair quadros ──► detector diz "tem veículo grande?" ──► agrupar em passagens
                                                                                   │
           avaliação ◄── treino do tipo ◄── separar por data ◄── rotular (teclas 1 a 4)
```

---

## Passo 0 — ADR 0002: aprender com a aprovação humana

Só documentação. Registra a decisão de que, no primeiro ano, toda sugestão passa por um humano, e de que o modelo é retreinado com essas confirmações.

```text
Leia o CLAUDE.md. Vamos fazer o Passo 0 do docs/roteiro.md.

Escreva a ADR 0002 — Ciclo de aprendizado com aprovação humana, em docs/adr/.
Decisão: no primeiro ano, 100% das sugestões do modelo são aprovadas ou corrigidas por um humano
(o dono, no Sistema da Draga). Cada confirmação guarda a imagem, o palpite do modelo, a confiança
e a resposta do humano, e vira um novo rótulo. O retreino é manual (por exemplo, mensal), e o modelo
novo só substitui o antigo se for melhor no mesmo teste (champion/challenger). O mês mais recente
fica sempre fora do treino, como teste.
Inclua alternativas (retreino automático, nunca retreinar, rotular tudo antes de começar) e
consequências, incluindo o viés de automação e a métrica "% de sugestões aprovadas sem correção,
mês a mês".
Atualize o caderno de aprendizado com esses conceitos e as perguntas de checagem.
Mostre o plano antes de escrever.
```

## Passo 1 — Extrair quadros de um `.dav`

Transforma um vídeo do gravador numa pasta de imagens, cada uma com data e hora reais no nome.

```text
Leia o CLAUDE.md. Vamos fazer o Passo 1 do docs/roteiro.md.

Quero um módulo src/video_monitoramento_ml/extracao.py que:
- abre um .dav com PyAV;
- salva 1 quadro a cada N segundos (padrão 1 s), em JPEG, numa pasta de saída;
- usa o horário real (pts × time_base) no nome: cam4_AAAA-MM-DD_HH-MM-SS.jpg;
- devolve a lista do que salvou (caminho e horário).
E um script scripts/extrair_quadros.py para chamar pela linha de comando.

Testes em testes/test_extracao.py, sem depender dos vídeos reais: gere um vídeo minúsculo no
próprio teste (o PyAV consegue escrever um) e confira quantos quadros saem e os nomes.
Adicione o CI no GitHub Actions rodando ruff e pytest.

Antes do código, me explique como um vídeo é guardado (quadros-chave, pts, time_base,
H.265) relacionando com coisas que eu já conheço. Mostre o plano e espere meu OK.
```

**Para rodar depois:** exporte um trecho com caminhão pelo SIM Next e rode o script nele.

## Passo 2 — Achar veículos com um detector pré-treinado (sem treino)

Joga fora as imagens de estrada vazia, pássaro e pessoa. É o "tem caminhão?", e já funciona sem treinar nada.

```text
Leia o CLAUDE.md. Vamos fazer o Passo 2 do docs/roteiro.md.

Quero src/video_monitoramento_ml/deteccao.py usando um detector pré-treinado no COCO, com licença
permissiva (torchvision, por exemplo Faster R-CNN ou RetinaNet; nada de Ultralytics, que é AGPL).
Para cada imagem, devolve as caixas das classes "truck", "car" e "bus", com a confiança.
E um script que passa por uma pasta de quadros e escreve um deteccoes.csv
(arquivo, data_hora, classe, confianca, x1, y1, x2, y2).

Testes: a lógica de filtrar e escrever o CSV deve ser testável sem baixar o modelo
(separe a parte que chama o modelo da parte que trata o resultado).

Antes do código, explique o que é um detector de objetos, o que é o COCO, o que é o limiar
de confiança e por que aqui o recall importa mais que a precisão. Compare 2 ou 3 detectores
(velocidade na CPU × qualidade) e recomende um. Mostre o plano e espere meu OK.
```

## Passo 3 — Agrupar quadros em passagens

Dez fotos do mesmo caminhão contam como **uma** passagem. Isso é o que impede o vazamento.

```text
Leia o CLAUDE.md. Vamos fazer o Passo 3 do docs/roteiro.md.

A partir do deteccoes.csv, agrupe as detecções em passagens: quadros com veículo separados por
menos de X segundos (padrão 20 s) são a mesma passagem. Gere passagens.csv
(passagem, inicio, fim, n_quadros, melhor_quadro), onde o melhor quadro é o de maior caixa
(o caminhão mais perto, que mostra mais os eixos).
É uma função pura, então teste bem: passagens coladas, quadros isolados, a virada da meia-noite.

Antes do código, explique de novo o vazamento de dados com este exemplo concreto, e por que a
passagem é a unidade certa. Mostre o plano e espere meu OK.
```

## Passo 4 — Rotular com o teclado

Você vê a foto e aperta uma tecla. Esse é o único trabalho manual.

```text
Leia o CLAUDE.md. Vamos fazer o Passo 4 do docs/roteiro.md.

Quero:
1. src/video_monitoramento_ml/rotulos.py: o formato do rotulos.csv (colunas em
   docs/01-definicao-do-problema.md) e um validador que acusa coluna faltando, tipo inválido,
   data mal formada e passagem repetida, com testes.
2. Uma ferramenta simples de rotulagem (pode ser uma janela com OpenCV ou uma página local com
   Streamlit; me mostre os prós e contras): mostra o melhor quadro de cada passagem e eu aperto
   1 toco, 2 truck, 3 bitruck, 4 carreta, 0 não é caminhão, e enlonado sim ou não. Salva no
   rotulos.csv e continua de onde parou.

Antes do código, explique por que a qualidade do rótulo limita o modelo, e o que é
concordância entre rotuladores. Mostre o plano e espere meu OK.
```

## Passo 5 — Separar treino, validação e teste por data

```text
Leia o CLAUDE.md. Vamos fazer o Passo 5 do docs/roteiro.md.

Separe o rotulos.csv em treino, validação e teste por data (por exemplo, os meses mais recentes
no teste), nunca passagem a passagem, e muito menos foto a foto. Mostre quantas passagens de
cada tipo caem em cada parte.

Depois faça o experimento do vazamento: um modelo simples avaliado com a separação aleatória
por foto e com a separação por data. Coloque os dois números lado a lado no caderno.

Antes do código, me pergunte o que eu acho que vai acontecer com os dois números.
Mostre o plano e espere meu OK.
```

## Passo 6 — Baseline e transfer learning para o tipo

```text
Leia o CLAUDE.md. Vamos fazer o Passo 6 do docs/roteiro.md.

1. Baseline: chutar sempre o tipo mais comum. Meça a acurácia e o recall por tipo.
2. Transfer learning: recorte o caminhão pela caixa do detector e treine só a última camada
   de uma rede pré-treinada no ImageNet (por exemplo ResNet-18 ou EfficientNet-B0, da
   torchvision). Depois, se fizer sentido, descongele mais camadas.
3. Alternativa: contar eixos com um detector de rodas, e comparar.
Use só treino e validação para decidir. Mostre a curva de aprendizado (erro de treino e de
validação por época) para eu ver o overfitting.

Antes do código, explique transfer learning relacionando com o autograd do Mini-IA:
o que é congelar camadas, o que é fine-tuning, e por que funciona com poucos dados.
Mostre o plano e espere meu OK.
```

## Passo 7 — Avaliação final

```text
Leia o CLAUDE.md. Vamos fazer o Passo 7 do docs/roteiro.md.

Avalie o melhor modelo da validação, uma única vez, no conjunto de teste: matriz de
confusão, precisão e recall por tipo, sempre com as contagens, comparando com o baseline e
com as metas de docs/01-definicao-do-problema.md. Mostre exemplos de erro (sem colocar
imagens no Git). Atualize o README com os resultados e o comando usado para gerá-los.

Antes, me explique por que o teste só pode ser usado uma vez.
```

---

## Depois do Passo 7

- Rodar tudo automático, um dia por vez, num computador na rede da draga (RTSP, sem o SIM Next).
- Ligar com o Sistema da Draga: cada passagem vira uma carga pendente para o dono confirmar (ADR 0002).
- Detectar se o caminhão está enlonado.
