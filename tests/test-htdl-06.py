"""HTDL 0.6: bibliotecas de componentes (.htdc), Libraries, load_catalog_with,
check_library e o diagnóstico H208.

O driver tests/fixtures/htdl-library-driver.assis recebe a página e as
bibliotecas separadas pelo byte 0 (uma parte que é só o byte 1 é uma biblioteca
que não baixou); um primeiro byte 2 confere o resto como biblioteca sozinha.
"""
import importlib.util
from pathlib import Path
import subprocess
import unittest

spec = importlib.util.spec_from_file_location('htdl05', Path(__file__).with_name('test-htdl-05.py'))
v05 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v05)
catalog = v05.catalog
element = catalog.element
base = catalog.base
ROOT = catalog.ROOT

TITLE = '<div type="title">T</div>'


def link(src='loja.htdc'):
    return element('components', '', f'src="{src}"')


def document(body='', head=None, version='0.6'):
    return v05.document(body, TITLE + link() if head is None else head, version)


def library(content, version='0.6', attrs=' lang="pt-BR"'):
    return f'<div type="library" version="{version}"{attrs}>{content}</div>'


def component(name, template, base_type='article'):
    return element('component', template, f'name="{name}" base="{base_type}"')


def slot(name, content=''):
    return element('slot', content, f'name="{name}"')


PRODUTO = component('x-produto', element('heading', slot('nome', 'Produto'), 'level="3"') + element('paragraph', slot('preco')))
LOJA = library('\n  ' + PRODUTO + '\n  <!-- comentário -->\n')
USO = element('x-produto', slot('nome', 'Café') + slot('preco', 'R$ 10'))


class HTDL06(catalog.Catalog):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.libraries = []
        for mode, flags in [('optimized', []), ('reference', ['--no-opt'])]:
            binary = Path(cls.shared.name) / (mode + '-library-driver.exe')
            r = subprocess.run([str(base.COMPILER), 'build', str(ROOT / 'tests/fixtures/htdl-library-driver.assis'),
                                '--safe', '--debug', '-o', str(binary), *flags], capture_output=True, timeout=60)
            if r.returncode:
                raise AssertionError(r.stderr.decode(errors='replace'))
            cls.libraries.append((mode, binary))

    def drive(self, data):
        outputs = []
        for mode, binary in self.libraries:
            r = subprocess.run([str(binary)], input=data, capture_output=True, timeout=30)
            self.assertEqual((r.returncode, r.stderr), (0, b''), (mode, r.stderr))
            outputs.append(r.stdout)
        self.assertEqual(outputs[0], outputs[1])
        return outputs[0].decode().splitlines()

    def load(self, page, *libraries, code=0, span=None):
        data = page.encode() + b''.join(b'\0' + (b'\1' if lib is None else lib.encode()) for lib in libraries)
        lines = self.drive(data)
        d = list(map(int, lines[0].split()))
        self.assertEqual(d[0], code, (page[:300], d))
        if span is not None:
            self.assertEqual(page.encode()[d[1]:d[2]].decode(), span)
        return lines

    def check(self, source, code=0):
        d = list(map(int, self.drive(b'\2' + source.encode())[0].split()))
        self.assertEqual(d[0], code, (source[:300], d))
        self.assertTrue(0 <= d[1] <= d[2] <= len(source.encode()))
        return d

    def tree(self, lines):
        """Elementos (tipo, nome do componente) na ordem do documento."""
        out = []
        for i in range(1, len(lines), 2):
            slot_id, kind, _, _, _, _, _ = map(int, lines[i].split())
            value = bytes.fromhex(lines[i + 1]).decode()
            if kind in (101, 154):
                out.append(value)
            elif kind == 2 and value.strip():
                out.append('"' + value.strip() + '"')
        return out

    def test_library_components_expand_into_the_page(self):
        lines = self.load(document(element('main', USO)), LOJA)
        self.assertEqual(self.tree(lines),
                         ['document', 'head', 'title', '"T"', 'components', 'body', 'main', 'article', 'x-produto',
                          'heading', '"Café"', 'paragraph', '"R$ 10"'])

    def test_example_page_and_library(self):
        page = (ROOT / 'exemplos/66_documento_06.htdl').read_text(encoding='utf-8')
        loja = (ROOT / 'exemplos/65_loja.htdc').read_text(encoding='utf-8')
        self.check(loja)
        lines = self.load(page, loja)
        names = self.tree(lines)
        self.assertEqual(names.count('x-produto'), 2)
        self.assertEqual(names.count('x-selo'), 2)
        self.assertIn('"Envio grátis"', names)
        self.assertNotIn('component', names)
        self.assertNotIn('library', names)
        # Sem a biblioteca, a página não ativa; load_catalog sozinho recusa o uso desconhecido.
        self.load(page, code=208, span=link('65_loja.htdc'))
        self.parse(page, 203)

    def test_links_and_libraries_must_match(self):
        two = TITLE + link('a.htdc') + link('b.htdc')
        self.load(document(''), code=208, span=link())
        self.load(document(''), None, code=208, span=link())
        self.load(document('', two), LOJA, code=208, span=link('b.htdc'))
        self.load(document(''), LOJA, LOJA, code=208, span=link())
        self.load(document('', TITLE), LOJA, code=208)
        self.load(document('', TITLE))
        self.load(document('', two), LOJA, library(component('x-outro', element('paragraph', 'x'))))
        self.load(document('', two), LOJA, None, code=208, span=link('b.htdc'))

    def test_load_catalog_alone_still_accepts_links(self):
        self.parse(document(''))
        self.parse(document(element('x-produto', slot('nome', 'x'))), 203)

    def test_invalid_library_is_h208_at_its_link(self):
        bad = [
            library(element('paragraph', 'x')),
            library('texto solto'),
            library(PRODUTO, version='0.3'),
            library(PRODUTO, version='0.7'),
            library(PRODUTO, attrs=' id="a"'),
            library(PRODUTO, attrs=' lang=" "'),
            library(PRODUTO) + library(PRODUTO),
            '<div type="document" version="0.6" lang="pt-BR"></div>',
            library(component('produto', element('paragraph', 'x'))),
            library(component('x-a', element('paragraph', 'x', 'id="a"'))),
            library(component('x-a', element('paragraph', 'x', 'data-cor="azul"'))),
            library(component('x-a', element('bogus', 'x'))),
            library(component('x-a', element('paragraph', 'x'), 'script')),
            library(''.join(component(f'x-a{i}', element('paragraph', 'x')) for i in range(257))),
            '<div type="library" version="0.6">',
            '\u0001',
        ]
        for lib in bad:
            with self.subTest(lib=lib[:120]):
                self.load(document(element('main', USO)), lib, code=208, span=link())

    def test_library_version_not_above_page(self):
        self.load(document(element('main', USO), version='0.5'), LOJA, code=208, span=link())
        self.load(document(element('main', USO), version='0.5'), library(PRODUTO, version='0.5'))
        self.load(document(element('main', USO)), library(PRODUTO, version='0.4'))
        # Um molde só usa tipos do catálogo da própria biblioteca.
        canvas = component('x-tela', element('canvas', '', 'a11y-label="Tela"'), 'container')
        self.load(document(''), library(canvas, version='0.4'))
        audio = component('x-som', element('audio', element('source', '', 'src="a.ogg" format="ogg"'), 'a11y-label="Som"'), 'container')
        self.load(document(''), library(audio, version='0.4'))
        components = component('x-l', element('components', '', 'src="a.htdc"'), 'container')
        self.load(document(''), library(components, version='0.4'), code=208)

    def test_repeated_names_are_h205_at_the_later_link(self):
        head = TITLE + link('a.htdc') + link('b.htdc')
        self.load(document('', head), LOJA, LOJA, code=205, span=link('b.htdc'))
        self.load(document('', TITLE + link() + PRODUTO), LOJA, code=205, span=link())
        self.load(document('', TITLE + PRODUTO + link()), LOJA, code=205, span=link())
        self.load(document('', TITLE + link()), library(PRODUTO + PRODUTO), code=205, span=link())

    def test_libraries_use_each_other_and_the_page(self):
        selo = component('x-selo', element('paragraph', slot('texto')), 'aside')
        usa_selo = component('x-caixa', element('x-selo', slot('texto', 'oi')), 'section')
        head = TITLE + link('a.htdc') + link('b.htdc')
        names = self.tree(self.load(document(element('x-caixa'), head), library(selo), library(usa_selo)))
        self.assertIn('x-selo', names)
        self.assertIn('"oi"', names)
        page_comp = component('x-pagina', element('paragraph', 'da página'), 'aside')
        names = self.tree(self.load(document(element('x-caixa2'), TITLE + link() + page_comp),
                                    library(component('x-caixa2', element('x-pagina'), 'section'))))
        self.assertIn('"da página"', names)
        # Recursão entre bibliotecas continua proibida.
        a = component('x-a', element('x-b'), 'section')
        b = component('x-b', element('x-a'), 'section')
        self.load(document(element('x-a'), head), library(a), library(b), code=204)

    def test_template_errors_found_on_use_point_to_the_link(self):
        lib = library(component('x-p', element('paragraph', element('heading', 'x', 'level="2"')), 'section'))
        self.load(document(element('x-p')), lib, code=204, span=link())
        self.load(document(''), lib)

    def test_check_library_alone(self):
        self.check(LOJA)
        self.check('\ufeff<!-- c -->' + library('<!-- vazia -->'))
        self.assertEqual(self.check(library(PRODUTO, version='0.8'), 200)[1], 0)
        d = self.check(library(component('x-a', element('bogus', 'x'))), 203)
        self.assertEqual(library(component('x-a', element('bogus', 'x'))).encode()[d[1]:d[2]], b'type="bogus"')
        self.check(library(PRODUTO + PRODUTO), 205)
        self.check(library('x'), 204)
        self.check('<div type="document" version="0.6"></div>', 204)
        self.check(library(PRODUTO, attrs=' href="a"'), 203)
        self.check(library(PRODUTO).replace('</div></div>', '</div>', 1)[:-6], 102)
        self.check('a' * 262145, 401)

    def test_library_links_lists_src_without_catalog_rules(self):
        page = catalog.bootstrap.literal(document(element('x-produto', slot('nome', 'x')),
                                                  TITLE + link('a.htdc') + link('https://example.org/b.htdc')))
        nine = catalog.bootstrap.literal(document('', TITLE + link('a.htdc') * 9))
        broken = catalog.bootstrap.literal('<div type="document"')
        empty = catalog.bootstrap.literal('<div type="document" version="0.6"></div>')
        self.accepted(catalog.bootstrap.PREFIX + catalog.bootstrap.main(
            'own s:documents::Store=try_new documents::Store(400000,2000,100);'
            'own out:htdl::Links=try_new htdl::Links(256);assert(out!=null && out.is_ready());'
            f'val n:int=htdl::library_links(s,1,{page},out);assert(n==2 && out.size()==2 && !s.has_candidate() && !s.has_active());'
            '{borrow a:slice<byte>=out.get(0);assert(len(a)==6 && a[0]==97);}'
            '{borrow b:slice<byte>=out.get(1);assert(len(b)==26 && b[0]==104);}'
            f'val m:int=htdl::library_links(s,2,{nine},out);assert(m==9 && out.size()==8);'
            f'val bad:int=htdl::library_links(s,3,{broken},out);assert(bad== -1 && out.size()==0);'
            f'val none:int=htdl::library_links(s,4,{empty},out);assert(none==0);'
            'own tiny:htdl::Links=try_new htdl::Links(3);'
            f'val small:int=htdl::library_links(s,5,{page},tiny);assert(small== -1);'))

    def test_pages_with_library_type_are_invalid(self):
        self.parse(document(element('library', '', 'version="0.6"')), 204)
        self.parse(document(element('library', '', 'version="0.6"'), version='0.5'), 203)
        self.parse(library(PRODUTO), 204)

    def test_older_documents_stay_valid_as_06(self):
        for name in ['62_documento_04.htdl', '63_componentes.htdl', '64_documento_05.htdl']:
            source = (ROOT / 'exemplos' / name).read_text(encoding='utf-8')
            for old in ['version="0.4"', 'version="0.5"']:
                source = source.replace(old, 'version="0.6"', 1)
            with self.subTest(name=name):
                self.parse(source)

    def test_query_and_version_api(self):
        literal = catalog.bootstrap.literal(document(''))
        lib = catalog.bootstrap.literal(LOJA)
        self.accepted(catalog.bootstrap.PREFIX + catalog.bootstrap.main(
            'own s:documents::Store=try_new documents::Store(400000,2000,100);assert(htdl::max_kind()==73);'
            'own libs:htdl::Libraries=try_new htdl::Libraries(4096);assert(libs!=null && libs.is_ready());'
            f'val ok:bool=libs.add({lib});assert(ok && libs.size()==1 && libs.present(0) && libs.largest()=={len(LOJA.encode())});'
            f'assert(htdl::check_library(s,1,{lib}).code==0 && !s.has_candidate() && !s.has_active());'
            f'assert(htdl::load_catalog_with(s,2,{literal},libs).code==0);'
            '{borrow d:documents::Document=s.active_document();'
            'assert(htdl::version(d.nodes())==6 && htdl::version_06(d.nodes()) && !htdl::version_05(d.nodes()));'
            'assert(doctree::absent(htdl::query(d.nodes(),69,utf8(""),new doctree::NodeId())));'
            'assert(doctree::absent(htdl::query(d.nodes(),66,utf8(""),new doctree::NodeId())));}'
            'own none:htdl::Libraries=try_new htdl::Libraries(0);assert(none!=null && none.is_ready());val added:bool=none.add(utf8("a"));assert(!added);'
            'val marked:bool=none.add_missing();assert(marked && !none.present(0));{borrow empty:slice<byte>=none.source(0);assert(len(empty)==0);}'
            'own full:htdl::Libraries=try_new htdl::Libraries(16);for(let i:int=0;i<8;i++){assert(full.add(utf8("ab")));}'
            'val more:bool=full.add(utf8("a"));val gone:bool=full.add_missing();assert(!more && !gone && full.size()==8);'))


if __name__ == '__main__':
    # Os testes herdados já rodam nos próprios arquivos.
    for cls in (catalog.base.Evolution, catalog.Catalog):
        for name in list(vars(cls)):
            if name.startswith('test_'):
                delattr(cls, name)
    unittest.main(verbosity=2)
