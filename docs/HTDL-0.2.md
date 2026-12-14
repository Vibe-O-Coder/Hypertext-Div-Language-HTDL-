# HTDL 0.2: elementos parecidos com os do HTML

Estado: **implementado** em `std/htdl.assis` (`stage_catalog`, `load_catalog`
e `inspect`), 13/12/2026. Testes em [tests/test-htdl-02.py](../tests/test-htdl-02.py).

Um documento 0.2 declara `version="0.2"` e mantém todas as regras e os 23 tipos
do [catálogo 0.1](PERFIL-HTDL-CATALOGO-V1.md). Ele acrescenta 22 tipos que cobrem
o que mais faz falta para escrever páginas reais. Em um documento 0.1 esses tipos
e atributos continuam recusados (H203), então nenhum documento 0.1 muda de
significado. O perfil bootstrap (`stage`/`load`) continua só 0.1.

Como no resto do HTDL, a gramática é estrita: cada tipo tem um modelo de conteúdo,
e um documento que o quebra nunca é ativado. Não existe o "conserto" automático
do HTML.

## Relação com os rascunhos

O [rascunho 15](rascunhos/docs/15-htdl-0.2-e-carregamento.md) definia a 0.2 só
como a 0.1 mais `presentation`. Essa parte segue o rascunho e o simulador HTDL Lab
ao pé da letra: vazio, só no `head`, `src` sem fragmento e `language` igual a
`fluxstyle` ou `ssc`. Os documentos 0.2 dos exemplos dos rascunhos (`contexto`,
`painéis`, `fluxstyle`, `leitura`) são aceitos, e os cenários negativos H01 e H02
dão H201 e H203, como o catálogo de cenários espera. Isso é verificado em
`test_reference_corpus_from_the_drafts`. Os outros 21 tipos são uma extensão nova,
pedida para aproximar o HTDL do HTML, e não estavam nos rascunhos.

## Tipos novos

| ID | Tipo | Equivalente HTML | Conteúdo | Atributos próprios |
| --- | --- | --- | --- | --- |
| 24 | `presentation` | `<link rel=stylesheet>` | vazio, só no `head` | `src` (obrigatório), `language` = `fluxstyle` ou `ssc` (obrigatório) |
| 25 | `emphasis` | `<em>` | inline | — |
| 26 | `strong` | `<strong>` | inline | — |
| 27 | `code` | `<code>` | só texto | `language` (identificador) |
| 28 | `span` | `<span>` | inline | — |
| 29 | `break` | `<br>` | vazio | — |
| 30 | `separator` | `<hr>` | vazio | — |
| 31 | `quote` | `<blockquote>` | blocos | `cite` (endereço) |
| 32 | `preformatted` | `<pre>` | só texto | `language` (identificador) |
| 33 | `table` | `<table>` | `caption` opcional primeiro, depois `row`+ | `a11y-label` |
| 34 | `row` | `<tr>` | `cell`/`header-cell`+ | — |
| 35 | `cell` | `<td>` | inline | `columns`, `rows` (1 a 999) |
| 36 | `header-cell` | `<th>` | inline | `columns`, `rows` (1 a 999) |
| 37 | `figure` | `<figure>` | blocos, com no máximo um `caption` no início ou no fim | `a11y-label` |
| 38 | `caption` | `<caption>`/`<figcaption>` | inline, texto obrigatório; só em `table` ou `figure` | — |
| 39 | `article` | `<article>` | blocos | `a11y-label` |
| 40 | `aside` | `<aside>` | blocos | `a11y-label` |
| 41 | `details` | `<details>` | `summary` primeiro (exatamente um), depois blocos | `open` (booleano) |
| 42 | `summary` | `<summary>` | inline, texto obrigatório; só em `details` | — |
| 43 | `select` | `<select>` | `option`+ | `name`, `disabled`, `required`, `a11y-label`, `on:change`, `on:focus`, `on:blur` |
| 44 | `option` | `<option>` | só texto, obrigatório | `value`, `selected`, `disabled` |
| 45 | `textarea` | `<textarea>` | só texto (valor inicial) | `name`, `placeholder`, `disabled`, `required`, `a11y-label`, `on:input`, `on:change`, `on:focus`, `on:blur` |

Todos aceitam `id`, `class`, `hidden` e `data-*`, menos `presentation`, que é
metadado do `head` (não aceita nenhum deles).

## Inline

Em 0.2, `paragraph`, `heading`, `label`, `cell`, `header-cell`, `caption`,
`summary`, `emphasis`, `strong` e `span` aceitam texto misturado com elementos
inline: `text`, `emphasis`, `strong`, `code`, `span`, `break` e `link`. `link`
aceita os mesmos, menos outro `link` (link dentro de link é H204). Elementos
inline não podem ficar soltos no fluxo de blocos: ponha-os num `paragraph`.

```htdl
<div type="paragraph">
  Use <div type="code" language="assis">htdl::load_catalog</div> para validar
  um documento <div type="strong">antes</div> de ativá-lo.<div type="break"></div>
  Veja o <div type="link" href="#tabela">exemplo de <div type="emphasis">tabela</div></div>.
</div>
```

## Blocos novos

`separator`, `quote`, `preformatted`, `table`, `figure`, `article`, `aside`,
`details`, `select` e `textarea` podem aparecer onde os blocos da 0.1 aparecem.
`quote`, `article`, `aside` e `details` (depois do `summary`) aceitam blocos.

## Controles

`select` e `textarea` seguem as regras do `input`: precisam de nome acessível
(`a11y-label` ou um `label for` apontando para o `id` deles), e o `name` é único
dentro do mesmo `form`, entre `input`, `select` e `textarea`. Um `select` tem
pelo menos uma `option` e no máximo uma com `selected="true"` (senão H206).
Eventos (`on:*`) exigem um `script` no `head`, como na 0.1.

## Apresentação

`presentation` liga um arquivo FluxStyle (`language="fluxstyle"`) ou SansSCript
(`language="ssc"`) ao documento, como no [rascunho 15](rascunhos/docs/15-htdl-0.2-e-carregamento.md).
O parser só valida a declaração: `src` é um endereço relativo ou HTTPS sem
fragmento. Abrir, carregar e aplicar o recurso é trabalho do navegador.

```htdl
<div type="head">
  <div type="title">Leitura</div>
  <div type="presentation" src="leitura.fxs" language="fluxstyle"></div>
  <div type="presentation" src="movimento.sscr" language="ssc"></div>
</div>
```

## API

- `htdl::kind` devolve os IDs 24 a 45; `htdl::max_kind()` devolve 45.
- `htdl::version_02(tree)` diz se o documento ativo é 0.2.
- `htdl::query` aceita tipos de 0 a 45.
- `htdl::attribute` aceita as chaves novas: `language`=31, `cite`=32,
  `columns`=33, `rows`=34, `open`=35, `selected`=36.

## Diagnósticos

Os códigos são os da 0.1: H200 para versão desconhecida (aceitas: `0.1` e
`0.2`), H203 para tipo ou atributo fora do lugar, H204 para modelo de conteúdo,
H205 para nome ou `id` repetido, H206 para valor inválido e H207 para rótulo sem
alvo ou controle sem nome acessível.

## O que ainda não está aqui

Mídia (`video`, `audio`), listas de definição, `dialog` e formulários com
validação chegaram na [0.3](HTDL-0.3.md). O carregamento real de
`presentation` continua com o navegador. O código do navegador que ainda vive no
AssisScript continua lendo documentos 0.1; ensinar o leitor e o frame a mostrar
os tipos novos é a próxima etapa.
