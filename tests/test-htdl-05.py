"""HTDL 0.5: envio de arquivos, validação por padrão, imagens responsivas e
ligação de bibliotecas de componentes.

Reaproveita os executáveis e o oráculo XML independente do teste do catálogo 0.1.
"""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('htdl04', Path(__file__).with_name('test-htdl-04.py'))
v04 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v04)
catalog = v04.catalog
catalog.KEYS.update({'accept': 55, 'max-size': 56, 'pattern': 57})
element = catalog.element
p = v04.p


def document(body='', head=None, version='0.5'):
    return v04.v03.v02.document(body, head, version)


def form(content):
    return element('form', content)


FILE = element('input', '', 'kind="file" name="cv" accept="pdf odt docx" max-size="5000000" multiple="true" a11y-label="Currículo"')
PATTERNS = (element('input', '', r'name="cep" pattern="\d{5}-\d{3}" a11y-label="CEP"') +
            element('input', '', r'name="placa" pattern="[A-Z]{3}\d[A-Z0-9]\d{2}" a11y-label="Placa"') +
            element('input', '', r'kind="email" name="e" pattern="[^@]+@empresa\.com\.br" a11y-label="E-mail"'))
IMAGE = element('image', element('source', '', 'src="a-800.webp" format="webp" width="800"') +
                element('source', '', 'src="a-1600.jpeg" format="jpeg" width="1600"'), 'alt="Serra" width="1600" height="900"')
HEAD = '<div type="title">T</div>' + element('components', '', 'src="loja.htdc"') + element('components', '', 'src="https://example.org/ui.htdc"')
ALL = form(FILE + PATTERNS) + IMAGE


class HTDL05(catalog.Catalog):
    def test_every_new_feature_with_independent_xml_tree(self):
        source = document(element('main', ALL + v04.ALL), HEAD)
        self.parse(source, oracle=True)
        self.assertEqual(self.inspect(source), ([], 0))

    def test_example_document_is_valid(self):
        source = (catalog.ROOT / 'exemplos/64_documento_05.htdl').read_text(encoding='utf-8')
        self.parse(source, oracle=True)
        self.assertEqual(self.inspect(source), ([], 0))

    def test_04_documents_stay_valid_as_05(self):
        for name in ['62_documento_04.htdl', '63_componentes.htdl']:
            source = (catalog.ROOT / 'exemplos' / name).read_text(encoding='utf-8')
            with self.subTest(name=name):
                self.parse(source.replace('version="0.4"', 'version="0.5"', 1))

    def test_older_versions_reject_05(self):
        for version in ['0.3', '0.4']:
            with self.subTest(version=version):
                self.parse(document(form(FILE), version=version), 206)
                self.parse(document(element('input', '', r'pattern="\d" a11y-label="P"'), version=version), 203)
                self.parse(document('', HEAD, version=version), 203)
        self.parse(document(IMAGE, version='0.4'), 204)

    def test_file_input(self):
        cases = [
            (element('input', '', 'kind="file" name="f" a11y-label="F"'), 204),
            (form(element('input', '', 'kind="file" name="f" a11y-label="F"')), 0),
            (form(element('input', '', 'kind="file" accept="image/*" a11y-label="F"')), 206),
            (form(element('input', '', 'kind="file" accept="pdf  png" a11y-label="F"')), 206),
            (form(element('input', '', 'kind="file" accept="pdf pdf" a11y-label="F"')), 206),
            (form(element('input', '', 'kind="file" accept=" pdf" a11y-label="F"')), 206),
            (form(element('input', '', 'kind="file" accept="exe" a11y-label="F"')), 206),
            (form(element('input', '', 'kind="file" max-size="0" a11y-label="F"')), 206),
            (form(element('input', '', 'kind="file" max-size="1000000000" a11y-label="F"')), 0),
            (form(element('input', '', 'kind="file" max-size="1000000001" a11y-label="F"')), 206),
            (form(element('input', '', 'kind="file" multiple="sim" a11y-label="F"')), 206),
            (form(element('input', '', 'kind="file" value="c:/x.pdf" a11y-label="F"')), 203),
            (form(element('input', '', 'kind="file" placeholder="x" a11y-label="F"')), 203),
            (form(element('input', '', 'kind="file" pattern="x" a11y-label="F"')), 203),
            (form(element('input', '', 'accept="pdf" a11y-label="T"')), 203),
            (form(element('input', '', 'kind="file"')), 207),
        ]
        for body, code in cases:
            with self.subTest(body=body):
                self.parse(document(body), code)

    def test_pattern_language(self):
        good = [r'\d{5}-\d{3}', r'[A-Z]{3}\d[A-Z0-9]\d{2}', r'\l+', r'.*', r'a?b*c+', r'[^ ]{1,999}', r'\.\-\[', r'[\d\-]+', r'x{0,3}']
        bad = ['', r'(a|b)', 'a|b', '^abc', 'abc$', r'\1', r'\w', 'a**', 'a?+', '*a', '[a', '[]', '[z-a]', 'a{1000}', 'a{3,2}',
               'a{0}', 'a{', 'a\\', ']', 'a{1,}']
        for value in good + bad:
            with self.subTest(pattern=value):
                attr = 'pattern="' + value.replace('&', '&amp;').replace('"', '&quot;') + '"'
                self.parse(document(element('input', '', attr + ' a11y-label="P"')), 0 if value in good else 206)
        for kind, code in [('number', 203), ('date', 203), ('checkbox', 203), ('search', 0), ('tel', 0), ('password', 0)]:
            with self.subTest(kind=kind):
                self.parse(document(element('input', '', f'kind="{kind}" pattern="\\d+" a11y-label="P"')), code)
        self.parse(document(element('textarea', '', r'pattern="\d" a11y-label="T"')), 203)

    def test_responsive_images(self):
        cases = [
            (element('image', element('source', '', 'src="a.webp" format="webp" width="800"'), 'src="a.png" alt="A"'), 204),
            (element('image', element('source', '', 'src="a.webp" format="webp"'), 'alt="A"'), 206),
            (element('image', element('source', '', 'src="a.mp4" format="mp4" width="800"'), 'alt="A"'), 206),
            (element('image', element('source', '', 'src="a.avif" format="avif" width="1"'), 'alt=""'), 0),
            (element('image', element('track', '', 'src="a.vtt" kind="chapters"'), 'src="a.png" alt="A"'), 204),
            (element('image', p('x'), 'src="a.png" alt="A"'), 204),
            (element('image', '', 'alt="A"'), 206),
            (element('video', element('source', '', 'src="a.webm" format="webp"'), 'a11y-label="V"'), 206),
            (element('video', element('source', '', 'src="a.webm" format="webm" width="800"'), 'a11y-label="V"'), 203),
        ]
        for body, code in cases:
            with self.subTest(body=body):
                self.parse(document(body), code)

    def test_component_library_links(self):
        title = '<div type="title">T</div>'
        cases = [
            (title + element('components', ''), 206),
            (title + element('components', '', 'src="a.htdc#x"'), 206),
            (title + element('components', '', 'src="ftp://x/a.htdc"'), 206),
            (title + element('components', 'x', 'src="a.htdc"'), 204),
            (title + element('components', '', 'src="a.htdc" id="x"'), 203),
            (title + element('components', '', 'src="a.htdc"') * 8, 0),
            (title + element('components', '', 'src="a.htdc"') * 9, 204),
        ]
        for head, code in cases:
            with self.subTest(head=head):
                self.parse(document('', head), code)
        self.parse(document(element('components', '', 'src="a.htdc"')), 204)

    def test_query_and_version_api(self):
        literal = catalog.bootstrap.literal(document(ALL, HEAD))
        self.accepted(catalog.bootstrap.PREFIX + catalog.bootstrap.main(
            'own s:documents::Store=try_new documents::Store(200000,1000,100);assert(htdl::max_kind()==69);'
            f'assert(htdl::load_catalog(s,1,{literal}).code==0);'
            '{borrow d:documents::Document=s.active_document();'
            'assert(htdl::version(d.nodes())==5 && htdl::version_05(d.nodes()) && !htdl::version_04(d.nodes()));'
            'val c:doctree::NodeId=htdl::query(d.nodes(),68,utf8(""),new doctree::NodeId());'
            'assert(htdl::value_equals(d.nodes(),htdl::attribute(d.nodes(),c,13),utf8("loja.htdc")));'
            'val f:doctree::NodeId=htdl::query(d.nodes(),21,utf8(""),new doctree::NodeId());'
            'assert(htdl::value_equals(d.nodes(),htdl::attribute(d.nodes(),f,55),utf8("pdf odt docx")));'
            'assert(doctree::absent(htdl::query(d.nodes(),69,utf8(""),new doctree::NodeId())));}'))


if __name__ == '__main__':
    # Os testes herdados já rodam nos próprios arquivos.
    for cls in (catalog.base.Evolution, catalog.Catalog, v04.v03.v02.HTDL02, v04.v03.HTDL03, v04.HTDL04):
        for name in list(vars(cls)):
            if name.startswith('test_'):
                delattr(cls, name)
    unittest.main(verbosity=2)
