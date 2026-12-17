# HTDL — Hypertext Div Language

HTDL é a linguagem de documentos do ecossistema AssisScript. Cumpre o papel do
HTML, mas só roda no **AssisBrowser** e não carrega as partes de compatibilidade
da web: todo elemento é um `<div>` com um `type` declarado, a gramática é
estrita e um documento inválido nunca chega a ser ativado.

```htdl
<div type="document" version="0.1" lang="pt-BR">
  <div type="head"><div type="title">Olá</div></div>
  <div type="body">
    <div type="heading" level="1">Olá, HTDL</div>
    <div type="paragraph">Texto UTF-8, entidades como &amp; e nada de script implícito.</div>
    <div type="button" id="continuar">Continuar</div>
  </div>
</div>
```

O estilo fica no [FluxStyle](https://github.com/Vibe-O-Coder/FluxStyle-FS-) e o
movimento físico no [SansSCript](https://github.com/Vibe-O-Coder/SansSCript-SSC-).

## Estado

- **Implementação:** [`std/htdl.assis`](std/htdl.assis), escrita em AssisScript.
  Valida UTF-8, a gramática e o catálogo 0.1 (23 tipos) antes de ativar; faz
  recuperação de erros para editor (`inspect`/`Diagnostics`) sem ativar o rascunho.
- **HTDL 0.2:** documentos com `version="0.2"` ganham 22 tipos parecidos com os
  do HTML: ênfase, negrito, código, `span`, quebra de linha, separador, citação,
  texto pré-formatado, tabelas, figuras com legenda, `article`, `aside`,
  `details`/`summary`, `select`/`option`, `textarea` e `presentation` para ligar
  FluxStyle e SansSCript. Veja [docs/HTDL-0.2.md](docs/HTDL-0.2.md) e o
  [exemplo](exemplos/60_documento_02.htdl).
- **HTDL 0.3:** documentos com `version="0.3"` ganham mais 18 tipos: `video`,
  `audio` e `track` (com a regra de privacidade de nunca tocar som sozinho),
  listas de definição, `dialog`, `group`/`legend`, `progress`, `meter` e
  inline semântico (`mark`, `small`, `abbreviation`, `time`, `subscript`,
  `superscript`, `keyboard`). Formulários ganham tipos de `input` (e-mail, data,
  faixa, `radio` e outros) e validação (`min`, `max`, `step`, `min-length`,
  `max-length`). Veja [docs/HTDL-0.3.md](docs/HTDL-0.3.md) e o
  [exemplo](exemplos/61_documento_03.htdl).
- **HTDL 0.4:** componentes próprios (cada site declara os seus tipos `x-*` a
  partir dos do catálogo, com `slot` para o conteúdo de quem usa), `source` para
  várias fontes de mídia, `canvas` para desenhar, `width`/`height` declarados e
  `input` de hora e cor. Veja [docs/HTDL-0.4.md](docs/HTDL-0.4.md) e os exemplos
  [62](exemplos/62_documento_04.htdl) e [63](exemplos/63_componentes.htdl).
- **HTDL 0.5:** envio de arquivos com privacidade (`input kind="file"`),
  validação por padrão que nunca trava (`pattern`), imagens responsivas
  (`source` em `image`) e ligação de bibliotecas de componentes
  (`components`). Veja [docs/HTDL-0.5.md](docs/HTDL-0.5.md).
- **HTDL 0.6:** bibliotecas de componentes (`.htdc`, raiz `library`) que um
  site inteiro reaproveita; o navegador baixa e entrega o texto, o parser junta
  os componentes à página (`load_catalog_with`) e confere uma biblioteca
  sozinha (`check_library`). Veja [docs/HTDL-0.6.md](docs/HTDL-0.6.md) e os
  exemplos [65](exemplos/65_loja.htdc) e [66](exemplos/66_documento_06.htdl).
- **HTDL 0.7:** cenas 3D (`scene`, `model`, `camera`, `light`), com modelos
  `.glb` ou formas prontas (`shape`); posição, cor e luz ficam no FluxStyle e o
  movimento no SansSCript. Veja [docs/HTDL-0.7.md](docs/HTDL-0.7.md) e o
  [exemplo 67](exemplos/67_cena_3d.htdl).
- **Documentação da biblioteca:** [docs/BIBLIOTECA-htdl.md](docs/BIBLIOTECA-htdl.md).
- **Contratos:** [catálogo 0.1](docs/PERFIL-HTDL-CATALOGO-V1.md) e
  [recuperação no editor](docs/RECUPERACAO-HTDL-EDITOR-V1.md).
- **Especificação (rascunhos de 29/10/2026):** [docs/rascunhos](docs/rascunhos/README.md),
  começando por [HTDL 0.1](docs/rascunhos/docs/02-htdl-0.1.md) e
  [HTDL 0.2 e carregamento](docs/rascunhos/docs/15-htdl-0.2-e-carregamento.md).
  Esses rascunhos cobrem o ecossistema inteiro (HTDL, FS, SSC, navegador) e
  ficam aqui como registro histórico do desenho.
- **Exemplos:** [exemplos/](exemplos).

## Como este repositório se relaciona com o AssisScript

Este repositório é a fonte oficial do HTDL. O AssisScript continua distribuindo
uma cópia de `std/htdl.assis` na stdlib, sincronizada a partir daqui, para que
`import "std/htdl.assis";` funcione em qualquer instalação. O código do
navegador que usa o HTDL (`viewer`, `reader`, `page*`, `frame*`) ainda vive no
AssisScript e vai para o [AssisBrowser](https://github.com/Vibe-O-Coder/AssisBrowser).

Para usar a versão deste repositório no lugar da distribuída, coloque a raiz
dele no `ASSIS_PATH`: o compilador procura `std/htdl.assis` ali antes da stdlib.

```sh
ASSIS_PATH=/caminho/para/Hypertext-Div-Language-HTDL- assis run meu_programa.assis
```

## Testes

Os testes usam o compilador e o arcabouço de testes do AssisScript:

```sh
git clone https://github.com/Vibe-O-Coder/AssisScript ../AssisScript
make -C ../AssisScript -B bin/assis
python3 tests/test-htdl-parser.py
python3 tests/test-htdl-catalog.py
python3 tests/test-htdl-recovery.py
python3 tests/test-htdl-02.py
python3 tests/test-htdl-03.py
python3 tests/test-htdl-04.py
python3 tests/test-htdl-05.py
python3 tests/test-htdl-06.py
python3 tests/test-htdl-07.py
python3 tests/test-htdl-04-componentes.py
```

`ASSISSCRIPT_ROOT` aponta para outro checkout, se ele não estiver ao lado deste.

## Licença

CC BY-NC-SA 4.0, a mesma do AssisScript.
