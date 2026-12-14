# HTDL 0.3: mídia, formulários completos e semântica fina

Estado: **implementado** em `std/htdl.assis` (`stage_catalog`, `load_catalog`
e `inspect`), 14/12/2026. Testes em [tests/test-htdl-03.py](../tests/test-htdl-03.py),
exemplo em [exemplos/61_documento_03.htdl](../exemplos/61_documento_03.htdl).

Um documento 0.3 declara `version="0.3"` e aceita tudo da
[0.2](HTDL-0.2.md) e da [0.1](PERFIL-HTDL-CATALOGO-V1.md). Um documento 0.2
continua válido se só trocar a versão. Em documentos 0.1 e 0.2 os tipos e
atributos novos continuam recusados (H203), então nenhum documento antigo muda
de significado.

A 0.3 fecha o que a 0.2 deixou em "O que ainda não está aqui": mídia, listas de
definição, `dialog` e formulários com validação. Aproveita para trazer a
semântica fina de texto do HTML e duas peças de acessibilidade.

## Tipos novos

| ID | Tipo | Equivalente HTML | Conteúdo | Atributos próprios |
| --- | --- | --- | --- | --- |
| 46 | `video` | `<video>` | só `track` | `src` (obrigatório), `a11y-label` (obrigatório), `poster`, `controls`, `loop`, `muted`, `autoplay` |
| 47 | `audio` | `<audio>` | só `track` | `src` (obrigatório), `a11y-label` (obrigatório), `controls`, `loop`, `muted`, `autoplay` |
| 48 | `track` | `<track>` | vazio, só em `video`/`audio` | `src` e `kind` (obrigatórios), `lang`, `a11y-label` |
| 49 | `definitions` | `<dl>` | `term`/`definition`, começa com `term` e termina com `definition` | — |
| 50 | `term` | `<dt>` | inline, texto obrigatório; só em `definitions` | — |
| 51 | `definition` | `<dd>` | blocos; só em `definitions` | — |
| 52 | `dialog` | `<dialog>` | blocos | `a11y-label` (obrigatório), `open` |
| 53 | `group` | `<fieldset>` | `legend` primeiro (exatamente um), depois blocos | `disabled` |
| 54 | `legend` | `<legend>` | inline, texto obrigatório; só como primeiro filho de `group` | — |
| 55 | `progress` | `<progress>` | vazio | `value`, `max`, `a11y-label` |
| 56 | `meter` | `<meter>` | vazio | `value` (obrigatório), `min`, `max`, `a11y-label` |
| 57 | `mark` | `<mark>` | inline | — |
| 58 | `small` | `<small>` | inline | — |
| 59 | `abbreviation` | `<abbr>` | inline, texto obrigatório | `expansion` |
| 60 | `time` | `<time>` | inline | `datetime` (obrigatório) |
| 61 | `subscript` | `<sub>` | inline | — |
| 62 | `superscript` | `<sup>` | inline | — |
| 63 | `keyboard` | `<kbd>` | só texto | — |

Todos aceitam `id`, `class`, `hidden`, `data-*` e os atributos globais novos
abaixo. Os tipos inline (57 a 63) podem aparecer em qualquer lugar onde
`emphasis` aparece, inclusive dentro de `link`.

## Atributos novos

| Chave | Atributo | Onde | Valor |
| --- | --- | --- | --- |
| 37 | `poster` | `video` | endereço relativo ou HTTPS |
| 38 | `controls` | `video`, `audio` | `true`/`false` |
| 39 | `loop` | `video`, `audio` | `true`/`false` |
| 40 | `muted` | `video`, `audio` | `true`/`false` |
| 41 | `autoplay` | `video`, `audio` | `true`/`false`; `true` só com `muted="true"` |
| 42 | `min` | `input` number/range/date, `meter` | número decimal, ou data em `date` |
| 43 | `max` | `input` number/range/date, `progress`, `meter` | número decimal, ou data em `date` |
| 44 | `step` | `input` number/range/date | decimal maior que zero; em `date`, dias (inteiro ≥ 1) |
| 45 | `min-length` | `input` de texto, `textarea` | inteiro de 0 a 999999 |
| 46 | `max-length` | `input` de texto, `textarea` | inteiro de 0 a 999999 |
| 47 | `datetime` | `time` | data, hora ou data e hora (abaixo) |
| 48 | `expansion` | `abbreviation` | texto não vazio (a forma por extenso) |
| 49 | `a11y-description` | qualquer elemento do `body` | `id` de outro elemento que descreve este |
| 50 | `multiple` | `select` | `true`/`false`; com `true`, várias `option` podem ter `selected` |

Além desses, `lang` (chave 3), que na 0.1 e na 0.2 só valia no `document`, passa
a valer em qualquer elemento do `body`, para marcar um trecho em outro idioma.
`value` (19) passa a valer em `progress` e `meter`, e `kind` (18) em `track`.

### Formatos

- **Número decimal:** `-` opcional, 1 a 12 dígitos sem zero à esquerda, e
  opcionalmente `.` com 1 a 6 dígitos. Sem expoente, sem `+`, sem espaços:
  `0`, `-1.5`, `0.72`. Valores fora desse formato dão H206.
- **Data:** `AAAA-MM-DD`, mês de 01 a 12 e dia de 01 a 31.
- **Hora:** `HH:MM` ou `HH:MM:SS`, de 00:00 a 23:59:59.
- **Data e hora:** `AAAA-MM-DDTHH:MM`, com segundos opcionais e fuso opcional
  `Z`, `+HH:MM` ou `-HH:MM`.

## Regras

### Mídia

`video` e `audio` precisam de `src` e de nome acessível em `a11y-label` (sem ele,
H207). Os filhos só podem ser `track`, e não há texto alternativo dentro: quem
não consegue tocar a mídia recebe o `a11y-label` e as faixas.

**Privacidade:** `autoplay="true"` só é aceito junto com `muted="true"`. Uma
página nunca começa a tocar som sozinha; isso é uma regra da linguagem, não uma
opção do navegador.

`track` aponta para um arquivo de legendas com `src` e diz o que ele é em `kind`:
`captions`, `subtitles`, `descriptions` ou `chapters`. `captions` e `subtitles`
exigem `lang`. Baixar e mostrar as faixas, e decidir quais formatos de vídeo,
áudio e legenda tocar, é trabalho do navegador.

### Listas de definição

`definitions` contém `term` e `definition`. Ela começa com um `term` e termina com
uma `definition`; vários termos seguidos podem dividir uma definição, como no HTML.
`term` aceita conteúdo inline; `definition` aceita blocos, igual a `item`.

### Diálogo

`dialog` aceita blocos, precisa de `a11y-label` e começa fechado, a menos que
`open="true"`. Abrir, fechar e prender o foco ficam com o navegador e o AssisWeb.

### Formulários

- `group` agrupa campos e começa com exatamente uma `legend`. `disabled="true"`
  desativa todos os campos do grupo.
- `input` ganha os tipos `email`, `url`, `password`, `search`, `tel`, `date`,
  `range` e `radio`, além de `text`, `number` e `checkbox`. Um tipo desconhecido
  continua dando H206.
- `min`, `max` e `step` valem para `number`, `range` e `date`. `min` não pode
  passar de `max`.
- `min-length` e `max-length` valem para os tipos de texto (`text`, `email`,
  `url`, `password`, `search`, `tel`) e para `textarea`. `min-length` não pode
  passar de `max-length`.
- `radio` precisa de `name`. Botões `radio` com o mesmo `name` no mesmo `form`
  formam um grupo, então o nome repetido é permitido entre eles (e só entre eles).
  `checked` vale em `checkbox` e `radio`, e só um `radio` de cada grupo pode vir
  com `checked="true"` (senão H206). Fora de um `form`, o grupo é o nome no
  documento.
- `select multiple="true"` aceita várias opções com `selected="true"`.

O parser valida a declaração. Conferir o que a pessoa digitou contra essas
regras na hora de enviar é trabalho do navegador.

### Medidores

`progress` mostra o andamento de uma tarefa: `value` de 0 até `max` (padrão 1).
Sem `value`, o andamento é indeterminado. `meter` mostra uma medida dentro de uma
faixa: `value` é obrigatório e fica entre `min` (padrão 0) e `max` (padrão 1),
com `min` menor que `max`. Os dois precisam de nome acessível: `a11y-label` ou um
`label for` apontando para eles.

### Acessibilidade

`a11y-description="id"` liga um elemento a outro que o descreve, como o
`aria-describedby` do HTML. O `id` precisa existir no documento e ser de outro
elemento, senão H207.

## API

- `htdl::kind` devolve os IDs 46 a 63; `htdl::max_kind()` devolve 63.
- `htdl::version(tree)` devolve 1, 2 ou 3 conforme a versão do documento ativo
  (0 se não houver documento). `htdl::version_03(tree)` diz se ele é 0.3;
  `htdl::version_02(tree)` continua dizendo se ele é exatamente 0.2.
- `htdl::query` aceita tipos de 0 a 63.
- `htdl::attribute` aceita as chaves 37 a 50 da tabela acima.

## Diagnósticos

Os mesmos da 0.1 e 0.2: H200 para versão desconhecida (aceitas: `0.1`, `0.2` e
`0.3`), H203 para tipo ou atributo fora do lugar, H204 para modelo de conteúdo,
H205 para nome ou `id` repetido, H206 para valor inválido e H207 para rótulo,
descrição ou nome acessível faltando.

## O que ainda não está aqui

A [0.4](HTDL-0.4.md) já trouxe `canvas`, várias fontes de mídia e `input` de
hora e cor. Continuam em aberto:

- Componentes próprios (algo como os custom elements do HTML), para cada site
  definir os seus tipos a partir dos existentes. É a peça de customização que
  falta, e precisa de decisão sobre como um tipo novo herda regras e
  acessibilidade.
- `canvas` ou uma superfície de desenho para o AssisWeb e o SansSCript.
- `input` de arquivo, cor e hora, e `pattern` (exigiria uma linguagem de padrões).
- Mais de uma fonte por mídia (`source`) e imagens responsivas.
- Mostrar os tipos novos: o leitor e o frame do navegador ainda são da 0.1, e
  essa parte está sendo feita no AssisBrowser.
