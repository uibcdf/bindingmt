"""Read a 7U2Z receptor with the checked local Vina runtime. No maps or search."""

import argparse
import json
import shutil
import sys
from hashlib import file_digest
from pathlib import Path
from tempfile import TemporaryDirectory

ENGINE = '5e9d470c913a1015a7110a14360a0bc0842988db307b95b69a2450f19d95e7cf'


def sha(path):
    with path.open('rb') as f:
        return file_digest(f, 'sha256').hexdigest()


def check(root, path, expected):
    assert sha(path) == expected and 'vina' not in sys.modules
    base = root / 'source-candidate-3611a93c-20261226'
    manifest = base / 'engine.json'
    assert sha(manifest) == ENGINE
    with TemporaryDirectory() as scratch:
        target = Path(scratch)
        pins = json.loads(manifest.read_bytes())
        for name, digest in pins.items():
            dest = target / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(base / 'inputs' / name, dest)
            assert sha(dest) == digest
        lib = target / 'engine/lib'
        sys.path.insert(0, str(lib / 'python3.14/site-packages'))
        import vina

        assert vina.__version__ == '1.2.7'
        reader = vina.Vina(cpu=1, seed=7126, verbosity=0)
        reader.set_receptor(str(path))
        assert sha(path) == expected
        mapped = {
            Path(line.split()[-1])
            for line in Path('/proc/self/maps').read_text().splitlines()
        }
        for name in pins:
            if (
                '/_vina_wrapper.' in name
                or 'libboost_thread' in name
                or 'libboost_filesystem' in name
            ):
                assert target / name in mapped
        print('Vina', vina.__version__, 'read', expected, 'using', ENGINE)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('local_data', type=Path)
    parser.add_argument('pdbqt', type=Path)
    parser.add_argument('digest')
    args = parser.parse_args()
    check(args.local_data, args.pdbqt, args.digest)
