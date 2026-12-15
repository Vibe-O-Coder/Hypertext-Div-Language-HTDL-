"""HTDL 0.4: componentes próprios (component, slot e tipos x-*).

Um uso de componente é expandido antes de qualquer conferência. Os testes
comparam a árvore ativada com a árvore XML independente do documento escrito
já expandido à mão, e conferem que um uso inválido recebe o diagnóstico da
árvore expandida.
"""
import importlib.util
from pathlib import Path
import subprocess
import unittest

spec = importlib.util.spec_from_file_location('htdl04', Path(__file__).with_name('test-htdl-04.py'))
v04 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v04)
catalog = v04.catalog
catalog.KEYS.update({'base': 53, 'component': 54})
element = catalog.element
p = v04.p
bootstrap = catalog.bootstrap


def document(body='', components='', version='0.4'):
    return v04.document(body, '<div type="title">Loja</div>' + components, version)


def component(name, base, template):
    return element('component', template, f'name="{name}" base="{base}"')


def slot(name, content=''):
    return element('slot', content, f'name="{name}"')


PRODUTO = component('x-produto', 'article',
                    element('heading', slot('nome'), 'level="3"') + p(slot('preco')) + slot('extra', p('Sem detalhes')))


class Componentes(catalog.Catalog):
    def tree(self, source):
        """Árvore ativada como (atributos, conteúdo), igual ao oráculo XML."""
        data = source.encode()
        outputs = []
        for mode, binary in self.drivers:
            r = subprocess.run([str(binary)], input=data, capture_output=True, timeout=30)
            self.assertEqual((r.returncode, r.stderr), (0, b''), (mode, r.stderr))
            outputs.append(r.stdout)
        self.assertEqual(outputs[0], outputs[1])
        lines = outputs[0].decode().splitlines()
        self.assertEqual(int(lines[0].split()[0]), 0, lines[0])
        records = []
        for i in range(1, len(lines), 2):
            slot_id, kind, pi, parent, start, end, size = map(int, lines[i].split())
            records.append(dict(slot=slot_id, kind=kind, parent_instance=pi, parent=parent, start=start, end=end,
                                value=bytes.fromhex(lines[i + 1]).decode()))
        children = {}
        for n in records:
            if n['parent_instance']:
                children.setdefault(n['parent'], []).append(n)
        names = {v + 100: k for k, v in catalog.KEYS.items()}

        def visit(n):
            attrs, content = {}, []
            for child in children.get(n['slot'], []):
                if child['kind'] > 100:
                    key = (data[child['start']:child['end']].split(b'=')[0].strip().decode() if child['kind'] == 200
                           else names[child['kind']])
                    attrs[key] = child['value']
                else:
                    value = visit(child) if child['kind'] == 1 else child['value']
                    if isinstance(value, str) and content and isinstance(content[-1], str):
                        content[-1] += value
                    else:
                        content.append(value)
            return attrs, content
        return visit(records[0])

    def expands_to(self, source, expected):
        got = self.tree(source)
        marks = []

        def strip(node):
            attrs, content = node
            if 'component' in attrs:
                marks.append(attrs.pop('component'))
            for c in content:
                if isinstance(c, tuple):
                    strip(c)
        strip(got)
        self.assertEqual(got, bootstrap.xml_model(expected.encode()))
        self.assertEqual(self.inspect(source), ([], 0))
        return marks

    def test_use_expands_to_base_with_slots_and_defaults(self):
        use = element('x-produto', slot('nome', 'Café') + ' ' + slot('preco', 'R$ 5'), 'a11y-label="Café" class="destaque"')
        expected = element('article', element('heading', 'Café', 'level="3"') + p('R$ 5') + p('Sem detalhes'),
                           'a11y-label="Café" class="destaque"')
        marks = self.expands_to(document(element('main', use), PRODUTO), document(element('main', expected)))
        self.assertEqual(marks, ['x-produto'])

    def test_slot_content_moves_with_inline_markup_and_blocks(self):
        use = element('x-produto', slot('nome', element('emphasis', 'Chá') + ' verde') + slot('preco', 'R$ 7') +
                      slot('extra', p('Orgânico') + element('list', element('item', p('100 g')))), 'a11y-label="Chá"')
        expected = element('article', element('heading', element('emphasis', 'Chá') + ' verde', 'level="3"') + p('R$ 7') +
                           p('Orgânico') + element('list', element('item', p('100 g'))), 'a11y-label="Chá"')
        self.expands_to(document(use, PRODUTO), document(expected))

    def test_ids_and_references_inside_slot_content_keep_working(self):
        form = component('x-campo', 'container', element('label', slot('rotulo'), 'for="email"') + slot('campo'))
        use = element('x-campo', slot('rotulo', 'E-mail') + slot('campo', element('input', '', 'id="email" kind="email" name="email"')))
        expected = element('container', element('label', 'E-mail', 'for="email"') + element('input', '', 'id="email" kind="email" name="email"'))
        self.expands_to(document(element('form', use), form), document(element('form', expected)))

    def test_components_use_other_components_and_repeat(self):
        preco = component('x-preco', 'span', element('strong', slot('valor')) + ' à vista')
        cartao = component('x-cartao', 'section', element('heading', slot('titulo'), 'level="2"') +
                           p('Por ' + element('x-preco', slot('valor', 'R$ 9'))))
        use = element('x-cartao', slot('titulo', 'A'), 'a11y-label="A"') + element('x-cartao', slot('titulo', 'B'), 'a11y-label="B"')
        one = lambda t: element('section', element('heading', t, 'level="2"') +
                                p('Por ' + element('span', element('strong', 'R$ 9') + ' à vista')), f'a11y-label="{t}"')
        marks = self.expands_to(document(use, preco + cartao), document(one('A') + one('B')))
        self.assertEqual(sorted(marks), ['x-cartao', 'x-cartao', 'x-preco', 'x-preco'])

    def test_slot_passes_through_to_an_inner_component(self):
        aviso = component('x-aviso', 'aside', p(element('strong', 'Aviso:') + ' ' + slot('texto')))
        secao = component('x-secao', 'section', slot('conteudo') + element('x-aviso', slot('texto', slot('nota', 'Sem nota'))))
        use = element('x-secao', slot('conteudo', p('A')) + slot('nota', 'Hoje'), 'a11y-label="S"')
        expected = element('section', p('A') + element('aside', p(element('strong', 'Aviso:') + ' Hoje')), 'a11y-label="S"')
        self.expands_to(document(use, aviso + secao), document(expected))
        empty = element('x-secao', slot('conteudo', p('A')), 'a11y-label="S"')
        expected = element('section', p('A') + element('aside', p(element('strong', 'Aviso:') + ' Sem nota')), 'a11y-label="S"')
        self.expands_to(document(empty, aviso + secao), document(expected))

    def test_editor_reports_expanded_diagnostics(self):
        bad = document(element('x-produto', slot('preco', 'B'), 'a11y-label="A"'), PRODUTO)
        ds, truncated = self.inspect(bad)
        self.assertEqual(([d[0] for d in ds], truncated), ([206], 0))
        ds, _ = self.inspect(document(element('x-nada'), PRODUTO))
        self.assertEqual([d[0] for d in ds], [203])

    def test_example_document_is_valid(self):
        source = (catalog.ROOT / 'exemplos/63_componentes.htdl').read_text(encoding='utf-8')
        self.parse(source)
        self.assertEqual(self.inspect(source), ([], 0))

    def test_component_api(self):
        literal = bootstrap.literal(document(element('x-produto', slot('nome', 'Café') + slot('preco', 'R$ 5'), 'a11y-label="Café"'), PRODUTO))
        self.accepted(bootstrap.PREFIX + bootstrap.main(
            'own s:documents::Store=try_new documents::Store(200000,1000,100);assert(htdl::max_kind()==67);'
            f'assert(htdl::load_catalog(s,1,{literal}).code==0);'
            '{borrow d:documents::Document=s.active_document();'
            'val a:doctree::NodeId=htdl::query(d.nodes(),39,utf8(""),new doctree::NodeId());assert(!doctree::absent(a));'
            'assert(htdl::value_equals(d.nodes(),htdl::attribute(d.nodes(),a,54),utf8("x-produto")));'
            'assert(htdl::value_equals(d.nodes(),htdl::attribute(d.nodes(),a,1),utf8("article")));'
            'assert(doctree::absent(htdl::query(d.nodes(),66,utf8(""),new doctree::NodeId())));'
            'assert(doctree::absent(htdl::query(d.nodes(),67,utf8(""),new doctree::NodeId())));}'))

    def test_older_versions_reject_components(self):
        use = element('x-produto', slot('nome', 'Café') + slot('preco', 'R$ 5'), 'a11y-label="Café"')
        for version in ['0.1', '0.2', '0.3']:
            with self.subTest(version=version):
                self.parse(document('', PRODUTO, version), 203)
                self.parse(document(use, '', version), 203)

    def test_invalid_declarations(self):
        h = element('heading', slot('t'), 'level="2"')
        cases = [
            (component('produto', 'article', h), 206),
            (component('x-', 'article', h), 206),
            (component('x-Produto', 'article', h), 206),
            (component('x--a', 'article', h), 206),
            (element('component', h, 'name="x-a"'), 206),
            (component('x-a', 'body', h), 206),
            (component('x-a', 'script', h), 206),
            (component('x-a', 'x-b', h), 206),
            (component('x-a', 'article', h) + component('x-a', 'section', h), 205),
            (element('component', h, 'name="x-a" base="article" class="c"'), 203),
            (component('x-a', 'article', element('heading', slot('t'), 'level="2" id="titulo"')), 203),
            (component('x-a', 'article', slot('t') + slot('t')), 205),
            (component('x-a', 'article', slot('t', slot('u'))), 204),
            (component('x-a', 'article', element('slot', '', 'name="t" class="c"')), 203),
            (component('x-a', 'article', element('slot', '', 'name="1t"')), 206),
            (component('x-a', 'article', component('x-b', 'section', h)), 204),
        ]
        for components, code in cases:
            with self.subTest(components=components):
                self.parse(document('', components), code)
        self.parse(document(component('x-a', 'article', h)), 204)

    def test_invalid_uses(self):
        cases = [
            (element('x-nada', slot('nome', 'A')), 203),
            (element('x-produto', p('solto') + slot('nome', 'A') + slot('preco', 'B'), 'a11y-label="A"'), 204),
            (element('x-produto', 'texto' + slot('nome', 'A'), 'a11y-label="A"'), 204),
            (element('x-produto', slot('nome', 'A') + slot('nome', 'B'), 'a11y-label="A"'), 205),
            (element('x-produto', slot('cor', 'A'), 'a11y-label="A"'), 204),
            (element('x-produto', element('slot', 'A', 'name="nome" class="c"'), 'a11y-label="A"'), 203),
            (slot('nome', 'A'), 204),
            # Diagnostics of the expanded tree: an empty heading and a block inside a heading.
            (element('x-produto', slot('preco', 'B'), 'a11y-label="A"'), 206),
            (element('x-produto', slot('nome', p('A')) + slot('preco', 'B'), 'a11y-label="A"'), 204),
            # Attributes are checked against the base type.
            (element('x-produto', slot('nome', 'A') + slot('preco', 'B'), 'a11y-label="A" href="#x"'), 203),
            (p(element('x-produto', slot('nome', 'A') + slot('preco', 'B'), 'a11y-label="A"')), 204),
        ]
        for body, code in cases:
            with self.subTest(body=body):
                self.parse(document(body, PRODUTO), code)
        # Two uses of a component never duplicate ids, because templates hold none;
        # ids passed through slots are still checked.
        twice = element('x-produto', slot('nome', element('span', 'A', 'id="n"')) + slot('preco', 'B'), 'a11y-label="A"')
        self.parse(document(twice + twice, PRODUTO), 205)

    def test_recursion_and_depth(self):
        loop = component('x-a', 'section', element('x-a', ''))
        self.parse(document(element('x-a'), loop), 204)
        pair = component('x-a', 'section', element('x-b')) + component('x-b', 'section', element('x-a'))
        self.parse(document(element('x-a'), pair), 204)
        chain = ''.join(component(f'x-n{i}', 'section', element(f'x-n{i + 1}') if i < 8 else p('fim')) for i in range(9))
        self.parse(document(element('x-n0'), chain), 204)
        chain = ''.join(component(f'x-n{i}', 'section', element(f'x-n{i + 1}') if i < 7 else p('fim')) for i in range(8))
        self.parse(document(element('x-n0'), chain))

    def test_expansion_is_bounded(self):
        # Each level doubles the copies; the node limit stops it with H401.
        levels = ''.join(component(f'x-l{i}', 'section', element(f'x-l{i + 1}') * 2 if i < 7 else p('x' * 20) * 200)
                         for i in range(8))
        self.parse(document(element('x-l0'), levels), 401)


if __name__ == '__main__':
    for cls in (catalog.base.Evolution, catalog.Catalog):
        for name in list(vars(cls)):
            if name.startswith('test_'):
                delattr(cls, name)
    unittest.main(verbosity=2)
