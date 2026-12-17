# HTDL 0.7: cenas 3D

Estado: **implementado** em `std/htdl.assis`, 17/12/2026, seguindo as opções
recomendadas da proposta publicada para o Hugo ("Proposta HTDL 0.7: cenas
3D") e os ajustes combinados com a frente do FluxStyle/SansSCript 1.0 (3D em
tempo real). Testes em [tests/test-htdl-07.py](../tests/test-htdl-07.py),
exemplo em [exemplos/67_cena_3d.htdl](../exemplos/67_cena_3d.htdl).

Um documento 0.7 declara `version="0.7"` e aceita tudo da [0.6](HTDL-0.6.md).
O HTDL diz **o que** existe na cena; o FluxStyle diz **como aparece**
(posição, rotação, escala, cor, material, luz, campo de visão) e o SansSCript
diz **como se move** (molas, gravidade, colisão). Nenhum tipo novo executa
código, e nenhum atributo novo guarda posição, cor ou intensidade.

## Tipos e chave novos

| Item | Onde | Atributos | Regras |
| --- | --- | --- | --- |
| 70 `scene` | onde cabe um `canvas` | `a11y-label` (obrigatório, H207), `width`, `height`, `controls`, globais | filhos: `camera`, `light` e `model` primeiro, depois conteúdo alternativo comum; nunca dentro de outra `scene`; até 64 `model` no total |
| 71 `model` | `scene` ou outro `model` | `src`, `format` (só `glb`), `shape`, `alt`, globais | `src` **ou** `shape` (os dois = H204); com um deles, `alt` é obrigatório (vazio = decorativo); sem os dois é um grupo, sem `alt`/`format` (H203); filhos só `model`; até 8 níveis |
| 72 `camera` | filho direto de `scene` | `kind` = `perspective` ou `orthographic` (obrigatório), globais | vazio; até 4 por cena; a primeira é a ativa |
| 73 `light` | filho direto de `scene` | `kind` = `ambient`, `directional`, `point` ou `spot` (obrigatório), globais | vazio; até 8 por cena |
| Chave 58 `shape` | `model` | `box`, `sphere`, `plane`, `cylinder`, `cone` | forma pronta, sem arquivo |

- `src` segue as regras de endereço de `image` e, sem `format`, precisa
  terminar em `.glb`. Só glTF 2.0 binário (`.glb`): um arquivo, buffers
  embutidos, sem URIs nem imagens externas. `.gltf` com arquivos soltos fica
  para uma versão futura.
- Sem `camera`, o navegador usa uma câmera padrão; sem `light`, uma luz
  ambiente padrão. A troca de câmera ativa é do FluxStyle (`camera.active`) e
  do AssisWeb, não de um atributo.
- `controls="true"` deixa a pessoa girar e aproximar a câmera com mouse, toque
  e teclado; sem ele, só a página move a câmera.
- Componentes próprios podem ter base `scene` ou `model`.

## Limites do navegador

Além das regras do parser, o navegador recusa desenhar mais de 65536
triângulos por página (somando os `.glb`) e mostra o conteúdo alternativo da
`scene` nesse caso, quando o 3D está desligado nas preferências ou quando o
aparelho não desenha 3D.

## Privacidade e acessibilidade

- O carregador lê só geometria, materiais e texturas embutidas; extensões que
  executem código são ignoradas.
- A página nunca lê de volta a imagem desenhada nem detalhes da placa de
  vídeo (fecha um caminho de impressão digital).
- `scene` exige `a11y-label` e cada `model` visível exige `alt`.
- Com "reduzir movimento", o navegador para as animações do FS/SSC na cena.
