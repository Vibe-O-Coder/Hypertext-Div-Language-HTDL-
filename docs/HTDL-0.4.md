# HTDL 0.4: várias fontes de mídia, superfície de desenho e mais campos

Estado: **implementado** em `std/htdl.assis`, 14/12/2026. Testes em
[tests/test-htdl-04.py](../tests/test-htdl-04.py), exemplo em
[exemplos/62_documento_04.htdl](../exemplos/62_documento_04.htdl).

Um documento 0.4 declara `version="0.4"` e aceita tudo da [0.3](HTDL-0.3.md).
Um documento 0.3 continua válido se só trocar a versão, e documentos 0.1 a 0.3
continuam recusando o que é novo.

## Tipos novos

| ID | Tipo | Equivalente HTML | Conteúdo | Atributos próprios |
| --- | --- | --- | --- | --- |
| 64 | `source` | `<source>` | vazio, só em `video`/`audio`, antes das `track` | `src` e `format` (obrigatórios) |
| 65 | `canvas` | `<canvas>` | vazio | `a11y-label` (obrigatório), `width`, `height` |

## Atributos novos

| Chave | Atributo | Onde | Valor |
| --- | --- | --- | --- |
| 51 | `width` | `image`, `video`, `canvas` | inteiro de 1 a 9999 (pixels de layout) |
| 52 | `height` | `image`, `video`, `canvas` | inteiro de 1 a 9999 |

`format` (chave 14, que já existia no `script`) vale em `source` com um destes
valores: `mp4`, `webm`, `ogg`, `mp3`, `wav`, `flac`, `opus`.

## Regras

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

- `htdl::max_kind()` devolve 65; `htdl::version(tree)` devolve 4 para a 0.4 e
  `htdl::version_04(tree)` diz se o documento é exatamente 0.4.
- `htdl::attribute` aceita as chaves 51 e 52.

## O que ainda não está aqui

Componentes próprios estão na [proposta de componentes](PROPOSTA-COMPONENTES.md),
esperando decisão. `input` de arquivo e `pattern` continuam fora.
