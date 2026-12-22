# The Jackbox Party Pack 4 — Tradução PT-BR 🇧🇷

Tradução **não oficial**, feita por fã, do **The Jackbox Party Pack 4** (versão Steam/PC) para o português do Brasil, com instalador e desinstalador.

> Você precisa ter o jogo original. Este repositório tem só as traduções deste projeto (em tabelas indexadas por hash, sem o texto original em inglês). Nenhum áudio, vídeo, imagem ou executável da Jackbox Games. Projeto sem vínculo com a Jackbox Games.

## O que está traduzido

| Jogo | Situação |
|---|---|
| **Fibbage 3** e **Fibbage: Enough About You** | Perguntas, respostas, sugestões, categorias e interface |
| **Survive the Internet** | Prompts, piadas do computador, temas e interface |
| **Monster Seeking Monster** | Monstros, poderes, respostas da plateia, patrocinadores e interface |
| **Bracketeering** | Prompts, iscas, twists e interface |
| **Civic Doodle** | Nomes, lojas e interface |
| **Menu do pacote** | Menu principal, configurações e textos gerais |

**Conteúdo abrasileirado:** perguntas, fatos, trocadilhos e referências americanas demais foram trocados por equivalentes brasileiros (no Fibbage, por fatos brasileiros reais), no mesmo tom de humor da Jackbox.

**Limitações:**
- **Os itens traduzidos ficam sem voz:** para o narrador não ler em inglês um texto que está em português, as perguntas e demais itens traduzidos não tocam a narração original. Você lê na tela. As falas do apresentador fora desses itens continuam em inglês.
- Logos, imagens e textos embutidos nas animações (arquivos .swf) continuam em inglês.

## Instalação

1. Feche o jogo.
2. Escolha **uma** das opções:
   - **Mais fácil:** baixe `Instalar-Traducao-PTBR.exe` na página de [**Releases**](../../releases) e dê dois cliques.
   - **Com Python:** baixe este repositório (**Code → Download ZIP**), extraia e dê dois cliques em `instalar.bat`. Requer [Python 3](https://www.python.org/downloads/).
3. Escolha **1) Instalar**.

O instalador acha o jogo sozinho em todas as bibliotecas da Steam. Se não achar, ele pede o caminho da pasta `The Jackbox Party Pack 4`.

Antes de gravar a tradução, ele guarda os arquivos originais (em inglês) em `The Jackbox Party Pack 4\_backup_ptbr\`. Só são alterados arquivos de texto.

> Se aparecer erro de permissão, clique com o botão direito no instalador e escolha **Executar como administrador**.
> O Windows SmartScreen ou o antivírus pode reclamar do `.exe` por ele não ser assinado. Se preferir, use a opção com Python, que tem o código aberto em `instalar.py`.

## Desinstalação (voltar ao inglês)

Rode o instalador de novo e escolha **2) Desinstalar**. Os arquivos originais são restaurados a partir do `_backup_ptbr` e a pasta de backup é apagada. A opção **3) Reinstalar** restaura os originais e instala de novo.

Outra opção é usar, na Steam, **Propriedades → Arquivos instalados → Verificar integridade dos arquivos**.

> Atualizações do jogo ou a verificação de integridade da Steam podem desfazer a tradução. Nesse caso, é só instalar de novo.

## Celulares (controle) em português

A tela do jogo continua mostrando **jackbox.tv** de propósito. Para ver o **controle no celular em português**, os jogadores devem entrar em:

### 👉 **[kaua0f0m.github.io/jackbox-lol](https://kaua0f0m.github.io/jackbox-lol)**

e digitar o código da sala normalmente. Quem entrar pelo jackbox.tv também joga, mas vê o controle em inglês.

## Linha de comando

```
python instalar.py --instalar
python instalar.py --desinstalar
python instalar.py --reinstalar
python instalar.py --pasta "C:\...\The Jackbox Party Pack 4" --instalar
```

## Créditos

Traduzido por este projeto, com auxílio do Claude (Anthropic).

## Avisos

Projeto feito por fã, sem fins lucrativos e sem vínculo com a Jackbox Games. *The Jackbox Party Pack 4* é marca e obra da Jackbox Games, Inc. Se você é da Jackbox Games e quer que algo seja removido, abra uma issue.

## Estrutura

- `files/`: tabelas de tradução (`tr_*.json` e, para textos que mudam conforme o jogo, `ctx_*.json`), indexadas por hash do texto original
- `instalar.py`: instalador/desinstalador
- `instalar.bat`: atalho que roda o `instalar.py`
