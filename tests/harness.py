"""Liga os testes deste repositório ao compilador e ao arcabouço de testes do AssisScript.

O compilador vem de um checkout do AssisScript (variável ASSISSCRIPT_ROOT, ou
uma pasta irmã ``AssisScript``/``.assisscript``). O módulo ``std/htdl.assis``
deste repositório entra pelo ASSIS_PATH e tem prioridade sobre a cópia
distribuída com o compilador, então os testes sempre exercitam este código.
"""
import importlib.util
import os
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def _assisscript():
    candidates = [os.environ.get('ASSISSCRIPT_ROOT'), REPO / '.assisscript', REPO.parent / 'AssisScript']
    for candidate in candidates:
        if candidate and (Path(candidate) / 'tests' / 'test-evolution.py').is_file():
            return Path(candidate).resolve()
    raise SystemExit('AssisScript não encontrado: defina ASSISSCRIPT_ROOT com um checkout do repositório')


ASSISSCRIPT = _assisscript()
if 'ASSIS_BIN' not in os.environ:
    os.environ['ASSIS_BIN'] = str(ASSISSCRIPT / 'bin' / ('assis.exe' if os.name == 'nt' else 'assis'))


def use_std_root(root):
    """Coloca ``root/std`` na frente das bibliotecas distribuídas com o compilador."""
    paths = [p for p in os.environ.get('ASSIS_PATH', '').split(os.pathsep) if p]
    root = str(Path(root).resolve())
    if root not in paths:
        paths.insert(0, root)
    os.environ['ASSIS_PATH'] = os.pathsep.join(paths)


use_std_root(REPO)


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def assisscript_test(file_name):
    """Carrega um módulo auxiliar de ``AssisScript/tests``."""
    return load(Path(file_name).stem.replace('-', '_'), ASSISSCRIPT / 'tests' / file_name)
