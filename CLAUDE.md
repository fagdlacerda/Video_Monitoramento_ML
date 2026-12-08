# CLAUDE.md

Guia para a IA que trabalha neste repositório. Leia antes de qualquer tarefa.

## O projeto

Visão computacional para reconhecer caminhões e classificar o tipo (toco, truck, bitruck, carreta) em imagens de uma câmera de segurança. Nasceu do [Sistema da Draga](https://github.com/fagdlacerda/Sistema_Financeiro_Automatizado). O problema, as métricas e as regras de dados estão em `docs/01-definicao-do-problema.md`.

O roteiro de código, passo a passo, está em `docs/roteiro.md`. Siga a ordem dele.

## De onde vêm os dados

O que já foi verificado (08/12/2026), para não precisar descobrir de novo:

- **Gravador:** DVR Intelbras MHDX 1104, 4 câmeras, gravando desde pelo menos 01/01/2025. Acesso pela nuvem da Intelbras (P2P) no programa **Intelbras SIM Next**, no Windows. Não há acesso por IP ou RTSP daqui, só exportando pelo SIM Next.
- **Câmeras:** por enquanto, as imagens são **as que o usuário mandar, de qualquer câmera**. Não presuma uma câmera "certa" nem filtre pelo número do canal (os canais já mudaram de posição no DVR). Quando houver mais de uma câmera, lembre que o mesmo caminhão pode aparecer em duas.
- **As câmeras só gravam quando há movimento.** A maior parte dos disparos é alarme falso: pássaros, bichos, pessoas, carros e picapes.
- **Exportação:** no SIM Next, Reprodução → selecionar o quadro da câmera → "Fazer backup de mídia" → horário → Baixar. Os arquivos caem em `C:\ProgramData\Intelbras\SIMNext\Recording\AAAA\MM\DD\` com nomes como `Draga-Ch.3-CAM 4-2025-01-01-06-41-12.dav`. No WSL: `/mnt/c/ProgramData/Intelbras/SIMNext/Recording/`.
- **Formato:** `.dav` (contêiner `dhav`), vídeo H.265 (HEVC), 1280x720, 30 quadros por segundo. O **PyAV** (`av` no PyPI, já traz o FFmpeg dentro) abre o arquivo sem instalar nada no sistema. O `pts` de cada quadro × `time_base` dá o **horário real da gravação** em segundos desde 1970. Use isso para a data e a hora, e não o nome do arquivo.
- **Tamanho:** um trecho de 33 min tinha 34 MB, mas só uns 4,5 min eram vídeo de verdade. O disco C: tem pouco espaço livre (~19 GB), então o processamento é **um dia por vez**: exportar, extrair os quadros, apagar o vídeo.
- **Ainda não temos** um trecho exportado com caminhão. Os primeiros testes podem usar o arquivo de 01/01/2025, que tem só uma picape, uma pessoa e animais (bom como exemplo negativo).

- **Fotos de teste:** 122 fotos exportadas do DVR (26/09 a 04/10/2024) estão em `data/jpg/` como `img001.jpg`...; a data e a hora de cada uma ficam em `data/jpg/indice.csv`, o gabarito em `data/jpg/rotulos.csv` e as detecções em `data/jpg/deteccoes.csv`. Tudo ignorado pelo Git.
- **GPU:** RTX 3060 Ti (8 GB), funcionando no WSL com o PyTorch CUDA (`cu132`). A GPU foi 43 vezes mais rápida que a CPU no detector: **não rode na CPU**.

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
- O código vive em `src/video_monitoramento_ml/`, um módulo por etapa (`extracao.py`, `deteccao.py`, `rotulos.py`...). Os testes ficam em `testes/`, com o mesmo nome (`test_extracao.py`).
- Os testes não dependem das imagens reais, que não estão no Git. Use imagens e vídeos minúsculos gerados no próprio teste, ou funções puras.
- Scripts de linha de comando ficam em `scripts/` e só chamam funções de `src/`.
