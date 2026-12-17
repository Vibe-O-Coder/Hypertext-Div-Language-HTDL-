# HTDL 0.5: arquivos, padrões, imagens responsivas e bibliotecas de componentes

Estado: **implementado** em `std/htdl.assis`, 17/12/2026, seguindo as opções
recomendadas da proposta publicada para o Hugo ("Proposta HTDL 0.5").
Testes em [tests/test-htdl-05.py](../tests/test-htdl-05.py), exemplo em
[exemplos/64_documento_05.htdl](../exemplos/64_documento_05.htdl).

Um documento 0.5 declara `version="0.5"` e aceita tudo da [0.4](HTDL-0.4.md),
inclusive componentes próprios. Documentos 0.1 a 0.4 continuam recusando o que
é novo.

## Novidades

| Item | Forma | Regras principais |
| --- | --- | --- |
| Tipo 68 `components` | `<div type="components" src="loja.htdc">` no `head` | vazio; `src` relativo ou HTTPS sem fragmento; até 8 por documento; não aceita `id`/`class` |
| `input kind="file"` (tipo de input 14) | `accept`, `max-size`, `multiple` | só dentro de `form`; nunca aceita `value` nem `placeholder` |
| Chave 55 `accept` | `accept="pdf png jpeg"` | nomes curtos de uma lista fechada, separados por um espaço, sem repetição |
| Chave 56 `max-size` | bytes por arquivo | inteiro de 1 a 1000000000 |
| Chave 57 `pattern` | `pattern="\d{5}-\d{3}"` | só nos `input` de texto (`text`, `email`, `url`, `password`, `search`, `tel`) |
| `source` dentro de `image` | `src`, `format`, `width` (obrigatório) | `image` tem `src` **ou** `source`; formatos `png`, `jpeg`, `webp`, `avif`, `gif`, `svg` |

Formatos aceitos em `accept`: `pdf png jpeg webp avif gif svg txt csv odt ods
odp docx xlsx pptx zip mp3 mp4 webm ogg wav json md htdl`.

## Envio de arquivos e privacidade

A página nunca vê o caminho do arquivo nem lê o conteúdo antes do envio do
formulário, e escolher o arquivo é sempre um gesto da pessoa no seletor do
navegador. Por isso `kind="file"` não aceita `value` (H203) e só existe dentro
de um `form` (H204).

## Linguagem de padrões

`pattern` vale para o texto inteiro digitado e é conferido pelo navegador. A
linguagem não tem grupos, alternativa, retrovisores nem âncoras, então conferir
qualquer padrão leva tempo proporcional ao tamanho do texto: uma entrada
maliciosa não trava a página (ReDoS).

- Literais; `\d` dígito, `\l` letra (inclusive acentuada), `\s` espaço, `.` qualquer
  caractere; outros símbolos escapados com `\` (`\.`, `\-`, `\[`).
- Classes `[A-Z0-9]`, negação `[^@]`, intervalos crescentes.
- Um quantificador por átomo: `?`, `*`, `+`, `{n}`, `{n,m}` com 1 ≤ m ≤ 999 e n ≤ m.
- Recusados com H206: `( ) | ^ $`, `\1`, `\w` e outras letras escapadas,
  quantificador sem átomo ou repetido, classe vazia ou aberta, `{0}`, `{n,}`.

## Imagens responsivas

```htdl
<div type="image" alt="Vista da serra" width="1600" height="900">
  <div type="source" src="serra-800.webp" format="webp" width="800"></div>
  <div type="source" src="serra-1600.jpeg" format="jpeg" width="1600"></div>
</div>
```

O navegador escolhe a menor versão que preenche o espaço, num formato que ele
sabe mostrar; o modo econômico de dados pode sempre pedir a menor.

## Bibliotecas de componentes

`components` liga um arquivo de componentes compartilhado entre páginas. Nesta
versão o parser valida só a ligação. Falta, para a próxima etapa: o formato do
arquivo `.htdc` (raiz `library` só com `component`), a API para o navegador
entregar as bibliotecas baixadas ao parser antes da expansão, o código H208 para
biblioteca que não carrega e a regra de nome repetido entre página e biblioteca
(H205).

## API

- `htdl::max_kind()` devolve 68; `htdl::version(tree)` devolve 5 e
  `htdl::version_05(tree)` diz se o documento é exatamente 0.5.
- `htdl::attribute` aceita as chaves 55 a 57.
