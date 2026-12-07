# ADR 0001 — Repositório próprio, começando por imagens

**Status:** Aceita · **Data:** 07/12/2026

## Contexto

O Sistema da Draga sempre previu um serviço de visão computacional separado, que fala com o backend pela API ([ADR 0001 da Draga](https://github.com/fagdlacerda/Sistema_Financeiro_Automatizado/blob/main/docs/adr/0001-monolito-modular.md)). A decisão de fazer a visão antes do financeiro está na ADR 0009 da Draga.

Faltava decidir **onde** esse código vive e **por onde** ele começa. O acesso automático ao gravador de vídeo ainda não foi testado, e a draga está parada pelas chuvas, então não há vídeo novo com caminhões.

## Decisão

1. **Um repositório próprio, o Video_Monitoramento_ML**, separado do Sistema da Draga.
2. **Começar por imagens paradas**, rotuladas à mão, e não por vídeo.
3. **A primeira entrega é offline:** entra uma pasta de imagens com um `rotulos.csv`, saem as respostas por imagem e as métricas. Ainda não há integração com a API da Draga.

## Alternativas consideradas

- **Uma pasta `visao/` dentro do repositório da Draga:** tudo num lugar só, mas mistura dependências pesadas (PyTorch, OpenCV) com o backend web, e prende o ritmo de experimentação às regras de produto da Draga (fatias, deploy contínuo na `main`).
- **Começar direto pelo vídeo:** é o formato final, mas exige resolver antes o acesso ao gravador e o rastreamento de objetos entre quadros. Com imagens, o problema central (reconhecer caminhão e tipo) é atacado sozinho.

## Consequências

- O Video_Monitoramento_ML tem as próprias dependências, testes e CI, e pode rodar em outra máquina (por exemplo, perto do gravador).
- O contexto do negócio fica no repositório da Draga. O README e a definição do problema resumem o necessário e apontam para lá.
- A ligação entre os dois projetos é estreita: o Video_Monitoramento_ML responde "tem caminhão, de tal tipo, nesta imagem", e a Draga transforma isso em carga pendente. Esse contrato será definido quando o financeiro existir.
- Vídeo vira "extrair imagens das gravações", um passo do roadmap que depende do acesso ao gravador.
