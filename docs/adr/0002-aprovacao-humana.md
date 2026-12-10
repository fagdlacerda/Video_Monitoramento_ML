# ADR 0002 — Ciclo de aprendizado com aprovação humana

**Status:** Proposta · **Data:** 10/12/2026

## Contexto

O pipeline conta caminhões em vídeos do DVR. Na validação com 62 vídeos (gabarito por câmera), ele acertou 57, não perdeu nenhum caminhão e contou 5 a mais. Os erros que sobram vêm de três lugares:

- **o detector** perde o caminhão por alguns segundos (CAM 4, até ~14 s, vendo "bird" no lugar), e o mesmo caminhão é contado duas vezes;
- **o gravador** grava 2 vídeos da mesma passagem quando o motorista para para abrir a porteira;
- **o rastreamento** pode juntar 2 caminhões em 1. Isso não aconteceu na validação, mas é o risco da tolerância de 8 s.

Cada caminhão vira dinheiro no Sistema da Draga, então uma contagem errada não pode passar sem que alguém veja. Ao mesmo tempo, o detector só melhora com exemplos desta câmera, e os mais valiosos são justamente os momentos em que ele errou.

## Decisão

1. **No primeiro ano, 100% das passagens são aprovadas ou corrigidas por um humano** (o dono, no Sistema da Draga). O sistema sugere: "caminhão às 10:06, CAM 4, melhor quadro tal". Ninguém conta sem aprovação.
2. **Toda decisão do humano é guardada:** a passagem, o palpite do modelo, a confiança e a resposta.
3. **As correções de contagem viram dados de fine-tuning:**
   - **duplicata** ("as trilhas #1 e #2 são o mesmo caminhão"): os quadros do **buraco** entre as duas trilhas são guardados, porque ali o caminhão estava e o detector não viu. Eles recebem uma caixa provisória, interpolada entre a última caixa da #1 e a primeira da #2, que uma pessoa ajusta numa ferramenta de anotação;
   - **fusão** ("esta trilha tinha 2 caminhões"): os quadros da trilha são guardados para marcar cada caminhão;
   - **porteira** (2 vídeos da mesma passagem): só o registro, porque não há quadros no meio.
4. **Os quadros de cada correção são copiados no momento da revisão** para `data/correcoes/` (fora do Git, LGPD), porque o pipeline apaga os quadros a cada execução.
5. **Retreino semanal, disparado à mão, em lote:**
   1. as correções se acumulam durante a semana;
   2. num dia fixo, o dono revisa as correções da semana e conserta os cliques errados;
   3. só então roda um único retreino com tudo o que foi juntado até ali.
6. **Champion/challenger:** o modelo novo (challenger) só substitui o atual (champion) se acertar mais num **conjunto de teste fixo**, separado por data e nunca usado no treino. Se sair pior, o atual continua e nada muda para quem aprova.

## Alternativas consideradas

- **Retreino automático a cada correção:** aprende mais rápido, mas:
  - um clique errado entra no modelo sem ninguém revisar;
  - na nuvem, isso exige GPU ligada o tempo todo;
  - não existe um ponto de comparação estável entre versões.
- **Retreino mensal:** mais barato, mas a mesma falha da CAM 4 seria corrigida à mão por um mês inteiro antes de o modelo aprender.
- **Nunca retreinar** (usar o detector pré-treinado para sempre): é simples, mas os erros da CAM 4 nunca vão embora.
- **Rotular tudo antes de começar:** os dados seriam melhores desde o início, mas exige desenhar caixas em milhares de quadros antes de o sistema dar qualquer retorno. Rotular só onde o modelo errou é muito mais barato.

## Consequências

- **Métrica principal: % de passagens aprovadas sem correção, semana a semana.** Se ela não sobe depois dos retreinos, eles não estão ajudando.
- **Viés de automação:** com o tempo, quem aprova tende a clicar "ok" sem olhar. Por isso:
  - a tela de aprovação mostra o melhor quadro de cada caminhão, e não só o número;
  - de vez em quando, uma amostra das aprovações é conferida.
- **Errar contando a mais é preferível a perder caminhão.** O humano recusa uma duplicata, mas não tem como aprovar um caminhão que o sistema nem mostrou. Por isso os parâmetros do rastreamento favorecem o recall.
- **Custo de nuvem previsível:** o treino roda uma vez por semana, então dá para ligar uma GPU só nesse dia. Onde o sistema vai rodar (nuvem ou máquina local) ainda não está decidido e fica para outra ADR.
- **Espaço:** cada correção guarda uns 15 MB de quadros (14 s × 4 quadros/s × ~250 KB). `data/correcoes/` precisa ser acompanhada.
- **Separação por data:** as correções entram no treino, validação e teste de acordo com a data do vídeo, nunca quadro a quadro, porque quadros seguidos são quase iguais.
- **Próximos passos:**
  - `correcoes.py`: o buraco e as caixas interpoladas, com testes;
  - a tela de aprovação;
  - o primeiro fine-tuning, com os 5 erros já conhecidos.
