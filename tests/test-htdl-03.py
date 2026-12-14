"""HTDL 0.3: mídia, listas de definição, diálogo, grupos de formulário, medidores,
inline semântico e validação de formulário.

Reaproveita os executáveis e o oráculo XML independente do teste do catálogo 0.1.
"""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('htdl02', Path(__file__).with_name('test-htdl-02.py'))
v02 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v02)
catalog = v02.catalog
catalog.KEYS.update(dict(zip(['poster', 'controls', 'loop', 'muted', 'autoplay', 'min', 'max', 'step', 'min-length',
                              'max-length', 'datetime', 'expansion', 'a11y-description', 'multiple'], range(37, 51))))
element = catalog.element


def document(body='', head=None, version='0.3'):
    return v02.document(body, head, version)


def p(content, attrs=''):
    return element('paragraph', content, attrs)


VIDEO = element('video', element('track', '', 'src="a.vtt" kind="captions" lang="pt-BR"') +
                element('track', '', 'src="b.vtt" kind="chapters"'),
                'src="filme.mp4" poster="capa.png" controls="true" loop="false" muted="true" autoplay="true" a11y-label="Filme"')
AUDIO = element('audio', '', 'src="https://example.org/som.ogg" controls="true" a11y-label="Som"')
DEFINITIONS = element('definitions', element('term', 'A') + element('term', 'B') +
                      element('definition', p('Def')) + element('term', 'C') + element('definition', p('Outra')))
INLINE = p('x' + element('mark', 'm') + element('small', 's') + element('abbreviation', 'ONU', 'expansion="Nações Unidas"') +
           element('time', 'hoje', 'datetime="2026-12-14T08:30+03:00"') + element('subscript', '2') +
           element('superscript', element('strong', '3')) + element('keyboard', 'Ctrl') +
           element('link', element('mark', 'link marcado'), 'href="#d"'), 'id="d"')
FORM = element('form',
               element('group', element('legend', 'Contato') +
                       element('input', '', 'kind="email" name="e" a11y-label="E-mail" min-length="3" max-length="80"') +
                       element('input', '', 'kind="number" name="n" a11y-label="N" min="-1.5" max="10" step="0.5"')) +
               element('input', '', 'kind="radio" name="r" value="1" checked="true" a11y-label="Um"') +
               element('input', '', 'kind="radio" name="r" value="2" a11y-label="Dois"') +
               element('select', element('option', 'a', 'selected="true"') + element('option', 'b', 'selected="true"'),
                       'name="s" multiple="true" a11y-label="Vários"') +
               element('textarea', '', 'name="t" a11y-label="T" max-length="500"'))
GAUGES = (element('label', 'Carga', 'for="carga"') + element('progress', '', 'id="carga" value="0.5"') +
          element('progress', '', 'a11y-label="Indeterminado"') +
          element('meter', '', 'value="-2" min="-10" max="0" a11y-label="Temperatura"'))
DIALOG = element('dialog', p('Olá', 'lang="en"'), 'open="true" a11y-label="Aviso" a11y-description="d"')
ALL = VIDEO + AUDIO + DEFINITIONS + INLINE + FORM + GAUGES + DIALOG


class HTDL03(catalog.Catalog):
    def test_every_new_type_with_independent_xml_tree(self):
        source = document(element('main', ALL))
        self.parse(source, oracle=True)
        self.assertEqual(self.inspect(source), ([], 0))

    def test_example_document_is_valid(self):
        source = (catalog.ROOT / 'exemplos/61_documento_03.htdl').read_text(encoding='utf-8')
        self.parse(source, oracle=True)
        self.assertEqual(self.inspect(source), ([], 0))

    def test_02_documents_stay_valid_as_03(self):
        source = (catalog.ROOT / 'exemplos/60_documento_02.htdl').read_text(encoding='utf-8')
        self.parse(source.replace('version="0.2"', 'version="0.3"', 1), oracle=True)

    def test_older_versions_reject_03_types_and_attributes(self):
        for version in ['0.1', '0.2']:
            for body in [VIDEO, DEFINITIONS, element('dialog', p('x'), 'a11y-label="D"'), p(element('mark', 'x')),
                         element('progress', '', 'a11y-label="P"'), p('x', 'lang="en"'),
                         element('input', '', 'kind="email" a11y-label="E"'),
                         element('textarea', '', 'a11y-label="T" max-length="3"')]:
                with self.subTest(version=version, body=body):
                    self.parse(document(body, version=version), 206 if 'kind="email"' in body else 203)

    def test_content_models(self):
        cases = [
            (element('video', p('x'), 'src="a.mp4" a11y-label="V"'), 204),
            (element('video', 'texto', 'src="a.mp4" a11y-label="V"'), 204),
            (element('track', '', 'src="a.vtt" kind="chapters"'), 204),
            (element('audio', element('track', 'x', 'src="a.vtt" kind="chapters"'), 'src="a.ogg" a11y-label="A"'), 204),
            (element('definitions', element('definition', p('sem termo'))), 204),
            (element('definitions', element('term', 'só termo')), 204),
            (element('definitions', element('term', 'a') + element('definition', p('b')) + element('term', 'c')), 204),
            (element('definitions', element('term', 'a') + p('solto') + element('definition', p('b'))), 204),
            (element('definitions', ''), 204),
            (element('term', 'fora'), 204),
            (element('definition', p('fora')), 204),
            (element('group', p('sem legenda')), 204),
            (element('group', element('legend', 'a') + element('legend', 'b')), 204),
            (element('group', p('antes') + element('legend', 'tarde')), 204),
            (element('legend', 'fora'), 204),
            (element('progress', 'texto', 'a11y-label="P"'), 204),
            (element('meter', p('x'), 'value="1" a11y-label="M"'), 204),
            (element('mark', 'inline solto'), 204),
            (p(element('keyboard', element('strong', 'x'))), 204),
            (p(element('time', p('x'), 'datetime="2026-01-01"')), 204),
            (p(element('dialog', p('x'), 'a11y-label="D"')), 204),
        ]
        for body, code in cases:
            with self.subTest(body=body):
                self.parse(document(body), code)

    def test_required_text(self):
        for body in [element('definitions', element('term', ' ') + element('definition', p('x'))),
                     element('group', element('legend', '')), p(element('abbreviation', ''))]:
            with self.subTest(body=body):
                self.parse(document(body), 206)

    def test_media_rules(self):
        cases = [
            (element('video', '', 'a11y-label="V"'), 206),
            (element('video', '', 'src="javascript:x" a11y-label="V"'), 206),
            (element('video', '', 'src="a.mp4" poster="ftp://x/a.png" a11y-label="V"'), 206),
            (element('video', '', 'src="a.mp4"'), 207),
            (element('audio', '', 'src="a.ogg"'), 207),
            # Privacidade: tocar sozinho só sem som.
            (element('video', '', 'src="a.mp4" autoplay="true" a11y-label="V"'), 206),
            (element('audio', '', 'src="a.ogg" autoplay="true" muted="false" a11y-label="A"'), 206),
            (element('audio', '', 'src="a.ogg" autoplay="false" a11y-label="A"'), 0),
            (element('audio', '', 'src="a.ogg" controls="sim" a11y-label="A"'), 206),
            (element('audio', '', 'src="a.ogg" poster="a.png" a11y-label="A"'), 203),
            (element('audio', element('track', '', 'src="a.vtt" kind="captions"'), 'src="a.ogg" a11y-label="A"'), 206),
            (element('audio', element('track', '', 'kind="chapters"'), 'src="a.ogg" a11y-label="A"'), 206),
            (element('audio', element('track', '', 'src="a.vtt"'), 'src="a.ogg" a11y-label="A"'), 206),
            (element('audio', element('track', '', 'src="a.vtt" kind="karaoke"'), 'src="a.ogg" a11y-label="A"'), 206),
            (element('audio', element('track', '', 'src="a.vtt" kind="descriptions"'), 'src="a.ogg" a11y-label="A"'), 0),
        ]
        for body, code in cases:
            with self.subTest(body=body):
                self.parse(document(body), code)

    def test_gauges(self):
        cases = [
            (element('progress', '', 'value="2" a11y-label="P"'), 206),
            (element('progress', '', 'value="-1" max="5" a11y-label="P"'), 206),
            (element('progress', '', 'max="0" a11y-label="P"'), 206),
            (element('progress', '', 'value="5" max="5" a11y-label="P"'), 0),
            (element('progress', '', 'value="1e3" max="5000" a11y-label="P"'), 206),
            (element('progress', '', 'value="01" max="5" a11y-label="P"'), 206),
            (element('progress', '', 'value="1." max="5" a11y-label="P"'), 206),
            (element('progress', '', 'value="0.1234567" a11y-label="P"'), 206),
            (element('progress', '', 'min="0" a11y-label="P"'), 203),
            (element('progress', ''), 207),
            (element('meter', '', 'a11y-label="M"'), 206),
            (element('meter', '', 'value="3" min="5" max="5" a11y-label="M"'), 206),
            (element('meter', '', 'value="11" max="10" a11y-label="M"'), 206),
            (element('meter', '', 'value="0.999999" a11y-label="M"'), 0),
            (element('meter', '', 'value="0.5"'), 207),
        ]
        for body, code in cases:
            with self.subTest(body=body):
                self.parse(document(body), code)

    def test_semantic_inline_attributes(self):
        good = ['2026-12-14', '08:30', '23:59:59', '2026-12-14T08:30', '2026-12-14T08:30:15Z', '2026-12-14T08:30-03:00']
        bad = ['2026-13-01', '2026-12-32', '24:00', '8:30', '2026-12-14 08:30', '2026-12-14T08:30+3', 'amanhã', '']
        for value in good + bad:
            with self.subTest(datetime=value):
                self.parse(document(p(element('time', 'x', f'datetime="{value}"'))), 0 if value in good else 206)
        self.parse(document(p(element('time', 'x'))), 206)
        self.parse(document(p(element('abbreviation', 'x', 'expansion=" "'))), 206)
        self.parse(document(p(element('mark', 'x', 'datetime="2026-01-01"'))), 203)
        self.parse(document(p('x', 'lang=" "')), 206)

    def test_form_validation_attributes(self):
        def form(control):
            return element('form', control)
        cases = [
            (element('input', '', 'kind="color" a11y-label="C"'), 206),
            (element('input', '', 'kind="number" min="5" max="1" a11y-label="N"'), 206),
            (element('input', '', 'kind="number" step="0" a11y-label="N"'), 206),
            (element('input', '', 'kind="number" step="-1" a11y-label="N"'), 206),
            (element('input', '', 'kind="range" min="a" a11y-label="N"'), 206),
            (element('input', '', 'kind="text" min="1" a11y-label="T"'), 203),
            (element('input', '', 'kind="number" max-length="1" a11y-label="N"'), 203),
            (element('input', '', 'kind="date" min="2026-02-30" a11y-label="D"'), 0),
            (element('input', '', 'kind="date" min="2026-1-1" a11y-label="D"'), 206),
            (element('input', '', 'kind="date" min="2026-12-01" max="2026-01-01" a11y-label="D"'), 206),
            (element('input', '', 'kind="date" step="7" a11y-label="D"'), 0),
            (element('input', '', 'kind="date" step="0" a11y-label="D"'), 206),
            (element('input', '', 'min-length="9" max-length="3" a11y-label="T"'), 206),
            (element('input', '', 'max-length="-3" a11y-label="T"'), 206),
            (element('textarea', '', 'min-length="1000000" a11y-label="T"'), 206),
            (element('input', '', 'kind="password" min-length="12" a11y-label="Senha"'), 0),
            (element('input', '', 'kind="radio" a11y-label="Sem nome"'), 206),
            (element('input', '', 'kind="email" checked="true" a11y-label="E"'), 206),
            (form(element('input', '', 'kind="radio" name="x" checked="true" a11y-label="A"') +
                  element('input', '', 'kind="radio" name="x" checked="true" a11y-label="B"')), 206),
            (element('input', '', 'kind="radio" name="x" checked="true" a11y-label="A"') +
             element('input', '', 'kind="radio" name="x" checked="true" a11y-label="B"'), 206),
            (form(element('input', '', 'kind="radio" name="x" checked="true" a11y-label="A"')) +
             form(element('input', '', 'kind="radio" name="x" checked="true" a11y-label="B"')), 0),
            (form(element('input', '', 'kind="radio" name="x" checked="true" a11y-label="A"') +
                  element('input', '', 'kind="radio" name="y" checked="true" a11y-label="B"') +
                  element('input', '', 'kind="radio" name="x" checked="false" a11y-label="C"')), 0),
            (form(element('input', '', 'kind="radio" name="x" a11y-label="A"') + element('input', '', 'name="x" a11y-label="B"')), 205),
            (form(element('select', element('option', 'a', 'selected="true"') + element('option', 'b', 'selected="true"'),
                          'name="s" multiple="false" a11y-label="S"')), 206),
            (element('select', element('option', 'a'), 'multiple="1" a11y-label="S"'), 206),
        ]
        for body, code in cases:
            with self.subTest(body=body):
                self.parse(document(body), code)

    def test_accessibility_description_and_dialog(self):
        self.parse(document(p('x', 'a11y-description="nada"')), 207)
        self.parse(document(p('x', 'id="eu" a11y-description="eu"')), 207)
        self.parse(document(p('x', 'a11y-description="1x"')), 206)
        self.parse(document(element('dialog', p('x'))), 207)
        self.parse(document(element('dialog', p('x'), 'a11y-label="D" open="talvez"')), 206)
        self.parse(document(element('label', 'Carga', 'for="c"') + element('meter', '', 'id="c" value="1"')), 0)
        self.parse(document(element('label', 'Vídeo', 'for="v"') + element('video', '', 'id="v" src="a.mp4" a11y-label="V"')), 207)

    def test_editor_reports_several_03_errors(self):
        source = document(element('video', '', 'src="a.mp4"') + element('meter', '', 'a11y-label="M"') + p('x', 'a11y-description="z"'))
        codes = sorted(d[0] for d in self.inspect(source)[0])
        self.assertEqual(codes, [206, 207, 207])

    def test_query_and_version_api(self):
        literal = catalog.bootstrap.literal(document(ALL))
        self.accepted(catalog.bootstrap.PREFIX + catalog.bootstrap.main(
            'own s:documents::Store=try_new documents::Store(400000,2000,100);assert(htdl::max_kind()==63);'
            f'assert(htdl::load_catalog(s,1,{literal}).code==0);'
            '{borrow d:documents::Document=s.active_document();'
            'assert(htdl::version(d.nodes())==3 && htdl::version_03(d.nodes()) && !htdl::version_02(d.nodes()));'
            'val m:doctree::NodeId=htdl::query(d.nodes(),56,utf8(""),new doctree::NodeId());'
            'assert(!doctree::absent(m) && htdl::kind(d.nodes(),m)==56);'
            'assert(htdl::value_equals(d.nodes(),htdl::attribute(d.nodes(),m,42),utf8("-10")));'
            'val v:doctree::NodeId=htdl::query(d.nodes(),46,utf8(""),new doctree::NodeId());'
            'assert(htdl::value_equals(d.nodes(),htdl::attribute(d.nodes(),v,37),utf8("capa.png")));'
            'assert(!doctree::absent(htdl::query(d.nodes(),63,utf8(""),new doctree::NodeId())));'
            'assert(doctree::absent(htdl::query(d.nodes(),64,utf8(""),new doctree::NodeId())));'
            'assert(doctree::absent(htdl::attribute(d.nodes(),v,51)));}'))


if __name__ == '__main__':
    # Os testes herdados já rodam nos próprios arquivos.
    for cls in (catalog.base.Evolution, catalog.Catalog, v02.HTDL02):
        for name in list(vars(cls)):
            if name.startswith('test_'):
                delattr(cls, name)
    unittest.main(verbosity=2)
