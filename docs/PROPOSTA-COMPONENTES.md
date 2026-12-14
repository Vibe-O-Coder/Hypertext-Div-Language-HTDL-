# Proposta: componentes próprios no HTDL

Estado: **proposta**, nada implementado. Precisa da decisão do Hugo.

## O problema

O roteiro pede um HTDL "com muita customização". Hoje cada site só pode usar os
65 tipos do catálogo e enfeitá-los com `class` e `data-*`. Um site que repete o
mesmo cartão de produto, aviso ou menu precisa copiar a mesma árvore de `div` em
todo lugar. No HTML isso se resolve com custom elements, que exigem JavaScript e
deixam a acessibilidade por conta de quem escreve.

## A ideia

Um documento declara no `head` um **componente**: um nome, o tipo do catálogo
em que ele se baseia e um molde. No `body`, `type="x-nome"` usa o componente.

```htdl
<div type="head">
  <div type="title">Loja</div>
  <div type="component" name="x-produto" base="article">
    <div type="heading" level="3"><div type="slot" name="nome"></div></div>
    <div type="paragraph"><div type="slot" name="preco"></div></div>
  </div>
</div>
<div type="body">
  <div type="x-produto" a11y-label="Café">
    <div type="slot" name="nome">Café</div>
    <div type="slot" name="preco">R$ 5</div>
  </div>
</div>
```

Regras propostas:

1. O nome começa com `x-` e é único no documento, então nunca colide com um tipo
   futuro do catálogo.
2. `base` é um tipo de bloco do catálogo. O componente herda o modelo de conteúdo,
   os atributos e o papel de acessibilidade da base. Ele não pode criar
   comportamento novo, só montar tipos que já existem.
3. O molde é validado uma vez, como se fosse escrito no lugar do uso. Um uso
   inválido dá o mesmo diagnóstico que daria a árvore expandida.
4. `slot` marca onde entra o conteúdo de quem usa. Cada `slot` declara se aceita
   texto inline ou blocos.
5. Sem script: componentes são só estrutura. Comportamento continua com o AssisWeb,
   e aparência com o FluxStyle (que pode mirar `x-produto` como um tipo).
6. Componentes podem vir de um arquivo compartilhado entre páginas, ligado como o
   `presentation` (`<div type="components" src="loja.htdc">`), para virar uma
   biblioteca de design do site.

## Decisões em aberto

- Nomes: `component`/`slot`/`base` ou algo em português?
- Expandir no parser (o motor só vê tipos do catálogo) ou manter `x-*` na árvore
  e deixar o motor saber da base? A primeira opção é mais simples para o motor e
  para o FluxStyle; a segunda guarda o nome do componente para as ferramentas.
- Componentes podem usar outros componentes? Propor sim, sem recursão, com
  limite de profundidade.
