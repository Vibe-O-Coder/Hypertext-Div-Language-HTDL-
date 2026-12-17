"""HTDL 0.2: elementos parecidos com os do HTML e recursos de apresentação.

Reaproveita os executáveis e o oráculo XML independente do teste do catálogo 0.1.
"""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('catalog', Path(__file__).with_name('test-htdl-catalog.py'))
catalog = importlib.util.module_from_spec(spec)
spec.loader.exec_module(catalog)
catalog.KEYS.update({'language': 31, 'cite': 32, 'columns': 33, 'rows': 34, 'open': 35, 'selected': 36})
element = catalog.element


def document(body='', head=None, version='0.2'):
    return (f'<div type="document" version="{version}" lang="pt-BR"><div type="head">' +
            (head if head is not None else '<div type="title">Title</div>') +
            '</div><div type="body">' + body + '</div></div>')


def p(content):
    return element('paragraph', content)


TABLE = element('table', element('caption', 'Preços') +
                element('row', element('header-cell', 'Item') + element('header-cell', 'Valor', 'columns="2"')) +
                element('row', element('cell', 'Café') + element('cell', element('strong', '5') + ' reais', 'rows="1"')))
FIGURE = element('figure', element('image', '', 'src="foto.png" alt="Uma foto"') + element('caption', 'Legenda'))
DETAILS = element('details', element('summary', 'Mais') + p('Escondido até abrir'), 'open="false"')
FORM = element('form',
               element('label', 'Cor', 'for="cor"') +
               element('select', element('option', 'Azul', 'value="azul" selected="true"') + element('option', 'Verde', 'value="verde"'),
                       'id="cor" name="cor" required="true"') +
               element('textarea', 'texto inicial', 'name="nota" a11y-label="Nota" placeholder="Escreva"') +
               element('button', 'Enviar', 'action="submit"'))
RICH = (element('article', element('heading', 'Título com ' + element('emphasis', 'ênfase'), 'level="2"') +
                p('Texto com ' + element('strong', 'forte') + ', ' + element('code', 'x = 1', 'language="assis"') +
                  ', ' + element('span', 'trecho', 'class="destaque"') + element('break') +
                  element('link', 'um ' + element('emphasis', 'link'), 'href="#topo"')) +
                element('separator') +
                element('quote', p('Citação'), 'cite="https://example.org/fonte"') +
                element('preformatted', 'linha 1\nlinha 2', 'language="text"')) +
        element('aside', p('Nota lateral'), 'a11y-label="Nota"') + TABLE + FIGURE + DETAILS + FORM)
HEAD = ('<div type="title">Title</div>' +
        element('presentation', '', 'src="estilo.fxs" language="fluxstyle"') +
        element('presentation', '', 'src="movimento.sscr" language="ssc"'))


class HTDL02(catalog.Catalog):
    def test_every_new_type_with_independent_xml_tree(self):
        source = document(element('main', element('heading', 'Topo', 'level="1" id="topo"') + RICH), HEAD)
        self.parse(source, oracle=True)
        self.assertEqual(self.inspect(source), ([], 0))

    def test_example_document_is_valid(self):
        source = (catalog.ROOT / 'exemplos/60_documento_02.htdl').read_text(encoding='utf-8')
        self.parse(source, oracle=True)
        self.assertEqual(self.inspect(source), ([], 0))

    def test_reference_corpus_from_the_drafts(self):
        # Cenários H01/H02 e documentos 0.2 dos rascunhos de 27/10/2026 (docs/rascunhos/exemplos).
        corpus = catalog.ROOT / 'docs/rascunhos/exemplos'
        expected = {'ola.htdl': 0, 'contador/index.htdl': 0, 'conformidade/context.htdl': 0,
                    'paineis/index.htdl': 0, 'fluxstyle/index.htdl': 0, 'leitura/index.htdl': 0,
                    'conformidade/invalid/presentation-in-0.1.htdl': 203,
                    'conformidade/invalid/missing-type.htdl': 201}
        self.assertEqual(sorted(str(p.relative_to(corpus)).replace('\\', '/') for p in corpus.rglob('*.htdl')), sorted(expected))
        for name, code in expected.items():
            with self.subTest(name=name):
                self.parse((corpus / name).read_text(encoding='utf-8'), code)

    def test_version_01_keeps_rejecting_new_types_and_attributes(self):
        for body in [TABLE, element('separator'), p(element('strong', 'x')), DETAILS]:
            self.parse(document(body, version='0.1'), 203)
        self.parse(document('', HEAD, version='0.1'), 203)
        self.parse(document(element('heading', 'X', 'level="1"'), version='0.6'), 200)

    def test_content_models(self):
        cases = [
            (element('table', element('row', element('paragraph', 'x'))), 204),
            (element('table', element('caption', 'c')), 204),
            (element('table', element('row', element('cell', 'a')) + element('caption', 'tarde')), 204),
            (element('table', element('caption', 'a') + element('caption', 'b') + element('row', element('cell', 'a'))), 204),
            (element('row', element('cell', 'a')), 204),
            (element('figure', element('caption', 'só legenda')), 204),
            (element('figure', p('a') + element('caption', 'meio') + p('b')), 204),
            (element('details', p('sem resumo')), 204),
            (element('details', element('summary', 'a') + element('summary', 'b')), 204),
            (element('summary', 'fora'), 204),
            (element('caption', 'fora'), 204),
            (p(element('paragraph', 'bloco dentro de inline')), 204),
            (p(element('code', element('strong', 'x'))), 204),
            (p(element('link', element('link', 'x', 'href="a"'), 'href="b"')), 204),
            (p(element('break', 'texto')), 204),
            (element('separator', 'texto'), 204),
            (element('emphasis', 'inline no fluxo'), 204),
            (element('preformatted', element('strong', 'x')), 204),
            (element('form', element('select', '', 'a11y-label="S" name="s"')), 204),
        ]
        for body, code in cases:
            with self.subTest(body=body):
                self.parse(document(body), code)

    def test_attributes(self):
        cases = [
            (element('table', element('row', element('cell', 'a', 'columns="0"'))), 206),
            (element('table', element('row', element('cell', 'a', 'columns="01"'))), 206),
            (element('table', element('row', element('cell', 'a', 'rows="1000"'))), 206),
            (element('table', element('row', element('cell', 'a', 'open="true"'))), 203),
            (element('details', element('summary', 'a'), 'open="sim"'), 206),
            (element('quote', p('x'), 'cite="ftp://x"'), 206),
            (p(element('code', 'x', 'language="não identificador"')), 206),
            (element('select', element('option', 'a', 'selected="true"') + element('option', 'b', 'selected="true"'), 'a11y-label="S"'), 206),
            (element('select', element('option', ''), 'a11y-label="S"'), 206),
            (element('textarea', ''), 207),
            (element('label', 'Rótulo', 'for="alvo"') + element('paragraph', 'x', 'id="alvo"'), 207),
        ]
        for body, code in cases:
            with self.subTest(body=body):
                self.parse(document(body), code)
        for head, code in [(HEAD.replace('language="ssc"', 'language="css"'), 206),
                           ('<div type="title">T</div>' + element('presentation', '', 'language="fluxstyle"'), 206),
                           ('<div type="title">T</div>' + element('presentation', '', 'src="a.fxs"'), 206),
                           ('<div type="title">T</div>' + element('presentation', '', 'src="a.fxs#parte" language="fluxstyle"'), 206),
                           ('<div type="title">T</div>' + element('presentation', '', 'src="a.fxs" language="fluxstyle" id="x"'), 203),
                           ('<div type="title">T</div>' + element('presentation', 'x', 'src="a.fxs" language="fluxstyle"'), 204)]:
            with self.subTest(head=head):
                self.parse(document('', head), code)

    def test_controls_share_label_and_form_name_rules(self):
        labelled = element('label', 'Nota', 'for="nota"') + element('textarea', '', 'id="nota"')
        self.parse(document(labelled))
        twice = element('form', element('textarea', '', 'name="n" a11y-label="A"') +
                        element('select', element('option', 'x'), 'name="n" a11y-label="B"'))
        self.parse(document(twice), 205)

    def test_query_accepts_new_type_ids(self):
        literal = catalog.bootstrap.literal(document(TABLE + FIGURE))
        self.accepted(catalog.bootstrap.PREFIX + catalog.bootstrap.main(
            'own s:documents::Store=try_new documents::Store(200000,1000,100);assert(htdl::max_kind()==68);'
            f'assert(htdl::load_catalog(s,1,{literal}).code==0);'
            '{borrow d:documents::Document=s.active_document();'
            'val cell:doctree::NodeId=htdl::query(d.nodes(),35,utf8(""),new doctree::NodeId());'
            'assert(!doctree::absent(cell) && htdl::kind(d.nodes(),cell)==35 && htdl::version_02(d.nodes()));'
            'assert(doctree::absent(htdl::query(d.nodes(),66,utf8(""),new doctree::NodeId())));}'))


if __name__ == '__main__':
    # Os testes herdados já rodam nos próprios arquivos.
    for cls in (catalog.base.Evolution, catalog.Catalog):
        for name in list(vars(cls)):
            if name.startswith('test_'):
                delattr(cls, name)
    unittest.main(verbosity=2)
