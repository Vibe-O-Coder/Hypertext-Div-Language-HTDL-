"""HTDL 0.4: várias fontes de mídia, superfície de desenho, tamanho declarado e
os tipos de input time e color.

Reaproveita os executáveis e o oráculo XML independente do teste do catálogo 0.1.
"""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('htdl03', Path(__file__).with_name('test-htdl-03.py'))
v03 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v03)
catalog = v03.catalog
catalog.KEYS.update({'width': 51, 'height': 52})
element = catalog.element
p = v03.p


def document(body='', head=None, version='0.4'):
    return v03.v02.document(body, head, version)


VIDEO = element('video', element('source', '', 'src="a.webm" format="webm"') + element('source', '', 'src="a.mp4" format="mp4"') +
                element('track', '', 'src="a.vtt" kind="captions" lang="pt-BR"'),
                'width="1280" height="720" controls="true" a11y-label="Filme"')
AUDIO = element('audio', element('source', '', 'src="https://example.org/a.opus" format="opus"') +
                element('source', '', 'src="a.mp3" format="mp3"'), 'a11y-label="Som"')
CANVAS = element('canvas', '', 'id="quadro" width="640" height="480" a11y-label="Gráfico de vendas"')
IMAGE = element('image', '', 'src="foto.png" alt="Foto" width="300" height="200"')
FORM = element('form', element('input', '', 'kind="time" name="hora" min="08:00" max="18:30" step="900" a11y-label="Hora"') +
               element('input', '', 'kind="color" name="cor" value="#1a2b3c" a11y-label="Cor"'))
ALL = VIDEO + AUDIO + CANVAS + IMAGE + FORM


class HTDL04(catalog.Catalog):
    def test_every_new_type_with_independent_xml_tree(self):
        source = document(element('main', ALL + v03.ALL))
        self.parse(source, oracle=True)
        self.assertEqual(self.inspect(source), ([], 0))

    def test_example_document_is_valid(self):
        source = (catalog.ROOT / 'exemplos/62_documento_04.htdl').read_text(encoding='utf-8')
        self.parse(source, oracle=True)
        self.assertEqual(self.inspect(source), ([], 0))

    def test_03_documents_stay_valid_as_04(self):
        source = (catalog.ROOT / 'exemplos/61_documento_03.htdl').read_text(encoding='utf-8')
        self.parse(source.replace('version="0.3"', 'version="0.4"', 1), oracle=True)

    def test_older_versions_reject_04(self):
        for version in ['0.1', '0.2', '0.3']:
            for body, code in [(CANVAS, 203), (IMAGE, 203),
                               (element('input', '', 'kind="time" a11y-label="H"'), 206)]:
                with self.subTest(version=version, body=body):
                    self.parse(document(body, version=version), code)
        self.parse(document(VIDEO, version='0.3'), 203)

    def test_media_sources(self):
        cases = [
            (element('video', element('source', '', 'src="a.mp4" format="mp4"'), 'src="b.mp4" a11y-label="V"'), 204),
            (element('video', element('track', '', 'src="a.vtt" kind="chapters"') + element('source', '', 'src="a.mp4" format="mp4"'),
                     'a11y-label="V"'), 204),
            (element('video', element('source', '', 'src="a.mp4"'), 'a11y-label="V"'), 206),
            (element('video', element('source', '', 'format="mp4"'), 'a11y-label="V"'), 206),
            (element('video', element('source', '', 'src="a.avi" format="avi"'), 'a11y-label="V"'), 206),
            (element('video', element('source', 'x', 'src="a.mp4" format="mp4"'), 'a11y-label="V"'), 204),
            (element('source', '', 'src="a.mp4" format="mp4"'), 204),
            (element('video', '', 'a11y-label="V"'), 206),
            (element('audio', element('source', '', 'src="a.mp4" format="mp4"'), 'a11y-label="A" width="10"'), 203),
        ]
        for body, code in cases:
            with self.subTest(body=body):
                self.parse(document(body), code)

    def test_canvas_and_sizes(self):
        cases = [
            (element('canvas', '', 'width="10" height="10"'), 207),
            (element('canvas', p('fallback'), 'a11y-label="C"'), 204),
            (element('canvas', '', 'width="0" a11y-label="C"'), 206),
            (element('canvas', '', 'width="10000" a11y-label="C"'), 206),
            (element('canvas', '', 'height="012" a11y-label="C"'), 206),
            (element('canvas', '', 'a11y-label="C"'), 0),
            (element('image', '', 'src="a.png" alt="" width="9999"'), 0),
            (p(element('canvas', '', 'a11y-label="C"')), 204),
        ]
        for body, code in cases:
            with self.subTest(body=body):
                self.parse(document(body), code)

    def test_time_and_color_inputs(self):
        cases = [
            (element('input', '', 'kind="time" min="8:00" a11y-label="H"'), 206),
            (element('input', '', 'kind="time" min="18:00" max="08:00" a11y-label="H"'), 206),
            (element('input', '', 'kind="time" min="08:00:30" max="08:00:31" a11y-label="H"'), 0),
            (element('input', '', 'kind="time" step="0" a11y-label="H"'), 206),
            (element('input', '', 'kind="color" value="#ABCDEF" a11y-label="C"'), 206),
            (element('input', '', 'kind="color" value="#abc" a11y-label="C"'), 206),
            (element('input', '', 'kind="color" value="azul" a11y-label="C"'), 206),
            (element('input', '', 'kind="color" min="1" a11y-label="C"'), 203),
            (element('input', '', 'kind="color" max-length="3" a11y-label="C"'), 203),
            (element('input', '', 'kind="text" value="#ABCDEF" a11y-label="T"'), 0),
        ]
        for body, code in cases:
            with self.subTest(body=body):
                self.parse(document(body), code)

    def test_query_and_version_api(self):
        literal = catalog.bootstrap.literal(document(ALL))
        self.accepted(catalog.bootstrap.PREFIX + catalog.bootstrap.main(
            'own s:documents::Store=try_new documents::Store(200000,1000,100);assert(htdl::max_kind()==65);'
            f'assert(htdl::load_catalog(s,1,{literal}).code==0);'
            '{borrow d:documents::Document=s.active_document();'
            'assert(htdl::version(d.nodes())==4 && htdl::version_04(d.nodes()) && !htdl::version_03(d.nodes()));'
            'val c:doctree::NodeId=htdl::query(d.nodes(),65,utf8(""),new doctree::NodeId());'
            'assert(htdl::value_equals(d.nodes(),htdl::attribute(d.nodes(),c,51),utf8("640")));'
            'assert(!doctree::absent(htdl::query(d.nodes(),64,utf8(""),new doctree::NodeId())));'
            'assert(doctree::absent(htdl::query(d.nodes(),66,utf8(""),new doctree::NodeId())));}'))


if __name__ == '__main__':
    # Os testes herdados já rodam nos próprios arquivos.
    for cls in (catalog.base.Evolution, catalog.Catalog, v03.v02.HTDL02, v03.HTDL03):
        for name in list(vars(cls)):
            if name.startswith('test_'):
                delattr(cls, name)
    unittest.main(verbosity=2)
