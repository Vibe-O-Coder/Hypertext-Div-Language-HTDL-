# HTDL 0.4: componentes próprios, várias fontes de mídia, desenho e mais campos

Estado: **implementado** em `std/htdl.assis`, 14/12/2026. Testes em
[tests/test-htdl-04.py](../tests/test-htdl-04.py) e
[tests/test-htdl-04-componentes.py](../tests/test-htdl-04-componentes.py),
exemplos em [exemplos/62_documento_04.htdl](../exemplos/62_documento_04.htdl) e
[exemplos/63_componentes.htdl](../exemplos/63_componentes.htdl).

Um documento 0.4 declara `version="0.4"` e aceita tudo da [0.3](HTDL-0.3.md).
A 0.4 traz a peça de customização que faltava, os componentes próprios, além de
várias fontes de mídia, uma superfície de desenho e campos de hora e cor.
Um documento 0.3 continua válido se só trocar a versão, e documentos 0.1 a 0.3
continuam recusando o que é novo.

## Tipos novos

| ID | Tipo | Equivalente HTML | Conteúdo | Atributos próprios |
| --- | --- | --- | --- | --- |
| 64 | `source` | `<source>` | vazio, só em `video`/`audio`, antes das `track` | `src` e `format` (obrigatórios) |
| 65 | `canvas` | `<canvas>` | vazio | `a11y-label` (obrigatório), `width`, `height` |
| 66 | `component` | (custom elements) | molde; só no `head` | `name` e `base` (obrigatórios) |
| 67 | `slot` | `<slot>` | conteúdo de quem usa, ou o conteúdo padrão | `name` (obrigatório) |

`component` e `slot` só existem na fonte: a expansão (abaixo) troca cada uso pelo
tipo base e tira as declarações, então uma árvore ativada nunca tem os tipos 66
e 67.

## Atributos novos

| Chave | Atributo | Onde | Valor |
| --- | --- | --- | --- |
| 51 | `width` | `image`, `video`, `canvas` | inteiro de 1 a 9999 (pixels de layout) |
| 52 | `height` | `image`, `video`, `canvas` | inteiro de 1 a 9999 |
| 53 | `base` | `component` | tipo do catálogo em que o componente se baseia |
| 54 | (sem nome na fonte) | todo elemento que veio de um uso | nome do componente, escrito pela expansão |

`format` (chave 14, que já existia no `script`) vale em `source` com um destes
valores: `mp4`, `webm`, `ogg`, `mp3`, `wav`, `flac`, `opus`.

## Regras

### Componentes próprios

Um site que repete o mesmo cartão, aviso ou menu declara um **componente** no
`head` e o usa no `body` com `type="x-nome"`, como os custom elements do HTML,
mas sem script e sem comportamento novo: um componente só monta tipos que já
existem.

```htdl
<div type="head">
  <div type="title">Loja</div>
  <div type="component" name="x-produto" base="article">
    <div type="heading" level="3"><div type="slot" name="nome"></div></div>
    <div type="paragraph"><div type="slot" name="preco"></div></div>
    <div type="slot" name="detalhes"><div type="paragraph">Pergunte no balcão.</div></div>
  </div>
</div>
<div type="body">
  <div type="x-produto" a11y-label="Café">
    <div type="slot" name="nome">Café</div>
    <div type="slot" name="preco">R$ 5</div>
  </div>
</div>
```

**Declaração.** `component` é filho direto do `head` e só aceita `name` e `base`.

- `name` começa com `x-`, seguido de letra minúscula ou dígito, e depois letras
  minúsculas, dígitos e `-` (até 64 bytes). Como o catálogo nunca terá um tipo
  com `x-`, um componente nunca colide com um tipo futuro. Nomes repetidos dão
  H205; nome inválido ou ausente, H206.
- `base` é um tipo do catálogo da versão do documento, menos os da estrutura do
  documento e do `head` (`document`, `head`, `title`, `body`, `meta`, `script`,
  `presentation`), e menos `component`, `slot` e outro `x-*` (H206).
- Os filhos da declaração são o **molde**: o conteúdo que o tipo base vai ter.
  O molde não pode ter `id` (H203), porque ele é copiado em cada uso e o `id`
  se repetiria, nem outro `component` (H204).
- `slot` no molde marca onde entra o conteúdo de quem usa. Ele só aceita `name`
  (um identificador, como um `id`), os nomes não se repetem no molde (H205) e um
  `slot` não fica dentro de outro (H204). O conteúdo de um `slot` no molde é o
  **conteúdo padrão**, usado quando o uso não preenche aquele `slot`.

**Uso.** `type="x-nome"` no `body` usa o componente declarado com esse nome
(sem declaração, H203).

- O uso aceita os atributos do tipo base: `a11y-label`, `class`, `id`, `hidden`,
  `data-*` e o que mais a base aceitar. Um atributo que a base não aceita dá H203.
- Os filhos do uso são só `slot` com `name`, cada um preenchendo um `slot` do
  molde uma vez. Outro elemento ou texto fora de `slot` dá H204; `slot` com nome
  que o molde não tem, H204; o mesmo `slot` duas vezes, H205.
- Um `slot` fora de um uso ou de um molde dá H204.

**Expansão.** Antes de qualquer conferência, o parser troca cada uso pela árvore
que ele representa: o elemento do uso passa a ter o tipo `base`, guarda os
próprios atributos e recebe uma cópia do molde. Cada `slot` do molde dá lugar ao
conteúdo do `slot` de mesmo nome do uso, ou ao conteúdo padrão. Depois disso as
declarações saem do `head`. O motor, o FluxStyle e o leitor de tela só veem tipos
do catálogo, e o componente herda o modelo de conteúdo, os atributos e o papel de
acessibilidade da base.

Por isso um uso inválido recebe o mesmo diagnóstico da árvore expandida: um
`x-produto` sem o `slot` `nome` deixa o `heading` vazio e dá H206, igual a um
`heading` vazio escrito à mão. O diagnóstico aponta para o molde quando o
problema está no que veio dele, e para o uso quando está no conteúdo de quem usa.

O elemento expandido guarda o nome do componente na chave 54, que não tem
grafia na fonte: `htdl::attribute(tree, node, 54)` devolve `x-produto`. Assim as
ferramentas sabem de qual componente um elemento veio.

**Componentes dentro de componentes.** Um molde pode usar outro componente.
Dentro do molde, um `slot` filho direto de um uso preenche aquele uso; os outros
`slot` são do molde. Assim um componente pode repassar o conteúdo de quem o usa
para um componente de dentro:

```htdl
<div type="component" name="x-secao" base="section">
  <div type="slot" name="conteudo"></div>
  <div type="x-aviso"><div type="slot" name="texto"><div type="slot" name="nota"></div></div></div>
</div>
```

Não há recursão: um componente que, direta ou indiretamente, usa a si mesmo dá
H204, e no máximo 8 componentes ficam um dentro do outro (o nono dá H204).

**Limites.** Até 256 declarações por documento. A expansão conta para o limite de
20.000 elementos e textos do documento, e passar dele dá H401, então um documento
pequeno não consegue gerar uma árvore enorme.

### Várias fontes

`video` e `audio` aceitam uma lista de `source` no lugar do `src`, para o
navegador escolher o primeiro formato que sabe tocar. Ou o elemento tem `src`,
ou tem `source` (os dois juntos dão H204; nenhum dos dois, H206). As `source`
vêm antes das `track`.

### Superfície de desenho

`canvas` é uma área retangular onde o AssisWeb (e, no futuro, o SansSCript)
desenha. Ela precisa de `a11y-label`, porque o desenho não tem texto para o
leitor de tela; para uma descrição longa, use `a11y-description` apontando para
um parágrafo. Sem `width`/`height`, o tamanho vem do FluxStyle. A API de desenho
fica com o AssisWeb.

### Tamanho declarado

`width` e `height` em `image`, `video` e `canvas` dizem o tamanho natural antes
de o recurso carregar, para a página não pular de lugar. O FluxStyle continua
mandando no tamanho final.

### Campos

`input` ganha `kind="time"` (hora; `min`/`max` em `HH:MM` ou `HH:MM:SS`, `step`
em segundos) e `kind="color"` (`value`, se houver, em `#rrggbb` minúsculo).

## API

- `htdl::max_kind()` devolve 67; `htdl::version(tree)` devolve 4 para a 0.4 e
  `htdl::version_04(tree)` diz se o documento é exatamente 0.4.
- `htdl::attribute` aceita as chaves 51 a 54. Na árvore ativada, a chave 53
  (`base`) nunca aparece e a 54 marca os elementos que vieram de um componente.
- `htdl::inspect` (editor) também expande antes de conferir, então o editor
  mostra os mesmos diagnósticos que o carregamento.
- Os intervalos de fonte (`span_start`/`span_end`) dos elementos copiados do
  molde apontam para o molde no `head`. Uma edição pelo `Patch` em um elemento
  copiado muda o molde, e portanto todos os usos.

## Decisões desta versão

As três decisões em aberto da [proposta de componentes](PROPOSTA-COMPONENTES.md)
foram tomadas assim, e ficam para o Hugo confirmar antes do merge:

1. **Nomes em inglês** (`component`, `slot`, `base`), como todos os outros tipos e
   atributos do catálogo e as APIs públicas do ecossistema.
2. **Expandir no parser**, guardando o nome do componente na chave 54. O motor e o
   FluxStyle não mudam nada, e as ferramentas ainda sabem de onde cada elemento veio.
3. **Componentes podem usar outros**, sem recursão e com até 8 níveis.

## O que ainda não está aqui

- Componentes em arquivo compartilhado entre páginas
  (`<div type="components" src="loja.htdc">`): precisa do carregador do
  navegador buscar o arquivo e de intervalos de fonte em mais de um arquivo.
- O FluxStyle mirar um componente pelo nome (hoje ele mira o tipo base, a
  `class` ou `data-*` do uso).
- `input` de arquivo e `pattern` (exigiria uma linguagem de padrões) e imagens
  responsivas.
