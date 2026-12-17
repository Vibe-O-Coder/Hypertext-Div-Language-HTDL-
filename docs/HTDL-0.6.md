# HTDL 0.6: bibliotecas de componentes

Estado: **implementado** em `std/htdl.assis`, 17/12/2026, seguindo as opções
recomendadas da proposta publicada para o Hugo ("Proposta HTDL 0.6:
bibliotecas de componentes"). Testes em
[tests/test-htdl-06.py](../tests/test-htdl-06.py), exemplos em
[exemplos/65_loja.htdc](../exemplos/65_loja.htdc) e
[exemplos/66_documento_06.htdl](../exemplos/66_documento_06.htdl).

A 0.5 deixou o `head` ligar arquivos de componentes com
`<div type="components" src="loja.htdc">`, mas só conferia a ligação. A 0.6
define o arquivo `.htdc` e como o navegador o entrega ao parser, para um site
inteiro usar a mesma biblioteca. Um documento 0.6 declara `version="0.6"` e
aceita tudo da [0.5](HTDL-0.5.md).

## O arquivo .htdc

```htdl
<div type="library" version="0.6" lang="pt-BR">
  <div type="component" name="x-produto" base="article">
    <div type="heading" level="3"><div type="slot" name="nome"></div></div>
    <div type="paragraph"><div type="slot" name="preco"></div></div>
  </div>
</div>
```

- Raiz `library` (tipo 69), só com `type`, `version` (obrigatório) e `lang`
  (opcional, não vazio). `library` nunca aparece numa página (H204).
- `version` é `0.4`, `0.5` ou `0.6` e diz o catálogo que os moldes usam: um
  molde só usa tipos desse nível (H203). A página só liga bibliotecas de versão
  igual ou menor que a dela.
- Filhos só `component` e comentários; texto que não seja espaço é H204.
- Cada `component` segue as regras da 0.4: nome `x-*`, `base` do catálogo,
  sem `id` no molde, `slot` com nome, sem repetir nome na biblioteca (H205).
- Moldes de biblioteca não usam atributos `data-*` (H203): o nome desses
  atributos é lido do texto da página, de que a biblioteca não faz parte.
- Até 256 componentes por biblioteca e 256 KB por arquivo; até 8 bibliotecas.
- Um molde pode usar qualquer componente da página ou de outra biblioteca
  ligada; recursão e mais de 8 níveis continuam proibidos (H204).

## API

O parser nunca abre arquivos nem rede. O navegador lê os `components` do
`head` com `library_links`, baixa cada `.htdc` com as regras de endereço do `presentation` e
entrega os textos, na ordem em que aparecem na página.

| Função | O que faz |
| --- | --- |
| `htdl::Libraries(capacidade)` | lista do chamador; `capacidade` em bytes (até 2 MB) |
| `libs.add(fonte)` | copia uma biblioteca; `false` se cheia, maior que 256 KB ou sem espaço |
| `libs.add_missing()` | marca uma biblioteca que não baixou (a página falha com H208 no link dela) |
| `libs.size()`, `present(i)`, `source(i)`, `largest()` | leitura |
| `htdl::load_catalog_with(loja, instância, página, libs)` | carrega como `load_catalog`, juntando antes da expansão os componentes de cada biblioteca ao `head` |
| `htdl::stage_catalog_with(loja, instância, página, libs, temporário)` | a mesma coisa sem ativar |
| `htdl::library_links(loja, instância, página, links)` | só a sintaxe: copia em `htdl::Links` os `src` dos `components` do `head`, em ordem; devolve quantos são (copia até 8) ou -1 com erro de sintaxe; nunca ativa nada |
| `htdl::check_library(loja, instância, fonte)` | confere um `.htdc` sozinho, com posições do próprio arquivo; sempre descarta o candidato |

A reserva de trabalho usa o maior entre a página e a maior biblioteca. Depois
da junção tudo segue igual à 0.4: o motor e o FluxStyle só veem tipos do
catálogo, e `component`/`library` nunca chegam à árvore ativa.

`load_catalog` sem bibliotecas continua aceitando uma página que liga
bibliotecas, desde que ela não use componente que só exista nelas (H203 no
uso), para ferramentas que conferem a página sozinha.

## Erros

| Situação | Diagnóstico | Posição |
| --- | --- | --- |
| Quantidade de bibliotecas diferente da de `components` | H208 | primeiro `components` sem biblioteca (ou o último, se sobrar biblioteca) |
| Biblioteca que não baixou (`add_missing`), texto inválido ou acima de 256 KB | H208 | o `components` dela |
| Biblioteca inválida (sintaxe, raiz, tipos, regras de `component`) | H208 | o `components` dela |
| Versão da biblioteca maior que a da página | H208 | o `components` dela |
| Nome repetido entre página e biblioteca ou entre bibliotecas | H205 | o `components` da biblioteca que chegou depois |
| Erro que só aparece no uso (slot desconhecido, tipo fora do lugar no molde) | o código de sempre | o uso na página, ou o `components` quando o problema está no molde da biblioteca |

`check_library` usa os códigos comuns (H102, H200 para versão inválida, H203,
H204, H205, H206, H401) com posições no `.htdc`.
