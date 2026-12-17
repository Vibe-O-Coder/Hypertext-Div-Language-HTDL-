"""HTDL 0.7: cenas 3D (scene, model, camera, light e a chave shape).

Reaproveita os executáveis e o oráculo XML independente do teste do catálogo 0.1.
"""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('htdl05', Path(__file__).with_name('test-htdl-05.py'))
v05 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v05)
catalog = v05.catalog
catalog.KEYS.update({'shape': 58})
element = catalog.element


def document(body='', head=None, version='0.7'):
    return v05.document(body, head, version)


def scene(content, attrs='a11y-label="Cena"'):
    return element('scene', content, attrs)


def model(content='', attrs='shape="box" alt="Caixa"'):
    return element('model', content, attrs)


CAMERA = element('camera', '', 'kind="perspective"')
LIGHT = element('light', '', 'kind="directional"')
GLB = model('', 'src="modelos/tenis.glb" alt="Tênis"')
CENA = scene(CAMERA + LIGHT + model(GLB, 'shape="cylinder" alt="Pedestal"') + model(model() + model('', 'shape="sphere" alt=""')) +
             element('paragraph', 'Sem 3D'), 'a11y-label="Vitrine" width="800" height="450" controls="true" id="v" class="c"')


class HTDL07(catalog.Catalog):
    def test_scene_with_independent_xml_tree(self):
        source = document(element('main', CENA))
        self.parse(source, oracle=True)
        self.assertEqual(self.inspect(source), ([], 0))

    def test_example_document_is_valid(self):
        source = (catalog.ROOT / 'exemplos/67_cena_3d.htdl').read_text(encoding='utf-8')
        self.parse(source)
        self.assertEqual(self.inspect(source), ([], 0))

    def test_older_documents_stay_valid_as_07(self):
        for name in ['62_documento_04.htdl', '63_componentes.htdl', '64_documento_05.htdl']:
            source = (catalog.ROOT / 'exemplos' / name).read_text(encoding='utf-8')
            for old in ['version="0.4"', 'version="0.5"']:
                source = source.replace(old, 'version="0.7"', 1)
            with self.subTest(name=name):
                self.parse(source)

    def test_older_versions_reject_07(self):
        for version in ['0.5', '0.6']:
            with self.subTest(version=version):
                self.parse(document(CENA, version=version), 203)

    def test_scene_rules(self):
        cases = [
            (scene(''), 0),
            (scene('', ''), 207),
            (scene('', 'a11y-label="C" width="0"'), 206),
            (scene('', 'a11y-label="C" controls="sim"'), 206),
            (scene('', 'a11y-label="C" src="a.glb"'), 203),
            (scene(scene('')), 204),
            (element('container', scene('')), 0),
            (element('paragraph', scene('')), 204),
            (scene('texto'), 204),
            (scene(element('paragraph', 'Sem 3D') + model()), 204),
            (scene(element('paragraph', 'Sem 3D') + CAMERA), 204),
            (scene(model() + element('paragraph', 'a') + element('image', '', 'src="a.png" alt="A"')), 0),
            (scene(CAMERA * 4 + LIGHT * 8), 0),
            (scene(CAMERA * 5), 204),
            (scene(LIGHT * 9), 204),
            (scene(model() * 64), 0),
            (scene(model() * 65), 204),
            (scene(model(model() * 63)), 0),
            (scene(model(model() * 64)), 204),
            (scene(element('canvas', '', 'a11y-label="C"')), 0),
        ]
        for body, code in cases:
            with self.subTest(body=body[:160]):
                self.parse(document(body), code)

    def test_model_rules(self):
        cases = [
            (model('', 'src="a.glb" alt="A"'), 0),
            (model('', 'src="https://example.org/m/a.glb" alt=""'), 0),
            (model('', 'src="a.bin" format="glb" alt="A"'), 0),
            (model('', 'src="a.gltf" alt="A"'), 206),
            (model('', 'src="a.gltf" format="gltf" alt="A"'), 206),
            (model('', 'src="a.glb"'), 206),
            (model('', 'src="javascript:x.glb" alt="A"'), 206),
            (model('', 'src="a.glb" shape="box" alt="A"'), 204),
            (model('', 'shape="box"'), 206),
            (model('', 'shape="torus" alt="A"'), 206),
            (model('', ''), 0),
            (model('', 'alt="Grupo"'), 203),
            (model('', 'format="glb"'), 203),
            (model('texto'), 204),
            (model(element('paragraph', 'x')), 204),
            (model(CAMERA), 204),
            (model('', 'shape="cone" alt="A" a11y-label="x"'), 203),
            (model('', 'shape="plane" alt="A" kind="perspective"'), 203),
        ]
        for content, code in cases:
            with self.subTest(content=content):
                self.parse(document(scene(content)), code)
        nest = model()
        for _ in range(7):
            nest = model(nest, '')
        self.parse(document(scene(nest)))
        self.parse(document(scene(model(nest, ''))), 204)
        self.parse(document(model()), 204)
        self.parse(document(element('container', model())), 204)

    def test_camera_and_light(self):
        cases = [
            (element('camera', '', 'kind="orthographic" id="c"'), 0),
            (element('camera', '', ''), 206),
            (element('camera', '', 'kind="fisheye"'), 206),
            (element('camera', 'x', 'kind="perspective"'), 204),
            (element('light', '', 'kind="spot" class="s"'), 0),
            (element('light', '', 'kind="point"'), 0),
            (element('light', '', 'kind="ambient"'), 0),
            (element('light', '', 'kind="sun"'), 206),
            (element('light', '', 'kind="point" src="a.glb"'), 203),
            (element('light', LIGHT, 'kind="point"'), 204),
        ]
        for content, code in cases:
            with self.subTest(content=content):
                self.parse(document(scene(content)), code)
        self.parse(document(CAMERA), 204)
        self.parse(document(scene(model(LIGHT))), 204)
        self.parse(document(element('main', LIGHT)), 204)

    def test_components_with_3d_bases(self):
        head = ('<div type="title">T</div>' +
                element('component', model('', 'shape="box" alt="Tampa"'), 'name="x-caixote" base="model"') +
                element('component', CAMERA + model('', 'shape="sphere" alt="Bola"'), 'name="x-palco" base="scene"'))
        self.parse(document(element('x-palco', '', '') if False else
                            '<div type="x-palco"></div>', head), 207)
        body = scene(element('x-caixote', '', 'shape="box" alt="Caixote"'))
        self.parse(document(body, head))
        self.parse(document(element('x-caixote', '', 'shape="box" alt="C"'), head), 204)

    def test_query_and_version_api(self):
        literal = catalog.bootstrap.literal(document(CENA))
        self.accepted(catalog.bootstrap.PREFIX + catalog.bootstrap.main(
            'own s:documents::Store=try_new documents::Store(400000,2000,100);assert(htdl::max_kind()==73);'
            f'assert(htdl::load_catalog(s,1,{literal}).code==0);'
            '{borrow d:documents::Document=s.active_document();'
            'assert(htdl::version(d.nodes())==7 && htdl::version_07(d.nodes()) && !htdl::version_06(d.nodes()));'
            'val c:doctree::NodeId=htdl::query(d.nodes(),70,utf8("c"),new doctree::NodeId());assert(!doctree::absent(c));'
            'val m:doctree::NodeId=htdl::query(d.nodes(),71,utf8(""),new doctree::NodeId());'
            'assert(htdl::value_equals(d.nodes(),htdl::attribute(d.nodes(),m,58),utf8("cylinder")));'
            'assert(!doctree::absent(htdl::query(d.nodes(),72,utf8(""),new doctree::NodeId())));'
            'assert(!doctree::absent(htdl::query(d.nodes(),73,utf8(""),new doctree::NodeId())));}'))


if __name__ == '__main__':
    # Os testes herdados já rodam nos próprios arquivos.
    for cls in (catalog.base.Evolution, catalog.Catalog):
        for name in list(vars(cls)):
            if name.startswith('test_'):
                delattr(cls, name)
    unittest.main(verbosity=2)
